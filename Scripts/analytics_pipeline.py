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

    # Update KPI history
    history_path = ROOT / "Analytics" / "kpi-history.json"
    history = []
    if history_path.exists():
        try:
            history = json.loads(history_path.read_text(encoding="utf-8"))
        except Exception:
            history = []

    history.append({
        "date": today,
        "queue_total": queue["total"],
        "posts_today": posts_today,
        "posts_all_time": total_posts,
        "days_automated": orchestrator["days_run"],
    })
    history = history[-90:]
    history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
    log(f"  KPI history updated ({len(history)} entries)")

    return {
        "posts_today": posts_today,
        "total_posts": total_posts,
        "days_automated": orchestrator["days_run"],
    }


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
    parser.add_argument("--summary", action="store_true", help="Quick summary (no ingestion)")
    parser.add_argument("--export-csv", action="store_true", help="Export to CSV")
    parser.add_argument("--export-json", action="store_true", help="Export to JSON")
    args = parser.parse_args()

    log("=" * 50)
    log("ANALYTICS PIPELINE")

    if args.summary:
        show_summary()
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

    # Quick output
    if result.get("ingestion"):
        log(f"Ingested {result['ingestion']['records_total']} total records")
    if result.get("kpi"):
        k = result["kpi"]
        log(f"Posts today: {k['posts_today']}, Total: {k['total_posts']}, Days automated: {k['days_automated']}")

    log("Analytics pipeline complete.")


if __name__ == "__main__":
    main()
