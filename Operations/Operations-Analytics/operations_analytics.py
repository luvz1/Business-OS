#!/usr/bin/env python3
"""
Operations Analytics — Metrics and analytics specific to operations.

Aggregates data from health checks, failure logs, maintenance runs,
heartbeat records, and state files into operational KPIs.

Usage:
    python operations_analytics.py                 # Generate operations report
    python operations_analytics.py --daily         # Daily ops KPI snapshot
    python operations_analytics.py --weekly        # Weekly operations summary
    python operations_analytics.py --uptime        # System uptime tracking
    python operations_analytics.py --export        # Export to JSON
"""

import argparse
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
ANALYTICS_DIR = Path(__file__).resolve().parent

# Data sources
ORCH_STATE = ROOT / "Operations" / "Orchestrator" / ".orchestrator-state.json"
HEARTBEAT_FILE = ROOT / "Operations" / "Orchestrator" / ".orchestrator-heartbeat.json"
HEALTH_REPORT = ROOT / "Operations" / "Health" / "health-report.json"
FAILURE_LOG = ROOT / "Operations" / "Recovery" / "failure-log.jsonl"
HEAL_LOG = ROOT / "Operations" / "Recovery" / "heal-log.jsonl"
MAINT_STATE = ROOT / "Operations" / "Maintenance" / ".maintenance-state.json"
EXEC_STATE = ROOT / "Systems" / "Execution-Engine" / ".orchestrator-state.json"
OPERATIONS_LOG = ROOT / "Logs" / "operations.jsonl"


def load_json(path: Path) -> dict:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def count_jsonl(path: Path) -> int:
    if not path.exists():
        return 0
    try:
        content = path.read_text(encoding="utf-8").strip()
        return len([l for l in content.split("\n") if l.strip()])
    except Exception:
        return 0


def collect_metrics() -> dict:
    """Collect all operational metrics from available data sources."""
    metrics = {
        "timestamp": datetime.now().isoformat(),
        "date": datetime.now().strftime("%Y-%m-%d"),
        "sources": {},
    }

    # 1. Orchestrator state
    orch = load_json(ORCH_STATE)
    exec_state = load_json(EXEC_STATE)
    combined = orch or exec_state or {}
    if combined:
        metrics["sources"]["orchestrator_state"] = {
            "total_days_run": combined.get("total_days_run", 0),
            "total_failures": combined.get("total_failures", 0),
            "last_full_run": combined.get("last_full_run"),
            "phase_history_count": len(combined.get("phase_history", [])),
            "recent_phases": {},
        }
        # Today's phases
        today_phases = combined.get("today", {})
        for key, val in today_phases.items():
            if isinstance(val, dict) and val.get("status"):
                metrics["sources"]["orchestrator_state"]["recent_phases"][key] = val["status"]

    # 2. Heartbeat
    hb = load_json(HEARTBEAT_FILE)
    if hb:
        metrics["sources"]["heartbeat"] = {
            "last_action": hb.get("action"),
            "last_status": hb.get("status"),
            "today_completed": hb.get("today_completed", 0),
            "pid": hb.get("pid"),
        }

    # 3. Health report
    health = load_json(HEALTH_REPORT)
    if health:
        metrics["sources"]["health"] = {
            "overall": health.get("overall_status"),
            "healthy": health.get("healthy", 0),
            "warnings": health.get("warnings", 0),
            "failures": health.get("failures", 0),
            "total_checks": health.get("total", 0),
        }

    # 4. Failure log
    failure_count = count_jsonl(FAILURE_LOG)
    metrics["sources"]["failures"] = {"total_entries": failure_count}

    # 5. Heal log
    heal_count = count_jsonl(HEAL_LOG)
    heal_log = load_json(HEAL_LOG) if False else {}
    metrics["sources"]["healing"] = {"total_actions": heal_count}

    # 6. Maintenance
    maint = load_json(MAINT_STATE)
    if maint:
        metrics["sources"]["maintenance"] = {
            "last_run": maint.get("last_maintenance"),
            "total_runs": maint.get("total_runs", 0),
            "total_cleaned": maint.get("total_cleaned", 0),
        }

    # 7. Operations log (if available)
    op_log_count = count_jsonl(OPERATIONS_LOG)
    metrics["sources"]["operations_log"] = {"entries": op_log_count}

    # Compute health score
    health_data = metrics["sources"].get("health", {})
    if health_data:
        total = health_data.get("total_checks", 1)
        healthy = health_data.get("healthy", 0)
        metrics["health_score"] = round(healthy / total * 100, 1) if total > 0 else 0
    else:
        metrics["health_score"] = None

    # Compute reliability
    op_data = metrics["sources"].get("orchestrator_state", {})
    days = op_data.get("total_days_run", 0)
    failures = op_data.get("total_failures", 0)
    if days > 0:
        reliability = round((days - failures) / days * 100, 1)
        metrics["reliability_pct"] = max(0, reliability)
    else:
        metrics["reliability_pct"] = None

    return metrics


def generate_daily_kpis() -> dict:
    """Generate daily KPI snapshot for operations."""
    metrics = collect_metrics()
    kpis = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "generated_at": datetime.now().isoformat(),
        "kpis": {
            "operations_health_score": metrics.get("health_score"),
            "operations_reliability": metrics.get("reliability_pct"),
            "phases_completed_today": metrics.get("sources", {}).get("orchestrator_state", {}).get("today_completed", 0),
            "total_failures": metrics.get("sources", {}).get("orchestrator_state", {}).get("total_failures", 0),
            "automated_days": metrics.get("sources", {}).get("orchestrator_state", {}).get("total_days_run", 0),
            "active_alerts": metrics.get("sources", {}).get("health", {}).get("failures", 0),
            "healing_actions": metrics.get("sources", {}).get("healing", {}).get("total_actions", 0),
        },
        "sources": metrics["sources"],
    }
    return kpis


def generate_weekly_summary() -> dict:
    """Generate a weekly operations summary."""
    kpis = generate_daily_kpis()
    summary = {
        "week_ending": datetime.now().strftime("%Y-%m-%d"),
        "generated_at": datetime.now().isoformat(),
        "summary": kpis,
        "trends": {},
    }

    # Try to load historical for trend analysis
    trend_file = ANALYTICS_DIR / "kpi-trend.json"
    history = []
    if trend_file.exists():
        try:
            history = json.loads(trend_file.read_text(encoding="utf-8"))
            if isinstance(history, list):
                history = history[-30:]
        except Exception:
            history = []

    # Append today's data
    today_entry = {
        "date": kpis["date"],
        "health_score": kpis["kpis"].get("operations_health_score"),
        "reliability": kpis["kpis"].get("operations_reliability"),
    }
    history.append(today_entry)
    if len(history) > 90:
        history = history[-90:]

    # Compute trends
    if len(history) >= 7:
        recent = history[-7:]
        health_scores = [h.get("health_score") or 0 for h in recent]
        avg_health = sum(health_scores) / len(health_scores) if health_scores else 0
        summary["trends"]["avg_7day_health"] = round(avg_health, 1)

    # Write trend data
    trend_file.parent.mkdir(parents=True, exist_ok=True)
    trend_file.write_text(json.dumps(history, indent=2), encoding="utf-8")

    return summary


def main():
    parser = argparse.ArgumentParser(description="Operations Analytics")
    parser.add_argument("--daily", action="store_true", help="Daily ops KPI snapshot")
    parser.add_argument("--weekly", action="store_true", help="Weekly operations summary")
    parser.add_argument("--uptime", action="store_true", help="Show uptime tracking")
    parser.add_argument("--export", type=str, help="Export to file path")
    args = parser.parse_args()

    if args.weekly:
        summary = generate_weekly_summary()
        output = json.dumps(summary, indent=2)
        print(output)
        if args.export:
            Path(args.export).write_text(output, encoding="utf-8")
        return

    if args.daily:
        kpis = generate_daily_kpis()
        output = json.dumps(kpis, indent=2)
        print(output)
        if args.export:
            Path(args.export).write_text(output, encoding="utf-8")
        return

    if args.uptime:
        metrics = collect_metrics()
        reliability = metrics.get("reliability_pct", "N/A")
        health = metrics.get("health_score", "N/A")
        days = metrics.get("sources", {}).get("orchestrator_state", {}).get("total_days_run", 0)
        print(f"\nUptime & Reliability")
        print(f"  Automated days: {days}")
        print(f"  Reliability: {reliability}%")
        print(f"  Health score: {health}%")
        return

    if args.export:
        metrics = collect_metrics()
        Path(args.export).write_text(json.dumps(metrics, indent=2), encoding="utf-8")
        print(f"Exported to {args.export}")
        return

    # Default: show report
    metrics = collect_metrics()
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
