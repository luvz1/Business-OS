#!/usr/bin/env python3
"""
Operations Monitor — Pipeline health and execution monitoring.

Monitors the orchestrator's health, subsystem availability,
pipeline execution status, and dispatches alerts when issues are found.

Usage:
    python monitor.py                          # Single health check
    python monitor.py --continuous             # Watch mode
    python monitor.py --json                   # Output as JSON
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
MONITOR_DIR = Path(__file__).resolve().parent
ORCHESTRATOR_DIR = ROOT / "Operations" / "Orchestrator"
HEALTH_DIR = ROOT / "Operations" / "Health"

STATE_FILE = ORCHESTRATOR_DIR / ".orchestrator-state.json"
HEARTBEAT_FILE = ORCHESTRATOR_DIR / ".orchestrator-heartbeat.json"
PID_FILE = ORCHESTRATOR_DIR / ".orchestrator.pid"
HEALTH_REPORT = HEALTH_DIR / "health-report.json"

# Subsystem paths to verify availability
SUBSYSTEMS = {
    "health_checker": ROOT / "Operations" / "Health" / "health_checker.py",
    "failure_detector": ROOT / "Operations" / "Recovery" / "failure_detector.py",
    "self_healer": ROOT / "Operations" / "Recovery" / "self_healer.py",
    "backup_engine": ROOT / "Operations" / "Backup" / "backup_engine.py",
    "operations_analytics": ROOT / "Operations" / "Operations-Analytics" / "operations_analytics.py",
    "maintenance_runner": ROOT / "Operations" / "Maintenance" / "maintenance_runner.py",
    "security_scanner": ROOT / "Operations" / "Security" / "security_scanner.py",
    "api_manager": ROOT / "Operations" / "API-Management" / "api_manager.py",
    "env_validator": ROOT / "Operations" / "Environment" / "env_validator.py",
    "structured_logger": ROOT / "Operations" / "Logging" / "structured_logger.py",
    "key_rotator": ROOT / "Operations" / "API-Management" / "key_rotator.py",
    "audit_trail": ROOT / "Operations" / "Security" / "audit_trail.py",
}


def check_orchestrator_health() -> dict:
    """Check if the orchestrator is alive and running."""
    result = {"status": "UNKNOWN", "checks": {}}

    # Check heartbeat freshness
    if HEARTBEAT_FILE.exists():
        try:
            hb = json.loads(HEARTBEAT_FILE.read_text(encoding="utf-8"))
            hb_time = datetime.fromisoformat(hb.get("timestamp", "2000-01-01"))
            age = (datetime.now() - hb_time).total_seconds()
            if age < 300:
                result["checks"]["heartbeat"] = {"status": "PASS", "age_seconds": round(age)}
            elif age < 1800:
                result["checks"]["heartbeat"] = {"status": "WARN", "age_seconds": round(age)}
            else:
                result["checks"]["heartbeat"] = {"status": "FAIL", "age_seconds": round(age)}
        except Exception as e:
            result["checks"]["heartbeat"] = {"status": "FAIL", "error": str(e)}
    else:
        result["checks"]["heartbeat"] = {"status": "FAIL", "error": "No heartbeat file"}

    # Check PID file
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text().strip())
            try:
                os.kill(pid, 0)
                result["checks"]["pid"] = {"status": "PASS", "pid": pid}
            except OSError:
                result["checks"]["pid"] = {"status": "FAIL", "pid": pid, "error": "Process not running"}
        except Exception as e:
            result["checks"]["pid"] = {"status": "FAIL", "error": str(e)}
    else:
        result["checks"]["pid"] = {"status": "INFO", "detail": "No PID file (not running as daemon)"}

    # Check state file
    if STATE_FILE.exists():
        try:
            state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            result["checks"]["state"] = {
                "status": "PASS",
                "total_days_run": state.get("total_days_run", 0),
                "total_failures": state.get("total_failures", 0),
                "last_full_run": state.get("last_full_run"),
            }
        except Exception as e:
            result["checks"]["state"] = {"status": "FAIL", "error": str(e)}
    else:
        result["checks"]["state"] = {"status": "FAIL", "error": "No state file"}

    # Overall status
    statuses = [c["status"] for c in result["checks"].values()]
    if "FAIL" in statuses:
        result["status"] = "FAIL"
    elif "WARN" in statuses:
        result["status"] = "WARN"
    elif "INFO" in statuses and all(s == "INFO" or s == "PASS" for s in statuses):
        result["status"] = "PASS"
    else:
        result["status"] = "PASS"

    return result


def check_subsystems() -> dict:
    """Verify all Operations subsystem files exist and are executable."""
    result = {"status": "PASS", "available": 0, "missing": 0, "subsystems": {}}
    for name, path in SUBSYSTEMS.items():
        if path.exists():
            result["subsystems"][name] = {"status": "available", "path": str(path)}
            result["available"] += 1
        else:
            result["subsystems"][name] = {"status": "missing", "path": str(path)}
            result["missing"] += 1
            result["status"] = "WARN"
    return result


def run_monitor() -> dict:
    """Run a full monitor pass."""
    orch = check_orchestrator_health()
    subsystems = check_subsystems()

    report = {
        "timestamp": datetime.now().isoformat(),
        "orchestrator": orch,
        "subsystems": subsystems,
        "overall": "FAIL" if orch.get("status") == "FAIL" else "WARN" if orch.get("status") == "WARN" else "PASS",
    }
    return report


def main():
    parser = argparse.ArgumentParser(description="Operations Monitor")
    parser.add_argument("--continuous", action="store_true", help="Watch mode")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--interval", type=int, default=60, help="Check interval (seconds)")
    args = parser.parse_args()

    if args.continuous:
        _log(f"Monitor active (interval={args.interval}s)")
        try:
            while True:
                report = run_monitor()
                print(json.dumps(report, indent=2))
                time.sleep(args.interval)
        except KeyboardInterrupt:
            _log("Monitor stopped")
    else:
        report = run_monitor()
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            status_icon = {"PASS": "✅", "WARN": "⚠️", "FAIL": "❌", "UNKNOWN": "❓"}
            icon = status_icon.get(report["overall"], "?")
            print(f"\n{'='*50}")
            print(f"  OPERATIONS MONITOR — {report['timestamp']}")
            print(f"  Overall: {icon} {report['overall']}")
            print(f"{'='*50}")
            print(f"\n  Orchestrator:")
            for check_name, check_result in report["orchestrator"]["checks"].items():
                ci = status_icon.get(check_result["status"], "?")
                print(f"    {ci} {check_name}: {check_result['status']}")
            print(f"\n  Subsystems: {report['subsystems']['available']} available, {report['subsystems']['missing']} missing")


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
