"""
Insight Generator — identifies patterns, winners, failures, and recommendations.

Inputs:
  - PerformanceReport (from performance_tracker)
  - ContentScore (from content_scorer)
  - KPI snapshots
  - Content memory (techniques_used, hooks_used)

Output: InsightReport per insight.schema.json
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
WINNERS_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "winners.md"
REPORTS_DIR = ROOT / "Analytics-Agent" / "reports"

# Recommendation priorities and their thresholds
PRIORITY_THRESHOLDS = {
    "critical": {"score_below": 30, "fail_rate_above": 0.8},
    "high": {"score_below": 50, "fail_rate_above": 0.5},
    "medium": {"score_below": 70, "fail_rate_above": 0.3},
}

# Pattern categories
PATTERN_CATEGORIES = ["platform", "content_type", "timing", "topic", "format"]


# ── Loaders ─────────────────────────────────────────────────────────

def load_content_memory() -> dict[str, Any]:
    """Load content-memory.json."""
    path = CONTENT_MEMORY_PATH
    if not path.exists():
        return {"techniques_used": {}, "hooks_used": []}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_kpi_files() -> list[dict[str, Any]]:
    """Load all KPI JSON files."""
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


def load_score_report(day: int, date_str: str) -> Optional[dict[str, Any]]:
    """Load a previously saved content score report."""
    path = REPORTS_DIR / f"score-day-{day:03d}-{date_str}.json"
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_performance_report(day: int, date_str: str) -> Optional[dict[str, Any]]:
    """Load a previously saved performance report."""
    path = REPORTS_DIR / f"performance-day-{day:03d}-{date_str}.json"
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ── Pattern Detection ───────────────────────────────────────────────

def detect_platform_patterns(
    perf_report: dict[str, Any],
) -> list[dict[str, Any]]:
    """Identify patterns in platform performance."""
    patterns: list[dict[str, Any]] = []
    by_platform = perf_report.get("by_platform", {})

    for platform, data in by_platform.items():
        published = data.get("published", 0)
        success = data.get("success", 0)
        failed = data.get("failed", 0)
        if published == 0:
            continue

        fail_rate = failed / published
        success_rate = success / published

        if success_rate >= 0.9:
            patterns.append({
                "id": f"pat-platform-{platform}-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
                "description": f"Platform '{platform}' has high success rate ({success_rate:.0%})",
                "confidence": "high",
                "evidence": [f"{data.get('success', 0)}/{published} publishes succeeded"],
                "category": "platform",
            })
        elif fail_rate >= 0.5:
            patterns.append({
                "id": f"pat-platform-{platform}-fail-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
                "description": f"Platform '{platform}' has high failure rate ({fail_rate:.0%})",
                "confidence": "high",
                "evidence": [f"{failed}/{published} publishes failed"],
                "category": "platform",
            })

    return patterns


def detect_content_type_patterns(
    perf_report: dict[str, Any],
) -> list[dict[str, Any]]:
    """Identify patterns in content type performance."""
    patterns: list[dict[str, Any]] = []
    by_content_type = perf_report.get("by_content_type", {})

    for ct, data in by_content_type.items():
        published = data.get("published", 0)
        success = data.get("success", 0)
        if published == 0:
            continue

        success_rate = success / published
        if success_rate >= 0.85:
            patterns.append({
                "id": f"pat-ct-{ct}-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
                "description": f"Content type '{ct}' performs well ({success_rate:.0%} success)",
                "confidence": "medium",
                "evidence": [f"{success}/{published} {ct} posts succeeded"],
                "category": "content_type",
            })
        elif success_rate < 0.5:
            patterns.append({
                "id": f"pat-ct-{ct}-fail-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
                "description": f"Content type '{ct}' underperforms ({success_rate:.0%} success)",
                "confidence": "medium",
                "evidence": [f"{published - success}/{published} {ct} posts failed"],
                "category": "content_type",
            })

    return patterns


def detect_frequency_patterns(content_memory: dict[str, Any]) -> list[dict[str, Any]]:
    """Identify patterns in technique/hook usage frequency."""
    patterns: list[dict[str, Any]] = []
    techniques = content_memory.get("techniques_used", {})
    hooks = content_memory.get("hooks_used", [])

    if techniques:
        sorted_techs = sorted(techniques.items(), key=lambda x: x[1], reverse=True)
        top_techs = sorted_techs[:3]
        if top_techs:
            patterns.append({
                "id": f"pat-top-techniques-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
                "description": f"Most used techniques: {', '.join(t[0] for t in top_techs)}",
                "confidence": "high",
                "evidence": [f"{t[0]}: used {t[1]} times" for t in top_techs],
                "category": "topic",
            })

    if hooks:
        patterns.append({
            "id": f"pat-hooks-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
            "description": f"Content has {len(hooks)} hooks in rotation",
            "confidence": "medium",
            "evidence": [f"{len(hooks)} hooks registered in content-memory"],
            "category": "format",
        })

    return patterns


def detect_timing_patterns(kpis: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Identify patterns in publishing timing and cadence."""
    patterns: list[dict[str, Any]] = []
    if not kpis:
        return patterns

    # Check if publishing has consistent daily output
    queue_sizes = []
    for kpi in kpis:
        queue = kpi.get("queue", {})
        total = queue.get("total", 0)
        if total > 0:
            queue_sizes.append(total)

    if queue_sizes:
        avg_queue = sum(queue_sizes) / len(queue_sizes)
        if avg_queue < 50:
            patterns.append({
                "id": f"pat-queue-size-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
                "description": f"Queue is building: avg {avg_queue:.0f} items queued daily",
                "confidence": "medium",
                "evidence": [f"Average queue size: {avg_queue:.0f} across {len(queue_sizes)} KPI snapshots"],
                "category": "timing",
            })

    return patterns


# ── Winner/Failure Detection ────────────────────────────────────────

def detect_winners(
    score_report: Optional[dict[str, Any]],
    perf_report: dict[str, Any],
) -> list[dict[str, Any]]:
    """Identify winning content patterns from score and performance data."""
    winners: list[dict[str, Any]] = []

    # From score report
    if score_report:
        top_performers = score_report.get("top_performers", [])
        if top_performers:
            # Group by category
            by_category: dict[str, list] = defaultdict(list)
            for p in top_performers:
                cat = p.get("content_type", p.get("platform", "unknown"))
                by_category[cat].append(p)

            for cat, items in by_category.items():
                scores = [i.get("score", 0) for i in items]
                winners.append({
                    "category": f"content_type:{cat}",
                    "description": f"Top-performing content type: '{cat}' "
                                   f"(avg score: {sum(scores)/len(scores):.1f})",
                    "example_files": [i.get("file", "") for i in items[:5]],
                    "score_range": {
                        "min": min(scores),
                        "max": max(scores),
                    },
                })

    # From performance report — successful platform patterns
    by_platform = perf_report.get("by_platform", {})
    for platform, data in by_platform.items():
        published = data.get("published", 0)
        success = data.get("success", 0)
        if published > 0 and success / published >= 0.9:
            winners.append({
                "category": f"platform:{platform}",
                "description": f"Platform '{platform}' has {success}/{published} successful publishes",
                "example_files": [f"platform:{platform}"],
                "score_range": {"min": 80.0, "max": 100.0},
            })

    return winners


def detect_failures(
    score_report: Optional[dict[str, Any]],
    perf_report: dict[str, Any],
) -> list[dict[str, Any]]:
    """Identify failing content patterns."""
    failures: list[dict[str, Any]] = []

    # From score report
    if score_report:
        underperformers = score_report.get("underperformers", [])
        if underperformers:
            by_category: dict[str, list] = defaultdict(list)
            for p in underperformers:
                cat = p.get("content_type", p.get("platform", "unknown"))
                by_category[cat].append(p)

            for cat, items in by_category.items():
                scores = [i.get("score", 0) for i in items]
                failures.append({
                    "category": f"content_type:{cat}",
                    "description": f"Underperforming content type: '{cat}' "
                                   f"(avg score: {sum(scores)/len(scores):.1f})",
                    "example_files": [i.get("file", "") for i in items[:5]],
                    "score_range": {
                        "min": min(scores),
                        "max": max(scores),
                    },
                })

    # From performance report — failing platforms
    by_platform = perf_report.get("by_platform", {})
    for platform, data in by_platform.items():
        published = data.get("published", 0)
        failed = data.get("failed", 0)
        if published > 0 and failed / published >= 0.5:
            failures.append({
                "category": f"platform:{platform}",
                "description": f"Platform '{platform}' has {failed}/{published} failed publishes",
                "example_files": [f"platform:{platform}"],
                "score_range": {"min": 0.0, "max": 40.0},
            })

    return failures


# ── Recommendation Generation ───────────────────────────────────────

def generate_recommendations(
    patterns: list[dict[str, Any]],
    winners: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Generate actionable recommendations from detected patterns."""
    recommendations: list[dict[str, Any]] = []
    rec_id = 0

    # Recommendations from failures
    for f in failures:
        rec_id += 1
        category = f.get("category", "")
        priority = "critical" if f.get("score_range", {}).get("min", 100) < 30 else "high"

        target_agent = "Content-Agent"
        action = ""
        if category.startswith("platform:"):
            platform = category.split(":", 1)[1]
            action = f"Investigate and resolve publishing failures on '{platform}'"
            target_agent = "Publishing-Agent"
        elif category.startswith("content_type:"):
            ct = category.split(":", 1)[1]
            action = f"Review and improve '{ct}' content strategy — consider format or angle changes"
            target_agent = "Content-Agent"

        recommendations.append({
            "id": f"rec-{rec_id:03d}-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
            "priority": priority,
            "target_agent": target_agent,
            "action": action,
            "rationale": f"Detected underperformance: {f.get('description', '')}",
            "expected_impact": "Improved success rate and content quality",
        })

    # Recommendations from patterns
    for p in patterns:
        if p["category"] in ("platform", "content_type") and p["confidence"] == "high":
            rec_id += 1
            target = "Content-Agent"
            if p["category"] == "platform":
                target = "Publishing-Agent"
            recommendations.append({
                "id": f"rec-{rec_id:03d}-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
                "priority": "medium",
                "target_agent": target,
                "action": f"Leverage detected pattern: {p['description']}",
                "rationale": f"Pattern confidence: {p['confidence']}",
                "expected_impact": "Reinforce successful patterns for consistent performance",
            })

    # General content recommendations
    rec_id += 1
    recommendations.append({
        "id": f"rec-{rec_id:03d}-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
        "priority": "low",
        "target_agent": "Research-Agent",
        "action": "Refresh research on high-performing topics to feed into Content-Agent",
        "rationale": "Continuous research refresh keeps content relevant and competitive",
        "expected_impact": "Improved content relevance and engagement potential",
    })

    return recommendations


# ── Report Builder ──────────────────────────────────────────────────

def build_insight_report(
    day: int,
    date_str: str,
    perf_report: Optional[dict[str, Any]] = None,
    score_report: Optional[dict[str, Any]] = None,
    content_memory: Optional[dict[str, Any]] = None,
    kpis: Optional[list[dict[str, Any]]] = None,
) -> dict[str, Any]:
    """Build a full InsightReport from all available data."""
    perf_report = perf_report or load_performance_report(day, date_str) or {}
    score_report = score_report or load_score_report(day, date_str) or None
    content_memory = content_memory or load_content_memory()
    kpis = kpis or load_kpi_files()

    # Run pattern detection
    patterns: list[dict[str, Any]] = []
    patterns.extend(detect_platform_patterns(perf_report))
    patterns.extend(detect_content_type_patterns(perf_report))
    patterns.extend(detect_frequency_patterns(content_memory))
    patterns.extend(detect_timing_patterns(kpis))

    # Run winner/failure detection
    winners = detect_winners(score_report, perf_report)
    failures = detect_failures(score_report, perf_report)

    # Generate recommendations
    recommendations = generate_recommendations(patterns, winners, failures)

    report: dict[str, Any] = {
        "date": date_str,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "day": day,
        "patterns": patterns,
        "winners": winners,
        "failures": failures,
        "recommendations": recommendations,
        "metadata": {
            "sources_consulted": len(patterns) + len(winners) + len(failures) + 2,
            "patterns_found": len(patterns),
            "recommendations_generated": len(recommendations),
        },
    }

    return report


def save_insight_report(report: dict[str, Any], day: int, date_str: str) -> Path:
    """Save an insight report to disk and return its path."""
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"insight-day-{day:03d}-{date_str}.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    logger.info(f"Insight report saved: {path}")
    return path
