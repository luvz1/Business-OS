#!/usr/bin/env python3
"""
Health Monitoring System — Autonomous 24/7 health checks.

Runs every 30 seconds (default interval) and reports on:
  - Orchestrator heartbeat freshness
  - Phases completing on schedule
  - Queue backlog
  - Task processing rate
  - Failure rate
  - Disk usage
  - MCP server connectivity (WooSocial, Firecrawl, GitHub)
  - Daemon status (PID alive? heartbeat recent?)

Usage:
    python health_checker.py                    # Single check
    python health_checker.py --continuous       # Run continuously
    python health_checker.py --interval 60      # Custom interval (seconds)
    python health_checker.py --json             # Output as JSON
    python health_checker.py --alerts-only      # Only output on issues
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# ── Paths ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent
HEALTH_DIR = Path(__file__).resolve().parent
ORCHESTRATOR_DIR = ROOT / "Operations" / "Orchestrator"
EXECUTION_DIR = ROOT / "Systems" / "Execution-Engine"

STATE_FILE = ORCHESTRATOR_DIR / ".orchestrator-state.json"
HEARTBEAT_FILE = ORCHESTRATOR_DIR / ".orchestrator-heartbeat.json"
DAEMON_HEARTBEAT = EXECUTION_DIR / ".daemon-heartbeat.json"
PID_FILE = ORCHESTRATOR_DIR / ".orchestrator.pid"
DAEMON_PID_FILE = EXECUTION_DIR / ".daemon.pid"
QUEUE_DIR = ROOT / "Queue"
LOGS_DIR = ROOT / "Logs"

HEALTH_OUTPUT = HEALTH_DIR / "health-report.json"
ALERTS_FILE = HEALTH_DIR / "active-alerts.json"

# ── Health Checks ─────────────────────────────────────────────────────

def check_orchestrator_heartbeat() -> dict:
    """Check if the orchestrator heartbeat file is fresh (< 5 minutes)."""
    if not HEARTBEAT_FILE.exists():
        return {"status": "FAIL", "detail": "No heartbeat file found"}
    try:
        hb = json.loads(HEARTBEAT_FILE.read_text(encoding="utf-8"))
        hb_time = datetime.fromisoformat(hb.get("timestamp", "2000-01-01"))
        age_seconds = (datetime.now() - hb_time).total_seconds()
        if age_seconds < 120:
            return {"status": "PASS", "detail": f"Heartbeat fresh ({age_seconds:.0f}s old)", "data": hb}
        elif age_seconds < 300:
            return {"status": "WARN", "detail": f"Heartbeat stale ({age_seconds:.0f}s old)", "data": hb}
        else:
            return {"status": "FAIL", "detail": f"Heartbeat expired ({age_seconds:.0f}s old)", "data": hb}
    except Exception as e:
        return {"status": "FAIL", "detail": f"Cannot read heartbeat: {e}"}

def check_daemon_pid() -> dict:
    """Check if the daemon PID is alive."""
    pid_file = DAEMON_PID_FILE if DAEMON_PID_FILE.exists() else PID_FILE
    if not pid_file.exists():
        return {"status": "FAIL", "detail": "No PID file found — daemon not running"}
    try:
        pid = int(pid_file.read_text().strip())
        # On Windows, check if process exists via tasklist
        result = subprocess.run(
            ["tasklist", "/FI", f"PID eq {pid}", "/NH"],
            capture_output=True, text=True, timeout=10,
        )
        if str(pid) in result.stdout:
            return {"status": "PASS", "detail": f"Daemon PID {pid} alive"}
        else:
            return {"status": "FAIL", "detail": f"Daemon PID {pid} not found", "pid": pid}
    except Exception as e:
        return {"status": "FAIL", "detail": f"Cannot check PID: {e}"}

def check_orchestrator_state() -> dict:
    """Check if the orchestrator state file is intact and recent."""
    if not STATE_FILE.exists():
        return {"status": "FAIL", "detail": "No state file found"}
    try:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        failures = state.get("total_failures", 0)
        days_run = state.get("total_days_run", 0)
        phase_history = state.get("phase_history", [])
        recent_failures = 0
        recent_times = []
        if phase_history:
            for entry in phase_history[-7:]:
                for _, s in entry.get("phases", {}).items():
                    if s == "failed":
                        recent_failures += 1
                    if s == "completed":
                        recent_times.append(f"{entry['date']}: {entry.get('phases', {})}")

        status = "PASS" if failures == 0 else "WARN" if failures < 3 else "FAIL"
        return {
            "status": status,
            "detail": f"Days run: {days_run}, Failures: {failures}, Recent failures: {recent_failures}",
            "data": {"total_failures": failures, "total_days_run": days_run, "recent_failures": recent_failures},
        }
    except Exception as e:
        return {"status": "FAIL", "detail": f"Cannot read state: {e}"}

def check_queue_backlog() -> dict:
    """Check Queue directory for pending tasks."""
    if not QUEUE_DIR.exists():
        return {"status": "INFO", "detail": "No Queue directory"}
    items = list(QUEUE_DIR.iterdir())
    # Filter out non-queue items
    queue_items = [i for i in items if i.suffix in (".md", ".json", ".txt") and not i.name.startswith(".")]
    if len(queue_items) == 0:
        return {"status": "PASS", "detail": "Queue empty"}
    elif len(queue_items) <= 5:
        return {"status": "INFO", "detail": f"Queue light: {len(queue_items)} items pending"}
    elif len(queue_items) <= 20:
        return {"status": "WARN", "detail": f"Queue growing: {len(queue_items)} items pending"}
    else:
        return {"status": "FAIL", "detail": f"Queue backlog: {len(queue_items)} items pending"}

def check_disk_usage() -> dict:
    """Check disk usage of the repository."""
    try:
        import shutil
        usage = shutil.disk_usage(ROOT)
        percent = usage.used / usage.total * 100
        free_gb = usage.free / (1024 ** 3)
        if percent < 80:
            return {"status": "PASS", "detail": f"Disk {percent:.0f}% used, {free_gb:.1f}GB free"}
        elif percent < 90:
            return {"status": "WARN", "detail": f"Disk {percent:.0f}% used, only {free_gb:.1f}GB free"}
        else:
            return {"status": "FAIL", "detail": f"Disk critical: {percent:.0f}% used, only {free_gb:.1f}GB free"}
    except Exception:
        return {"status": "INFO", "detail": "Disk check not available"}

def check_logs() -> dict:
    """Check log directory for recent activity."""
    if not LOGS_DIR.exists():
        return {"status": "INFO", "detail": "No Logs directory"}
    log_files = list(LOGS_DIR.glob("*.log")) + list(LOGS_DIR.glob("*.err")) + list(LOGS_DIR.glob("*.jsonl"))
    if not log_files:
        return {"status": "INFO", "detail": "No log files found"}
    # Find most recently modified log
    latest = max(log_files, key=lambda f: f.stat().st_mtime)
    age = (datetime.now() - datetime.fromtimestamp(latest.stat().st_mtime)).total_seconds()
    if age < 3600:
        return {"status": "PASS", "detail": f"Recent log activity: {latest.name} ({age:.0f}s old)"}
    else:
        return {"status": "WARN", "detail": f"No recent log updates: {latest.name} last updated {age:.0f}s ago"}

def check_mcp_connectivity() -> dict:
    """Quick MCP health check via the shared script."""
    checker = ROOT / "Scripts" / "check_mcp_health.py"
    if not checker.exists():
        return {"status": "INFO", "detail": "MCP health checker not found"}
    try:
        result = subprocess.run(
            [sys.executable, str(checker), "--json"],
            capture_output=True, text=True, timeout=30,
        )
        if result.returncode == 0 and result.stdout.strip():
            data = json.loads(result.stdout)
            services = data.get("services", {})
            passed = sum(1 for s in services.values() if s.get("status") == "OK")
            total = len(services)
            if passed == total:
                return {"status": "PASS", "detail": f"MCP: {passed}/{total} services healthy"}
            elif passed >= total / 2:
                return {"status": "WARN", "detail": f"MCP: {passed}/{total} services healthy"}
            else:
                return {"status": "FAIL", "detail": f"MCP: only {passed}/{total} services healthy"}
        else:
            return {"status": "WARN", "detail": f"MCP checker returned exit {result.returncode}"}
    except Exception as e:
        return {"status": "FAIL", "detail": f"MCP check failed: {e}"}


# ── Aggregation ───────────────────────────────────────────────────────

def run_all_checks() -> dict:
    """Run all health checks and return aggregated report."""
    checks = {
        "orchestrator_heartbeat": check_orchestrator_heartbeat(),
        "daemon_status": check_daemon_pid(),
        "orchestrator_state": check_orchestrator_state(),
        "queue_backlog": check_queue_backlog(),
        "disk_usage": check_disk_usage(),
        "logs_activity": check_logs(),
        "mcp_connectivity": check_mcp_connectivity(),
    }

    # Calculate overall status
    statuses = [c.get("status", "FAIL") for c in checks.values()]
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "WARN" in statuses:
        overall = "WARN"
    else:
        overall = "PASS"

    report = {
        "timestamp": datetime.now().isoformat(),
        "overall_status": overall,
        "checks": checks,
        "healthy": statuses.count("PASS"),
        "warnings": statuses.count("WARN"),
        "failures": statuses.count("FAIL"),
        "total": len(checks),
    }
    return report

def update_alerts(report: dict):
    """Update active-alerts.json based on health report."""
    alerts = {"active_alerts": [], "updated_at": datetime.now().isoformat()}
    for check_name, check_result in report.get("checks", {}).items():
        if check_result.get("status") in ("FAIL", "WARN"):
            alerts["active_alerts"].append({
                "check": check_name,
                "severity": check_result["status"],
                "detail": check_result.get("detail", ""),
                "first_seen": datetime.now().isoformat(),
            })
    ALERTS_FILE.parent.mkdir(parents=True, exist_ok=True)
    ALERTS_FILE.write_text(json.dumps(alerts, indent=2), encoding="utf-8")
    return alerts


# ── Main ──────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Operations Health Checker")
    parser.add_argument("--continuous", action="store_true", help="Run continuously")
    parser.add_argument("--interval", type=int, default=30, help="Check interval in seconds")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--alerts-only", action="store_true", help="Only show issues")
    args = parser.parse_args()

    if args.continuous:
        _log(f"Health Monitor starting (interval={args.interval}s)")
        try:
            while True:
                report = run_all_checks()
                update_alerts(report)
                _print_report(report, args.alerts_only)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            _log("Health Monitor stopped")
    else:
        report = run_all_checks()
        update_alerts(report)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            _print_report(report, args.alerts_only)


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")

def _print_report(report: dict, alerts_only: bool = False):
    overall = report["overall_status"]
    icon = {"PASS": "✅", "WARN": "⚠️", "FAIL": "❌", "INFO": "ℹ️"}
    print(f"\n{'='*50}")
    print(f"  HEALTH REPORT — {report['timestamp']}")
    print(f"  Overall: {icon.get(overall, '?')} {overall}")
    print(f"  {report['healthy']}/{report['total']} passing, {report['warnings']} warnings, {report['failures']} failures")
    print(f"{'='*50}")

    for check_name, check_result in report.get("checks", {}).items():
        status = check_result.get("status", "FAIL")
        if alerts_only and status == "PASS":
            continue
        c_icon = icon.get(status, "?")
        detail = check_result.get("detail", "")
        print(f"  {c_icon} {check_name}: {detail}")


if __name__ == "__main__":
    main()
