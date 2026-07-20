#!/usr/bin/env python3
"""
Analytics-Agent — Automated Business Intelligence Agent

Aggregates performance metrics, builds dashboards, detects trends,
and generates KPI reports. The data backbone for all business unit
analytics.

Usage:
    python agent.py --dashboard            # Generate performance dashboard
    python agent.py --trends               # Run trend analysis
    python agent.py --kpi                  # Generate daily KPI report
    python agent.py --full-cycle           # Run all workflows
    python agent.py --ingest               # Ingest log data first
    python agent.py --summary              # Quick analytics summary
    python agent.py --help
"""

import argparse
import json
import logging
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("Analytics-Agent")

BASE_DIR = Path(__file__).resolve().parent
ROOT_DIR = BASE_DIR.parent.parent

# Paths to analytics data
ANALYTICS_DIR = ROOT_DIR / "Analytics"
DB_ANALYTICS_DIR = ROOT_DIR / "Businesses" / "Digital-Products-Business" / "Analytics"
COLLECTOR_DIR = ROOT_DIR / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector"
DASHBOARD_DIR = ROOT_DIR / "Dashboard"


# ── Shared Helpers ────────────────────────────────────────────────────────────

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def load_analytics_store() -> dict:
    """Load the analytics store, ingesting first if needed."""
    sys.path.insert(0, str(COLLECTOR_DIR))
    from analytics_collector import AnalyticsCollector
    ac = AnalyticsCollector()
    store = ac._store
    if not store.get("records"):
        logger.info("Analytics store empty — running ingestion...")
        counts = ac.ingest_all()
        total = len(ac._store.get("records", []))
        logger.info(f"Ingested {total} records from {len(counts)} sources")
    return ac


# ── Dashboard Workflow ────────────────────────────────────────────────────────

def generate_dashboard() -> dict:
    """Generate comprehensive performance dashboard."""
    logger.info("Generating performance dashboard...")
    ac = load_analytics_store()
    store = ac._store
    records = store.get("records", [])

    today = today_str()

    # Overall summary
    summary = ac.summary()
    platform_stats = ac.by_platform()
    daily_breakdown = ac.by_date(days=30)

    # Time-based segmentation
    now = datetime.now(timezone.utc)
    last_7 = now - timedelta(days=7)
    last_30 = now - timedelta(days=30)

    segment_7 = {"total": 0, "success": 0, "failed": 0}
    segment_30 = {"total": 0, "success": 0, "failed": 0}
    for r in records:
        ts = r.get("timestamp", "")
        if not ts:
            continue
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            continue
        action = r.get("action", "")
        if dt >= last_7:
            segment_7["total"] += 1
            if action == "publish_success":
                segment_7["success"] += 1
            elif action == "publish_fail":
                segment_7["failed"] += 1
        if dt >= last_30:
            segment_30["total"] += 1
            if action == "publish_success":
                segment_30["success"] += 1
            elif action == "publish_fail":
                segment_30["failed"] += 1

    # Top platforms by activity
    top_platforms = sorted(
        platform_stats.items(),
        key=lambda x: x[1]["total"],
        reverse=True,
    )[:10]

    # Build dashboard document
    dashboard = {
        "generated_at": now_iso(),
        "date": today,
        "overview": summary,
        "last_7_days": {
            "total": segment_7["total"],
            "success": segment_7["success"],
            "failed": segment_7["failed"],
            "success_rate": round(segment_7["success"] / max(segment_7["total"], 1) * 100, 1),
        },
        "last_30_days": {
            "total": segment_30["total"],
            "success": segment_30["success"],
            "failed": segment_30["failed"],
            "success_rate": round(segment_30["success"] / max(segment_30["total"], 1) * 100, 1),
        },
        "platforms": [{"name": p, **s} for p, s in top_platforms],
        "daily_breakdown": daily_breakdown[-14:],  # Last 14 days
    }

    # Save to dashboard directory
    dash_path = ANALYTICS_DIR / f"performance-dashboard-{today}.json"
    dash_path.write_text(json.dumps(dashboard, indent=2), encoding="utf-8")
    logger.info(f"Dashboard saved: {dash_path}")

    # Generate markdown version
    md = (
        f"# Performance Dashboard — {today}\n\n"
        f"**Generated:** {dashboard['generated_at']}\n\n"
        f"## Overview\n"
        f"- Total posts: {summary.get('total_posts', 0)}\n"
        f"- Successes: {summary.get('successes', 0)}\n"
        f"- Failures: {summary.get('failures', 0)}\n"
        f"- Success rate: {summary.get('success_rate', 0)}%\n"
        f"- Unique platforms: {summary.get('unique_platforms', 0)}\n"
        f"- Last activity: {summary.get('last_activity', 'never')}\n\n"
        f"## Last 7 Days\n"
        f"- Posts: {segment_7['total']} ({segment_7['success']} ok, {segment_7['failed']} fail)\n"
        f"- Success rate: {dashboard['last_7_days']['success_rate']}%\n\n"
        f"## Last 30 Days\n"
        f"- Posts: {segment_30['total']} ({segment_30['success']} ok, {segment_30['failed']} fail)\n"
        f"- Success rate: {dashboard['last_30_days']['success_rate']}%\n\n"
        f"## Top Platforms\n"
    )
    for p in top_platforms:
        md += f"- **{p[0]}**: {p[1]['total']} posts ({p[1]['success']} ok, {p[1]['failed']} fail, {p[1].get('success_rate', 0)}% success)\n"

    md += f"\n## Daily Breakdown (Last 14 Days)\n"
    for d in daily_breakdown[-14:]:
        md += f"- **{d['date']}**: {d['total']} posts ({d['success']} ok, {d['failed']} fail, {d.get('success_rate', 0)}%)\n"

    md += f"\n---\n*Auto-generated by Analytics-Agent*\n"
    md_path = DASHBOARD_DIR / f"analytics-dashboard-{today}.md"
    md_path.write_text(md, encoding="utf-8")
    logger.info(f"Dashboard markdown saved: {md_path}")

    return dashboard


# ── Trend Analysis Workflow ───────────────────────────────────────────────────

def analyze_trends() -> dict:
    """Analyze publishing trends and detect patterns."""
    logger.info("Running trend analysis...")
    ac = load_analytics_store()
    store = ac._store
    records = store.get("records", [])

    now = datetime.now(timezone.utc)

    # Weekly comparison (this week vs last week)
    this_week_start = now - timedelta(days=7)
    last_week_start = now - timedelta(days=14)
    last_week_end = now - timedelta(days=7)

    this_week = {"total": 0, "success": 0, "failed": 0}
    last_week = {"total": 0, "success": 0, "failed": 0}

    for r in records:
        ts = r.get("timestamp", "")
        if not ts:
            continue
        try:
            dt = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            continue
        action = r.get("action", "")
        if dt >= this_week_start:
            this_week["total"] += 1
            if action == "publish_success":
                this_week["success"] += 1
            elif action == "publish_fail":
                this_week["failed"] += 1
        elif last_week_start <= dt < last_week_end:
            last_week["total"] += 1
            if action == "publish_success":
                last_week["success"] += 1
            elif action == "publish_fail":
                last_week["failed"] += 1

    # Platform performance change
    platform_7 = ac.last_7_days()
    platform_30 = ac.last_30_days()
    bp = ac.by_platform()

    trends = {
        "generated_at": now_iso(),
        "this_week": this_week,
        "last_week": last_week,
        "week_over_week_change": {
            "total": this_week["total"] - last_week["total"],
            "total_pct": round(
                (this_week["total"] - last_week["total"])
                / max(last_week["total"], 1) * 100, 1
            ),
        },
        "platforms": bp,
        "last_7_day_summary": platform_7,
        "last_30_day_summary": platform_30,
    }

    # Save trend report
    today = today_str()
    trend_path = ANALYTICS_DIR / f"trend-analysis-{today}.json"
    trend_path.write_text(json.dumps(trends, indent=2), encoding="utf-8")
    logger.info(f"Trend analysis saved: {trend_path}")

    # Print summary
    print(f"\nTrend Analysis — {today}")
    print(f"  This week:  {this_week['total']} posts ({this_week['success']} ok, {this_week['failed']} fail)")
    print(f"  Last week:  {last_week['total']} posts ({last_week['success']} ok, {last_week['failed']} fail)")
    print(f"  Change:     {trends['week_over_week_change']['total']:+d} ({trends['week_over_week_change']['total_pct']:+.1f}%)")
    print(f"  Platforms:  {len(bp)}")

    return trends


# ── KPI Reporting Workflow ────────────────────────────────────────────────────

def generate_kpi_report() -> dict:
    """Generate a structured KPI report."""
    logger.info("Generating KPI report...")

    # Delegate to the analytics pipeline for KPI aggregation
    sys.path.insert(0, str(ROOT_DIR / "Scripts"))
    from analytics_pipeline import stage_kpi
    result = stage_kpi()

    # Load the KPI data just written
    today = today_str()
    kpi_path = ANALYTICS_DIR / f"kpi-{today}.json"
    if kpi_path.exists():
        kpi = json.loads(kpi_path.read_text(encoding="utf-8"))
    else:
        kpi = {"error": "KPI file not found", "date": today}

    return kpi


# ── Ingestion ─────────────────────────────────────────────────────────────────

def run_ingestion() -> dict:
    """Ingest all log data into the analytics store."""
    logger.info("Running log ingestion...")
    sys.path.insert(0, str(COLLECTOR_DIR))
    from analytics_collector import AnalyticsCollector
    ac = AnalyticsCollector()
    counts = ac.ingest_all()
    total = len(ac._store.get("records", []))
    logger.info(f"Ingestion complete: {total} total records from {len(counts)} sources")
    return {"records_total": total, "sources": counts}


# ── Summary ───────────────────────────────────────────────────────────────────

def print_summary():
    """Print a human-readable analytics summary."""
    ac = load_analytics_store()
    s = ac.summary()
    bp = ac.by_platform()
    daily = ac.by_date(days=7)

    print(f"\n{'='*60}")
    print(f"  ANALYTICS SUMMARY")
    print(f"{'='*60}")
    print(f"  Total records:   {s.get('total_posts', 0)}")
    print(f"  Successes:       {s.get('successes', 0)}")
    print(f"  Failures:        {s.get('failures', 0)}")
    print(f"  Success rate:    {s.get('success_rate', 0)}%")
    print(f"  Platforms:       {s.get('unique_platforms', 0)}")
    print(f"  Last activity:   {s.get('last_activity', 'never')}")
    print()

    if bp:
        print(f"  {'Platform':<20s} {'Total':>8s} {'OK':>8s} {'Fail':>8s} {'Rate':>8s}")
        print(f"  {'-'*20} {'-'*8} {'-'*8} {'-'*8} {'-'*8}")
        for plat, stats in sorted(bp.items()):
            print(f"  {plat:<20s} {stats['total']:>8d} {stats['success']:>8d} {stats['failed']:>8d} {stats.get('success_rate', 0):>7.1f}%")

    if daily:
        print(f"\n  Last 7 days:")
        for d in daily:
            print(f"    {d['date']}: {d['total']} posts, {d['success']} ok, {d['failed']} fail ({d.get('success_rate', 0)}%)")

    print()

    # Data quality summary
    ac2 = load_analytics_store()
    store = ac2._store
    records = store.get("records", [])
    missing_platform = sum(1 for r in records if not r.get("platform"))
    missing_action = sum(1 for r in records if not r.get("action"))
    if missing_platform or missing_action:
        print(f"  Data quality:")
        if missing_platform:
            print(f"    Records missing platform: {missing_platform}")
        if missing_action:
            print(f"    Records missing action:   {missing_action}")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Analytics-Agent — Automated Business Intelligence"
    )
    parser.add_argument("--dashboard", action="store_true", help="Generate performance dashboard")
    parser.add_argument("--trends", action="store_true", help="Run trend analysis")
    parser.add_argument("--kpi", action="store_true", help="Generate daily KPI report")
    parser.add_argument("--full-cycle", action="store_true", help="Run all workflows")
    parser.add_argument("--ingest", action="store_true", help="Ingest log data")
    parser.add_argument("--summary", action="store_true", help="Print analytics summary")
    args = parser.parse_args()

    if not any(vars(args).values()):
        parser.print_help()
        return

    logger.info("Analytics-Agent starting...")

    if args.ingest:
        run_ingestion()

    if args.dashboard:
        generate_dashboard()

    if args.trends:
        analyze_trends()

    if args.kpi:
        generate_kpi_report()

    if args.full_cycle:
        logger.info("Running full analytics cycle...")
        run_ingestion()
        generate_dashboard()
        analyze_trends()
        generate_kpi_report()
        print_summary()

    if args.summary:
        print_summary()

    logger.info("Analytics-Agent complete.")


if __name__ == "__main__":
    main()
