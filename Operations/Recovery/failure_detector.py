#!/usr/bin/env python3
"""
Failure Detector — Event-driven failure detection & alerting.

Monitors health reports, orchestrator state, and system signals
to detect failures and trigger self-healing.

Usage:
    python failure_detector.py                     # Single detection pass
    python failure_detector.py --continuous        # Watch mode
    python failure_detector.py --check-alerts      # Check and report
    python failure_detector.py --simulate-heal     # Test healing action
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent
RECOVERY_DIR = Path(__file__).resolve().parent
HEALTH_DIR = ROOT / "Operations" / "Health"
ORCHESTRATOR_DIR = ROOT / "Operations" / "Orchestrator"

HEALTH_REPORT = HEALTH_DIR / "health-report.json"
ALERTS_FILE = HEALTH_DIR / "active-alerts.json"
HEARTBEAT_FILE = ORCHESTRATOR_DIR / ".orchestrator-heartbeat.json"
STATE_FILE = ORCHESTRATOR_DIR / ".orchestrator-state.json"

FAILURE_LOG = RECOVERY_DIR / "failure-log.jsonl"

# ── Failure Scanners ──────────────────────────────────────────────────

def scan_health_report() -> list:
    """Scan the latest health report for failures."""
    failures = []
    if not HEALTH_REPORT.exists():
        failures.append({
            "type": "missing_health_report",
            "severity": "WARN",
            "detail": "No health report exists",
            "timestamp": datetime.now().isoformat(),
        })
        return failures

    try:
        report = json.loads(HEALTH_REPORT.read_text(encoding="utf-8"))
        checks = report.get("checks", {})

        # Check each failing/warning check
        for check_name, check_result in checks.items():
            status = check_result.get("status", "FAIL")
            if status in ("FAIL", "WARN"):
                failures.append({
                    "type": f"health_check_{status.lower()}",
                    "severity": status,
                    "check": check_name,
                    "detail": check_result.get("detail", ""),
                    "timestamp": datetime.now().isoformat(),
                })

        # Overall failure
        if report.get("overall_status") == "FAIL":
            failures.append({
                "type": "overall_health_failure",
                "severity": "FAIL",
                "detail": "Overall health status is FAIL",
                "timestamp": datetime.now().isoformat(),
            })

    except Exception as e:
        failures.append({
            "type": "health_report_parse_error",
            "severity": "WARN",
            "detail": f"Cannot parse health report: {e}",
            "timestamp": datetime.now().isoformat(),
        })

    return failures


def scan_orchestrator_state() -> list:
    """Scan orchestrator state for execution failures."""
    failures = []
    if not STATE_FILE.exists():
        return failures

    try:
        state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
        today = state.get("today", {})
        today_completed = today.get("all_completed", False)

        # Check for today's phase failures
        for key, val in today.items():
            if isinstance(val, dict) and val.get("status") == "failed":
                failures.append({
                    "type": "phase_failure",
                    "severity": "FAIL",
                    "phase": key,
                    "detail": f"Phase {key} failed today",
                    "timestamp": datetime.now().isoformat(),
                })

        # Check total failure count
        total_fail = state.get("total_failures", 0)
        if total_fail > 0:
            failures.append({
                "type": "cumulative_failures",
                "severity": "WARN" if total_fail < 5 else "FAIL",
                "detail": f"{total_fail} total failures recorded",
                "count": total_fail,
                "timestamp": datetime.now().isoformat(),
            })

    except Exception as e:
        failures.append({
            "type": "state_parse_error",
            "severity": "WARN",
            "detail": f"Cannot parse state: {e}",
            "timestamp": datetime.now().isoformat(),
        })

    return failures


def scan_heartbeat_staleness() -> list:
    """Check if heartbeat is too old."""
    failures = []
    if not HEARTBEAT_FILE.exists():
        return failures

    try:
        hb = json.loads(HEARTBEAT_FILE.read_text(encoding="utf-8"))
        hb_time = datetime.fromisoformat(hb.get("timestamp", "2000-01-01"))
        age = (datetime.now() - hb_time).total_seconds()
        if age > 1800:  # 30 min
            failures.append({
                "type": "heartbeat_stale",
                "severity": "FAIL",
                "detail": f"Heartbeat {age:.0f}s old (>30 min threshold)",
                "timestamp": datetime.now().isoformat(),
            })
    except Exception:
        pass

    return failures


# ── Healing Actions ───────────────────────────────────────────────────

def heal_action(action: str, target: str = "") -> dict:
    """Execute a healing action."""
    _log(f"[HEAL] Action: {action} | Target: {target}")
    result = {"action": action, "target": target, "status": "unknown", "timestamp": datetime.now().isoformat()}

    if action == "restart_orchestrator":
        orch_script = ORCHESTRATOR_DIR / "master_orchestrator.py"
        if orch_script.exists():
            try:
                # Kill existing first
                pid_file = ORCHESTRATOR_DIR / ".orchestrator.pid"
                if pid_file.exists():
                    pid = int(pid_file.read_text().strip())
                    try:
                        os.kill(pid, 9)  # SIGTERM on Windows
                        _log(f"[HEAL] Killed old orchestrator PID {pid}")
                    except (ProcessLookupError, OSError):
                        pass
                    pid_file.unlink(missing_ok=True)
                subprocess.Popen(
                    [sys.executable, str(orch_script), "--daemon"],
                    creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
                )
                result["status"] = "restarted"
            except Exception as e:
                result["status"] = "failed"
                result["error"] = str(e)
        else:
            result["status"] = "not_found"

    elif action == "clear_state":
        try:
            state = {
                "last_full_run": None,
                "today": {},
                "phase_history": [],
                "total_days_run": 0,
                "total_failures": 0,
            }
            STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
            HEARTBEAT_FILE.write_text(json.dumps({
                "timestamp": datetime.now().isoformat(),
                "action": "recovery_clear",
                "status": "reset"
            }), encoding="utf-8")
            result["status"] = "cleared"
        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)

    elif action == "heal_health_checker":
        try:
            health_py = HEALTH_DIR / "health_checker.py"
            subprocess.Popen(
                [sys.executable, str(health_py), "--continuous"],
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            result["status"] = "started"
        except Exception as e:
            result["status"] = "failed"
            result["error"] = str(e)

    elif action == "recover":
        orch_script = ORCHESTRATOR_DIR / "master_orchestrator.py"
        if orch_script.exists():
            try:
                subprocess.run([sys.executable, str(orch_script), "--recover"], timeout=30)
                result["status"] = "recovered"
            except Exception as e:
                result["status"] = "failed"
                result["error"] = str(e)
        else:
            result["status"] = "not_found"

    else:
        result["status"] = "unknown_action"

    _log(f"[HEAL] Result: {result['status']}")
    return result


# ── Logging ───────────────────────────────────────────────────────────

def log_failure(failures: list):
    """Append failures to the failure log."""
    RECOVERY_DIR.mkdir(parents=True, exist_ok=True)
    for f in failures:
        line = json.dumps(f)
        with open(FAILURE_LOG, "a", encoding="utf-8") as fh:
            fh.write(line + "\n")


# ── Main ──────────────────────────────────────────────────────────────

def run_detection() -> dict:
    """Run all detection scanners and return results."""
    all_failures = []
    all_failures.extend(scan_health_report())
    all_failures.extend(scan_orchestrator_state())
    all_failures.extend(scan_heartbeat_staleness())

    log_failure(all_failures)

    # Determine if healing is needed
    has_fail = any(f.get("severity") == "FAIL" for f in all_failures)
    has_warn = any(f.get("severity") == "WARN" for f in all_failures)

    return {
        "timestamp": datetime.now().isoformat(),
        "failures_found": len(all_failures),
        "critical": has_fail,
        "warnings": has_warn,
        "failures": all_failures,
    }


def main():
    parser = argparse.ArgumentParser(description="Failure Detector & Self-Healer")
    parser.add_argument("--continuous", action="store_true", help="Watch mode")
    parser.add_argument("--check-alerts", action="store_true", help="Check and report")
    parser.add_argument("--simulate-heal", type=str, help="Test a healing action")
    parser.add_argument("--interval", type=int, default=60, help="Check interval (seconds)")
    args = parser.parse_args()

    if args.simulate_heal:
        result = heal_action(args.simulate_heal)
        print(json.dumps(result, indent=2))
        return

    if args.continuous:
        _log(f"Failure Detector watching (interval={args.interval}s)")
        try:
            while True:
                result = run_detection()
                if result["failures_found"] > 0:
                    print(json.dumps(result, indent=2))
                time.sleep(args.interval)
        except KeyboardInterrupt:
            _log("Failure Detector stopped")
    else:
        result = run_detection()
        print(json.dumps(result, indent=2))


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
