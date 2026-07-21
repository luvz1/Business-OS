#!/usr/bin/env python3
"""
Publishing Orchestrator — 4 daily cycles for staggered content publishing.

Spreads 35-38 daily assets across 4 cycles:
  Cycle 1 (12:00): TikTok + Pinterest     — visual, midday engagement
  Cycle 2 (15:00): Instagram Stories + Reddit  — afternoon scroll
  Cycle 3 (18:00): Bluesky + Quora        — evening discussion
  Cycle 4 (21:00): Medium                 — long-form evening reading

Tracks completed cycles per day to prevent re-publishing on restart.

Usage:
    python Businesses/Digital-Products-Business/Scripts/posting/publishing_orchestrator.py --cycle 1
    python Businesses/Digital-Products-Business/Scripts/posting/publishing_orchestrator.py --cycle 2 --day 10
    python Businesses/Digital-Products-Business/Scripts/posting/publishing_orchestrator.py --status
    python Businesses/Digital-Products-Business/Scripts/posting/publishing_orchestrator.py --setup-tasks
"""

import json
import os
import sys
import argparse
import subprocess
from datetime import datetime, timezone
from pathlib import Path

try:
    from dotenv import load_dotenv
    _dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(_dpb_env, override=True)
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
POSTER = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting" / "daily_poster.py"
CYCLE_LOG = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "posting-logs" / "cycles.jsonl"

CYCLES = {
    1: {"name": "Midday Visuals", "platforms": ["tiktok", "pinterest"], "time": "12:00"},
    2: {"name": "Afternoon Engagement", "platforms": ["story", "reddit"], "time": "15:00"},
    3: {"name": "Evening Discussion", "platforms": ["bluesky", "quora"], "time": "18:00"},
    4: {"name": "Night Long-Form", "platforms": ["reddit"], "time": "21:00"},
    # reddit appears in cycle 2 and 4 to get 2 posts per cycle
}


def log_cycle(day: int, cycle: int, status: str, detail: str = ""):
    """Record cycle execution in the cycle log."""
    CYCLE_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "day": day,
        "cycle": cycle,
        "status": status,
        "detail": detail,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    with open(CYCLE_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def is_cycle_completed(day: int, cycle: int) -> bool:
    """Check if a cycle has already been completed for a given day."""
    if not CYCLE_LOG.exists():
        return False
    for line in CYCLE_LOG.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            if entry.get("day") == day and entry.get("cycle") == cycle:
                if entry.get("status") == "completed":
                    return True
        except json.JSONDecodeError:
            continue
    return False


def get_completed_cycles(day: int) -> list[int]:
    """Get list of completed cycle numbers for a given day."""
    completed = []
    if not CYCLE_LOG.exists():
        return completed
    for line in CYCLE_LOG.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            if entry.get("day") == day and entry.get("status") == "completed":
                completed.append(entry.get("cycle"))
        except json.JSONDecodeError:
            continue
    return sorted(set(completed))


def run_cycle(cycle: int, day: int | None = None, dry_run: bool = False) -> bool:
    """Execute a publishing cycle by calling daily_poster.py for each platform."""
    if cycle not in CYCLES:
        print(f"  [X] Unknown cycle: {cycle}. Valid: {list(CYCLES.keys())}")
        return False

    today = datetime.now().strftime("%Y-%m-%d")
    day_num = day if day else 0  # daily_poster resolves latest if --day omitted

    cycle_info = CYCLES[cycle]

    # Check if already completed
    if is_cycle_completed(day_num or 0, cycle):
        print(f"  [SKIP] Cycle {cycle} ({cycle_info['name']}) already completed for day {day_num}")
        return True

    print(f"\n{'='*60}")
    print(f"  CYCLE {cycle}: {cycle_info['name']} ({cycle_info['time']})")
    print(f"  Platforms: {', '.join(cycle_info['platforms'])}")
    print(f"  Day: {day_num or 'latest'} | Date: {today}")
    print(f"{'='*60}")

    all_ok = True
    for platform in cycle_info["platforms"]:
        cmd = [sys.executable, str(POSTER)]
        if day is not None:
            cmd.extend(["--day", str(day)])
        cmd.extend(["--platform", platform])
        if dry_run:
            cmd.append("--dry-run")

        print(f"\n  >> Platform: {platform}")
        print(f"  >> Command: {' '.join(str(c) for c in cmd)}")
        print()

        result = subprocess.run(cmd)
        if result.returncode != 0:
            all_ok = False
            print(f"  [FAIL] Platform {platform} returned exit code {result.returncode}")

    if not dry_run:
        status = "completed" if all_ok else "partial"
        log_cycle(day_num or 0, cycle, status, f"all_ok={all_ok}")
        print(f"\n  >> Cycle {cycle} {status}")
    else:
        print(f"\n  >> [DRY-RUN] Cycle {cycle} would run")
        print(f"  >> Run without --dry-run to execute")

    return all_ok


def show_status():
    """Show publishing cycle status."""
    print(f"\n{'='*60}")
    print(f"  PUBLISHING ORCHESTRATOR STATUS")
    print(f"{'='*60}\n")

    today = datetime.now().strftime("%Y-%m-%d")

    # Scan queue for latest day
    day_dirs = sorted(
        [d for d in (ROOT / "Businesses" / "Digital-Products-Business" / "Queue").glob("DAY-???" + "*") if d.is_dir() and d.name.startswith("DAY-") and len(d.name.split("-")) >= 2 and d.name.split("-")[1].isdigit() and 0 < int(d.name.split("-")[1]) < 1000],
        key=lambda d: d.name.split("-", 2)[-1] or d.name,
        reverse=True,
    )
    if day_dirs:
        latest = day_dirs[0]
        try:
            day_num = int(latest.name.split("-")[1])
        except (IndexError, ValueError):
            day_num = 0

        print(f"  Queue: {latest.name}")
        print(f"  Date:  {today}")
        print()

        completed = get_completed_cycles(day_num)

        print(f"  Cycles for Day {day_num}:")
        for c in sorted(CYCLES.keys()):
            info = CYCLES[c]
            done = c in completed
            icon = "✅" if done else "⬜"
            print(f"    {icon} Cycle {c}: {info['name']} ({info['time']})")
            if done:
                print(f"       Platforms: {', '.join(info['platforms'])} ✅")
            else:
                print(f"       Platforms: {', '.join(info['platforms'])}")

        print(f"\n  Progress: {len(completed)}/4 cycles")
        print(f"  All complete: {'✅ YES' if len(completed) >= 4 else '⬜ Not yet'}")
    else:
        print("  No queue days found.")

    # Check cycle log entries
    if CYCLE_LOG.exists():
        lines = [l for l in CYCLE_LOG.read_text(encoding="utf-8").strip().split("\n") if l]
        print(f"\n  Cycle log: {len(lines)} total entries")
    print()


def setup_scheduled_tasks():
    """Register 4 Windows Task Scheduler entries for publishing cycles."""
    script_path = Path(sys.executable).parent / "python.exe"
    orchestrator = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting" / "publishing_orchestrator.py"

    schedule = {
        1: {"time": "12:00", "name": "Business-OS-Publish-Cycle-1"},
        2: {"time": "15:00", "name": "Business-OS-Publish-Cycle-2"},
        3: {"time": "18:00", "name": "Business-OS-Publish-Cycle-3"},
        4: {"time": "21:00", "name": "Business-OS-Publish-Cycle-4"},
    }

    print(f"\n{'='*60}")
    print(f"  SETTING UP PUBLISHING SCHEDULED TASKS")
    print(f"{'='*60}\n")

    for cycle, info in schedule.items():
        cmd = f'"{script_path}" "{orchestrator}" --cycle {cycle}'
        task_name = info["name"]
        task_time = info["time"]
        task_path = "\\Business-OS\\"

        print(f"  Setting up: {task_name}")
        print(f"    Time: {task_time}")
        print(f"    Cmd:  {cmd}")
        print()

        # Create scheduled task
        ps_cmd = (
            f'$action = New-ScheduledTaskAction -Execute "{script_path}" '
            f'-Argument \'"{orchestrator}" --cycle {cycle}\' ; '
            f'$trigger = New-ScheduledTaskTrigger -Daily -At "{task_time}" ; '
            f'$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries '
            f'-StartWhenAvailable ; '
            f'Register-ScheduledTask -TaskName "{task_name}" -TaskPath "{task_path}" '
            f'-Action $action -Trigger $trigger -Settings $settings -Force'
        )

        try:
            import subprocess as sp
            result = sp.run(["powershell", "-NoProfile", "-Command", ps_cmd], capture_output=True, text=True, timeout=15)
            if result.returncode == 0:
                print(f"    ✅ Registered successfully")
            else:
                print(f"    ⚠️  Register result: {result.stderr[:200]}")
        except Exception as e:
            print(f"    ❌ Error: {e}")

        print()

    print(f"  Done. 4 publishing cycles scheduled.\n")


def main():
    parser = argparse.ArgumentParser(description="Publishing Orchestrator — 4 daily cycles")
    parser.add_argument("--cycle", type=int, choices=[1, 2, 3, 4], help="Cycle number to execute")
    parser.add_argument("--day", type=int, default=None, help="Specific day number")
    parser.add_argument("--dry-run", action="store_true", help="Preview without posting")
    parser.add_argument("--status", action="store_true", help="Show cycle status")
    parser.add_argument("--setup-tasks", action="store_true", help="Register Windows scheduled tasks")
    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.setup_tasks:
        setup_scheduled_tasks()
        return

    if args.cycle:
        run_cycle(args.cycle, day=args.day, dry_run=args.dry_run)
        return

    # Default: show status
    show_status()


if __name__ == "__main__":
    main()
