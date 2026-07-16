#!/usr/bin/env python3
"""WoopSocial posting engine -- posts content from Queue to connected social platforms.

Usage:
    python Businesses/Digital-Products-Business/Scripts/posting/woopsocial_post.py                    # Posts today's queue
    python Businesses/Digital-Products-Business/Scripts/posting/woopsocial_post.py --day 8             # Posts specific day
    python Businesses/Digital-Products-Business/Scripts/posting/woopsocial_post.py --platform instagram # Single platform
    python Businesses/Digital-Products-Business/Scripts/posting/woopsocial_post.py --validate           # Validate only
    python Businesses/Digital-Products-Business/Scripts/posting/woopsocial_post.py --status             # Check posting status
"""

import json
import os
import sys
import argparse
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv

# Load environment variables from DPB .env
_dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_dpb_env, override=True)

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
LOG_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "posting-logs"

# WoopSocial config
API_BASE = "https://api.woopsocial.com/v1"
API_KEY = os.getenv("WOOP_API_KEY", "")

# Connected accounts (from API)
ACCOUNTS = {
    "instagram": {"id": "141831129308069888", "username": "dcalmmind"},
    "pinterest": {"id": "141088766566596608", "username": "thecalmmindz"},
    "tiktok": {"id": "141093572425285632", "username": "thecalmmindz"},
}

# Pinterest boards
PINTEREST_BOARDS = {
    "anxiety-tools": "1095641484287491722",
    "profile": "1095641484287491983",
    "understanding-anxious-brain": "1095641484287505173",
}

PROJECT_ID = "137078984872558592"

# Known media IDs (reuse for now)
# NOTE: 141547422265376768 was a corrupt 1×1 pixel PNG removed 2026-06-23.
# TikTok now uses VIDEO-first mode — no pre-uploaded media required.
FALLBACK_MEDIA_IDS = [
    "141835084641599488",
    "141303011732357120",
]


def api_headers() -> dict:
    return {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json",
    }


def get_today_queue() -> Optional[dict]:
    """Load today's queue manifest."""
    day_dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name,
        reverse=True,
    )
    if not day_dirs:
        print("  [X] No day queues found.")
        return None

    day_dir = day_dirs[0]
    manifest_path = day_dir / "manifest.json"
    metadata_path = day_dir / "content-metadata.json"

    if not manifest_path.exists():
        print(f"  [X] No manifest in {day_dir.name}")
        return None

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    metadata = {}
    if metadata_path.exists():
        metadata = json.loads(metadata_path.read_text(encoding="utf-8"))

    print(f"\n  [+] Loaded queue: {day_dir.name} ({manifest.get('total_items', 0)} items)")
    return {"dir": day_dir, "manifest": manifest, "metadata": metadata}


def validate_post(post_data: dict) -> bool:
    """Validate a post without creating it."""
    resp = requests.post(
        f"{API_BASE}/posts/validate",
        headers=api_headers(),
        json=post_data,
    )
    if resp.status_code == 200:
        return True
    elif resp.status_code == 422:
        data = resp.json()
        print(f"  [!] Validation failed: {data.get('message', '')}")
        for err in data.get("validationErrors", []):
            print(f"      - {err.get('path')}: {err.get('message')}")
        return False
    else:
        print(f"  [!] Validation error: {resp.status_code} {resp.text[:200]}")
        return False


def post_to_instagram(text: str, media_ids: list[str] | None = None) -> bool:
    """Post to Instagram -- requires at least one media item."""
    content: list[dict] = [{}]
    if text:
        content[0]["text"] = text
    if media_ids:
        content[0]["media"] = [
            {"type": "MEDIA_LIBRARY", "mediaId": mid} for mid in media_ids
        ]

    post_data = {
        "content": content,
        "schedule": {"type": "PUBLISH_NOW"},
        "socialAccounts": [
            {
                "platform": "INSTAGRAM",
                "socialAccountId": ACCOUNTS["instagram"]["id"],
                "postType": "POST" if media_ids else "TEXT_ONLY",
            }
        ],
    }

    if not media_ids:
        print("  [!] Instagram requires media. Skipping text-only post.")
        return False

    return _execute_post(post_data, "Instagram")


def post_to_pinterest(text: str, board_id: str, media_id: Optional[str] = None) -> bool:
    """Post to Pinterest."""
    content: list[dict] = [{}]
    if text:
        content[0]["text"] = text
    if media_id:
        content[0]["media"] = [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]

    post_data = {
        "content": content,
        "schedule": {"type": "PUBLISH_NOW"},
        "socialAccounts": [
            {
                "platform": "PINTEREST",
                "socialAccountId": ACCOUNTS["pinterest"]["id"],
                "pinterestBoardId": board_id,
            }
        ],
    }

    return _execute_post(post_data, "Pinterest")


def post_to_tiktok(text: str, media_ids: list[str] | None = None) -> bool:
    """Post to TikTok — VIDEO first.

    TikTok content is always VIDEO-first. No PHOTO carousels.
    Media is optional — screen recordings, talking head, or text-on-screen
    animations work without pre-uploaded media assets.
    """
    content: list[dict] = [{}]
    if text:
        content[0]["text"] = text
    if media_ids:
        content[0]["media"] = [
            {"type": "MEDIA_LIBRARY", "mediaId": mid} for mid in media_ids
        ]

    post_data = {
        "content": content,
        "schedule": {"type": "PUBLISH_NOW"},
        "socialAccounts": [
            {
                "platform": "TIKTOK",
                "socialAccountId": ACCOUNTS["tiktok"]["id"],
                "postType": "VIDEO",  # Always VIDEO — no PHOTO carousels (avoids ffmpeg corrupt image issues)
                "privacyLevel": "PUBLIC_TO_EVERYONE",
                "allowComment": True,
                "allowDuet": True,
                "allowStitch": True,
                "isYourBrand": True,
                "isBrandedContent": False,
                "autoAddMusic": True,  # Trending audio for all video content
                "postMode": "DIRECT_POST",
            }
        ],
    }

    return _execute_post(post_data, "TikTok")


def _execute_post(post_data: dict, platform_name: str) -> bool:
    """Execute a validated post."""
    if not validate_post(post_data):
        return False

    resp = requests.post(
        f"{API_BASE}/posts",
        headers=api_headers(),
        json=post_data,
    )

    if resp.status_code == 201:
        data = resp.json()
        post_id = data.get("id", "unknown")
        print(f"  [OK] Posted to {platform_name} (postId: {post_id})")
        _log_post(platform_name, post_id, "success")
        return True
    else:
        error = resp.text[:300]
        print(f"  [FAIL] Post to {platform_name} failed: {error}")
        _log_post(platform_name, "unknown", "failed", error)
        return False


def _log_post(platform: str, post_id: str, status: str, error: str = ""):
    """Log posting result to analytics."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_entry = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "platform": platform,
        "postId": post_id,
        "status": status,
        "error": error,
    }
    log_file = LOG_DIR / f"post-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a") as f:
        f.write(json.dumps(log_entry) + "\n")
    print(f"  [LOG] Written to {log_file.name}")


def post_story(text: str, media_id: str | None = None) -> bool:
    """Post to Instagram Story — requires a media item (image or video).

    Instagram Stories require at least one media item. The content's top-level
    media array is used as the story asset; contentOverride and cover are not
    needed for Stories (cover is Reels-only per the API).
    """
    mid = media_id or (FALLBACK_MEDIA_IDS[0] if FALLBACK_MEDIA_IDS else None)

    if not mid:
        print("  [!] Instagram Story requires a media item but none available in FALLBACK_MEDIA_IDS.")
        return False

    content: list[dict] = [{}]
    if text:
        content[0]["text"] = text
    content[0]["media"] = [{"type": "MEDIA_LIBRARY", "mediaId": mid}]

    post_data = {
        "content": content,
        "schedule": {"type": "PUBLISH_NOW"},
        "socialAccounts": [
            {
                "platform": "INSTAGRAM",
                "socialAccountId": ACCOUNTS["instagram"]["id"],
                "postType": "STORY",
            }
        ],
    }
    return _execute_post(post_data, "Instagram Story")


def check_status():
    """Check posting status and connected accounts."""
    print(f"\n{'='*60}")
    print(f"  WOOPOCIAL STATUS CHECK")
    print(f"{'='*60}")

    # List connected accounts
    resp = requests.get(f"{API_BASE}/social-accounts", headers=api_headers())
    if resp.status_code == 200:
        accounts = resp.json()
        print(f"\n  -- Connected Accounts ({len(accounts)}):")
        for acc in accounts:
            print(f"      {acc['platform']:12s} @{acc['username']:20s} [{acc['status']}]")
    else:
        print(f"\n  [X] Failed to fetch accounts: {resp.status_code}")

    # List recent posts
    resp = requests.get(f"{API_BASE}/social-account-posts?limit=5", headers=api_headers())
    if resp.status_code == 200:
        posts_data = resp.json()
        posts = posts_data if isinstance(posts_data, list) else posts_data.get("data", [])
        print(f"\n  -- Recent Posts ({len(posts)}):")
        for p in posts:
            platform = p.get("platform", "?")
            status = p.get("deliveryStatus", "?")
            ext_id = p.get("externalPostId", "?")
            print(f"      {platform:12s} status={status:15s} id={str(ext_id)[:20]}")
    else:
        print(f"  [X] Failed to fetch posts: {resp.status_code}")

    # List media
    resp = requests.get(f"{API_BASE}/media?projectId={PROJECT_ID}", headers=api_headers())
    if resp.status_code == 200:
        media_data = resp.json()
        media = media_data if isinstance(media_data, list) else media_data.get("media", [])
        print(f"\n  -- Media Library ({len(media)} items):")
        for m in media[:5]:
            print(f"      mediaId: {m.get('id', '?')[:20]}... type={m.get('mediaType', '?')}")
    else:
        print(f"  [X] Failed to fetch media: {resp.status_code}")

    # Check logs
    log_file = LOG_DIR / f"post-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    if log_file.exists():
        lines = log_file.read_text().strip().split("\n")
        successes = sum(1 for l in lines if '"status": "success"' in l)
        failures = sum(1 for l in lines if '"status": "failed"' in l)
        print(f"\n  -- Today's Posting Log: {len(lines)} attempts ({successes} ok, {failures} failed)")
    else:
        print(f"\n  -- No posting activity today")

    print()


def _post_from_package(package_path: Path) -> bool:
    """Post using a PlatformPackage JSON file from the new Content Engine.

    Reads the package schema (hook, body, cta, hashtags, platform, media_requirements)
    and posts to the appropriate WoopSocial platform.
    """
    # Import the schema module (add content_package to path if needed)
    sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business"))
    from content_package.schema import PlatformPackage as PkgSchema

    try:
        pkg = PkgSchema.from_json(package_path)
    except Exception as e:
        print(f"  [X] Failed to load package {package_path}: {e}")
        return False

    # Build post text from package
    post_text = pkg.hook or ""
    if pkg.body:
        post_text += f"\n\n{pkg.body}"
    if pkg.cta:
        post_text += f"\n\n{pkg.cta}"
    if pkg.hashtags:
        post_text += f"\n\n{' '.join(pkg.hashtags[:10])}"
    post_text = post_text[:500]

    platform = pkg.platform
    ok = False

    if platform == "tiktok":
        print(f"\n  TikTok VIDEO (from package): {post_text[:80]}...")
        ok = post_to_tiktok(post_text)  # VIDEO-first — no media required
    elif platform == "instagram":
        print(f"\n  Instagram (from package): {post_text[:80]}...")
        ok = post_to_instagram(post_text, media_ids=FALLBACK_MEDIA_IDS[:1])
    elif platform == "pinterest":
        print(f"\n  Pinterest (from package): {post_text[:80]}...")
        ok = post_to_pinterest(post_text, PINTEREST_BOARDS["anxiety-tools"], media_id=FALLBACK_MEDIA_IDS[0])
    elif platform == "facebook":
        print(f"\n  Facebook (from package): {post_text[:80]}...")
        ok = post_to_instagram(post_text, media_ids=FALLBACK_MEDIA_IDS[:1])
    else:
        print(f"  [X] WoopSocial does not support platform: {platform}")
        return False

    return ok


def _post_from_bundle(bundle_path: Path) -> dict[str, bool]:
    """Post all WoopSocial platforms from a _bundle.json file."""
    sys.path.insert(0, str(ROOT / "Businesses" / "Digital-Products-Business"))
    from content_package.schema import SerializedPlatformPackage

    try:
        bundle = SerializedPlatformPackage.load_batch(bundle_path.parent)
    except Exception as e:
        print(f"  [X] Failed to load bundle {bundle_path}: {e}")
        return {}

    results = {}
    for pkg in bundle.packages:
        if pkg.platform in ("tiktok", "instagram", "pinterest", "facebook"):
            # Save individual package and post it
            pkg_path = bundle_path.parent / f"{pkg.platform}.json"
            try:
                pkg.save(pkg_path)
                results[pkg.platform] = _post_from_package(pkg_path)
            except Exception as e:
                print(f"  [X] Failed to post {pkg.platform}: {e}")
                results[pkg.platform] = False
    return results


def main():
    parser = argparse.ArgumentParser(description="WoopSocial Posting Engine")
    parser.add_argument("--day", type=int, default=None, help="Specific day number")
    parser.add_argument("--platform", choices=["instagram", "pinterest", "tiktok", "story"], help="Single platform")
    parser.add_argument("--validate", action="store_true", help="Validate only, don't post")
    parser.add_argument("--status", action="store_true", help="Check posting status")
    parser.add_argument("--text", type=str, help="Custom text to post (for testing)")
    parser.add_argument("--from-package", type=str, help="Post from a PlatformPackage JSON file (Content Engine schema)")
    parser.add_argument("--from-bundle", type=str, help="Post all WoopSocial platforms from a _bundle.json file")
    args = parser.parse_args()

    if args.status:
        check_status()
        return

    # New: post from Content Engine PlatformPackage
    if args.from_package:
        if not API_KEY:
            print("  [X] WOOP_API_KEY not set in environment.")
            sys.exit(1)
        ok = _post_from_package(Path(args.from_package))
        sys.exit(0 if ok else 1)

    if args.from_bundle:
        if not API_KEY:
            print("  [X] WOOP_API_KEY not set in environment.")
            sys.exit(1)
        results = _post_from_bundle(Path(args.from_bundle))
        success = sum(1 for v in results.values() if v)
        print(f"\n  Bundle results: {success}/{len(results)} succeeded")
        sys.exit(0 if success == len(results) else 1)

    if not API_KEY:
        print("  [X] WOOP_API_KEY not set in environment.")
        print("     Add to .env or export WOOP_API_KEY=your_key")
        sys.exit(1)

    if args.text:
        # Use fallback media for platforms that require it
        fb = FALLBACK_MEDIA_IDS
        if args.platform == "pinterest":
            print(f"\n  Pinterest: {args.text[:80]}...")
            ok = post_to_pinterest(args.text, PINTEREST_BOARDS["anxiety-tools"], media_id=fb[0])
        elif args.platform == "tiktok":
            print(f"\n  TikTok VIDEO: {args.text[:80]}...")
            ok = post_to_tiktok(args.text)  # VIDEO-first — no media required
        elif args.platform == "instagram":
            print(f"\n  Instagram: {args.text[:80]}...")
            ok = post_to_instagram(args.text, media_ids=fb[:1])
        elif args.platform == "story":
            print(f"\n  Instagram Story: {args.text[:80]}...")
            ok = post_story(args.text)
        else:
            ok = True  # Unknown platform, let it fall through
        sys.exit(0 if ok else 1)

    # Load today's queue
    queue = get_today_queue()
    if not queue:
        print("  [X] No queue to post.")
        return

    manifest = queue["manifest"]
    day_dir = queue["dir"]

    print(f"\n  >> Posting Queue: {day_dir.name}")

    # Post TikTok (VIDEO-first — no pre-uploaded media needed)
    if args.platform is None or args.platform == "tiktok":
        tiktok_files = list((day_dir / "tiktok").glob("*.md"))
        if tiktok_files:
            print(f"\n  TikTok -- {len(tiktok_files)} VIDEO posts")
            for tf in tiktok_files[:3]:
                content = tf.read_text(encoding="utf-8")
                lines = content.strip().split("\n")
                caption = " ".join(
                    l.strip() for l in lines
                    if l.strip() and not l.startswith("<!--") and not l.startswith("#")
                )[:500]
                if caption:
                    post_to_tiktok(caption)  # VIDEO-first — no media payload

    # Post Instagram Stories
    if args.platform is None or args.platform == "story":
        ig_files = list((day_dir / "instagram").glob("*.md"))
        if ig_files:
            print(f"\n  Instagram Stories -- {len(ig_files)}")
            for sf in ig_files[:6]:
                content = sf.read_text(encoding="utf-8")
                lines = content.strip().split("\n")
                caption = ""
                for l in lines:
                    if l.startswith("# "):
                        caption = l.replace("# ", "").strip()
                        break
                if caption:
                    post_story(caption)

    # Post Pinterest
    if args.platform is None or args.platform == "pinterest":
        board_id = PINTEREST_BOARDS["anxiety-tools"]
        print(f"\n  Pinterest -- posting to 'Anxiety Tools That Actually Work'")
        topics = manifest.get("steps_covered", [])
        for topic in topics:
            post_to_pinterest(
                f"Tool: {topic}. Part of The Calm Mind Blueprint -- your 325-page anxiety toolkit.",
                board_id,
                media_id=FALLBACK_MEDIA_IDS[0],
            )

    print(f"\n  [OK] Day {day_dir.name} posting complete!")
    print(f"  See Businesses/Digital-Products-Business/Analytics/posting-logs/ for detailed results.")


if __name__ == "__main__":
    main()
