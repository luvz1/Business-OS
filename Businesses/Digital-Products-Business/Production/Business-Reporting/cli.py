"""CLI for the Business Reporting system.

Generates structured reports from across the Business-OS analytics ecosystem.

Usage:
    python cli.py daily              # Generate daily summary
    python cli.py weekly             # Generate weekly performance report
    python cli.py monthly            # Generate monthly review
    python cli.py executive          # Generate executive snapshot
    python cli.py all                # Generate all report types
    python cli.py export             # Export all reports + markdown
    python cli.py render <file>      # Render a JSON report as markdown
    python cli.py validate           # Validate reporting system config
    python cli.py sources            # List available data sources
    python cli.py department <dept>  # Generate a department-specific report
    python cli.py departments        # Generate all 15 department reports
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone

from report_generator import ReportGenerator, validate_reporting_config, ANALYTICS_DIR, REVENUE_DIR, REPORTS_DIR
from department_reports import DepartmentReportFactory, DEPARTMENT_NAMES


def _print_json(data, indent=2):
    """Print data as formatted JSON."""
    print(json.dumps(data, indent=indent, default=str))


def cmd_daily(args: list[str], json_output: bool) -> int:
    """Generate a daily summary report."""
    gen = ReportGenerator()
    report = gen.daily_summary()
    if json_output:
        _print_json(report)
    else:
        print(f"\n  Daily Summary — {report['date']}")
        print(f"  {'=' * 50}")
        today = report.get("today", {})
        print(f"  Queue Items:       {today.get('queue_items', 0)}")
        print(f"  Posts Published:   {today.get('posts_published', 0)}")
        print(f"  Revenue:           ${today.get('revenue', 0):.2f}")
        print(f"  Sales:             {today.get('sales', 0)}")
        print(f"  Automation Days:   {today.get('automation_days_run', 0)}")
        rm = report.get("rolling_metrics", {})
        print(f"\n  Rolling (30-Day):")
        print(f"  Total Revenue:     ${rm.get('total_revenue', 0):.2f}")
        print(f"  Weekly Revenue:    ${rm.get('weekly_revenue', 0):.2f}")
        print(f"  Monthly Revenue:   ${rm.get('monthly_revenue', 0):.2f}")
        print(f"  Total Sales:       {rm.get('total_sales', 0)}")
        print(f"  AOV:               ${rm.get('aov', 0):.2f}")
        print(f"  Revenue Trend:     {rm.get('revenue_trend_pct', 0):+.1f}%")
        print(f"\n  Data Sources: {report.get('highlights', {}).get('data_sources', {}).get('available_sources', 0)}/7\n")
    return 0


def cmd_weekly(args: list[str], json_output: bool) -> int:
    """Generate a weekly performance report."""
    gen = ReportGenerator()
    report = gen.weekly_report()
    if json_output:
        _print_json(report)
    else:
        week = report.get("week_ending", "")
        summary = report.get("summary", {})
        print(f"\n  Weekly Performance Report — Week Ending {week}")
        print(f"  {'=' * 50}")
        print(f"  Total Revenue:      ${summary.get('total_revenue', 0):.2f}")
        print(f"  Total Sales:        {summary.get('total_sales', 0)}")
        print(f"  AOV:                ${summary.get('aov', 0):.2f}")
        print(f"  Avg Daily Queue:    {summary.get('avg_daily_queue', 0)}")
        print(f"  Automation Days:    {summary.get('automation_days', 0)}")
        print(f"  Revenue vs Prior:   {summary.get('revenue_vs_prior_week_pct', 0):+.1f}%\n")
    return 0


def cmd_monthly(args: list[str], json_output: bool) -> int:
    """Generate a monthly review report."""
    gen = ReportGenerator()
    report = gen.monthly_review()
    if json_output:
        _print_json(report)
    else:
        month = report.get("month", "")
        es = report.get("executive_summary", {})
        print(f"\n  Monthly Business Review — {month}")
        print(f"  {'=' * 50}")
        print(f"  Total Revenue:      ${es.get('total_revenue', 0):.2f}")
        print(f"  Total Sales:        {es.get('total_sales', 0)}")
        print(f"  Revenue Growth:     {es.get('revenue_growth_pct', 0):+.1f}%")
        print(f"  AOV:                ${es.get('aov', 0):.2f}")
        print(f"  Automation Reliab.: {es.get('automation_reliability_pct', 0)}%")
        print(f"  Data Sources:       {es.get('data_sources_available', 0)}/7\n")
        recs = report.get("recommendations", [])
        if recs:
            print("  Recommendations:")
            for r in recs:
                print(f"    [{r.get('priority', 'info').upper()}] {r.get('area', 'general')}: {r.get('action', '')}")
            print()
    return 0


def cmd_executive(args: list[str], json_output: bool) -> int:
    """Generate an executive snapshot."""
    gen = ReportGenerator()
    report = gen.executive_snapshot()
    if json_output:
        _print_json(report)
    else:
        print(f"\n  Executive Snapshot — {report.get('date', '')}")
        print(f"  {'=' * 50}")
        health = report.get("health", {})
        print(f"  Overall Health:     {health.get('overall', 'unknown').upper()}")
        indicators = health.get("indicators", {})
        for name, status in indicators.items():
            print(f"  {name.title():20s} {status}")
        issues = health.get("issues", [])
        if issues:
            print(f"\n  Issues ({len(issues)}):")
            for issue in issues:
                print(f"    [!] {issue}")
        km = report.get("key_metrics", {})
        print(f"\n  Key Metrics:")
        for name, val in km.items():
            print(f"    {name.replace('_', ' ').title():25s} {val}")
        print()
    return 0


def cmd_all(args: list[str], json_output: bool) -> int:
    """Generate all report types."""
    gen = ReportGenerator()
    summary = gen.export_fresh()
    if json_output:
        _print_json(summary)
    else:
        print(f"\n  All Reports Generated — {summary.get('date', '')}")
        print(f"  {'=' * 50}")
        print(f"  Reports: {', '.join(summary.get('reports_generated', []))}")
        print(f"  Markdown: {summary.get('markdown_report', '')}")
        print(f"  Saved to: Analytics/reports/\n")
    return 0


def cmd_export(args: list[str], json_output: bool) -> int:
    """Export all reports and write markdown."""
    return cmd_all(args, json_output)


def cmd_render(args: list[str], json_output: bool) -> int:
    """Render a JSON report file as markdown."""
    if not args:
        print("  Usage: python cli.py render <path-to-report.json>", file=sys.stderr)
        return 1
    path = args[0]
    try:
        with open(path, "r", encoding="utf-8") as f:
            report = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"  Error: {e}", file=sys.stderr)
        return 1

    md = ReportGenerator.to_markdown(report)
    if json_output:
        _print_json({"report": path, "markdown": md})
    else:
        print(md)
    return 0


def cmd_validate(args: list[str], json_output: bool) -> int:
    """Validate the reporting system configuration."""
    config = validate_reporting_config()
    if json_output:
        _print_json(config)
    else:
        print(f"\n  Reporting System Validation")
        print(f"  {'=' * 50}")
        ok = all(config.values()) if all(isinstance(v, bool) for v in config.values()) else all(
            v is True if isinstance(v, bool) else v >= 0 for v in config.values()
        )
        for key, value in config.items():
            status = "[OK]" if value else "[!!]"
            print(f"  {status} {key}")
        print(f"\n  Overall: {'[PASS]' if ok else '[WARN] (some issues)'}\n")
    return 0


def cmd_sources(args: list[str], json_output: bool) -> int:
    """List available data sources."""
    # Scan directories for data files
    kpi_files = sorted(ANALYTICS_DIR.glob("kpi-*.json"))
    rev_files = sorted(REVENUE_DIR.glob("revenue-dashboard-*.json"))
    extra_files = sorted(REVENUE_DIR.glob("*.json"))
    other_files = [
        ANALYTICS_DIR / "live-metrics.json",
        ANALYTICS_DIR / "kpi-history.json",
        ANALYTICS_DIR / "content-memory.json",
        ANALYTICS_DIR / "content-performance.csv",
        REVENUE_DIR / "latest-revenue.json",
        REVENUE_DIR / "publishing-stats.json",
        REVENUE_DIR / "email-sales-stats.json",
    ]

    sources = {
        "kpi_files": len(kpi_files),
        "revenue_dashboards": len(rev_files),
        "available_other": [str(f.name) for f in other_files if f.exists()],
        "missing": [str(f.name) for f in other_files if not f.exists()],
    }

    if json_output:
        _print_json(sources)
    else:
        print(f"\n  Available Data Sources")
        print(f"  {'=' * 50}")
        print(f"  KPI Files:          {sources['kpi_files']}")
        print(f"  Revenue Dashboards: {sources['revenue_dashboards']}")
        print(f"\n  Other Available:")
        for f in sources["available_other"]:
            print(f"    [OK] {f}")
        if sources["missing"]:
            print(f"\n  Missing (expected when system hasn't fully run):")
            for f in sources["missing"]:
                print(f"    [--] {f}")
        print()
    return 0


def cmd_department(args: list[str], json_output: bool) -> int:
    """Generate a department-specific report."""
    if not args or args[0] not in DEPARTMENT_NAMES:
        print(f"  Usage: python cli.py department <dept_id>")
        print(f"  Departments: {', '.join(sorted(DEPARTMENT_NAMES.keys()))}")
        return 1

    dept_id = args[0]
    factory = DepartmentReportFactory()
    result = factory.generate(dept_id)

    if json_output:
        _print_json(result)
    else:
        name = DEPARTMENT_NAMES.get(dept_id, dept_id)
        print(f"\n  Department Report — {name}")
        print(f"  {'=' * 55}")
        for key, val in result.items():
            if key in ("report_type", "department", "generated_at", "date"):
                print(f"  {key.replace('_', ' ').title():30s} {val}")
            elif isinstance(val, dict):
                for sub_key, sub_val in val.items():
                    if not isinstance(sub_val, (dict, list)):
                        label = sub_key.replace('_', ' ').title()
                        print(f"  {label:30s} {sub_val}")
        print()
    return 0


def cmd_departments(args: list[str], json_output: bool) -> int:
    """Generate all 15 department reports."""
    factory = DepartmentReportFactory()
    results = factory.generate_all()

    if json_output:
        _print_json(results)
    else:
        success = sum(1 for r in results.values() if r.get("status") != "error")
        failed = sum(1 for r in results.values() if r.get("status") == "error")
        now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        print(f"\n  Department Reports Generated — {now}")
        print(f"  {'=' * 55}")
        print(f"  Successful: {success}/15")
        print(f"  Failed:     {failed}/15")
        print()
        for dept_id in sorted(DEPARTMENT_NAMES.keys()):
            r = results.get(dept_id, {})
            name = DEPARTMENT_NAMES[dept_id]
            if r.get("status") == "error":
                print(f"    [!] {name:35s} ERROR: {r.get('error', 'unknown')}")
            else:
                print(f"    [OK] {name}")
        print()
    return 0


def print_help():
    print("""Business Reporting CLI — Generate structured business reports.

Usage:
    python cli.py <command> [options]

Commands:
    daily                Generate daily summary report
    weekly               Generate weekly performance report
    monthly              Generate monthly business review
    executive            Generate executive snapshot
    all                  Generate all report types
    export               Export all reports (alias for all)
    render <file>        Render a JSON report as markdown
    validate             Validate reporting system configuration
    sources              List available data sources
    department <dept>    Generate a department-specific report
    departments          Generate all 15 department reports

Departments:
    ceo, coo, cso, marketing, sales, product, revenue, finance,
    content_strategy, content_writing, content_agent, publishing,
    daily_report, product_builder, operations

Options:
    --json               Output raw JSON instead of formatted text
    --help               Show this help message
""")


def main():
    args = sys.argv[1:]
    json_output = "--json" in args
    args = [a for a in args if a != "--json"]

    if not args or args[0] in ("--help", "-h"):
        print_help()
        return 0

    command = args[0]
    cmd_args = args[1:]

    commands = {
        "daily": cmd_daily,
        "weekly": cmd_weekly,
        "monthly": cmd_monthly,
        "executive": cmd_executive,
        "all": cmd_all,
        "export": cmd_export,
        "render": cmd_render,
        "validate": cmd_validate,
        "sources": cmd_sources,
        "department": cmd_department,
        "departments": cmd_departments,
    }

    if command not in commands:
        print(f"  Unknown command: {command}")
        print(f"  Use --help for available commands.")
        return 1

    return commands[command](cmd_args, json_output)


if __name__ == "__main__":
    sys.exit(main())
