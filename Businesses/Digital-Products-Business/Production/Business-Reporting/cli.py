"""CLI for the Business Reporting system.

Generates structured reports from across the Business-OS analytics ecosystem.

Usage:
    python cli.py daily              # Generate daily summary
    python cli.py weekly             # Generate weekly performance report
    python cli.py monthly            # Generate monthly review
    python cli.py executive          # Generate executive snapshot
    python cli.py ceo                # Generate CEO Daily Briefing
    python cli.py hourly <hour>      # Generate hourly KPI report
    python cli.py morning            # Generate morning report
    python cli.py afternoon          # Generate afternoon report
    python cli.py evening            # Generate evening report
    python cli.py revenue            # Generate deep revenue report
    python cli.py publishing         # Generate publishing report
    python cli.py department         # Generate department health report
    python cli.py automation         # Generate automation report
    python cli.py learning           # Generate learning report
    python cli.py health             # Generate business health report
    python cli.py dashboard          # Generate executive dashboard
    python cli.py all                # Generate all report types
    python cli.py export             # Export all reports + markdown
    python cli.py render <file>      # Render a JSON report as markdown
    python cli.py validate           # Validate reporting system config
    python cli.py sources            # List available data sources
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone

from report_generator import ReportGenerator, validate_reporting_config, ANALYTICS_DIR, REVENUE_DIR, REPORTS_DIR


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


def cmd_ceo(args: list[str], json_output: bool) -> int:
    """Generate the CEO Daily Briefing (06:00 mandatory)."""
    gen = ReportGenerator()
    report = gen.ceo_daily_briefing()
    if json_output:
        _print_json(report)
    else:
        print(f"\n  CEO Daily Briefing — {report.get('date', report.get('generated_at', ''))[:10]}")
        print(f"  {'=' * 60}")
        rev = report.get("revenue", {})
        print(f"  Revenue Today:     ${rev.get('today', 0):.2f}")
        print(f"  Revenue This Week: ${rev.get('this_week', 0):.2f}")
        print(f"  Revenue This Month: ${rev.get('this_month', 0):.2f}")
        print(f"  Total Sales:       {rev.get('total_sales', 0)}")
        print(f"  AOV:               ${rev.get('aov', 0):.2f}")
        print(f"  Weekly Trend:      {rev.get('weekly_trend_pct', 0):+.1f}%")
        prod = report.get("products", {})
        print(f"\n  Products:           {prod.get('created', 0)} created, {prod.get('improved', 0)} improved")
        cont = report.get("content", {})
        print(f"  Content:            {cont.get('videos_created', 0)} videos, {cont.get('images_created', 0)} images, {cont.get('articles_written', 0)} articles")
        pub = report.get("publishing", {})
        print(f"  Publishing:         {pub.get('posts_today', 0)} today, {pub.get('total_publishes', 0)} total")
        eng = report.get("engagement", {})
        print(f"  Followers:          {eng.get('total_followers', 0)} (+{eng.get('followers_gained', 0)})")
        sh = report.get("system_health", {})
        print(f"\n  Health:             {sh.get('overall', '?')}/100 overall")
        print(f"  Dept Health:        {sh.get('department_health', '?')}/100")
        print(f"  Revenue Health:     {sh.get('revenue_health', '?')}/100")
        print(f"  Current Revenue:    ${sh.get('current_revenue', 0):.2f}")
        plan = report.get("today_plan", {})
        print(f"\n  Revenue Forecast:   ${plan.get('revenue_forecast', 0):.2f}")
        print(f"  Month Forecast:     ${plan.get('month_forecast', 0):.2f}")
        print(f"  Upcoming Publishes: {len(plan.get('upcoming_publishes', []))}")
        print()
    return 0


def cmd_hourly(args: list[str], json_output: bool) -> int:
    """Generate an hourly KPI report."""
    hour = int(args[0]) if args else datetime.now(timezone.utc).hour
    gen = ReportGenerator()
    report = gen.hourly_report(hour)
    if json_output:
        _print_json(report)
    else:
        kpis = report.get("kpis", {})
        print(f"\n  Hourly Report — Hour {report.get('hour', hour)}")
        print(f"  {'=' * 40}")
        print(f"  Posts Published:    {kpis.get('posts_published', 0)}")
        print(f"  Revenue Today:      ${kpis.get('revenue_today', 0):.2f}")
        print(f"  Queue Items:        {kpis.get('queue_items', 0)}")
        print(f"  Streak:             {kpis.get('automation_streak', 0)} days")
        print(f"  Health:             {kpis.get('overall_health', 0)}/100\n")
    return 0


def cmd_morning(args: list[str], json_output: bool) -> int:
    """Generate the morning report (yesterday's results + today's plan)."""
    gen = ReportGenerator()
    report = gen.morning_report()
    if json_output:
        _print_json(report)
    else:
        yd = report.get("yesterday", {})
        print(f"\n  Morning Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Yesterday Revenue:  ${yd.get('revenue', 0):.2f}")
        print(f"  Yesterday Posts:    {yd.get('posts_published', 0)}")
        tp = report.get("today_plan", {})
        print(f"\n  Today's Plan:")
        print(f"  Queue Items:        {tp.get('queue_items', 0)}")
        print(f"  Scheduled Publishes: {tp.get('publish_count', 0)}")
        sp = tp.get("scheduled_publishes", [])
        for p in sp[:5]:
            print(f"    {p.get('time', '')} {p.get('platform', ''):12s} {p.get('label', '')}")
        print()
    return 0


def cmd_afternoon(args: list[str], json_output: bool) -> int:
    """Generate the afternoon report (midday progress)."""
    gen = ReportGenerator()
    report = gen.afternoon_report()
    if json_output:
        _print_json(report)
    else:
        prog = report.get("progress", {})
        print(f"\n  Afternoon Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Posts Published:    {prog.get('posts_published', 0)}/{prog.get('post_target', 0)}")
        print(f"  Progress:           {prog.get('post_progress_pct', 0)}%")
        print(f"  Queue Remaining:    {prog.get('queue_remaining', 0)}")
        print(f"  Revenue Today:      ${prog.get('revenue_today', 0):.2f}")
        print(f"  On Track:           {'YES' if prog.get('on_track') else 'NO'}")
        alerts = report.get("alerts", [])
        for a in alerts:
            print(f"  [WARN] {a}")
        print()
    return 0


def cmd_evening(args: list[str], json_output: bool) -> int:
    """Generate the evening report (end-of-day summary)."""
    gen = ReportGenerator()
    report = gen.evening_report()
    if json_output:
        _print_json(report)
    else:
        ds = report.get("day_summary", {})
        print(f"\n  Evening Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Revenue:            ${ds.get('revenue', 0):.2f}")
        print(f"  Sales:              {ds.get('sales', 0)}")
        print(f"  Posts Published:    {ds.get('posts_published', 0)}")
        print(f"  Queue Remaining:    {ds.get('queue_remaining', 0)}")
        print(f"  Automation Streak:  {ds.get('automation_streak', 0)} days")
        op = report.get("overnight_plan", {})
        print(f"\n  Overnight Plan:")
        for a in op.get("activities", []):
            print(f"    - {a}")
        print()
    return 0


def cmd_revenue(args: list[str], json_output: bool) -> int:
    """Generate a deep revenue analysis report."""
    gen = ReportGenerator()
    report = gen.revenue_report()
    if json_output:
        _print_json(report)
    else:
        summary = report.get("summary", {})
        print(f"\n  Revenue Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Days Analysed:      {summary.get('days_analysed', 0)}")
        print(f"  Avg Daily Revenue:  ${summary.get('avg_daily_revenue', 0):.2f}")
        print(f"  Total Revenue:      ${summary.get('total_revenue', 0):.2f}")
        print(f"  Total Sales:        {summary.get('total_sales', 0)}")
        print(f"  Trend:              {report.get('trend', 'stable')}")
        best = report.get("best_day", {})
        worst = report.get("worst_day", {})
        if best:
            print(f"  Best Day:           {best.get('date', '')} (${best.get('revenue', 0):.2f})")
        if worst:
            print(f"  Worst Day:          {worst.get('date', '')} (${worst.get('revenue', 0):.2f})")
        anomalies = report.get("anomalies", [])
        if anomalies:
            print(f"  Anomalies:          {len(anomalies)}")
        print()
    return 0


def cmd_publishing(args: list[str], json_output: bool) -> int:
    """Generate a publishing report."""
    gen = ReportGenerator()
    report = gen.publishing_report()
    if json_output:
        _print_json(report)
    else:
        today = report.get("today", {})
        print(f"\n  Publishing Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Posts Published:    {today.get('posts_published', 0)}")
        hist = report.get("history", {})
        print(f"  History:            {hist.get('total_entries', 0)} total entries")
        bp = hist.get("by_platform", {})
        for plat, count in sorted(bp.items(), key=lambda x: -x[1]):
            print(f"    {plat:12s} {count}")
        print(f"  Upcoming:           {len(report.get('upcoming', []))} publishes")
        print()
    return 0


def cmd_department(args: list[str], json_output: bool) -> int:
    """Generate a department health report."""
    gen = ReportGenerator()
    report = gen.department_report()
    if json_output:
        _print_json(report)
    else:
        summary = report.get("summary", {})
        print(f"\n  Department Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Overall Health:     {summary.get('overall_dept_health', 0)}/100")
        print(f"  Healthy:            {summary.get('healthy_depts', 0)}/{summary.get('total_depts', 0)}")
        print(f"  Success Rate:       {summary.get('success_rate', 0)}%")
        depts = report.get("departments", {})
        print(f"\n  Departments:")
        for dname, info in sorted(depts.items()):
            s = info.get("status", "?")
            h = info.get("health", "?")
            lr = (info.get("last_run", "N/A") or "N/A")[:16]
            print(f"    {dname:20s} {s:10s} {h:>4s}  last: {lr}")
        print()
    return 0


def cmd_automation(args: list[str], json_output: bool) -> int:
    """Generate an automation report."""
    gen = ReportGenerator()
    report = gen.automation_report()
    if json_output:
        _print_json(report)
    else:
        auto = report.get("automation", {})
        print(f"\n  Automation Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Days Run:           {auto.get('days_run', 0)}")
        print(f"  Streak:             {auto.get('streak', 0)} days")
        print(f"  Success Rate:       {auto.get('success_rate', 0)}%")
        print(f"  Completed Tasks:    {auto.get('completed_tasks', 0)}")
        print(f"  Failed Tasks:       {auto.get('failed_tasks', 0)}")
        print()
    return 0


def cmd_learning(args: list[str], json_output: bool) -> int:
    """Generate a learning report."""
    gen = ReportGenerator()
    report = gen.learning_report()
    if json_output:
        _print_json(report)
    else:
        learn = report.get("learning", {})
        print(f"\n  Learning Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Iterations:         {learn.get('iterations', 0)}")
        print(f"  Quality History:    {learn.get('quality_history_entries', 0)} entries")
        print(f"  Unique Hooks:       {learn.get('unique_hooks', 0)}")
        print(f"  Themes Covered:     {learn.get('themes_covered', 0)}")
        imps = report.get("improvements", [])
        if imps:
            print(f"\n  Improvements:")
            for imp in imps:
                print(f"    {imp.get('area', 'general')}: {imp.get('suggestion', '')}")
        print()
    return 0


def cmd_health(args: list[str], json_output: bool) -> int:
    """Generate a business health report."""
    gen = ReportGenerator()
    report = gen.business_health_report()
    if json_output:
        _print_json(report)
    else:
        print(f"\n  Business Health Report — {report.get('date', '')[:10]}")
        print(f"  {'=' * 50}")
        print(f"  Overall Score:      {report.get('overall_score', 0):3d}/100")
        dims = report.get("dimensions", {})
        for name, info in dims.items():
            score = info.get("score", 0)
            status = info.get("status", "?")
            icon = {"healthy": "OK", "attention": "!", "critical": "!!"}.get(status, "?")
            print(f"  [{icon}] {name:25s} {score:3.0f}/100 ({status})")
        print()
    return 0


def cmd_dashboard(args: list[str], json_output: bool) -> int:
    """Generate an executive dashboard."""
    gen = ReportGenerator()
    report = gen.executive_dashboard()
    if json_output:
        _print_json(report)
    else:
        ov = report.get("overview", {})
        print(f"\n  Executive Dashboard — {report.get('date', '')[:10]}")
        print(f"  {'=' * 60}")
        print(f"  Revenue Today:      ${ov.get('revenue_today', 0):.2f}")
        print(f"  Weekly Revenue:     ${ov.get('weekly_revenue', 0):.2f}")
        print(f"  Monthly Revenue:    ${ov.get('monthly_revenue', 0):.2f}")
        print(f"  Total Sales:        {ov.get('total_sales', 0)}")
        print(f"  AOV:                ${ov.get('aov', 0):.2f}")
        print(f"  Health Score:       {ov.get('health_score', 0)}/100")
        print(f"  Queue Items:        {ov.get('queue_items', 0)}")
        print(f"  Automation Streak:  {ov.get('automation_streak', 0)} days")
        flags = report.get("flags", {})
        if flags:
            print(f"\n  Status Flags:")
            for name, val in flags.items():
                icon = "✅" if val else "❌"
                print(f"    {icon} {name.replace('_', ' ').title()}")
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


def print_help():
    print("""Business Reporting CLI — Generate structured business reports.

Usage:
    python cli.py <command> [options]

Commands:
    daily                Generate daily summary report
    weekly               Generate weekly performance report
    monthly              Generate monthly business review
    executive            Generate executive snapshot
    ceo                  Generate CEO Daily Briefing (06:00 mandatory)
    hourly [hour]        Generate hourly KPI report (default: current hour)
    morning              Generate morning report (yesterday + today's plan)
    afternoon            Generate afternoon report (midday progress)
    evening              Generate evening report (end-of-day + overnight plan)
    revenue              Generate deep revenue analysis (60-day)
    publishing           Generate publishing platform stats report
    department           Generate department health report
    automation           Generate automation execution report
    learning             Generate continuous learning report
    health               Generate business health composite report
    dashboard            Generate executive dashboard
    all                  Generate all report types
    export               Export all reports (alias for all)
    render <file>        Render a JSON report as markdown
    validate             Validate reporting system configuration
    sources              List available data sources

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
        "ceo": cmd_ceo,
        "hourly": cmd_hourly,
        "morning": cmd_morning,
        "afternoon": cmd_afternoon,
        "evening": cmd_evening,
        "revenue": cmd_revenue,
        "publishing": cmd_publishing,
        "department": cmd_department,
        "automation": cmd_automation,
        "learning": cmd_learning,
        "health": cmd_health,
        "dashboard": cmd_dashboard,
        "all": cmd_all,
        "export": cmd_export,
        "render": cmd_render,
        "validate": cmd_validate,
        "sources": cmd_sources,
    }

    if command not in commands:
        print(f"  Unknown command: {command}")
        print(f"  Use --help for available commands.")
        return 1

    return commands[command](cmd_args, json_output)


if __name__ == "__main__":
    sys.exit(main())
