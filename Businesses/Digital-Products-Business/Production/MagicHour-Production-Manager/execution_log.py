"""MagicHour Execution Log — Persistent Render History & Analytics.

Provides structured logging for every render event with:
  - Per-render JSON detail records
  - Error categorization with suggested recovery strategies
  - Performance metrics (render time, retry count, success rate)
  - Analytics integration (writes summary to Analytics/)
  - Queryable render history

Usage:
    log = ExecutionLog()
    log.log_render(
        batch_id="abc123", platform="tiktok",
        topic="Nervous System", success=True,
        duration_s=8, render_time_s=45,
        accounts_used=["1", "2"],
    )
    history = log.get_history(limit=10)
    stats = log.get_stats(days=7)
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, short_id, safe


# ── Constants ───────────────────────────────────────────────────────────────────

LOG_DIR = OUTPUT_DIR / "magichour" / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

RENDER_LOG = LOG_DIR / "renders.jsonl"
ERROR_LOG = LOG_DIR / "errors.jsonl"
DAILY_STATS_DIR = LOG_DIR / "daily"
DAILY_STATS_DIR.mkdir(exist_ok=True)

ANALYTICS_TARGET = (
    Path(__file__).resolve().parent.parent.parent.parent.parent.parent
    / "Analytics"
    / "revenue"
)
ANALYTICS_TARGET.mkdir(parents=True, exist_ok=True)


# ── Error Categories ───────────────────────────────────────────────────────────

ERROR_CATEGORIES = {
    "api_error": {
        "pattern": "API",
        "severity": "high",
        "recovery": "Check API key validity and network connectivity. Retry with different account.",
    },
    "submission_failed": {
        "pattern": "submission_failed",
        "severity": "high",
        "recovery": "API rejected the submission. Verify payload format, token validity, and account credits.",
    },
    "poll_failed": {
        "pattern": "poll_failed",
        "severity": "medium",
        "recovery": "Polling returned no valid result. The job may still be processing — check MagicHour dashboard.",
    },
    "timeout": {
        "pattern": "timed out",
        "severity": "medium",
        "recovery": "Render exceeded the 10-minute polling timeout. Consider longer timeout or smaller segments.",
    },
    "download_failed": {
        "pattern": "download_failed",
        "severity": "medium",
        "recovery": "Download URL was not available or returned an error. Retry the download.",
    },
    "no_healthy_accounts": {
        "pattern": "no_healthy_accounts",
        "severity": "high",
        "recovery": "All accounts are exhausted, rate-limited, or degraded. Wait for cooldown or add new API keys.",
    },
    "credit_exhausted": {
        "pattern": "402",
        "severity": "high",
        "recovery": "Account credit limit reached. Add credits or switch to a different account.",
    },
    "rate_limited": {
        "pattern": "429",
        "severity": "medium",
        "recovery": "Rate limited. Automatic 60s cooldown applied. Retry with different account.",
    },
    "executor_error": {
        "pattern": "executor_error",
        "severity": "critical",
        "recovery": "Internal executor error. Check system state and logs.",
    },
    "all_segments_failed": {
        "pattern": "all_segments_failed",
        "severity": "critical",
        "recovery": "All render segments failed. No video produced. Check account health and credits.",
    },
}


def categorize_error(error_str: str) -> dict:
    """Categorize an error string into a structured object.

    Returns:
        Dict with ``category``, ``severity``, and ``recovery`` keys.
    """
    if not error_str:
        return {
            "category": "unknown",
            "severity": "low",
            "recovery": "No error information available.",
        }

    for cat, info in ERROR_CATEGORIES.items():
        if info["pattern"].lower() in error_str.lower():
            return {
                "category": cat,
                "severity": info["severity"],
                "recovery": info["recovery"],
            }

    return {
        "category": "unclassified",
        "severity": "medium",
        "recovery": "Unclassified error. Check render logs and MagicHour API dashboard.",
    }


class ExecutionLog:
    """Persistent execution log for MagicHour renders.

    Tracks every render event with structured JSON records,
    error categorization, performance metrics, and daily stats
    aggregated for analytics.
    """

    def __init__(self):
        self.id = short_id()

    # ── Public API ──────────────────────────────────────────────────────────

    def log_render(
        self,
        batch_id: str,
        platform: str,
        topic: str,
        success: bool,
        duration_s: int = 0,
        render_time_s: float = 0,
        accounts_used: Optional[list[str]] = None,
        video_path: str = "",
        error: str = "",
        render_id: str = "",
        schedule_id: str = "",
    ) -> dict:
        """Record a single render event.

        Returns:
            The structured record that was logged.
        """
        now = now_iso()
        error_info = categorize_error(error) if error else {}

        record = {
            "record_id": f"r-{short_id()}",
            "batch_id": batch_id,
            "schedule_id": schedule_id,
            "render_id": render_id,
            "timestamp": now,
            "platform": platform,
            "topic": safe(topic[:100]),
            "success": success,
            "duration_s": duration_s,
            "render_time_s": round(render_time_s, 1),
            "accounts_used": accounts_used or [],
            "video_path": video_path,
            "error": error,
            "error_category": error_info.get("category", ""),
            "error_severity": error_info.get("severity", ""),
        }

        # Write to render log
        self._append_jsonl(RENDER_LOG, record)

        # Write to error log if failed
        if not success and error:
            error_record = {
                **record,
                "error_info": error_info,
                "recovery_suggestion": error_info.get("recovery", ""),
            }
            self._append_jsonl(ERROR_LOG, error_record)

        # Update daily stats
        self._update_daily_stats(record)

        return record

    def get_history(
        self,
        limit: int = 50,
        platform: Optional[str] = None,
        success_only: Optional[bool] = None,
        since: Optional[str] = None,
    ) -> list[dict]:
        """Query the render history.

        Args:
            limit: Max records to return.
            platform: Filter by platform.
            success_only: Filter by success/failure.
            since: ISO date string (e.g. '2026-07-01').

        Returns:
            List of render records, most recent first.
        """
        records = self._read_log(RENDER_LOG, reverse=True)

        if platform:
            records = [r for r in records if r.get("platform") == platform]
        if success_only is not None:
            records = [r for r in records if r.get("success") == success_only]
        if since:
            records = [r for r in records if r.get("timestamp", "")[:10] >= since]

        return records[:limit]

    def get_stats(self, days: int = 7) -> dict:
        """Get aggregated render statistics for the last N days.

        Returns:
            Dict with totals, success rate, platform breakdown, and errors.
        """
        since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
        records = self._read_log(RENDER_LOG, reverse=False)
        recent = [r for r in records if r.get("timestamp", "")[:10] >= since]

        total = len(recent)
        successful = sum(1 for r in recent if r.get("success"))
        failed = total - successful

        by_platform: dict[str, dict] = {}
        error_counts: dict[str, int] = defaultdict(int)

        for r in recent:
            plat = r.get("platform", "unknown")
            if plat not in by_platform:
                by_platform[plat] = {"total": 0, "successful": 0, "failed": 0}
            by_platform[plat]["total"] += 1
            if r.get("success"):
                by_platform[plat]["successful"] += 1
            else:
                by_platform[plat]["failed"] += 1

            cat = r.get("error_category", "")
            if cat:
                error_counts[cat] += 1

        avg_render_time = (
            sum(r.get("render_time_s", 0) for r in recent if r.get("render_time_s"))
            / max(sum(1 for r in recent if r.get("render_time_s")), 1)
        )

        return {
            "period_days": days,
            "since": since,
            "total_renders": total,
            "successful": successful,
            "failed": failed,
            "success_rate": round(successful / max(total, 1) * 100, 1),
            "avg_render_time_s": round(avg_render_time, 1),
            "by_platform": by_platform,
            "error_breakdown": dict(error_counts),
            "timestamp": now_iso(),
        }

    def get_error_report(self, days: int = 7) -> list[dict]:
        """Get all errors from the last N days with recovery suggestions.

        Returns:
            List of error records, most recent first.
        """
        since = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
        records = self._read_log(ERROR_LOG, reverse=True)
        return [r for r in records if r.get("timestamp", "")[:10] >= since]

    def export_to_analytics(self) -> dict:
        """Write current stats to the Analytics directory.

        Returns:
            The exported stats dict.
        """
        stats = self.get_stats(days=7)
        stats["exported_at"] = now_iso()
        stats["source"] = "MagicHour Execution Log"

        # Write to Analytics/revenue/magichour_stats.json
        path = ANALYTICS_TARGET / "magichour-stats.json"
        try:
            path.write_text(json.dumps(stats, indent=2, default=str), encoding="utf-8")
            print(f"[EXEC LOG] Stats exported to {path}")
        except OSError as exc:
            print(f"[EXEC LOG] Could not export: {exc}")

        return stats

    # ── Internal ────────────────────────────────────────────────────────────

    @staticmethod
    def _append_jsonl(path: Path, record: dict) -> None:
        """Append a JSON line to a log file."""
        try:
            with open(path, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, default=str) + "\n")
        except OSError as exc:
            print(f"[EXEC LOG] Write error {path.name}: {exc}")

    @staticmethod
    def _read_log(path: Path, reverse: bool = False) -> list[dict]:
        """Read all records from a JSONL log file."""
        if not path.exists():
            return []
        records = []
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError:
                        continue
        except OSError:
            return []

        if reverse:
            records.reverse()
        return records

    def _update_daily_stats(self, record: dict) -> None:
        """Update the daily stats file for today."""
        today = record.get("timestamp", "")[:10]
        if not today:
            return

        daily_file = DAILY_STATS_DIR / f"{today}.json"

        # Read existing or start fresh
        if daily_file.exists():
            try:
                stats = json.loads(daily_file.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                stats = self._empty_daily_stats()
        else:
            stats = self._empty_daily_stats()

        platform = record.get("platform", "unknown")
        success = record.get("success", False)

        stats["total"] += 1
        stats["by_platform"][platform] = stats["by_platform"].get(platform, 0) + 1
        if success:
            stats["successful"] += 1
            stats["by_platform_success"][platform] = stats["by_platform_success"].get(platform, 0) + 1
        else:
            stats["failed"] += 1
            stats["by_platform_failed"][platform] = stats["by_platform_failed"].get(platform, 0) + 1

        stats["last_update"] = now_iso()

        try:
            daily_file.write_text(json.dumps(stats, indent=2, default=str), encoding="utf-8")
        except OSError:
            pass

    @staticmethod
    def _empty_daily_stats() -> dict:
        return {
            "total": 0,
            "successful": 0,
            "failed": 0,
            "by_platform": {},
            "by_platform_success": {},
            "by_platform_failed": {},
            "last_update": "",
        }

    def __repr__(self) -> str:
        count = len(self._read_log(RENDER_LOG))
        return f"<ExecutionLog id={self.id} records={count}>"
