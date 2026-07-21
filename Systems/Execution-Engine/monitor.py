#!/usr/bin/env python3
"""Business-OS Monitor -- Health checks, KPI aggregation, dashboard updates.

Collects metrics from all systems and writes live data to dashboard files.
Designed to run every 15 minutes via Task Scheduler.

Usage:
    python monitor.py                          # Full health check + dashboard update
    python monitor.py --quick                  # Quick ping only
    python monitor.py --dashboard              # Update dashboard files only
    python monitor.py --daily-kpi              # Daily KPI aggregation (run at 4 AM)
"""

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
DASHBOARD_DIR = ROOT / "Dashboard"
ANALYTICS_DIR = ROOT / "Analytics"
TRACKING_DIR = ROOT / "Tracking"
STATE_FILE = ROOT / "Systems" / "Execution-Engine" / ".orchestrator-state.json"
HEALTH_CACHE = ROOT / "Systems" / "Execution-Engine" / ".monitor-cache.json"

POST_LOG = TRACKING_DIR / "post-log.csv"

TRACKING_DIR.mkdir(parents=True, exist_ok=True)

WEEKDAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]


def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")


def load_cache() -> dict:
    if HEALTH_CACHE.exists():
        try:
            return json.loads(HEALTH_CACHE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"last_update": None, "mcp_status": {}, "post_counts": {}}


def save_cache(data: dict):
    HEALTH_CACHE.write_text(json.dumps(data, indent=2), encoding="utf-8")


# --- Metric Collectors ---------------------------------------

def count_queue_items() -> dict:
    """Count items in Queue by platform."""
    counts = {"total": 0, "by_platform": {}, "days": 0}
    day_dirs = sorted(
        [d for d in QUEUE_DIR.iterdir() if d.is_dir() and d.name.startswith("DAY-")]
    )
    counts["days"] = len(day_dirs)

    for day_dir in day_dirs:
        manifest = day_dir / "manifest.json"
        if manifest.exists():
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                counts["total"] += data.get("total_items", 0)
                for platform in data.get("platforms", {}):
                    counts["by_platform"][platform] = (
                        counts["by_platform"].get(platform, 0)
                        + len(data["platforms"][platform])
                    )
            except Exception:
                pass

    return counts


def count_posts_today() -> dict:
    """Count posts logged today using the analytics store."""
    today = datetime.now().strftime("%Y-%m-%d")
    counts = {"today": 0, "all_time": 0, "by_platform": {}}

    try:
        sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector"))
        from analytics_collector import AnalyticsCollector
        ac = AnalyticsCollector()
        store = ac._store
        records = store.get("records", [])

        for record in records:
            counts["all_time"] += 1
            plat = record.get("platform", "unknown")
            counts["by_platform"][plat] = counts["by_platform"].get(plat, 0) + 1

            ts = record.get("timestamp", "")
            if ts.startswith(today):
                counts["today"] += 1
    except ImportError:
        # Fallback: check if CSV post-log exists (legacy)
        if POST_LOG.exists():
            try:
                with open(POST_LOG, "r", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        counts["all_time"] += 1
                        plat = row.get("platform", "unknown")
                        counts["by_platform"][plat] = counts["by_platform"].get(plat, 0) + 1
                        if row.get("date") == today:
                            counts["today"] += 1
            except Exception:
                pass
    except Exception:
        pass

    return counts


def check_mcp_health() -> dict:
    """Ping MCP servers and report status."""
    status = {}

    # Check WooSocial MCP
    try:
        sys.path.insert(0, str(ROOT / "Systems" / "Execution-Engine"))
        from mcp_client import woosocial, social_analytics, higgsfield

        for name, client_fn in [
            ("woosocial", woosocial),
            ("higgsfield", higgsfield),
        ]:
            try:
                client = client_fn()
                tools = client.list_tools()
                status[name] = {
                    "status": "online" if tools else "error",
                    "tools": len(tools),
                    "last_check": datetime.now().isoformat(),
                }
            except Exception as e:
                status[name] = {"status": "offline", "error": str(e)[:100]}
    except ImportError:
        status["mcp_client"] = {"status": "unavailable"}

    # Check analytics pipeline script existence
    analytics_script = ROOT / "Scripts" / "analytics_pipeline.py"
    status["analytics_pipeline"] = {
        "status": "online" if analytics_script.exists() else "missing",
        "path": str(analytics_script),
    }

    return status


def check_orchestrator_state() -> dict:
    """Read orchestrator execution state."""
    if not STATE_FILE.exists():
        return {"days_run": 0, "last_run": None, "today_status": "not_started"}

    try:
        data = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        today = datetime.now().strftime("%Y-%m-%d")
        today_state = data.get("today", {})
        completed = sum(
            1 for v in today_state.values()
            if isinstance(v, dict) and v.get("status") == "completed"
        )
        total_phases = 9
        return {
            "days_run": data.get("total_days_run", 0),
            "last_run": data.get("last_full_run"),
            "today_status": f"{completed}/{total_phases} phases completed",
            "today_completed": completed,
        }
    except Exception as e:
        return {"days_run": 0, "last_run": None, "today_status": f"error: {e}"}


def check_disk_usage() -> dict:
    """Check disk usage for key directories."""
    import shutil
    usage = {}
    for name, path in [
        ("queue", QUEUE_DIR),
        ("agents", ROOT / "Agents"),
        ("content", ROOT / "Content"),
        ("engine", ROOT / "Systems" / "Execution-Engine"),
    ]:
        if path.exists():
            try:
                total = sum(
                    f.stat().st_size for f in path.rglob("*") if f.is_file()
                )
                usage[name] = f"{total / 1024:.0f} KB"
            except Exception:
                usage[name] = "unknown"
    return usage


# --- Dashboard Writer ----------------------------------------

def update_dashboard(metrics: dict):
    """Write live metrics to dashboard files."""
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S")

    # Update system-overview.md
    overview_path = DASHBOARD_DIR / "system-overview.md"
    if overview_path.exists():
        content = overview_path.read_text(encoding="utf-8")
        # Don't overwrite -- just note the live update
        log("  system-overview.md exists (not overwriting manual content)")
    else:
        overview_path.write_text(
            f"# Business-OS -- System Overview\n\n"
            f"> **Auto-generated by monitor.py**\n"
            f"> **Last Updated:** {timestamp}\n\n"
            f"## Live Metrics\n\n"
            f"| Metric | Value |\n"
            f"|---|---|\n"
            f"| **Queue Items** | {metrics['queue']['total']} |\n"
            f"| **Content Days** | {metrics['queue']['days']} |\n"
            f"| **Posts Today** | {metrics['posts']['today']} |\n"
            f"| **All-Time Posts** | {metrics['posts']['all_time']} |\n"
            f"| **Orchestrator Days Run** | {metrics['orchestrator']['days_run']} |\n"
            f"| **Last Full Cycle** | {metrics['orchestrator']['last_run'] or 'never'} |\n"
            f"| **Today's Progress** | {metrics['orchestrator']['today_status']} |\n\n"
            f"## MCP Status\n\n"
            f"| Server | Status |\n"
            f"|---|---|\n"
            + "".join(
                f"| **{name}** | {data['status']} |\n"
                for name, data in metrics.get("mcp", {}).items()
            )
            + f"\n## Platform Distribution\n\n"
            f"| Platform | Items in Queue |\n"
            f"|---|---|\n"
            + "".join(
                f"| {p} | {c} |\n"
                for p, c in sorted(metrics["queue"]["by_platform"].items())
            )
            + f"\n---\n*Auto-generated: {timestamp}*\n",
            encoding="utf-8",
        )

    # Write live-metrics.json for programmatic access
    metrics_path = ANALYTICS_DIR / "live-metrics.json"
    metrics_path.write_text(
        json.dumps({
            "timestamp": timestamp,
            "date": today,
            "queue": metrics["queue"],
            "posts": metrics["posts"],
            "orchestrator": metrics["orchestrator"],
            "mcp": metrics.get("mcp", {}),
            "disk": metrics.get("disk", {}),
        }, indent=2),
        encoding="utf-8",
    )

    log(f"  Metrics saved: {metrics_path.name}")

    # Write health summary
    health_path = DASHBOARD_DIR / "health-summary.md"
    health_path.write_text(
        f"# Health Summary\n\n"
        f"**Last check:** {timestamp}\n\n"
        f"## Content Engine\n"
        f"- Queue items: {metrics['queue']['total']}\n"
        f"- Content days: {metrics['queue']['days']}\n\n"
        f"## Distribution\n"
        f"- Posted today: {metrics['posts']['today']}\n"
        f"- All-time: {metrics['posts']['all_time']}\n\n"
        f"## Orchestrator\n"
        f"- Total automated days: {metrics['orchestrator']['days_run']}\n"
        f"- Last run: {metrics['orchestrator']['last_run'] or 'never'}\n"
        f"- Today: {metrics['orchestrator']['today_status']}\n\n"
        f"## MCP Servers\n"
        + "".join(
            f"- {name}: {data['status']}\n"
            for name, data in metrics.get("mcp", {}).items()
        )
        + "\n---\n*Auto-generated*\n",
        encoding="utf-8",
    )
    log(f"  Health summary saved: {health_path.name}")

    # Update daily KPI report
    kpi_path = ANALYTICS_DIR / f"kpi-{today}.json"
    if kpi_path.exists():
        try:
            existing = json.loads(kpi_path.read_text(encoding="utf-8"))
            existing["last_update"] = timestamp
            existing["queue"] = metrics["queue"]
            existing["posts"] = metrics["posts"]
            kpi_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
        except Exception:
            pass


# --- Daily KPI Aggregation -----------------------------------

def aggregate_daily_kpi():
    """Aggregate today's KPIs and write reports (run at 4 AM)."""
    log("Running daily KPI aggregation...")
    today = datetime.now().strftime("%Y-%m-%d")
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")

    queue = count_queue_items()
    posts = count_posts_today()
    orchestrator = check_orchestrator_state()

    kpi = {
        "date": today,
        "generated_at": datetime.now().isoformat(),
        "queue": queue,
        "posts": posts,
        "orchestrator": orchestrator,
        "notes": "Auto-collected by monitor.py",
    }

    # Save
    kpi_path = ANALYTICS_DIR / f"kpi-{today}.json"
    kpi_path.write_text(json.dumps(kpi, indent=2), encoding="utf-8")

    # Generate KPI report
    report = (
        f"# Daily KPI Report -- {yesterday}\n\n"
        f"## Content Pipeline\n"
        f"- Items in queue: {queue['total']}\n"
        f"- Content days: {queue['days']}\n"
        f"- Platforms: {len(queue['by_platform'])}\n\n"
        f"## Distribution\n"
        f"- Posts today: {posts['today']}\n"
        f"- All-time total: {posts['all_time']}\n\n"
        f"## Automation\n"
        f"- Automated days: {orchestrator['days_run']}\n"
        f"- Last cycle: {orchestrator['last_run'] or 'never'}\n\n"
        f"## Platform Breakdown\n"
        + "".join(
            f"- {p}: {c}\n" for p, c in sorted(posts['by_platform'].items())
        )
        + f"\n---\n*Generated: {datetime.now().isoformat()}*\n"
    )
    report_path = ANALYTICS_DIR / f"kpi-report-{today}.md"
    report_path.write_text(report, encoding="utf-8")
    log(f"  KPI report: {report_path.name}")

    # Update historical KPI tracker
    history_path = ANALYTICS_DIR / "kpi-history.json"
    if history_path.exists():
        try:
            history = json.loads(history_path.read_text(encoding="utf-8"))
        except Exception:
            history = []
    else:
        history = []

    # Upsert: replace existing entry for today rather than duplicating
    entry = {
        "date": today,
        "queue_total": queue["total"],
        "posts_today": posts["today"],
        "posts_all_time": posts["all_time"],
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
    # Keep last 90 days
    history = history[-90:]
    history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")

    return kpi


# --- Main ----------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Business-OS Monitor")
    parser.add_argument("--quick", action="store_true", help="Quick ping only")
    parser.add_argument("--dashboard", action="store_true", help="Update dashboard files only")
    parser.add_argument("--daily-kpi", action="store_true", help="Daily KPI aggregation")
    args = parser.parse_args()

    log("=" * 50)
    log("BUSINESS-OS MONITOR")

    if args.daily_kpi:
        aggregate_daily_kpi()
        log("Done.")
        return

    if args.dashboard:
        log("Dashboard-only mode")
        cache = load_cache()
        metrics = cache.get("last_metrics", {})
        if metrics:
            update_dashboard(metrics)
        else:
            log("No cached metrics. Run without --dashboard first.")
        log("Done.")
        return

    log("Collecting metrics...")

    # Collect all metrics
    queue = count_queue_items()
    posts = count_posts_today()
    orchestrator = check_orchestrator_state()

    metrics = {
        "queue": queue,
        "posts": posts,
        "orchestrator": orchestrator,
    }

    if not args.quick:
        log("Checking MCP health...")
        metrics["mcp"] = check_mcp_health()
        metrics["disk"] = check_disk_usage()

    log(f"  Queue: {queue['total']} items across {queue['days']} days")
    log(f"  Posts today: {posts['today']} (all-time: {posts['all_time']})")
    log(f"  Orchestrator: {orchestrator['days_run']} days, today: {orchestrator['today_status']}")

    if not args.quick:
        log("Updating dashboard...")
        update_dashboard(metrics)

    # Cache metrics
    cache = load_cache()
    cache["last_update"] = datetime.now().isoformat()
    cache["last_metrics"] = metrics
    save_cache(cache)

    log(f"Done. Next check: {datetime.now() + timedelta(minutes=15)}")


if __name__ == "__main__":
    main()
