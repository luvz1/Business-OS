#!/usr/bin/env python3
"""Analytics Pipeline — daily analytics ingestion + KPI aggregation.

Runs the full analytics cycle:
  1. Ingests all JSONL log files into the analytics store
  2. Generates live-metrics.json and KPI files
  3. Provides CLI for automated and manual runs

Designed to be called by the Master-Orchestrator dispatch system
or run standalone via cron / Task Scheduler.

Usage:
    python Scripts/analytics_pipeline.py                    # Full cycle
    python Scripts/analytics_pipeline.py --ingest-only      # Ingestion only
    python Scripts/analytics_pipeline.py --kpi-only         # KPI aggregation only
    python Scripts/analytics_pipeline.py --summary          # Quick summary (no ingestion)
    python Scripts/analytics_pipeline.py --export-csv       # Export to CSV
    python Scripts/analytics_pipeline.py --export-json      # Export to JSON
"""

import argparse
import json
import sys
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector"))

# ── Pipeline Stages ───────────────────────────────────────────────────────────

def log(msg: str):
    print(f"[ANALYTICS] {msg}")


def stage_ingest() -> dict:
    """Stage 1: Ingest all log files into the analytics store."""
    log("Stage 1: Ingesting log files...")
    from analytics_collector import AnalyticsCollector
    ac = AnalyticsCollector()
    counts = ac.ingest_all()
    total = len(ac._store.get("records", []))
    log(f"  Sources processed: {len(counts)}")
    for source, count in sorted(counts.items()):
        if count:
            log(f"    {source}: {count} records")
    log(f"  Total records in store: {total}")
    return {"records_total": total, "sources": counts}


def stage_kpi() -> dict:
    """Stage 2: Aggregate daily KPI from the analytics store."""
    log("Stage 2: Aggregating daily KPIs...")

    # Read from analytics store for real post counts
    from analytics_collector import AnalyticsCollector, STORE_PATH
    ac = AnalyticsCollector()
    store = ac._store
    records = store.get("records", [])

    today_posts = ac.by_date(days=1)
    posts_today = sum(r.get("success", 0) + r.get("fail", 0) + r.get("attempt", 0)
                      for r in today_posts) if today_posts else 0

    all_time_data = ac.summary()
    total_posts = all_time_data.get("total_posts", 0)
    total_successes = all_time_data.get("successes", 0)
    total_failures = all_time_data.get("failures", 0)

    # Get per-platform breakdown from 7-day window
    platform_data = ac.by_platform()

    # Run monitor's orchestrator state check
    sys.path.insert(0, str(ROOT / "Systems" / "Execution-Engine"))
    from monitor import check_orchestrator_state, count_queue_items, check_disk_usage

    orchestrator = check_orchestrator_state()
    queue = count_queue_items()
    disk = check_disk_usage()

    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    kpi = {
        "date": today,
        "generated_at": datetime.now().isoformat(),
        "queue": queue,
        "posts": {
            "today": posts_today,
            "all_time": total_posts,
            "successes": total_successes,
            "failures": total_failures,
            "by_platform": {p: s.get("total", 0) for p, s in platform_data.items()},
        },
        "orchestrator": orchestrator,
        "notes": "Auto-collected by analytics_pipeline.py",
        "last_update": timestamp,
    }

    # Write live-metrics.json
    live_path = ROOT / "Analytics" / "live-metrics.json"
    live_path.write_text(json.dumps(kpi, indent=2), encoding="utf-8")
    log(f"  Live metrics saved: {live_path}")

    # Write daily KPI JSON (same format monitor.py uses)
    kpi_path = ROOT / "Analytics" / f"kpi-{today}.json"
    kpi_path.write_text(json.dumps(kpi, indent=2), encoding="utf-8")
    log(f"  KPI file saved: {kpi_path}")

    # Update KPI history (upsert by date — replace existing entry for today rather than duplicating)
    history_path = ROOT / "Analytics" / "kpi-history.json"
    history = []
    if history_path.exists():
        try:
            history = json.loads(history_path.read_text(encoding="utf-8"))
        except Exception:
            history = []

    entry = {
        "date": today,
        "queue_total": queue["total"],
        "posts_today": posts_today,
        "posts_all_time": total_posts,
        "days_automated": orchestrator["days_run"],
    }
    updated = False
    for i, h in enumerate(history):
        if isinstance(h, dict) and h.get("date") == today:
            history[i] = entry
            updated = True
            break
    if not updated:
        history.append(entry)
    history = history[-90:]
    history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    log(f"  KPI history updated ({len(history)} entries)")

    return {
        "posts_today": posts_today,
        "total_posts": total_posts,
        "days_automated": orchestrator["days_run"],
    }


def stage_anomaly_scan() -> dict:
    """Stage 3: Run anomaly detection and create alerts."""
    log("Stage 3: Running anomaly detection...")
    sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Analytics"))
    from anomalies.core import detect_anomalies, print_report
    from alerts.core import Alerter

    result = detect_anomalies()
    total = result.get("total_anomalies", 0)

    if total:
        log(f"  Found {total} anomaly(ies)")
        for a in result.get("anomalies", []):
            sev = a.get("severity", "unknown")
            typ = a.get("type", "unknown")
            det = a.get("detail", "---")
            icon = {"info": "[i]", "warn": "[!]", "critical": "[!!]"}.get(sev, "[?]")
            log(f"  {icon} [{sev}] {typ} — {det[:80]}")
        alerter = Alerter()
        created = alerter.process_anomalies(result)
        log(f"  Created {len(created)} alerts")
    else:
        log("  [OK] No anomalies detected.")

    return result


def stage_dashboard() -> dict:
    """Stage 4: Generate CEO dashboard."""
    log("Stage 4: Generating CEO dashboard...")
    sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Analytics"))
    from dashboards.ceo import generate_ceo_dashboard, save_dashboard

    dashboard = generate_ceo_dashboard()
    save_dashboard(dashboard)

    o = dashboard["overview"]
    log(f"  Total posts: {o['total_posts']}, Success rate: {o['success_rate']}%")
    log(f"  Today: {dashboard['today']['posts']} posts")
    log(f"  Alerts: {dashboard['alerts']['open_total']} open")

    return dashboard


def show_summary():
    """Print a quick analytics summary."""
    from analytics_collector import AnalyticsCollector
    ac = AnalyticsCollector()
    s = ac.summary()
    print(json.dumps(s, indent=2))
    bp = ac.by_platform()
    if bp:
        print("\nPer-platform:")
        for plat, stats in sorted(bp.items()):
            print(f"  {plat}: {stats}")
    daily = ac.by_date(days=7)
    if daily:
        print("\nLast 7 days:")
        for d in daily:
            print(f"  {d['date']}: {d['total']} posts ({d['success']} ok, {d['failed']} fail)")


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Analytics Pipeline")
    parser.add_argument("--ingest-only", action="store_true", help="Ingestion only")
    parser.add_argument("--kpi-only", action="store_true", help="KPI aggregation only")
    parser.add_argument("--no-anomaly-scan", action="store_true", help="Skip anomaly detection (full cycle)")
    parser.add_argument("--no-dashboard", action="store_true", help="Skip CEO dashboard generation (full cycle)")
    parser.add_argument("--validate", action="store_true", help="Run analytics validation")
    parser.add_argument("--renormalize", action="store_true", help="Re-normalize existing records (no re-ingest)")
    parser.add_argument("--reingest", action="store_true", help="Clear store and re-ingest from scratch")
    parser.add_argument("--summary", action="store_true", help="Quick summary (no ingestion)")
    parser.add_argument("--anomaly-scan", action="store_true", help="Run anomaly detection + create alerts")
    parser.add_argument("--dashboard", action="store_true", help="Generate CEO dashboard only")
    parser.add_argument("--events", action="store_true", help="Show event system stats")
    parser.add_argument("--export-csv", action="store_true", help="Export to CSV")
    parser.add_argument("--export-json", action="store_true", help="Export to JSON")
    args = parser.parse_args()

    log("=" * 50)
    log("ANALYTICS PIPELINE")

    if args.renormalize:
        log("Stage: Re-normalizing existing records...")
        from analytics_collector import AnalyticsCollector
        ac = AnalyticsCollector()
        n = ac.renormalize_all()
        log(f"  Updated {n} records")
        log("Done.")
        return

    if args.validate:
        log("Stage: Running analytics validation...")
        sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Analytics"))
        from validate.core import validate_store, print_report
        report = validate_store()
        print_report(report)
        log("Done.")
        return

    if args.reingest:
        log("Stage: Clearing store and re-ingesting...")
        from analytics_collector import AnalyticsCollector
        ac = AnalyticsCollector()
        counts = ac.clear_and_reingest()
        log(f"  Re-ingested {len(ac._store.get('records', []))} records")
        for src, cnt in sorted(counts.items()):
            if cnt:
                log(f"    {src}: {cnt}")
        log("Done.")
        return

    if args.summary:
        show_summary()
        log("Done.")
        return

    if args.events:
        log("Stage: Event system stats...")
        sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Analytics"))
        from events.core import get_stats
        stats = get_stats()
        print(json.dumps(stats, indent=2))
        log("Done.")
        return

    if args.anomaly_scan:
        log("Stage: Running anomaly detection...")
        sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Analytics"))
        from anomalies.core import detect_anomalies, print_report
        from alerts.core import Alerter
        result = detect_anomalies()
        print_report(result)
        alerter = Alerter()
        created = alerter.process_anomalies(result)
        log(f"  Created {len(created)} alerts from {result['total_anomalies']} anomalies")
        log("Done.")
        return

    if args.dashboard:
        log("Stage: Generating CEO dashboard...")
        sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Analytics"))
        from dashboards.ceo import generate_ceo_dashboard, save_dashboard
        dashboard = generate_ceo_dashboard()
        save_dashboard(dashboard)
        log("Done.")
        return

    if args.export_csv or args.export_json:
        from analytics_collector import AnalyticsCollector
        ac = AnalyticsCollector()
        if args.export_csv:
            p = ac.export_csv()
            print(f"Exported to: {p}" if p else "Export failed")
        if args.export_json:
            p = ac.export_json()
            print(f"Exported to: {p}" if p else "Export failed")
        log("Done.")
        return

    # Full cycle or partial
    result = {}

    if not args.kpi_only:
        result["ingestion"] = stage_ingest()
    else:
        log("Skipping ingestion.")

    if not args.ingest_only:
        result["kpi"] = stage_kpi()
    else:
        log("Skipping KPI aggregation.")

    if not args.no_anomaly_scan and not args.ingest_only and not args.kpi_only:
        result["anomaly_scan"] = stage_anomaly_scan()
    else:
        log("Skipping anomaly detection.")

    if not args.no_dashboard and not args.ingest_only and not args.kpi_only:
        result["dashboard"] = stage_dashboard()
    else:
        log("Skipping CEO dashboard.")

    # Quick output
    if result.get("ingestion"):
        log(f"Ingested {result['ingestion']['records_total']} total records")
    if result.get("kpi"):
        k = result["kpi"]
        log(f"Posts today: {k['posts_today']}, Total: {k['total_posts']}, Days automated: {k['days_automated']}")

    log("Analytics pipeline complete.")


if __name__ == "__main__":
    main()
