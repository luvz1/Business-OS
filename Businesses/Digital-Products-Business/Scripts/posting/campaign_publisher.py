#!/usr/bin/env python3
"""Campaign Publisher — orchestrates publishing a campaign across all platforms.

Reads a campaign's queue directory and publishes all posts via:
  - WoopSocial for TikTok, Instagram, Pinterest, X/Twitter, Facebook
  - Buffer for YouTube (video posts) and Bluesky (text posts)
  - Scheduled tasks / manual for Reddit, Quora, Medium

Usage:
    # Publish the latest campaign queue
    python Scripts/posting/campaign_publisher.py

    # Publish a specific campaign queue by day number
    python Scripts/posting/campaign_publisher.py --day 15

    # Publish a specific campaign by campaign ID
    python Scripts/posting/campaign_publisher.py --campaign-id CAMPAIGN-2026-07-14-ABCDEF01

    # Single platform only
    python Scripts/posting/campaign_publisher.py --day 15 --platform tiktok

    # Dry-run (show what would be posted)
    python Scripts/posting/campaign_publisher.py --day 15 --dry-run

    # Status check on a campaign
    python Scripts/posting/campaign_publisher.py --day 15 --status
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    _dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(_dpb_env, override=True)
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
LOG_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "posting-logs"
PUBLISH_LOG = LOG_DIR / "publish-log.jsonl"
SCRIPTS_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts"
WOOP_POSTER = SCRIPTS_DIR / "posting" / "woopsocial_post.py"
BUFFER_POSTER = SCRIPTS_DIR / "posting" / "buffer_poster.py"

# WoopSocial account IDs (same as woopsocial_post.py)
TIKTOK_ACCOUNT = "141093572425285632"
INSTAGRAM_ACCOUNT = "141831129308069888"
PINTEREST_ACCOUNT = "141088766566596608"
X_ACCOUNT = ""        # Set via discover or config
FACEBOOK_ACCOUNT = "" # Set via discover or config
WOOP_PROJECT = "137078984872558592"


# ── Logging ────────────────────────────────────────────────────────────────────

def log(status: str, platform: str, detail: str = ""):
    """Log a publishing event to the JSONL posting log."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "platform": platform,
        "status": status,
        "detail": detail,
    }
    # Post-log format (for sync_post_metrics.py)
    sync_file = LOG_DIR / f"post-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(sync_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    # Also write to main publish log
    with open(PUBLISH_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    icon = "[OK]" if status == "success" else "[SKIP]" if status == "skipped" else "[FAIL]"
    print(f"  {icon} {platform}: {detail}")


# ── Queue Loading ──────────────────────────────────────────────────────────────

def find_queue(day: Optional[int] = None) -> Optional[Path]:
    """Find a queue directory by day number (or the latest)."""
    day_dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name.split("-", 2)[-1] or d.name,
        reverse=True,
    )
    if not day_dirs:
        print("  [X] No queue directories found.")
        return None
    if day:
        target = [d for d in day_dirs if f"DAY-{day:03d}" in d.name]
        if not target:
            print(f"  [X] Day {day} not found.")
            return None
        return target[0]
    return day_dirs[0]


def get_day_number(queue_path: Path) -> int:
    """Extract day number from directory name."""
    try:
        return int(queue_path.name.split("-")[1])
    except (IndexError, ValueError):
        return 0


def load_manifest(queue_path: Path) -> Optional[dict]:
    """Load the manifest.json from a queue directory."""
    manifest_path = queue_path / "manifest.json"
    if not manifest_path.exists():
        print(f"  [X] No manifest in {queue_path.name}")
        return None
    return json.loads(manifest_path.read_text(encoding="utf-8"))


def list_posts_for_platform(queue_path: Path, platform: str) -> list[Path]:
    """List all markdown post files for a platform in a queue."""
    plat_dir = queue_path / platform
    if not plat_dir.exists():
        return []
    return sorted(plat_dir.glob("*.md"))


# ── WoopSocial Publishing ──────────────────────────────────────────────────────

def post_via_woopsocial(args: list[str]) -> bool:
    """Run woopsocial_post.py with the given args."""
    cmd = [sys.executable, str(WOOP_POSTER)] + args
    print(f"\n  >>> Running: {' '.join(str(a) for a in cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0


# ── Buffer Publishing ──────────────────────────────────────────────────────────

def post_via_buffer(args: list[str]) -> bool:
    """Run buffer_poster.py with the given args."""
    cmd = [sys.executable, str(BUFFER_POSTER)] + args
    print(f"\n  >>> Running: {' '.join(str(a) for a in cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0


def parse_post_file(filepath: Path) -> dict:
    """Extract text content from a queue post markdown file."""
    content = filepath.read_text(encoding="utf-8")
    lines = content.strip().split("\n")

    # Extract hook from frontmatter (first # title line)
    hook = ""
    for l in lines:
        if l.startswith("# ") and not l.startswith("# "):
            hook = l[2:].strip()
            break
        if l.startswith("# ") and not hook:
            hook = l[2:].strip()
            break

    # Get body text (between the two --- separators)
    body_parts = []
    in_body = False
    sep_count = 0
    for l in lines:
        if l.strip() == "---":
            sep_count += 1
            if sep_count == 1:
                in_body = True
                continue
            elif sep_count == 2:
                break
        if in_body and l.strip() and not l.startswith("**"):
            body_parts.append(l.strip())

    # Extract CTA and hashtags from footer
    cta = ""
    hashtags = ""
    for l in lines:
        if l.startswith("**Hashtags:**"):
            hashtags = l.replace("**Hashtags:**", "").strip()
        if l.startswith("**CTA:**"):
            cta = l.replace("**CTA:**", "").strip()
        if l.startswith("**Platform:**"):
            pass  # unused here

    full_text = hook or body_parts[0] if body_parts else ""

    return {
        "text": full_text,
        "body": " ".join(body_parts),
        "hook": hook,
        "cta": cta,
        "hashtags": hashtags,
    }


# ── Platform Publishers ────────────────────────────────────────────────────────

def publish_tiktok(queue_path: Path, dry_run: bool = False) -> int:
    """Publish TikTok posts from queue via WoopSocial."""
    files = list_posts_for_platform(queue_path, "tiktok")
    if not files:
        log("skipped", "TikTok", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"tiktok/{f.name}"
        data = parse_post_file(f)
        text = data["hook"] or data["text"]
        if not text:
            log("skipped", "TikTok", f"{rel_path}: empty content")
            continue

        if dry_run:
            print(f"  [DRY-RUN] TikTok: {text[:80]}...")
            count += 1
            continue

        result = post_via_woopsocial(["--platform", "tiktok", "--text", text])
        if result:
            log("success", "TikTok", f"{rel_path}")
        else:
            log("failed", "TikTok", f"{rel_path}")
        count += 1

    return count


def publish_instagram(queue_path: Path, dry_run: bool = False) -> int:
    """Publish Instagram posts from queue via WoopSocial."""
    files = list_posts_for_platform(queue_path, "instagram")
    if not files:
        log("skipped", "Instagram", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"instagram/{f.name}"
        data = parse_post_file(f)
        text = data["hook"] or data["text"]
        if not text:
            log("skipped", "Instagram", f"{rel_path}: empty content")
            continue

        if dry_run:
            print(f"  [DRY-RUN] Instagram: {text[:80]}...")
            count += 1
            continue

        result = post_via_woopsocial(["--platform", "instagram", "--text", text])
        if result:
            log("success", "Instagram", f"{rel_path}")
        else:
            log("failed", "Instagram", f"{rel_path}")
        count += 1

    return count


def publish_pinterest(queue_path: Path, dry_run: bool = False) -> int:
    """Publish Pinterest pins from queue via WoopSocial."""
    files = list_posts_for_platform(queue_path, "pinterest")
    if not files:
        log("skipped", "Pinterest", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"pinterest/{f.name}"
        data = parse_post_file(f)
        text = data["hook"] or data["text"]
        if not text:
            log("skipped", "Pinterest", f"{rel_path}: empty content")
            continue

        if dry_run:
            print(f"  [DRY-RUN] Pinterest: {text[:80]}...")
            count += 1
            continue

        result = post_via_woopsocial(["--platform", "pinterest", "--text", text])
        if result:
            log("success", "Pinterest", f"{rel_path}")
        else:
            log("failed", "Pinterest", f"{rel_path}")
        count += 1

    return count


def publish_x(queue_path: Path, dry_run: bool = False) -> int:
    """Publish X/Twitter posts from queue via WoopSocial."""
    files = list_posts_for_platform(queue_path, "x")
    if not files:
        log("skipped", "X", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"x/{f.name}"
        data = parse_post_file(f)
        text = data["hook"] or data["text"]
        if not text:
            log("skipped", "X", f"{rel_path}: empty content")
            continue

        if dry_run:
            print(f"  [DRY-RUN] X: {text[:80]}...")
            count += 1
            continue

        result = post_via_woopsocial(["--platform", "x", "--text", text])
        if result:
            log("success", "X", f"{rel_path}")
        else:
            log("failed", "X", f"{rel_path}")
        count += 1

    return count


def publish_facebook(queue_path: Path, dry_run: bool = False) -> int:
    """Publish Facebook posts from queue via WoopSocial."""
    files = list_posts_for_platform(queue_path, "facebook")
    if not files:
        log("skipped", "Facebook", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"facebook/{f.name}"
        data = parse_post_file(f)
        text = data["hook"] or data["text"]
        if not text:
            log("skipped", "Facebook", f"{rel_path}: empty content")
            continue

        if dry_run:
            print(f"  [DRY-RUN] Facebook: {text[:80]}...")
            count += 1
            continue

        result = post_via_woopsocial(["--platform", "facebook", "--text", text])
        if result:
            log("success", "Facebook", f"{rel_path}")
        else:
            log("failed", "Facebook", f"{rel_path}")
        count += 1

    return count


def publish_youtube(queue_path: Path, dry_run: bool = False) -> int:
    """Publish YouTube posts from queue via Buffer."""
    files = list_posts_for_platform(queue_path, "youtube")
    if not files:
        log("skipped", "YouTube", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"youtube/{f.name}"
        data = parse_post_file(f)
        title = data["hook"] or "Video"
        description = data.get("body", data.get("text", ""))

        if dry_run:
            print(f"  [DRY-RUN] YouTube: {title[:80]}...")
            count += 1
            continue

        # YouTube posts via Buffer use title + description.
        # No video link from queue posts (content scripts, not actual videos).
        result = post_via_buffer([
            "--platform", "youtube",
            "--title", title[:300],
            "--text", description[:5000],
            "--now",
        ])

        if result:
            log("success", "YouTube", f"{rel_path}")
        else:
            log("failed", "YouTube", f"{rel_path}")
        count += 1

    return count


def publish_bluesky(queue_path: Path, dry_run: bool = False) -> int:
    """Publish Bluesky posts from queue via Buffer."""
    files = list_posts_for_platform(queue_path, "bluesky")
    if not files:
        log("skipped", "Bluesky", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"bluesky/{f.name}"
        data = parse_post_file(f)
        text = data["hook"] or data["text"]
        if not text:
            log("skipped", "Bluesky", f"{rel_path}: empty content")
            continue

        if dry_run:
            print(f"  [DRY-RUN] Bluesky: {text[:80]}...")
            count += 1
            continue

        # Bluesky posts via Buffer (text only, optionally with link)
        result = post_via_buffer(["--platform", "bluesky", "--text", text[:5000], "--now"])

        if result:
            log("success", "Bluesky", f"{rel_path}")
        else:
            log("failed", "Bluesky", f"{rel_path}")
        count += 1

    return count


def publish_reddit(queue_path: Path, dry_run: bool = False) -> int:
    """Log Reddit posts for manual posting via scheduled task."""
    files = list_posts_for_platform(queue_path, "reddit")
    if not files:
        log("skipped", "Reddit", "No content files")
        return 0

    count = 0
    for f in files:
        rel_path = f"reddit/{f.name}"
        if dry_run:
            data = parse_post_file(f)
            print(f"  [DRY-RUN] Reddit: {data['hook'][:80] if data['hook'] else f.name}...")
        log("queued", "Reddit", f"Ready to post: {rel_path}")
        count += 1

    return count


# ── Status Check ───────────────────────────────────────────────────────────────

def status_check(queue_path: Path) -> dict:
    """Check which posts in a queue have been published."""
    manifest = load_manifest(queue_path)
    if not manifest:
        return {"error": "No manifest found"}

    platforms = manifest.get("platforms", {})
    if not platforms:
        # Check filesystem directly
        platforms = {}
        for p in ["tiktok", "instagram", "pinterest", "x", "facebook",
                   "youtube", "bluesky", "reddit", "quora", "medium"]:
            files = list_posts_for_platform(queue_path, p)
            if files:
                platforms[p] = [{"file": f"{p}/{f.name}", "category": "unknown"}
                                for f in files]

    results = {}
    for platform, entries in platforms.items():
        posted = 0
        total = len(entries)
        for entry in entries:
            file_path = entry.get("file", "")
            if not file_path:
                total -= 1
                continue
            # Check the publish log
            if PUBLISH_LOG.exists():
                for line in PUBLISH_LOG.read_text(encoding="utf-8").strip().split("\n"):
                    if not line.strip():
                        continue
                    try:
                        e = json.loads(line)
                        if e.get("file") == file_path and e.get("platform") == platform:
                            if e.get("status") == "success":
                                posted += 1
                    except json.JSONDecodeError:
                        continue

        results[platform] = {
            "total": total,
            "posted": posted,
            "pending": total - posted,
        }

    return results


# ═══════════════════════════════════════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Campaign Publisher — publish a campaign across all platforms"
    )
    parser.add_argument("--day", type=int, default=None,
                        help="Day number to publish (default: latest)")
    parser.add_argument("--campaign-id", type=str, default=None,
                        help="Campaign ID to publish (overrides --day)")
    parser.add_argument("--platform", type=str, default=None,
                        choices=["tiktok", "instagram", "pinterest", "x",
                                  "facebook", "youtube", "bluesky", "reddit",
                                  "all"],
                        help="Single platform to publish (default: all)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would be posted without publishing")
    parser.add_argument("--status", action="store_true",
                        help="Check posting status instead of publishing")

    args = parser.parse_args()

    # Find queue
    queue_path: Optional[Path] = None

    if args.campaign_id:
        # Search for campaign in queue manifests
        for d in sorted(QUEUE_DIR.iterdir()):
            if d.is_dir() and d.name.startswith("DAY-"):
                manifest = load_manifest(d)
                if manifest and manifest.get("campaign_id") == args.campaign_id:
                    queue_path = d
                    break
        if not queue_path:
            print(f"[X] Campaign '{args.campaign_id}' not found in any queue.")
            sys.exit(1)
    else:
        queue_path = find_queue(args.day)

    if not queue_path:
        print("[X] No queue found to publish.")
        sys.exit(1)

    queue_name = queue_path.name
    print(f"\n{'='*60}")
    print(f"Campaign Publisher — {queue_name}")
    print(f"{'='*60}")

    manifest = load_manifest(queue_path)
    if manifest:
        print(f"Product:    {manifest.get('product_title', 'N/A')}")
        print(f"Topic:      {manifest.get('topic', 'N/A')}")
        print(f"Items:      {manifest.get('total_items', 'N/A')}")
        if manifest.get("campaign_id"):
            print(f"Campaign:   {manifest['campaign_id']}")
        print()

    # Status check mode
    if args.status:
        print("Publishing Status:")
        status = status_check(queue_path)
        total_pending = 0
        total_posted = 0
        for platform, info in sorted(status.items()):
            icon = "[OK]" if info["pending"] == 0 else "[PENDING]"
            print(f"  {icon} {platform:<12} {info['posted']}/{info['total']} posted"
                  f" ({info['pending']} pending)")
            total_posted += info["posted"]
            total_pending += info["pending"]
        print(f"\n  Total: {total_posted} posted, {total_pending} pending")
        return

    # Publish mode
    if args.dry_run:
        print("[DRY RUN MODE] No posts will be published.\n")

    platforms_to_publish = [
        "tiktok", "instagram", "pinterest",
        "x", "facebook",
        "youtube", "bluesky",
        "reddit",
    ]
    if args.platform and args.platform != "all":
        platforms_to_publish = [args.platform]

    results = {}
    for platform in platforms_to_publish:
        publisher_map = {
            "tiktok": publish_tiktok,
            "instagram": publish_instagram,
            "pinterest": publish_pinterest,
            "x": publish_x,
            "facebook": publish_facebook,
            "youtube": publish_youtube,
            "bluesky": publish_bluesky,
            "reddit": publish_reddit,
        }
        publisher = publisher_map.get(platform)
        if not publisher:
            print(f"  [SKIP] No publisher for {platform}")
            continue

        print(f"\n── {platform.upper()} ──")
        try:
            count = publisher(queue_path, dry_run=args.dry_run)
            results[platform] = count
        except Exception as exc:
            log("failed", platform, str(exc))
            results[platform] = 0

    # Summary
    print(f"\n{'='*60}")
    print("Summary:")
    total = sum(results.values())
    for platform, count in sorted(results.items()):
        print(f"  {platform:<12} {count} posts")
    print(f"  {'TOTAL':<12} {total} posts")
    if args.dry_run:
        print(f"\n[Dry run complete] Run without --dry-run to publish for real.")

    # Generate run log
    run_log = {
        "publisher_run": f"PUBLISH-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}",
        "queue": queue_name,
        "dry_run": args.dry_run,
        "results": results,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
    (LOG_DIR / f"campaign-publish-{datetime.now().strftime('%Y-%m-%d')}.jsonl").write_text(
        json.dumps(run_log) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    main()
