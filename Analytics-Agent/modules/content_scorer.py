"""
Content Scorer — scores and ranks content performance.

Data sources:
  - PerformanceReport (from performance_tracker)
  - Analytics/content-memory.json (techniques_used frequency)
  - Analytics/kpi-*.json (KPI snapshots)

Scoring methodology:
  - success_rate: ratio of successful publishes per platform/content_type
  - frequency_score: how often a technique/hook is used (from content-memory)
  - composite_score: weighted combination (success_rate * 0.6 + frequency * 0.4)

Output: ContentScore per content_score.schema.json
"""

import json
import logging
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent.parent

CONTENT_MEMORY_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "content-memory.json"
KPI_GLOB = "Businesses/Digital-Products-Business/Analytics/kpi-[0-9]*.json"
REPORTS_DIR = ROOT / "Analytics-Agent" / "reports"

# Scoring weights
WEIGHT_SUCCESS_RATE = 0.6
WEIGHT_FREQUENCY = 0.4

# Content type classification for scoring
CONTENT_TYPES = ["discovery", "education", "product", "trust"]


# ── Loaders ─────────────────────────────────────────────────────────

def load_content_memory(path: Optional[Path] = None) -> dict[str, Any]:
    """Load content-memory.json."""
    path = path or CONTENT_MEMORY_PATH
    if not path.exists():
        logger.warning(f"Content memory not found: {path}")
        return {"techniques_used": {}, "hooks_used": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_kpi_files() -> list[dict[str, Any]]:
    """Load all KPI JSON files from Analytics/.

    NOTE: This function is currently unused (dead code). It was provisionally
    written for future KPI cross-validation. Callers currently exist in
    insight_generator.py and dashboard_builder.py (their own instances).
    """
    kpis: list[dict[str, Any]] = []
    for path in sorted(ROOT.glob(KPI_GLOB)):
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                kpis.append(data)
            else:
                logger.warning(f"Skipping non-dict KPI file {path} (type={type(data).__name__})")
        except (json.JSONDecodeError, OSError) as e:
            logger.warning(f"Failed to load KPI file {path}: {e}")
    return kpis


def load_performance_report(day: int, date_str: str) -> Optional[dict[str, Any]]:
    """Load a previously saved performance report."""
    path = REPORTS_DIR / f"performance-day-{day:03d}-{date_str}.json"
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ── Scorers ─────────────────────────────────────────────────────────

def score_by_platform(perf_report: dict[str, Any]) -> list[dict[str, Any]]:
    """Score each platform based on success rate."""
    by_platform = perf_report.get("by_platform", {})
    scored: list[dict[str, Any]] = []
    for platform, data in by_platform.items():
        published = data.get("published", 0)
        success = data.get("success", 0)
        success_rate = (success / published * 100) if published > 0 else 0.0
        engagement = data.get("engagement_score", 0.0)

        # Composite score: success rate weighted + engagement modifier
        score = (success_rate * 0.7) + (min(engagement, 100) * 0.3)
        scored.append({
            "file": f"platform:{platform}",
            "platform": platform,
            "content_type": "aggregate",
            "score": round(min(score, 100), 1),
            "status": "success" if success_rate >= 50 else "failed",
            "engagement_weight": engagement,
        })
    return scored


def score_by_content_type(
    perf_report: dict[str, Any],
    content_memory: Optional[dict[str, Any]] = None,
) -> list[dict[str, Any]]:
    """Score each content type by success rate and usage frequency."""
    by_content_type = perf_report.get("by_content_type", {})
    memory = content_memory or load_content_memory()
    techniques = memory.get("techniques_used", {})

    scored: list[dict[str, Any]] = []
    max_freq = max(techniques.values()) if techniques else 1

    for ct in CONTENT_TYPES:
        data = by_content_type.get(ct, {"published": 0, "success": 0, "failed": 0})
        published = data.get("published", 0)
        success = data.get("success", 0)
        success_rate = (success / published * 100) if published > 0 else 0.0

        # Frequency score: how many techniques of this type are in use
        freq_count = sum(1 for t in techniques if ct.lower() in t.lower())
        frequency_score = min((freq_count / max(max_freq, 1)) * 100, 100)

        composite = (success_rate * WEIGHT_SUCCESS_RATE) + (frequency_score * WEIGHT_FREQUENCY)
        scored.append({
            "file": f"content_type:{ct}",
            "platform": "all",
            "content_type": ct,
            "score": round(min(composite, 100), 1),
            "status": "success" if success_rate >= 50 else "failed",
        })
    return scored


def score_recent_posts(
    perf_report: dict[str, Any],
) -> list[dict[str, Any]]:
    """Score individual recent posts from the performance report."""
    recent = perf_report.get("recent_posts", [])
    scored: list[dict[str, Any]] = []
    for i, post in enumerate(recent):
        status = post.get("status", "unknown")
        base_score = 80.0 if status == "success" else 30.0 if status == "failed" else 50.0
        scored.append({
            "file": post.get("file", f"post-{i}"),
            "platform": post.get("platform", "unknown"),
            "content_type": post.get("content_type", "unknown"),
            "score": round(base_score, 1),
            "status": status,
            "rank": i + 1,
        })
    return scored


# ── Thresholds ──────────────────────────────────────────────────────

def compute_thresholds(all_scores: list[float]) -> dict[str, float]:
    """Compute score distribution thresholds."""
    if not all_scores:
        return {"mean": 0.0, "median": 0.0, "top": 0.0, "bottom": 0.0}
    sorted_scores = sorted(all_scores)
    n = len(sorted_scores)
    mean = sum(sorted_scores) / n
    median = sorted_scores[n // 2] if n % 2 == 1 else (sorted_scores[n // 2 - 1] + sorted_scores[n // 2]) / 2
    top_idx = max(int(n * 0.75) - 1, 0)
    bottom_idx = min(int(n * 0.25), n - 1)
    return {
        "mean": round(mean, 1),
        "median": round(median, 1),
        "top": round(sorted_scores[top_idx], 1),
        "bottom": round(sorted_scores[bottom_idx], 1),
    }


# ── Report Builder ──────────────────────────────────────────────────

def build_content_score(
    day: int,
    date_str: str,
    perf_report: Optional[dict[str, Any]] = None,
) -> dict[str, Any]:
    """Build a full ContentScore report."""
    if perf_report is None:
        perf_report = load_performance_report(day, date_str)
    if perf_report is None:
        perf_report = {}

    content_memory = load_content_memory()

    # Score by dimension
    platform_scores = score_by_platform(perf_report)
    content_type_scores = score_by_content_type(perf_report, content_memory)
    post_scores = score_recent_posts(perf_report)

    # Combine all scored items
    all_scored = platform_scores + content_type_scores + post_scores
    all_scores = [s["score"] for s in all_scored]
    thresholds = compute_thresholds(all_scores)

    # Rank all scored items
    ranked = sorted(all_scored, key=lambda x: x["score"], reverse=True)
    for i, item in enumerate(ranked):
        item["rank"] = i + 1

    top_threshold_val = thresholds["top"]
    bottom_threshold_val = thresholds["bottom"]

    top_performers = [s for s in ranked if s["score"] >= top_threshold_val]
    underperformers = [s for s in ranked if s["score"] <= bottom_threshold_val]

    report: dict[str, Any] = {
        "date": date_str,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "day": day,
        "score_summary": {
            "total_scored": len(all_scored),
            "mean_score": thresholds["mean"],
            "median_score": thresholds["median"],
            "top_threshold": top_threshold_val,
            "bottom_threshold": bottom_threshold_val,
        },
        "ranked": ranked,
        "top_performers": top_performers,
        "underperformers": underperformers,
    }

    return report


def save_content_score(report: dict[str, Any], day: int, date_str: str) -> Path:
    """Save a content score report to disk and return its path."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"score-day-{day:03d}-{date_str}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    logger.info(f"Content score saved: {path}")
    return path
