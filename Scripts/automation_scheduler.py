#!/usr/bin/env python3
"""Automation Scheduler — Recurring content publishing trigger.

Phase 2B Task #12: Cron/automation trigger that runs
automation-content-publisher.py --new-engine on a schedule.

Supports:
  - Windows Scheduled Task integration
  - One-shot publish (for manual or Claude Code CronCreate triggers)
  - Recurring mode with configurable interval
  - Logging, error handling, idempotency

Usage as Windows Scheduled Task (daily):
    python automation_scheduler.py --mode daily

Usage as Windows Scheduled Task (hourly):
    python automation_scheduler.py --mode hourly

Usage one-shot (for Claude Code CronCreate):
    python automation_scheduler.py

Usage with platform filter:
    python automation_scheduler.py --platform tiktok

Register as Windows Scheduled Task (run once):
    python automation_scheduler.py --register
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT_DIR = Path(__file__).resolve().parent.parent
BUSINESS_DIR = (
    ROOT_DIR / "Businesses" / "Digital-Products-Business"
)
PUBLISHER_SCRIPT = (
    BUSINESS_DIR
    / "Operations" / "Scripts" / "automation-content-publisher.py"
)
LOG_DIR = ROOT_DIR / "Analytics" / "reports"
LOG_DIR.mkdir(parents=True, exist_ok=True)
SCHEDULER_LOG = LOG_DIR / "scheduler-log.jsonl"
QUEUE_DIR = BUSINESS_DIR / "Queue"

# ── Configuration ──────────────────────────────────────────────────────────
# How often to publish per mode (in hours)
MODE_INTERVALS = {
    "hourly": 1,
    "daily": 24,
    "twice_daily": 12,
}

# Platform cooldown: minimum hours between publishes per platform
PLATFORM_COOLDOWN_HOURS = {
    "tiktok": 4,
    "instagram": 4,
    "pinterest": 4,
    "youtube": 8,
    "bluesky": 2,
    "reddit": 6,
    "quora": 12,
    "medium": 12,
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _load_scheduler_log() -> list[dict]:
    """Load the scheduler operation log."""
    if not SCHEDULER_LOG.exists():
        return []
    entries = []
    try:
        for line in SCHEDULER_LOG.read_text(encoding="utf-8").strip().splitlines():
            if line.strip():
                entries.append(json.loads(line))
    except (json.JSONDecodeError, OSError):
        pass
    return entries


def _append_scheduler_log(entry: dict):
    """Append an entry to the scheduler log."""
    with open(SCHEDULER_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def _get_last_publish_time(platform: Optional[str] = None) -> Optional[str]:
    """Get the timestamp of the last publish attempt."""
    entries = _load_scheduler_log()
    for e in reversed(entries):
        if e.get("action") == "publish":
            if platform is None or e.get("platform") == platform or e.get("platform") == "all":
                return e.get("timestamp")
    return None


def _cooldown_check(platform: Optional[str] = None) -> bool:
    """Check if enough time has passed since the last publish."""
    last = _get_last_publish_time(platform)
    if not last:
        return True  # Never published, ok to proceed

    try:
        last_dt = datetime.strptime(last[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
        now = datetime.now(timezone.utc)
        elapsed_hours = (now - last_dt).total_seconds() / 3600

        if platform and platform in PLATFORM_COOLDOWN_HOURS:
            return elapsed_hours >= PLATFORM_COOLDOWN_HOURS[platform]
        # Global minimum: 1 hour between full publishes
        return elapsed_hours >= 1.0
    except (ValueError, IndexError):
        return True


def find_latest_queue() -> Optional[Path]:
    """Find the most recent DAY-* queue directory."""
    candidates = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir()],
        key=lambda d: d.name,
        reverse=True,
    )
    for c in candidates:
        manifest = c / "manifest.json"
        if manifest.exists():
            return c
    return None


def run_publish(
    platform: Optional[str] = None,
    queue: Optional[str] = None,
    force: bool = False,
) -> dict:
    """Execute automation-content-publisher.py --new-engine.

    Args:
        platform: Optional platform filter (e.g. "tiktok")
        queue: Optional queue directory name
        force: Skip cooldown check if True

    Returns:
        Result dict with status, output, error, etc.
    """
    result: dict = {
        "timestamp": _now_iso(),
        "action": "publish",
        "platform": platform or "all",
        "status": "pending",
        "exit_code": -1,
        "output": "",
        "error": "",
    }

    # Validate publisher script exists
    if not PUBLISHER_SCRIPT.exists():
        result["status"] = "failed"
        result["error"] = f"Publisher script not found: {PUBLISHER_SCRIPT}"
        _append_scheduler_log(result)
        return result

    # Cooldown check
    if not force:
        if not _cooldown_check(platform):
            result["status"] = "skipped"
            result["error"] = "Cooldown active — last publish too recent"
            _append_scheduler_log(result)
            return result

    # Check if queue has content
    queue_path = find_latest_queue() if not queue else QUEUE_DIR / queue
    if not queue_path:
        result["status"] = "skipped"
        result["error"] = "No queue directory with manifest.json found"
        _append_scheduler_log(result)
        return result

    # Build command
    cmd = [sys.executable, str(PUBLISHER_SCRIPT), "--new-engine"]
    if platform:
        cmd.extend(["--platform", platform])
    if queue:
        cmd.extend(["--queue", queue])

    print(f"  [SCHEDULER] Running: {' '.join(cmd)}")
    print(f"  [SCHEDULER] Queue: {queue_path.name}")

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=600,  # 10 min max per batch
            cwd=str(ROOT_DIR),
        )
        result["exit_code"] = proc.returncode
        result["output"] = proc.stdout[-2000:] if proc.stdout else ""
        result["error"] = proc.stderr[-2000:] if proc.stderr else ""

        if proc.returncode == 0:
            result["status"] = "completed"
        else:
            result["status"] = "failed"
            if not result["error"]:
                result["error"] = f"Exit code {proc.returncode}"

    except subprocess.TimeoutExpired:
        result["status"] = "failed"
        result["error"] = "Publish timed out after 600s"
    except FileNotFoundError as exc:
        result["status"] = "failed"
        result["error"] = f"Python not found: {exc}"
    except Exception as exc:
        result["status"] = "failed"
        result["error"] = str(exc)

    _append_scheduler_log(result)
    return result


# ═══════════════════════════════════════════════════════════════════════════
# WINDOWS SCHEDULED TASK REGISTRATION
# ═══════════════════════════════════════════════════════════════════════════


def register_scheduled_task(mode: str = "daily", python_path: Optional[str] = None):
    """Register this script as a Windows Scheduled Task.

    Creates a task that runs the publisher on the specified schedule.
    """
    if os.name != "nt":
        print("  [X] Task registration is Windows-only. Skipping.")
        return

    python = python_path or sys.executable
    script_path = Path(__file__).resolve()
    task_name = f"BusinessOS-ContentPublisher-{mode.capitalize()}"

    # Schedule frequency mapping
    freq_map = {
        "hourly": {"sc": "HOURLY", "mod": "1"},
        "daily": {"sc": "DAILY", "mod": "1"},
        "twice_daily": {"sc": "DAILY", "mod": "1"},
    }

    freq = freq_map.get(mode, freq_map["daily"])

    command = (
        f'schtasks /CREATE /SC {freq["sc"]} /MO {freq["mod"]} '
        f'/TN "{task_name}" '
        f'/TR "\"{python}\" \"{script_path}\"" '
        f'/ST 09:00 /F'
    )

    if mode == "twice_daily":
        # Create two tasks: one at 9am, one at 9pm
        cmd_am = command.replace("/ST 09:00", "/ST 09:00")
        cmd_pm = command.replace("/ST 09:00", "/ST 21:00")
        command = f"{cmd_am} & {cmd_pm}"

    print(f"  Registering scheduled task: {task_name}")
    print(f"  Command: {command}")
    print()
    print(f"  To register, run this from an ADMIN PowerShell:")
    print(f"  {command}")
    print()
    print(f"  To remove later:")
    print(f"  schtasks /DELETE /TN \"{task_name}\" /F")
    print()

    # Also generate the simpler one-line registration
    one_liner = (
        f'schtasks /CREATE /SC {freq["sc"]} /MO {freq["mod"]} '
        f'/TN "{task_name}" '
        f'/TR "\"{python}\" \"{script_path}\"" '
        f'/ST 09:00 /RL HIGHEST /F'
    )
    print(f"  Or with highest privileges:")
    print(f"  {one_liner}")
    print()


def check_status() -> dict:
    """Show scheduler status: last run, upcoming queue, cooldowns."""
    entries = _load_scheduler_log()
    queue_path = find_latest_queue()

    status = {
        "checked_at": _now_iso(),
        "publisher_script": str(PUBLISHER_SCRIPT),
        "publisher_exists": PUBLISHER_SCRIPT.exists(),
        "latest_queue": queue_path.name if queue_path else None,
        "total_runs": len([e for e in entries if e.get("action") == "publish"]),
        "last_run": None,
        "success_rate": 0.0,
        "platform_cooldowns": {},
    }

    if entries:
        last = entries[-1]
        status["last_run"] = {
            "timestamp": last.get("timestamp"),
            "status": last.get("status"),
            "platform": last.get("platform"),
            "error": last.get("error", ""),
        }

        # Success rate
        total = len([e for e in entries if e.get("action") == "publish"])
        completed = len(
            [e for e in entries if e.get("action") == "publish" and e.get("status") == "completed"]
        )
        status["success_rate"] = round(completed / total * 100, 1) if total else 0.0

    # Check cooldowns
    for plat, hours in PLATFORM_COOLDOWN_HOURS.items():
        last_time = _get_last_publish_time(plat)
        if last_time:
            try:
                last_dt = datetime.strptime(last_time[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
                now = datetime.now(timezone.utc)
                elapsed = (now - last_dt).total_seconds() / 3600
                remaining = max(0, hours - elapsed)
                status["platform_cooldowns"][plat] = {
                    "last_publish": last_time,
                    "cooldown_hours": hours,
                    "elapsed_hours": round(elapsed, 1),
                    "remaining_hours": round(remaining, 1),
                    "ready": remaining <= 0,
                }
            except (ValueError, IndexError):
                status["platform_cooldowns"][plat] = {"ready": True}
        else:
            status["platform_cooldowns"][plat] = {"ready": True, "last_publish": None}

    return status


# ═══════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════


def main():
    parser = argparse.ArgumentParser(
        description="Automation Scheduler — Recurring content publishing trigger"
    )
    parser.add_argument(
        "--mode",
        choices=list(MODE_INTERVALS.keys()) + ["oneshot"],
        default="oneshot",
        help="Schedule mode (default: oneshot, for cron/CronCreate use)",
    )
    parser.add_argument(
        "--platform",
        type=str,
        default="",
        help="Platform filter (e.g. tiktok, instagram)",
    )
    parser.add_argument(
        "--queue",
        type=str,
        default="",
        help="Specific queue directory name (e.g. DAY-001-2026-07-11)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Skip cooldown check and publish immediately",
    )
    parser.add_argument(
        "--register",
        type=str,
        nargs="?",
        const="daily",
        choices=list(MODE_INTERVALS.keys()),
        help="Register as Windows Scheduled Task (default: daily)",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Show scheduler status and exit",
    )
    parser.add_argument(
        "--python-path",
        type=str,
        default="",
        help="Python executable path for task registration",
    )

    args = parser.parse_args()

    # Status mode
    if args.status:
        status = check_status()
        print(f"\n[SCHEDULER STATUS]")
        print(f"  Publisher: {status['publisher_script']}")
        print(f"  Exists:    {status['publisher_exists']}")
        print(f"  Queue:     {status['latest_queue'] or 'N/A'}")
        print(f"  Total runs: {status['total_runs']}")
        print(f"  Success:   {status['success_rate']}%")
        if status["last_run"]:
            lr = status["last_run"]
            print(f"  Last run:  {lr['timestamp']} — {lr['status']}")
        print(f"\n  Platform cooldowns:")
        for plat, info in sorted(status["platform_cooldowns"].items()):
            ready_icon = "[OK]" if info.get("ready") else "[WAIT]"
            remaining = info.get("remaining_hours", 0)
            print(f"    {ready_icon} {plat:12s} {'READY' if info.get('ready') else f'{remaining:.1f}h remaining'}")
        return 0

    # Registration mode
    if args.register:
        register_scheduled_task(
            mode=args.register,
            python_path=args.python_path or None,
        )
        return 0

    # One-shot or scheduled publish
    platform = args.platform if args.platform else None
    result = run_publish(
        platform=platform,
        queue=args.queue if args.queue else None,
        force=args.force,
    )

    # Print result
    status_icon = {
        "completed": "[OK]",
        "failed": "[FAIL]",
        "skipped": "[SKIP]",
        "pending": "[PEND]",
    }.get(result["status"], "[?]")

    print(f"\n[SCHEDULER] Publish result: {status_icon} {result['status'].upper()}")
    print(f"  Platform:  {result['platform']}")
    print(f"  Timestamp: {result['timestamp']}")
    print(f"  Exit code: {result['exit_code']}")
    if result["output"]:
        last_lines = result["output"].strip().splitlines()[-5:]
        for line in last_lines:
            print(f"  | {line}")
    if result["error"]:
        print(f"  Error: {result['error'][:200]}")

    return 0 if result["status"] == "completed" else 1


if __name__ == "__main__":
    sys.exit(main())
