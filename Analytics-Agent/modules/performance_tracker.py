"""
Performance Tracker — reads publishing logs and aggregates performance metrics.

Data sources:
  - Analytics/posting-logs/publish-log.jsonl (canonical)
  - Analytics/posting-logs/cycles.jsonl
  - Analytics/publishing-logs/publish-*.jsonl (per-day logs)

Output: PerformanceReport per performance_report.schema.json
"""

import json
import logging
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Data Source Resolution ──────────────────────────────────────────

ROOT = Path(__file__).resolve().parent.parent.parent

PUBLISH_LOG_PATH = ROOT / "Analytics" / "posting-logs" / "publish-log.jsonl"
CYCLES_LOG_PATH = ROOT / "Analytics" / "posting-logs" / "cycles.jsonl"
PUBLISHING_LOGS_DIR = ROOT / "Analytics" / "publishing-logs"
REPORTS_DIR = ROOT / "Analytics-Agent" / "reports"

# ── Data Structures ─────────────────────────────────────────────────

PublishEntry = dict[str, Any]
CycleEntry = dict[str, Any]


# ── Loaders ─────────────────────────────────────────────────────────

def load_publish_log(path: Optional[Path] = None) -> list[PublishEntry]:
    """Load the canonical publish-log.jsonl into a list of dicts."""
    path = path or PUBLISH_LOG_PATH
    entries: list[PublishEntry] = []
    if not path.exists():
        logger.warning(f"Publish log not found: {path}")
        return entries
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError as e:
                    logger.warning(f"Skipping malformed line in {path}: {e}")
    return entries


def load_cycles_log(path: Optional[Path] = None) -> list[CycleEntry]:
    """Load cycles.jsonl into a list of dicts."""
    path = path or CYCLES_LOG_PATH
    entries: list[CycleEntry] = []
    if not path.exists():
        logger.warning(f"Cycles log not found: {path}")
        return entries
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError as e:
                    logger.warning(f"Skipping malformed line in {path}: {e}")
    return entries


def load_daily_publish_logs(date_str: Optional[str] = None) -> list[PublishEntry]:
    """Load per-day publishing logs. If date_str given, load only that day."""
    entries: list[PublishEntry] = []
    if not PUBLISHING_LOGS_DIR.exists():
        return entries

    pattern = f"publish-{date_str}.jsonl" if date_str else "publish-*.jsonl"
    for path in sorted(PUBLISHING_LOGS_DIR.glob(pattern)):
        entries.extend(load_publish_log(path))
    return entries


# ── Aggregators ─────────────────────────────────────────────────────

def aggregate_publish_log(entries: list[PublishEntry]) -> dict[str, Any]:
    """Summarize the publish log: totals, by-platform, by-content-type."""
    total = len(entries)
    success = sum(1 for e in entries if e.get("status") == "success")
    failed = sum(1 for e in entries if e.get("status") == "failed")
    unique_days = len({e.get("day") for e in entries if e.get("day") is not None})

    # By platform
    by_platform: dict[str, dict] = defaultdict(
        lambda: {"published": 0, "success": 0, "failed": 0, "engagement_score": 0.0, "topics": []}
    )
    for e in entries:
        plat = e.get("platform", "unknown")
        by_platform[plat]["published"] += 1
        by_platform[plat]["success"] += 1 if e.get("status") == "success" else 0
        by_platform[plat]["failed"] += 1 if e.get("status") == "failed" else 0

    # By content type (inferred from filename: {platform}-{content_type}-N.md)
    by_content_type: dict[str, dict] = defaultdict(
        lambda: {"published": 0, "success": 0, "failed": 0}
    )
    for e in entries:
        fname = e.get("file", "")
        # Extract content type from filename pattern: platform-content_type-N.ext
        parts = Path(fname).stem.split("-")
        content_type = "discovery"  # default
        if len(parts) >= 2:
            ct = parts[-3] if len(parts) >= 3 else parts[0]
            # Map known content type tokens
            ct_map = {"discovery": "discovery", "education": "education",
                      "product": "product", "trust": "trust"}
            content_type = ct_map.get(ct.lower(), "discovery")

        by_content_type[content_type]["published"] += 1
        by_content_type[content_type]["success"] += 1 if e.get("status") == "success" else 0
        by_content_type[content_type]["failed"] += 1 if e.get("status") == "failed" else 0

    return {
        "total_published": total,
        "total_success": success,
        "total_failed": failed,
        "unique_days": unique_days,
        "average_daily": round(total / unique_days, 1) if unique_days > 0 else 0.0,
        "by_platform": dict(by_platform),
        "by_content_type": dict(by_content_type),
    }


def aggregate_cycles(entries: list[CycleEntry]) -> list[dict]:
    """Summarize cycle completions from cycles.jsonl."""
    return [
        {
            "day": e.get("day"),
            "cycle": e.get("cycle"),
            "status": e.get("status"),
            "detail": e.get("detail", ""),
            "timestamp": e.get("timestamp"),
        }
        for e in entries
    ]


# ── Report Builder ──────────────────────────────────────────────────

def build_performance_report(
    day: int,
    date_str: str,
) -> dict[str, Any]:
    """Build a full PerformanceReport from available data sources."""
    publish_entries = load_publish_log()
    cycle_entries = load_cycles_log()
    daily_entries = load_daily_publish_logs(date_str)

    # Merge daily entries into the aggregate if they aren't already in publish-log
    all_publish = publish_entries + daily_entries
    # Deduplicate by (day, file, platform)
    seen = set()
    deduped = []
    for e in all_publish:
        key = (e.get("day"), e.get("file"), e.get("platform"))
        if key not in seen:
            seen.add(key)
            deduped.append(e)

    summary = aggregate_publish_log(deduped)
    by_platform = summary.pop("by_platform")
    by_content_type = summary.pop("by_content_type")

    # Recent posts (last 20 from publish log)
    recent = sorted(publish_entries, key=lambda x: x.get("timestamp", ""), reverse=True)[:20]

    report: dict[str, Any] = {
        "date": date_str,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "day": day,
        "summary": summary,
        "by_platform": by_platform,
        "by_content_type": by_content_type,
        "recent_posts": recent,
    }

    return report


def save_report(report: dict[str, Any], day: int, date_str: str) -> Path:
    """Save a performance report to disk and return its path."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"performance-day-{day:03d}-{date_str}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    logger.info(f"Performance report saved: {path}")
    return path
