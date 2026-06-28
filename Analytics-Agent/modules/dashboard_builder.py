"""
Dashboard Builder — produces aggregated summaries for the Dashboard/.

Outputs:
  - Dashboard/daily-summary.md         — Daily performance summary
  - Dashboard/weekly-summary.md        — Weekly trends
  - Dashboard/platform-report.md       — Per-platform breakdown
  - Dashboard/revenue-summary.md       — Revenue metrics
  - Analytics-Agent/reports/*.json     — Structured JSON reports
"""

import json
import logging
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent.parent

DASHBOARD_DIR = ROOT / "Dashboard"
ANALYTICS_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics"
REPORTS_DIR = ROOT / "Analytics-Agent" / "reports"
REVENUE_DIR = ANALYTICS_DIR / "revenue"
KPI_GLOB = "Businesses/Digital-Products-Business/Analytics/kpi-[0-9]*.json"


# ── Loaders ─────────────────────────────────────────────────────────

def load_latest_revenue() -> dict[str, Any]:
    """Load the latest revenue JSON."""
    path = REVENUE_DIR / "latest-revenue.json"
    if not path.exists():
        return {"metrics": {}, "products": {}}
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_kpi_files() -> list[dict[str, Any]]:
    """Load all KPI files from Analytics/."""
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
    """Load a performance report."""
    path = REPORTS_DIR / f"performance-day-{day:03d}-{date_str}.json"
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def load_insight_report(day: int, date_str: str) -> Optional[dict[str, Any]]:
    """Load an insight report."""
    path = REPORTS_DIR / f"insight-day-{day:03d}-{date_str}.json"
    if not path.exists():
        return None
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


# ── Markdown Builders ───────────────────────────────────────────────

def build_daily_summary(
    day: int,
    date_str: str,
    perf_report: Optional[dict[str, Any]] = None,
    score_report: Optional[dict[str, Any]] = None,
    insight_report: Optional[dict[str, Any]] = None,
) -> str:
    """Build a daily summary markdown for Dashboard/daily-summary.md."""
    lines: list[str] = [
        f"# Daily Summary — {date_str}",
        f"",
        f"> **Generated:** {datetime.now(timezone.utc).isoformat()}",
        f"> **Day:** {day}",
        f"",
        f"---",
        f"",
    ]

    if perf_report:
        s = perf_report.get("summary", {})
        lines.extend([
            f"## Performance",
            f"",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total Published | {s.get('total_published', 0)} |",
            f"| Successful | {s.get('total_success', 0)} |",
            f"| Failed | {s.get('total_failed', 0)} |",
            f"| Unique Days | {s.get('unique_days', 0)} |",
            f"| Average Daily | {s.get('average_daily', 0)} |",
            f"",
        ])

        # Platform breakdown
        by_platform = perf_report.get("by_platform", {})
        if by_platform:
            lines.extend([
                f"### By Platform",
                f"",
                f"| Platform | Published | Success | Failed |",
                f"|----------|-----------|---------|--------|",
            ])
            for platform, data in sorted(by_platform.items()):
                lines.append(
                    f"| {platform} | {data.get('published', 0)} | "
                    f"{data.get('success', 0)} | {data.get('failed', 0)} |"
                )
            lines.append("")

        # Content type breakdown
        by_content_type = perf_report.get("by_content_type", {})
        if by_content_type:
            lines.extend([
                f"### By Content Type",
                f"",
                f"| Type | Published | Success | Failed |",
                f"|------|-----------|---------|--------|",
            ])
            for ct, data in sorted(by_content_type.items()):
                lines.append(
                    f"| {ct} | {data.get('published', 0)} | "
                    f"{data.get('success', 0)} | {data.get('failed', 0)} |"
                )
            lines.append("")

    if insight_report:
        patterns = insight_report.get("patterns", [])
        winners = insight_report.get("winners", [])
        failures = insight_report.get("failures", [])
        recommendations = insight_report.get("recommendations", [])

        if patterns:
            lines.extend([
                f"## Patterns",
                f"",
            ])
            for p in patterns:
                lines.append(f"- **{p.get('category')}** ({p.get('confidence')}): "
                             f"{p.get('description')}")
            lines.append("")

        if winners:
            lines.extend([
                f"## Winners",
                f"",
            ])
            for w in winners:
                sr = w.get("score_range", {})
                lines.append(f"- **{w.get('category')}**: {w.get('description')} "
                             f"(score: {sr.get('min', '?')}–{sr.get('max', '?')})")
            lines.append("")

        if failures:
            lines.extend([
                f"## Failures / Issues",
                f"",
            ])
            for f_item in failures:
                sr = f_item.get("score_range", {})
                lines.append(f"- **{f_item.get('category')}**: {f_item.get('description')} "
                             f"(score: {sr.get('min', '?')}–{sr.get('max', '?')})")
            lines.append("")

        if recommendations:
            lines.extend([
                f"## Recommendations",
                f"",
                f"| # | Priority | Agent | Action |",
                f"|---|----------|-------|--------|",
            ])
            for i, rec in enumerate(recommendations[:10], 1):
                lines.append(
                    f"| {i} | {rec.get('priority', '?')} | "
                    f"{rec.get('target_agent', '?')} | {rec.get('action', '')} |"
                )
            lines.append("")

    # Footer
    lines.extend([
        f"---",
        f"*Auto-generated by Analytics-Agent on {datetime.now(timezone.utc).isoformat()}*",
    ])

    return "\n".join(lines)


def build_platform_report(perf_report: Optional[dict[str, Any]] = None) -> str:
    """Build a per-platform report."""
    lines: list[str] = [
        f"# Platform Report",
        f"",
        f"> **Generated:** {datetime.now(timezone.utc).isoformat()}",
        f"",
        f"---",
        f"",
    ]

    if not perf_report:
        lines.append("No performance data available.\n")
        return "\n".join(lines)

    by_platform = perf_report.get("by_platform", {})
    for platform, data in sorted(by_platform.items()):
        published = data.get("published", 0)
        success = data.get("success", 0)
        failed = data.get("failed", 0)
        success_rate = (success / published * 100) if published > 0 else 0
        engagement = data.get("engagement_score", "N/A")

        lines.extend([
            f"## {platform}",
            f"",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Published | {published} |",
            f"| Success | {success} |",
            f"| Failed | {failed} |",
            f"| Success Rate | {success_rate:.1f}% |",
            f"| Engagement Score | {engagement} |",
            f"",
        ])

    return "\n".join(lines)


def build_revenue_summary() -> str:
    """Build a revenue summary markdown."""
    revenue = load_latest_revenue()
    metrics = revenue.get("metrics", {})
    products = revenue.get("products", {})

    lines: list[str] = [
        f"# Revenue Summary",
        f"",
        f"> **Generated:** {datetime.now(timezone.utc).isoformat()}",
        f"",
        f"---",
        f"",
    ]

    if metrics:
        lines.extend([
            f"## Key Metrics",
            f"",
            f"| Metric | Value |",
            f"|--------|-------|",
            f"| Total Revenue | ${metrics.get('total_revenue', 0):.2f} |",
            f"| Total Sales | {metrics.get('total_sales', 0)} |",
            f"| AOV | ${metrics.get('aov', 0):.2f} |",
            f"| Today Revenue | ${metrics.get('today_revenue', 0):.2f} |",
            f"| Week Revenue | ${metrics.get('week_revenue', 0):.2f} |",
            f"| Month Revenue | ${metrics.get('month_revenue', 0):.2f} |",
            f"",
        ])

    if products:
        lines.extend([
            f"## Product Breakdown",
            f"",
            f"| Product | Sales | Revenue |",
            f"|---------|-------|---------|",
        ])
        for pid, pdata in sorted(products.items())[:10]:
            lines.append(
                f"| {pdata.get('name', pid)} | {pdata.get('sales', 0)} | "
                f"${pdata.get('revenue', 0):.2f} |"
            )
        lines.append("")

    return "\n".join(lines)


def build_system_overview() -> dict[str, Any]:
    """Build a structured system overview dict (for Dashboard/system-overview.md)."""
    kpis = load_kpi_files()
    revenue = load_latest_revenue()

    latest_kpi = kpis[-1] if kpis else {}

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "system": {
            "days_run": latest_kpi.get("orchestrator", {}).get("days_run", 0),
            "last_orchestrator_run": latest_kpi.get("orchestrator", {}).get("last_run", "N/A"),
            "today_orchestrator_status": latest_kpi.get("orchestrator", {}).get("today_status", "N/A"),
        },
        "queue": latest_kpi.get("queue", {}),
        "posts": latest_kpi.get("posts", {}),
        "revenue": revenue.get("metrics", {}),
        "note": "System overview — metrics snapshot",
    }


# ── Writers ─────────────────────────────────────────────────────────

def save_daily_summary(markdown: str, date_str: str) -> Path:
    """Save daily summary to Dashboard/."""
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    path = DASHBOARD_DIR / f"daily-summary-{date_str}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(markdown)
    logger.info(f"Daily summary saved: {path}")
    return path


def save_platform_report(markdown: str, date_str: str) -> Path:
    """Save platform report to Dashboard/."""
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    path = DASHBOARD_DIR / f"platform-report-{date_str}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(markdown)
    logger.info(f"Platform report saved: {path}")
    return path


def save_revenue_summary(markdown: str, date_str: str) -> Path:
    """Save revenue summary to Dashboard/."""
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    path = DASHBOARD_DIR / f"revenue-summary-{date_str}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(markdown)
    logger.info(f"Revenue summary saved: {path}")
    return path


def save_overview_dashboard(overview: dict[str, Any]) -> Path:
    """Save system overview to Dashboard/."""
    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    path = DASHBOARD_DIR / "system-overview.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(overview, f, indent=2, default=str)
    logger.info(f"System overview saved: {path}")
    return path
