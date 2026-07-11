#!/usr/bin/env python3
"""
Multi-Platform Publishing Orchestrator — 4x Daily Publishing Cycles.
Runs at 12:00, 15:00, 18:00, 21:00.
Orchestrates publishing via the Content Factory pipeline (PublishingExecutor).

Usage:
    python Scripts/executive/publishing_orchestrator.py              # Run current cycle
    python Scripts/executive/publishing_orchestrator.py --cycle 1    # Cycle #1 (12:00)
    python Scripts/executive/publishing_orchestrator.py --platform tiktok  # Single platform
    python Scripts/executive/publishing_orchestrator.py --status     # Check publishing status
    python Scripts/executive/publishing_orchestrator.py --daemon     # 24/7 daemon mode
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# ── Import PublishingExecutor from the active pipeline ─────────────────
_EXECUTOR_DIR = Path(__file__).resolve().parent.parent.parent / "Businesses" / "Digital-Products-Business" / "Production" / "Publishing-Execution-Manager"
if str(_EXECUTOR_DIR) not in sys.path:
    sys.path.insert(0, str(_EXECUTOR_DIR))

from publishing_executor import PublishingExecutor, PublishStatus

ROOT = Path(__file__).resolve().parent.parent.parent
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
CONTENT_FACTORY_OUTPUT = ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "Content-Factory" / "output"
LOG_DIR = ROOT / "Analytics" / "publishing-logs"

# ── Import Content Image Bridge (for platform-unique images) ────────────
_CONTENT_BRIDGE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "Content-Factory"
if str(_CONTENT_BRIDGE_DIR) not in sys.path:
    sys.path.insert(0, str(_CONTENT_BRIDGE_DIR))
try:
    from content_image_bridge import generate_content_image
    _HAS_IMAGE_BRIDGE = True
except ImportError:
    _HAS_IMAGE_BRIDGE = False

CYCLES = {
    1: {"time": "12:00", "name": "Morning Cycle"},
    2: {"time": "15:00", "name": "Afternoon Cycle"},
    3: {"time": "18:00", "name": "Evening Cycle"},
    4: {"time": "21:00", "name": "Night Cycle"},
}

# Platform config: which pipeline handles it, and whether it's active
PLATFORMS = {
    "tiktok":    {"enabled": True,  "pipeline": "woopsocial"},
    "instagram": {"enabled": True,  "pipeline": "woopsocial"},
    "pinterest": {"enabled": True,  "pipeline": "woopsocial"},
    "youtube":   {"enabled": True,  "pipeline": "buffer"},
    "bluesky":   {"enabled": True,  "pipeline": "buffer"},
    "x":         {"enabled": False, "pipeline": "buffer"},
    "reddit":    {"enabled": False, "pipeline": "manual"},
    "quora":     {"enabled": False, "pipeline": "manual"},
    "medium":    {"enabled": False, "pipeline": "manual"},
}

# Map platform keys to content_image_bridge content types for unique image gen
PLATFORM_IMAGE_TYPES = {
    "tiktok":    "tiktok",
    "instagram": "instagram_carousel",
    "pinterest": "pinterest",
    "youtube":   "youtube_description",
    "bluesky":   "bluesky_post",
}

# Map queue/platform dir names to standardised platform keys
QUEUE_PLATFORM_ALIAS = {
    "tiktok": "tiktok",
    "instagram": "instagram",
    "pinterest": "pinterest",
    "bluesky": "bluesky",
    "youtube": "youtube",
    "x": "x",
    "reddit": "reddit",
    "quora": "quora",
    "medium": "medium",
}

LOG_DIR.mkdir(parents=True, exist_ok=True)


# ── Helpers ──────────────────────────────────────────────────────────────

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
    icon = {"success": "OK", "failed": "FAIL", "skipped": "SKIP", "error": "ERR"}.get(status, "INFO")
    print(f"  [{icon:4s}] [{platform:12s}] {detail}")


def _queue_sort_key(d: Path) -> str:
    """Extract a sortable key from queue directory name.

    Handles both formats:
      DAY-NNN-YYYY-MM-DD (Content Factory, with sequence number)
      day-YYYY-MM-DD    (legacy)
    Normalises to YYYY-MM-DD-NNN for chronological sort.
    """
    name = d.name.upper()
    parts = name.split("-")
    if len(parts) >= 4 and parts[1].isdigit() and parts[1].isascii():
        # DAY-NNN-YYYY-MM-DD → YYYY-MM-DD-NNN (zero-padded sequence for tie-breaking)
        seq = parts[1].zfill(4)
        rest = "-".join(parts[2:])
        return f"{rest}-{seq}"
    return name  # fallback


def get_latest_queue() -> Optional[Path]:
    """Find the latest queue directory (DAY-NNN-YYYY-MM-DD or day-YYYY-MM-DD)."""
    dirs = sorted(
        [d for d in QUEUE_DIR.iterdir() if d.is_dir() and d.name.upper().startswith("DAY")],
        key=_queue_sort_key, reverse=True,
    )
    return dirs[0] if dirs else None


def load_queue_manifest(queue_dir: Path) -> dict:
    """Load the manifest.json from a queue directory."""
    manifest_path = queue_dir / "manifest.json"
    if manifest_path.exists():
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    return {}


def find_latest_video(platform: str) -> Optional[str]:
    """Find the most recently generated video for a platform in Content Factory output."""
    video_dir = CONTENT_FACTORY_OUTPUT / "videos"
    if not video_dir.exists():
        return None
    # Match files that look like they're for this platform
    candidates = sorted(video_dir.glob(f"*{platform}*.mp4"), reverse=True)
    if not candidates:
        # Fallback: any mp4 in the output directory
        candidates = sorted(video_dir.glob("*.mp4"), reverse=True)
    return str(candidates[0]) if candidates else None


def find_latest_image(platform: str) -> Optional[str]:
    """Find the most recently generated image for a platform."""
    image_dirs = [
        CONTENT_FACTORY_OUTPUT / "scenes",
        ROOT / "Businesses" / "Digital-Products-Business" / "Assets" / "images",
    ]
    for img_dir in image_dirs:
        if img_dir.exists():
            candidates = sorted(img_dir.glob("*.png"), reverse=True)
            if candidates:
                return str(candidates[0])
            candidates = sorted(img_dir.glob("*.jpg"), reverse=True)
            if candidates:
                return str(candidates[0])
    return None


# ── Core publishing logic ───────────────────────────────────────────────

def run_platform(
    executor: PublishingExecutor,
    platform: str,
    cycle: int,
    queue_dir: Optional[Path] = None,
) -> bool:
    """Publish to a single platform using the Content Factory pipeline."""
    config = PLATFORMS.get(platform)
    if not config:
        log_publish(platform, "error", f"Unknown platform", cycle)
        return False
    if not config["enabled"]:
        log_publish(platform, "skipped", "Platform not yet enabled", cycle)
        return True

    # Build publish content from queue items if available
    content_text = ""
    topic = ""
    hook = ""
    if queue_dir:
        platform_dir_name = platform  # most platforms match their dir name
        platform_queue = queue_dir / platform_dir_name
        if not platform_queue.exists():
            # Try alternate dir name (e.g. pde/ subdir)
            pass
        if platform_queue.exists():
            # Pick the first (or best) content item
            json_files = sorted(platform_queue.glob("*.json"))
            if json_files:
                try:
                    item = json.loads(json_files[0].read_text(encoding="utf-8"))
                    content_text = item.get("script_body", "")
                    topic = item.get("content_type", "") or ""
                    hook = item.get("hook", "") or ""
                except (json.JSONDecodeError, OSError):
                    pass

    # Build the content dict for PublishingBridge
    content = {
        "caption": content_text,
        "hashtags": [],
        "text": content_text,
    }

    # Generate a platform-specific image via Pollinations (unique per platform)
    img_type = PLATFORM_IMAGE_TYPES.get(platform, "")
    generated_image = None
    if _HAS_IMAGE_BRIDGE and topic and img_type:
        try:
            generated_image = generate_content_image(
                topic=topic,
                content_type=img_type,
                hook=hook or content_text[:100],
            )
            if generated_image and generated_image.get("url"):
                print(f"  [IMG] Generated {platform}-specific image: {generated_image['url'][:60]}...")
                # Pass public URL to bridge (Buffer platforms use this directly)
                content["public_media_url"] = generated_image["url"]
        except Exception as exc:
            print(f"  [IMG] Platform image gen skipped for {platform}: {exc}")

    # Find media
    video_path = None
    image_path = None
    pipeline = config["pipeline"]

    if pipeline == "woopsocial":
        video_path = find_latest_video(platform)
        if not video_path:
            image_path = find_latest_image(platform)
            # Use generated image path as fallback for WoopSocial
            if generated_image and generated_image.get("path"):
                image_path = generated_image["path"]

    elif pipeline == "buffer":
        if platform == "youtube":
            video_path = find_latest_video(platform)
        elif platform == "bluesky":
            image_path = find_latest_image(platform)
        # Pass public media URL to bridge so it writes into outbox JSON
        if generated_image and generated_image.get("url"):
            content["public_media_url"] = generated_image["url"]

    # Submit and execute
    try:
        batch_id = executor.submit_batch([{
            "video_path": video_path,
            "image_path": image_path,
            "content": content,
            "platform": platform,
        }])
        results = executor.execute_batch(batch_id=batch_id)

        if results:
            status = results[0].get("status", "")
            if status in (PublishStatus.PUBLISHED.value, PublishStatus.SAVED_FOR_BUFFER.value):
                tag = "published" if status == PublishStatus.PUBLISHED.value else "outbox"
                log_publish(platform, "success", f"{tag} via {pipeline} | batch={batch_id}", cycle)
                return True
            else:
                error = results[0].get("error", f"Status: {status}")
                log_publish(platform, "failed", f"{error}", cycle)
                return False
        else:
            log_publish(platform, "failed", "No results returned", cycle)
            return False

    except Exception as exc:
        log_publish(platform, "failed", str(exc), cycle)
        return False


def run_publishing_cycle(cycle_number: int):
    """Execute one complete publishing cycle."""
    cycle_info = CYCLES.get(cycle_number, {"time": "?", "name": f"Cycle #{cycle_number}"})
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    print(f"\n{'='*60}")
    print(f"  [CYCLE #{cycle_number}] {cycle_info['name']}")
    print(f"  Schedule: {cycle_info['time']} | Now: {now_str}")
    print(f"{'='*60}")

    # Check for queue
    queue_dir = get_latest_queue()
    if queue_dir:
        manifest = load_queue_manifest(queue_dir)
        platform_count = len(manifest.get("platforms", {}))
        print(f"  Queue: {queue_dir.name} ({platform_count} platforms)")
    else:
        print(f"  Queue: none found (content may not be generated yet)")

    print(f"  Active platforms: {', '.join(p for p, c in PLATFORMS.items() if c['enabled'])}")
    print()

    # Initialise the publishing executor
    executor = PublishingExecutor()

    results = {"total": 0, "success": 0, "failed": 0, "skipped": 0}

    for platform, config in PLATFORMS.items():
        if config["enabled"]:
            ok = run_platform(executor, platform, cycle_number, queue_dir)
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
    print(f"  OK={results['success']}  FAIL={results['failed']}  SKIP={results['skipped']}")
    print(f"{'='*60}")

    log_publish("system",
                "success" if results["failed"] == 0 else "warning",
                f"Cycle #{cycle_number} complete: {results['success']} ok, {results['failed']} failed",
                cycle_number)

    return results


# ── Status & Daemon ─────────────────────────────────────────────────────

def check_status():
    """Show publishing system status."""
    print(f"\n{'='*60}")
    print(f"  [PUBLISH] PUBLISHING SYSTEM STATUS")
    print(f"{'='*60}")

    # Queue
    queue_dir = get_latest_queue()
    if queue_dir:
        manifest = load_queue_manifest(queue_dir)
        platform_count = len(manifest.get("platforms", {}))
        print(f"\n  Queue: {queue_dir.name} ({platform_count} platforms)")
        for platform, items in manifest.get("platforms", {}).items():
            print(f"    {platform}: {len(items)} items")
    else:
        print(f"\n  Queue: empty")

    # Platform status
    print(f"\n  Platforms:")
    for platform, config in PLATFORMS.items():
        pipeline_tag = {"woopsocial": "SOCIAL", "buffer": "BUF", "manual": "MAN"}.get(config["pipeline"], "???")
        status = "Enabled" if config["enabled"] else "Disabled"
        print(f"    [{pipeline_tag:6s}] {status:9s} — {platform}")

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

    # Generated media
    video_dir = CONTENT_FACTORY_OUTPUT / "videos"
    if video_dir.exists():
        video_count = len(list(video_dir.glob("*.mp4")))
        print(f"\n  Generated media: {video_count} videos ready")

    print()


def daemon_loop():
    """Run 24/7 — checking every 60 seconds for scheduled cycles."""
    print(f"\n{'='*60}")
    print(f"  [DAEMON] PUBLISHING ORCHESTRATOR DAEMON")
    print(f"  24/7 Multi-Platform Publishing System")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")
    print(f"\n  Publishing Schedule:")
    for num, info in CYCLES.items():
        print(f"    Cycle #{num}: {info['time']} ({info['name']})")
    print(f"\n  Daemon running — checking every 60s...")
    print()

    last_cycles: dict[int, float] = {1: 0, 2: 0, 3: 0, 4: 0}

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

        time.sleep(60)


def main():
    parser = argparse.ArgumentParser(description="Multi-Platform Publishing Orchestrator (Content Factory pipeline)")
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
        executor = PublishingExecutor()
        run_platform(executor, args.platform, 0, queue_dir=get_latest_queue())
        return

    # Default: run the current cycle based on time
    hour = datetime.now().hour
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
