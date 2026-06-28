"""
Feedback Loop — converts Analytics-Agent insights into structured JSON contracts
for upstream agents (Research-Agent, Content-Agent).

Output: FeedbackReport per feedback.schema.json, written to:
  - Analytics/feedback/feedback-report.json (Engine contract)
  - Analytics-Agent/reports/feedback-*.json (local copy)

The Engine orchestrator reads feedback-report.json as a contract that
Research-Agent and Content-Agent can consume in subsequent daily runs.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent.parent

FEEDBACK_CONTRACT_DIR = ROOT / "Analytics" / "feedback"
FEEDBACK_CONTRACT_PATH = FEEDBACK_CONTRACT_DIR / "feedback-report.json"
REPORTS_DIR = ROOT / "Analytics-Agent" / "reports"


def build_feedback_report(
    day: int,
    date_str: str,
    cycle: str = "daily",
    target_agent: str = "Content-Agent",
    insight_report: Optional[dict[str, Any]] = None,
    perf_report: Optional[dict[str, Any]] = None,
    score_report: Optional[dict[str, Any]] = None,
    override_recommendations: Optional[list[dict[str, Any]]] = None,
) -> dict[str, Any]:
    """
    Build a structured FeedbackReport targeting a specific upstream agent.

    Converts analytical findings into actionable recommendations formatted
    as Engine contract files that Research-Agent and Content-Agent can parse.

    Args:
        day: Business day number
        date_str: ISO date string (YYYY-MM-DD)
        cycle: Feedback cycle ('daily', 'weekly', 'ad_hoc')
        target_agent: Intended recipient ('Research-Agent', 'Content-Agent',
                      'Media-Agent', 'Publishing-Agent', 'Orchestrator')
        insight_report: Pre-built InsightReport data (optional)
        perf_report: Pre-built PerformanceReport data (optional)
        score_report: Pre-built ContentScore data (optional)
        override_recommendations: Override auto-generated recommendations

    Returns:
        FeedbackReport dict
    """
    # If we have insight data, derive recommendations from it
    recommendations: list[dict[str, Any]] = []

    if override_recommendations:
        recommendations = override_recommendations
    elif insight_report:
        # Filter recommendations for the target agent
        all_recs = insight_report.get("recommendations", [])
        recommendations = [r for r in all_recs if r.get("target_agent") == target_agent]

        # If no agent-specific recommendations, include high-priority ones
        if not recommendations:
            recommendations = [r for r in all_recs if r.get("priority") in ("critical", "high")][:5]

    # If still empty, generate a basic recommendation
    if not recommendations:
        recommendations = [{
            "id": f"rec-gen-{datetime.now(timezone.utc).strftime('%Y%m%d')}",
            "priority": "medium",
            "category": "content_type",
            "action": "Continue producing content at current cadence",
            "rationale": "Insufficient performance data to generate targeted recommendations",
            "supporting_data": {"metric": "days_active", "value": day},
            "expected_impact": "Sustained content production builds the data foundation for optimization",
        }]

    # Gather source count
    sources = 0
    if insight_report:
        sources += 1
    if perf_report:
        sources += 1
    if score_report:
        sources += 1

    report: dict[str, Any] = {
        "date": date_str,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "day": day,
        "cycle": cycle,
        "target_agent": target_agent,
        "recommendations": recommendations,
        "insights_summary": _build_summary(insight_report, perf_report),
        "metadata": {
            "sources_consulted": sources,
            "recommendations_count": len(recommendations),
            "data_recency": f"Last updated: {datetime.now(timezone.utc).isoformat()}",
        },
    }

    return report


def _build_summary(
    insight_report: Optional[dict[str, Any]],
    perf_report: Optional[dict[str, Any]],
) -> str:
    """Build a human-readable summary from available reports."""
    parts: list[str] = []

    if perf_report:
        s = perf_report.get("summary", {})
        total = s.get("total_published", 0)
        success = s.get("total_success", 0)
        failed = s.get("total_failed", 0)
        parts.append(f"Total published: {total} ({success} ok, {failed} failed)")

    if insight_report:
        rec_count = len(insight_report.get("recommendations", []))
        winners_count = len(insight_report.get("winners", []))
        failures_count = len(insight_report.get("failures", []))
        parts.append(f"Insights: {winners_count} winners, {failures_count} failures, "
                     f"{rec_count} recommendations")

    return "; ".join(parts) if parts else "Analytics run completed."


def save_feedback_contract(report: dict[str, Any], day: int, date_str: str) -> Path:
    """
    Save the feedback report to the Engine contract location AND local reports/.
    The Engine orchestrator reads Analytics/feedback/feedback-report.json.
    """
    # Save to Engine contract location
    FEEDBACK_CONTRACT_DIR.mkdir(parents=True, exist_ok=True)
    with open(FEEDBACK_CONTRACT_PATH, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    logger.info(f"Feedback contract saved: {FEEDBACK_CONTRACT_PATH}")

    # Save local copy with day stamp
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    local_path = REPORTS_DIR / f"feedback-day-{day:03d}-{date_str}.json"
    with open(local_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, default=str)
    logger.info(f"Feedback report saved: {local_path}")

    return local_path


def load_feedback_contract() -> Optional[dict[str, Any]]:
    """Load the latest feedback contract from the Engine contract location."""
    if not FEEDBACK_CONTRACT_PATH.exists():
        logger.warning(f"Feedback contract not found: {FEEDBACK_CONTRACT_PATH}")
        return None
    with open(FEEDBACK_CONTRACT_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
