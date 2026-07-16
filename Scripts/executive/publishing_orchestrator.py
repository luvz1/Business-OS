#!/usr/bin/env python3
"""
Multi-Platform Publishing Orchestrator — 4x Daily Publishing Cycles.
Runs at 12:00, 15:00, 18:00, 21:00.
Orchestrates the 7 platform-specific publishers.

Usage:
    python Scripts/executive/publishing_orchestrator.py              # Run current cycle
    python Scripts/executive/publishing_orchestrator.py --cycle 1    # Cycle #1 (12:00)
    python Scripts/executive/publishing_orchestrator.py --platform tiktok  # Single platform
    python Scripts/executive/publishing_orchestrator.py --status     # Check publishing status
    python Scripts/executive/publishing_orchestrator.py --daemon     # 24/7 daemon mode
"""

import argparse
import json
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
POSTING_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
LOG_DIR = ROOT / "Analytics" / "publishing-logs"

CYCLES = {
    1: {"time": "12:00", "name": "Morning Cycle"},
    2: {"time": "15:00", "name": "Afternoon Cycle"},
    3: {"time": "18:00", "name": "Evening Cycle"},
    4: {"time": "21:00", "name": "Night Cycle"},
}

PLATFORMS = {
    "tiktok": {"script": POSTING_DIR / "woopsocial_post.py", "args": ["--platform", "tiktok"], "enabled": True},
    "instagram": {"script": POSTING_DIR / "woopsocial_post.py", "args": ["--platform", "story"], "enabled": True},
    "pinterest": {"script": POSTING_DIR / "woopsocial_post.py", "args": ["--platform", "pinterest"], "enabled": True},
    "reddit": {"script": POSTING_DIR / "daily_poster.py", "args": ["--platform", "reddit"], "enabled": False},
    "quora": {"script": POSTING_DIR / "daily_poster.py", "args": ["--platform", "quora"], "enabled": False},
    "medium": {"script": POSTING_DIR / "daily_poster.py", "args": ["--platform", "medium"], "enabled": False},
    "bluesky": {"script": POSTING_DIR / "daily_poster.py", "args": ["--platform", "bluesky"], "enabled": False},
}

LOG_DIR.mkdir(parents=True, exist_ok=True)


def log_publish(platform: str, status: str, detail: str, cycle: int = 0):
    """Write a structured publishing log entry."""
    entry = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "cycle": cycle,
        "platform": platform,
        "status": status,
        "detail": detail,
    }
    log_file = LOG_DIR / f"publish-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    icon = {"success": "✅", "failed": "❌", "skipped": "⏭️", "error": "⚠️"}.get(status, "ℹ️")
    print(f"  {icon} [{platform:12s}] {detail}")


def get_latest_queue() -> Path | None:
    """Find the latest DAY-XXX queue directory."""
    dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name, reverse=True,
    )
    return dirs[0] if dirs else None


def run_platform(platform: str, cycle: int) -> bool:
    """Run a specific platform publisher."""
    config = PLATFORMS.get(platform)
    if not config:
        log_publish(platform, "error", f"Unknown platform", cycle)
        return False
    if not config["enabled"]:
        log_publish(platform, "skipped", "Not yet enabled", cycle)
        return True  # Not a failure, just not ready

    script = config["script"]
    if not script.exists():
        log_publish(platform, "error", f"Script not found: {script.name}", cycle)
        return False

    cmd = [sys.executable, str(script)] + config["args"]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if result.returncode == 0:
            log_publish(platform, "success", f"Posted OK", cycle)
            return True
        else:
            log_publish(platform, "failed", f"Exit {result.returncode}: {result.stdout[:100]}", cycle)
            return False
    except subprocess.TimeoutExpired:
        log_publish(platform, "failed", "Timeout (120s)", cycle)
        return False


def run_publishing_cycle(cycle_number: int):
    """Execute one complete publishing cycle."""
    cycle_info = CYCLES.get(cycle_number, {"time": "?", "name": f"Cycle #{cycle_number}"})
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n{'='*60}")
    print(f"  📤 PUBLISHING CYCLE #{cycle_number} — {cycle_info['name']}")
    print(f"  {cycle_info['time']} · {now}")
    print(f"{'='*60}")

    # Check for queue
    queue_dir = get_latest_queue()
    if not queue_dir:
        msg = "No queue directories found"
        print(f"  ⚠️ {msg}")
        log_publish("system", "skipped", f"Cycle #{cycle_number}: {msg}", cycle_number)
        return {"total": 0, "success": 0, "failed": 0, "skipped": 0}

    print(f"  Queue: {queue_dir.name}")
    print(f"  Platforms: {', '.join(p for p in PLATFORMS if PLATFORMS[p]['enabled'])}")
    print()

    results = {"total": 0, "success": 0, "failed": 0, "skipped": 0}

    for platform, config in PLATFORMS.items():
        if config["enabled"]:
            ok = run_platform(platform, cycle_number)
            results["total"] += 1
            if ok:
                results["success"] += 1
            else:
                results["failed"] += 1
        else:
            log_publish(platform, "skipped", "Platform not yet enabled", cycle_number)
            results["skipped"] += 1

    # Summary
    print(f"\n{'='*60}")
    print(f"  CYCLE #{cycle_number} SUMMARY")
    print(f"  ✅ {results['success']} success · ❌ {results['failed']} failed · ⏭️ {results['skipped']} skipped")
    print(f"{'='*60}")

    # Log to Master Intelligence format
    log_publish("system", "success" if results["failed"] == 0 else "warning",
                f"Cycle #{cycle_number} complete: {results['success']} ok, {results['failed']} failed",
                cycle_number)

    return results


def check_status():
    """Show publishing status."""
    print(f"\n{'='*60}")
    print(f"  📤 PUBLISHING SYSTEM STATUS")
    print(f"{'='*60}")

    # Queue
    queue_dir = get_latest_queue()
    if queue_dir:
        print(f"\n  Queue: {queue_dir.name}")
    else:
        print(f"\n  Queue: empty")

    # Platform status
    print(f"\n  Platforms:")
    for platform, config in PLATFORMS.items():
        status = "✅ Enabled" if config["enabled"] else "⏳ Disabled"
        print(f"    {status} — {platform}")

    # Cycle schedule
    print(f"\n  Publishing Schedule:")
    for num, info in CYCLES.items():
        print(f"    Cycle #{num}: {info['time']} ({info['name']})")

    # Recent logs
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = LOG_DIR / f"publish-{today}.jsonl"
    if log_file.exists():
        lines = [l for l in log_file.read_text(encoding="utf-8").strip().split("\n") if l]
        successes = sum(1 for l in lines if '"success"' in l)
        failures = sum(1 for l in lines if '"failed"' in l)
        print(f"\n  Today: {len(lines)} entries ({successes} ok, {failures} failed)")
    else:
        print(f"\n  Today: No publishing activity yet")

    print()


def daemon_loop():
    """Run 24/7 — checking every 30 seconds for scheduled cycles."""
    print(f"\n{'='*60}")
    print(f"  📤 PUBLISHING ORCHESTRATOR DAEMON")
    print(f"  24/7 Multi-Platform Publishing System")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    print(f"\n  Publishing Schedule:")
    for num, info in CYCLES.items():
        print(f"    Cycle #{num}: {info['time']} ({info['name']})")
    print(f"\n  Daemon running — checking every 30s...")
    print()

    last_cycles = {1: 0, 2: 0, 3: 0, 4: 0}

    while True:
        now = datetime.now()
        hour = now.hour
        minute = now.minute

        # Cycle 1: 12:00
        if hour == 12 and 0 <= minute < 2 and (now.timestamp() - last_cycles[1]) > 300:
            run_publishing_cycle(1)
            last_cycles[1] = now.timestamp()

        # Cycle 2: 15:00
        if hour == 15 and 0 <= minute < 2 and (now.timestamp() - last_cycles[2]) > 300:
            run_publishing_cycle(2)
            last_cycles[2] = now.timestamp()

        # Cycle 3: 18:00
        if hour == 18 and 0 <= minute < 2 and (now.timestamp() - last_cycles[3]) > 300:
            run_publishing_cycle(3)
            last_cycles[3] = now.timestamp()

        # Cycle 4: 21:00
        if hour == 21 and 0 <= minute < 2 and (now.timestamp() - last_cycles[4]) > 300:
            run_publishing_cycle(4)
            last_cycles[4] = now.timestamp()

        time.sleep(30)


def main():
    parser = argparse.ArgumentParser(description="Multi-Platform Publishing Orchestrator")
    parser.add_argument("--cycle", type=int, choices=[1, 2, 3, 4], help="Specific publishing cycle")
    parser.add_argument("--platform", choices=list(PLATFORMS.keys()), help="Single platform")
    parser.add_argument("--status", action="store_true", help="Check publishing status")
    parser.add_argument("--daemon", action="store_true", help="24/7 daemon mode")
    args = parser.parse_args()

    if args.status:
        check_status()
        return

    if args.daemon:
        try:
            daemon_loop()
        except KeyboardInterrupt:
            print("\n  Daemon stopped by user.")
        return

    if args.cycle:
        run_publishing_cycle(args.cycle)
        return

    if args.platform:
        run_platform(args.platform, 0)
        return

    # Default: run the current cycle based on time
    now = datetime.now()
    hour = now.hour
    if 12 <= hour < 14:
        run_publishing_cycle(1)
    elif 15 <= hour < 17:
        run_publishing_cycle(2)
    elif 18 <= hour < 20:
        run_publishing_cycle(3)
    elif 21 <= hour < 23:
        run_publishing_cycle(4)
    else:
        # Off hours — just show status
        check_status()


if __name__ == "__main__":
    main()
