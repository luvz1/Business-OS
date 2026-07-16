#!/usr/bin/env python3
"""Continuous Automation Loop — runs the posting pipeline & logs activity.

Runs in the background, posting queue content to all platforms periodically.
Logs everything to Analytics/posting-logs/ for the dashboard to pick up.

Usage:
    python Scripts/automation_loop.py              # Single loop cycle
    python Scripts/automation_loop.py --watch      # Continuous polling loop
    python Scripts/automation_loop.py --daemon     # 24/7 daemon mode
    python Scripts/automation_loop.py --status     # Check what was posted
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
POSTING_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting"
LOG_DIR = ROOT / "Analytics" / "posting-logs"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"

WOOP_POSTER = POSTING_DIR / "woopsocial_post.py"

POST_CYCLE_INTERVAL = 3600  # 1 hour between full posting cycles
WATCH_INTERVAL = 300        # 5 min between status checks


def log_activity(platform: str, status: str, detail: str):
    """Write a structured log entry immediately."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "platform": platform,
        "status": status,
        "detail": detail,
    }
    log_file = LOG_DIR / f"automation-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    icon = "[OK]" if status == "success" else "[!]"
    print(f"  {icon} {platform}: {detail}")


def get_latest_queue() -> Path | None:
    """Find the latest DAY-XXX queue directory."""
    dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name,
        reverse=True,
    )
    return dirs[0] if dirs else None


def post_platform_woop(platform: str, text: str) -> bool:
    """Post to a WoopSocial platform and return True on success."""
    cmd = [sys.executable, str(WOOP_POSTER), "--platform", platform, "--text", text[:500]]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        # Check both exit code and output for success markers
        if result.returncode == 0 and "[OK]" in result.stdout:
            return True
        # Log the failure output for debugging
        print(f"  [!] {platform}: exit={result.returncode}, out={result.stdout[:200]}")
        return False
    except subprocess.TimeoutExpired:
        print(f"  [!] {platform}: timeout")
        return False


def run_full_posting_cycle():
    """Execute one complete cycle of content posting."""
    print(f"\n{'='*60}")
    print(f"  AUTOMATION CYCLE — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    queue_dir = get_latest_queue()
    if not queue_dir:
        msg = "No queue directories found"
        print(f"  [X] {msg}")
        log_activity("System", "skipped", msg)
        return

    day_name = queue_dir.name
    manifest_path = queue_dir / "manifest.json"
    if not manifest_path.exists():
        msg = f"No manifest in {day_name}"
        print(f"  [X] {msg}")
        log_activity("System", "skipped", msg)
        return

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    total_items = manifest.get("total_items", 0)
    topics = manifest.get("steps_covered", [])

    print(f"  Queue: {day_name} ({total_items} items)")
    print(f"  Topics: {', '.join(topics)}")
    log_activity("System", "info", f"Starting cycle: {day_name} ({total_items} items)")

    # --- POST TO ALL WOOP PLATFORMS ---
    posted = 0
    failed = 0

    # TikTok — post each TikTok content file
    tiktok_dir = queue_dir / "tiktok"
    if tiktok_dir.exists():
        tiktok_files = sorted(tiktok_dir.glob("*.md"))
        print(f"\n  TikTok: {len(tiktok_files)} posts")
        for f in tiktok_files:
            content = f.read_text(encoding="utf-8")
            lines = content.strip().split("\n")
            text = " ".join(
                l.strip() for l in lines
                if l.strip() and not l.startswith("<!--") and not l.startswith("#")
            )[:500]
            if not text:
                continue
            if post_platform_woop("tiktok", text):
                log_activity("TikTok", "success", f"{f.name}")
                posted += 1
            else:
                log_activity("TikTok", "failed", f"{f.name}")
                failed += 1

    # Pinterest — post each topic
    pinterest_dir = queue_dir / "pinterest"
    if pinterest_dir.exists():
        pin_files = sorted(pinterest_dir.glob("*.json"))
        print(f"\n  Pinterest: {len(pin_files)} pins")
        for f in pin_files:
            try:
                pins = json.loads(f.read_text(encoding="utf-8"))
                for pin in pins:
                    text = pin.get("title", "") + " — " + pin.get("description", "")
                    if not text.strip():
                        continue
                    if post_platform_woop("pinterest", text[:500]):
                        log_activity("Pinterest", "success", f"{pin.get('title','')[:50]}")
                        posted += 1
                    else:
                        log_activity("Pinterest", "failed", f"{pin.get('title','')[:50]}")
                        failed += 1
            except Exception as e:
                log_activity("Pinterest", "error", f"{f.name}: {e}")
                failed += 1

    # Instagram Stories
    ig_dir = queue_dir / "instagram"
    if ig_dir.exists():
        story_files = sorted(ig_dir.glob("stories-*.md")) + sorted(ig_dir.glob("stories*.md"))
        print(f"\n  Instagram Stories: {len(story_files)}")
        for f in story_files:
            content = f.read_text(encoding="utf-8")
            lines = content.strip().split("\n")
            caption_lines = [l for l in lines if "Caption:" in l or "caption:" in l]
            caption_lines = [l for l in lines if "Caption:" in l or "caption:" in l]
            caption = " ".join(caption_lines).replace("**Caption:**", "").replace("Caption:", "").strip()
            if not caption:
                continue
            if post_platform_woop("story", caption[:500]):
                log_activity("Instagram Stories", "success", f"{f.name}")
                posted += 1
            else:
                log_activity("Instagram Stories", "failed", f"{f.name}")
                failed += 1

    # --- SUMMARY ---
    print(f"\n{'='*60}")
    print(f"  CYCLE SUMMARY — {posted} posted, {failed} failed")
    print(f"{'='*60}")
    log_activity("System", "info" if failed == 0 else "warning",
                 f"Cycle complete: {posted} posted, {failed} failed")

    return {"posted": posted, "failed": failed}


def daemon_loop():
    """Run continuous posting cycles forever."""
    print(f"\n{'='*60}")
    print(f"  AUTOMATION DAEMON STARTED")
    print(f"  Posting cycle: every {POST_CYCLE_INTERVAL}s")
    print(f"  Watching: every {WATCH_INTERVAL}s")
    print(f"{'='*60}")
    log_activity("System", "info", "Automation daemon started — continuous posting active")

    cycle_count = 0
    last_cycle_time = 0

    while True:
        now = time.time()

        # Run a full posting cycle
        if now - last_cycle_time >= POST_CYCLE_INTERVAL or last_cycle_time == 0:
            print(f"\n  >>> Cycle #{cycle_count + 1}")
            result = run_full_posting_cycle()
            last_cycle_time = now
            cycle_count += 1

        # Sleep before checking again
        time.sleep(WATCH_INTERVAL)


def main():
    parser = argparse.ArgumentParser(description="Business-OS Automation Loop")
    parser.add_argument("--watch", action="store_true", help="Continuous polling loop (runs every 5min)")
    parser.add_argument("--daemon", action="store_true", help="24/7 daemon mode")
    parser.add_argument("--cycle", action="store_true", help="Run one cycle and exit")
    parser.add_argument("--status", action="store_true", help="Show automation status")
    args = parser.parse_args()

    if args.status:
        # Show recent automation logs
        log_files = sorted(LOG_DIR.glob("automation-*.jsonl"), reverse=True)
        if log_files:
            lines = []
            for lf in log_files[:3]:
                lines.extend([l.strip() for l in lf.read_text().strip().split("\n") if l])
            print(f"\n  Automation Logs: {len(lines)} entries")
            for l in lines[-10:]:
                entry = json.loads(l)
                print(f"    {entry['timestamp']} [{entry['platform']}] {entry['status']}: {entry['detail'][:80]}")
        else:
            print("  No automation logs yet")
        return

    if args.daemon:
        daemon_loop()
    elif args.watch:
        # Watch mode: keep checking but not full cycle
        log_activity("System", "info", "Watch mode active — monitoring queue")
        while True:
            result = run_full_posting_cycle()
            time.sleep(1200)  # 20 minutes
    else:
        run_full_posting_cycle()


if __name__ == "__main__":
    main()
