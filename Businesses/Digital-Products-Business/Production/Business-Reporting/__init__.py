"""Business Reporting System.

Unified reporting engine that aggregates data from across the Business-OS
analytics ecosystem and produces structured reports for daily, weekly,
monthly, and executive consumption.

Data sources:
  - Analytics/kpi-*.json                 — Daily KPI snapshots
  - Analytics/kpi-history.json           — KPI trend data
  - Analytics/live-metrics.json          — Live system health
  - Analytics/content-memory.json        — Content factory performance
  - Analytics/revenue/revenue-dashboard-* — Revenue data
  - Analytics/revenue/email-sales-stats.json  — Part 11 export
  - Analytics/revenue/publishing-stats.json   — Part 10 export

Usage:
    from report_generator import ReportGenerator
    gen = ReportGenerator()
    daily = gen.daily_summary()

    # Render as markdown
    from report_generator import ReportGenerator
    md = ReportGenerator.to_markdown(daily)
    print(md)

CLI:
    # python cli.py daily
    # python cli.py weekly
    # python cli.py monthly
    # python cli.py all
    # python cli.py render daily-report.json
    # python cli.py validate
    # python cli.py sources
"""

from .report_generator import ReportGenerator, validate_reporting_config

__all__ = [
    "ReportGenerator",
    "validate_reporting_config",
]
