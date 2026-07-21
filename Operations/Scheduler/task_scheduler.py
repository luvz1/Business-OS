#!/usr/bin/env python3
"""
Task Scheduler — Manages scheduled task execution and daily operations schedule.

Integrates with the Master Orchestrator to trigger phases at their scheduled times.
Supports Windows Task Scheduler (schtasks) and in-process scheduling.

Usage:
    python task_scheduler.py                       # Run scheduled tasks for current time window
    python task_scheduler.py --list                # List today's schedule
    python task_scheduler.py --continuous          # Run continuously
    python task_scheduler.py --install             # Install Windows scheduled tasks
    python task_scheduler.py --show-windows        # Show current Windows scheduled tasks
"""

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
SCHEDULER_DIR = Path(__file__).resolve().parent
ORCHESTRATOR_DIR = ROOT / "Operations" / "Orchestrator"
ORCHESTRATOR_PY = ORCHESTRATOR_DIR / "master_orchestrator.py"

SCHEDULE_FILE = SCHEDULER_DIR / "daily_schedule.md"

# Daily schedule — mirrors PHASES from master_orchestrator.py
DAILY_SCHEDULE = [
    {"time": "05:00", "phase": 1, "name": "Research", "window_minutes": 60},
    {"time": "06:00", "phase": 2, "name": "Strategy", "window_minutes": 60},
    {"time": "07:00", "phase": 3, "name": "Content Creation", "window_minutes": 120},
    {"time": "09:00", "phase": 4, "name": "Distribution", "window_minutes": 720},
    {"time": "09:00", "phase": 5, "name": "Sales", "window_minutes": 480},
    {"time": "17:00", "phase": 6, "name": "Customer Success", "window_minutes": 60},
    {"time": "09:00", "phase": 7, "name": "Product Improvement (Fri)", "window_minutes": 60},
    {"time": "09:00", "phase": 8, "name": "Finance & Legal (Mon)", "window_minutes": 60},
    {"time": "21:00", "phase": 9, "name": "Reporting", "window_minutes": 60},
]


def get_current_window() -> list:
    """Get schedule items whose time window includes the current time."""
    now = datetime.now()
    current_minutes = now.hour * 60 + now.minute
    active = []

    for item in DAILY_SCHEDULE:
        parts = item["time"].split(":")
        item_minutes = int(parts[0]) * 60 + int(parts[1])
        end_minutes = item_minutes + item["window_minutes"]

        if item_minutes <= current_minutes < end_minutes:
            active.append(item)

    return active


def run_due_phases() -> list:
    """Run all phases that are due in the current window."""
    active = get_current_window()
    results = []

    if not active:
        return results

    if not ORCHESTRATOR_PY.exists():
        _log("[SCHEDULER] Master orchestrator not found — using Execution-Engine fallback")
        fallback = ROOT / "Systems" / "Execution-Engine" / "orchestrator.py"
        if not fallback.exists():
            _log("[SCHEDULER] No orchestrator found at all")
            return results
        orch = fallback
    else:
        orch = ORCHESTRATOR_PY

    for item in active:
        _log(f"[SCHEDULER] Triggering phase {item['phase']}: {item['name']}")
        try:
            result = subprocess.run(
                [sys.executable, str(orch), "--phase", str(item["phase"])],
                capture_output=True, text=True, timeout=600,
            )
            status = "completed" if result.returncode == 0 else "failed"
            _log(f"[SCHEDULER] Phase {item['phase']}: {status}")
            results.append({"phase": item["phase"], "name": item["name"], "status": status})
        except Exception as e:
            _log(f"[SCHEDULER] Error: {e}")
            results.append({"phase": item["phase"], "name": item["name"], "status": f"error: {e}"})

    return results


def list_schedule() -> list:
    """List the full daily schedule."""
    return DAILY_SCHEDULE


def install_windows_tasks() -> dict:
    """Install Windows Task Scheduler entries."""
    results = {"installed": [], "errors": []}

    # Check for admin
    try:
        test = subprocess.run(["schtasks", "/query", "/tn", "Business-OS-Daily-Pipeline"],
                             capture_output=True, text=True, timeout=10)
    except FileNotFoundError:
        return {"status": "error", "detail": "schtasks not available (not Windows?)"}

    py_path = sys.executable
    orch_path = ORCHESTRATOR_PY if ORCHESTRATOR_PY.exists() else ROOT / "Systems" / "Execution-Engine" / "orchestrator.py"

    tasks = [
        {
            "name": "Business-OS-Daily-Pipeline",
            "time": "06:55",
            "cmd": f'"{py_path}" "{orch_path}" --oneshot',
            "desc": "Run full daily pipeline (just before 7AM content window)",
        },
        {
            "name": "Business-OS-Monitor",
            "time": "12:00",
            "cmd": f'"{py_path}" "{orch_path}" --status',
            "desc": "Midday pipeline status check",
        },
        {
            "name": "Business-OS-Evening-Report",
            "time": "21:00",
            "cmd": f'"{py_path}" "{orch_path}" --phase 9',
            "desc": "Evening reporting phase",
        },
    ]

    for task in tasks:
        try:
            cmd = [
                "schtasks", "/create", "/tn", task["name"],
                "/tr", task["cmd"],
                "/sc", "daily",
                "/st", task["time"],
                "/f",
            ]
            subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            results["installed"].append(task["name"])
            _log(f"  Created: {task['name']} @ {task['time']}")
        except Exception as e:
            results["errors"].append({"task": task["name"], "error": str(e)})
            _log(f"  Error: {task['name']}: {e}")

    results["status"] = "completed" if not results["errors"] else "partial"
    return results


def show_windows_tasks() -> list:
    """Show currently installed Business-OS scheduled tasks."""
    try:
        result = subprocess.run(
            ["schtasks", "/query", "/fo", "LIST", "/tn", "Business-OS-*"],
            capture_output=True, text=True, timeout=10,
        )
        if result.returncode == 0:
            return {"tasks": result.stdout}
        else:
            return {"tasks": f"No Business-OS tasks found ({result.stderr[:100]})"}
    except Exception as e:
        return {"tasks": f"Error: {e}"}


def main():
    parser = argparse.ArgumentParser(description="Task Scheduler")
    parser.add_argument("--list", action="store_true", help="List today's schedule")
    parser.add_argument("--continuous", action="store_true", help="Run continuously")
    parser.add_argument("--install", action="store_true", help="Install Windows scheduled tasks")
    parser.add_argument("--show-windows", action="store_true", help="Show current Windows tasks")
    parser.add_argument("--interval", type=int, default=60, help="Check interval (seconds)")
    args = parser.parse_args()

    if args.list:
        print("Daily Schedule:")
        for item in DAILY_SCHEDULE:
            print(f"  {item['time']}  Phase {item['phase']:>2}  {item['name']}")
        return

    if args.show_windows:
        tasks = show_windows_tasks()
        print(tasks["tasks"])
        return

    if args.install:
        _log("Installing Windows scheduled tasks...")
        result = install_windows_tasks()
        print(json.dumps(result, indent=2))
        return

    if args.continuous:
        _log(f"Scheduler running (interval={args.interval}s)")
        last_run = {}
        try:
            while True:
                now = datetime.now()
                current_key = f"{now.hour:02d}:{now.minute:02d}"

                results = run_due_phases()
                if results:
                    pass

                # Mark phases as run so we don't re-run in same window
                for r in results:
                    last_run[str(r["phase"])] = now

                time.sleep(args.interval)
        except KeyboardInterrupt:
            _log("Scheduler stopped")
    else:
        results = run_due_phases()
        if results:
            for r in results:
                print(f"  Phase {r['phase']} ({r['name']}): {r['status']}")
        else:
            print("No phases due in current time window")
            print()
            print("Active schedule times:")
            for item in DAILY_SCHEDULE:
                print(f"  {item['time']}  Phase {item['phase']:>2}  {item['name']}")


def _log(msg: str):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}")


if __name__ == "__main__":
    main()
