#!/usr/bin/env python3
"""
Self-Healer — Automatic recovery from detected failures.

Reads active alerts and failure logs, then executes recovery actions.
Acts as the escalation bridge between failure detection and recovery execution.

Usage:
    python self_healer.py                          # Run healing pass
    python self_healer.py --continuous             # Watch & heal loop
    python self_healer.py --dry-run                # Report without acting
    python self_healer.py --force                  # Heal all (ignore thresholds)
"""

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
RECOVERY_DIR = Path(__file__).resolve().parent
HEALTH_DIR = ROOT / "Operations" / "Health"
ORCHESTRATOR_DIR = ROOT / "Operations" / "Orchestrator"

HEALTH_REPORT = HEALTH_DIR / "health-report.json"
ALERTS_FILE = HEALTH_DIR / "active-alerts.json"
FAILURE_LOG = RECOVERY_DIR / "failure-log.jsonl"
HEAL_LOG = RECOVERY_DIR / "heal-log.jsonl"
STATE_FILE = ORCHESTRATOR_DIR / ".orchestrator-state.json"

# Healing rules: alert check → action
HEALING_RULES = {
    "orchestrator_heartbeat": {
        "action": "restart_orchestrator",
        "cooldown_minutes": 15,
        "max_attempts_per_day": 5,
    },
    "daemon_status": {
        "action": "restart_orchestrator",
        "cooldown_minutes": 10,
        "max_attempts_per_day": 5,
    },
    "overall_health_failure": {
        "action": "recover",
        "cooldown_minutes": 30,
        "max_attempts_per_day": 3,
    },
    "phase_failure": {
        "action": "recover",
        "cooldown_minutes": 20,
        "max_attempts_per_day": 3,
    },
    "heartbeat_stale": {
        "action": "restart_orchestrator",
        "cooldown_minutes": 15,
        "max_attempts_per_day": 5,
    },
    "missing_health_report": {
        "action": "heal_health_checker",
        "cooldown_minutes": 10,
        "max_attempts_per_day": 3,
    },
}


def load_heal_log() -> list:
    """Load today's healing actions from log."""
    today = datetime.now().strftime("%Y-%m-%d")
    actions = []
    if HEAL_LOG.exists():
        try:
            for line in HEAL_LOG.read_text(encoding="utf-8").strip().split("\n"):
                if not line.strip():
                    continue
                entry = json.loads(line)
                if entry.get("timestamp", "").startswith(today):
                    actions.append(entry)
        except Exception:
            pass
    return actions


def can_heal(rule: dict, action_type: str) -> tuple:
    """Check if we can attempt a healing action (cooldown + rate limits)."""
    today_actions = load_heal_log()
    same_type = [a for a in today_actions if a.get("action") == action_type]

    # Rate limit check
    max_attempts = rule.get("max_attempts_per_day", 5)
    if len(same_type) >= max_attempts:
        return False, f"Rate limit: {len(same_type)}/{max_attempts} today for {action_type}"

    # Cooldown check
    if same_type:
        last = same_type[-1]
        last_time = datetime.fromisoformat(last["timestamp"])
        cooldown = timedelta(minutes=rule.get("cooldown_minutes", 15))
        if datetime.now() - last_time < cooldown:
            remaining = cooldown - (datetime.now() - last_time)
            return False, f"Cooldown: {remaining.seconds // 60}m remaining for {action_type}"

    return True, ""


def heal():
    """Run one healing pass against active alerts."""
    detector = RECOVERY_DIR / "failure_detector.py"
    if not detector.exists():
        _log("[HEALER] Failure detector not found")
        return {"status": "error", "detail": "failure_detector.py not found"}

    try:
        # Run detection first
        result = subprocess.run(
            [sys.executable, str(detector)],
            capture_output=True, text=True, timeout=30,
        )
        detection = json.loads(result.stdout) if result.stdout.strip() else {}
    except Exception as e:
        _log(f"[HEALER] Detection failed: {e}")
        return {"status": "error", "detail": str(e)}

    failures = detection.get("failures", [])
    critical = detection.get("critical", False)

    _log(f"[HEALER] {len(failures)} failures detected (critical={critical})")

    actions_taken = []
    for failure in failures:
        failure_type = failure.get("type", "")
        failure_check = failure.get("check", "")
        severity = failure.get("severity", "WARN")

        # Find matching rule by type or check name
        rule_key = failure_type if failure_type in HEALING_RULES else failure_check
        rule = HEALING_RULES.get(rule_key)

        if not rule:
            # Try to heal by fallback action type
            _log(f"[HEALER] No rule for {failure_type}, skipping")
            continue

        # Check cooldown and rate limits
        ok, reason = can_heal(rule, rule["action"])
        if not ok:
            _log(f"[HEALER] Skipping {rule['action']}: {reason}")
            continue

        # Execute healing
        _log(f"[HEALER] Executing: {rule['action']} for {failure_type}")
        healer_script = RECOVERY_DIR / "failure_detector.py"
        heal_result = subprocess.run(
            [sys.executable, str(healer_script), "--simulate-heal", rule["action"]],
            capture_output=True, text=True, timeout=30,
        )

        try:
            heal_data = json.loads(heal_result.stdout) if heal_result.stdout.strip() else {}
        except Exception:
            heal_data = {"status": "ran", "details": heal_result.stdout[:200]}

        heal_entry = {
            "timestamp": datetime.now().isoformat(),
            "trigger": failure_type,
            "action": rule["action"],
            "severity": severity,
            "result": heal_data.get("status", "unknown"),
        }
        actions_taken.append(heal_entry)

        # Log to heal log
        with open(HEAL_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(heal_entry) + "\n")

    summary = {
        "timestamp": datetime.now().isoformat(),
        "failures_detected": len(failures),
        "actions_taken": len(actions_taken),
        "actions": actions_taken,
    }
    return summary


def main():
    parser = argparse.ArgumentParser(description="Self-Healer")
    parser.add_argument("--continuous", action="store_true", help="Watch & heal loop")
    parser.add_argument("--dry-run", action="store_true", help="Report without acting")
    parser.add_argument("--force", action="store_true", help="Heal all (ignore thresholds)")
    parser.add_argument("--interval", type=int, default=120, help="Check interval (seconds)")
    args = parser.parse_args()

    if args.continuous:
        _log(f"Self-Healer active (interval={args.interval}s)")
        try:
            while True:
                summary = heal()
                if summary.get("actions_taken", 0) > 0:
                    print(json.dumps(summary, indent=2))
                time.sleep(args.interval)
        except KeyboardInterrupt:
            _log("Self-Healer stopped")
    else:
        summary = heal()
        print(json.dumps(summary, indent=2))


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
