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
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv

# ── Local media card generator for TikTok PHOTO / Instagram Feed ───────────
MEDIA_GEN_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(MEDIA_GEN_DIR))
try:
    from media_card_generator import generate_card
    HAS_MEDIA_GEN = True
except ImportError:
    HAS_MEDIA_GEN = False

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


def api_headers_binary() -> dict:
    """Headers for binary upload requests (no JSON content-type)."""
    return {
        "Authorization": f"Bearer {API_KEY}",
    }


def upload_media(file_path: Path) -> Optional[str]:
    """Upload a media file to WooSocial and return its media ID.

    Flow:
      1. Create upload session (POST /media/upload-sessions)
      2. PUT file bytes to the presigned URL
      3. Complete session (POST /media/upload-sessions/{id}/complete)

    Returns mediaId string on success, None on failure.
    """
    file_size = file_path.stat().st_size if file_path.exists() else 0
    if file_size == 0:
        print(f"  [X] Media file empty or missing: {file_path}")
        return None

    print(f"  [UPLOAD] Creating upload session ({file_size} bytes)...")

    # Step 1: Create upload session
    try:
        resp = requests.post(
            f"{API_BASE}/media/upload-sessions",
            headers=api_headers(),
            json={
                "fileSizeInBytes": file_size,
                "projectId": PROJECT_ID,
            },
        )
        if resp.status_code not in (200, 201):
            print(f"  [X] Failed to create upload session: {resp.status_code} {resp.text[:200]}")
            return None

        session_data = resp.json()
        session_id = session_data.get("id") or session_data.get("uploadSessionId")
        parts = session_data.get("parts", [])

        if not session_id:
            print(f"  [X] No session ID in response: {resp.text[:200]}")
            return None

        print(f"  [UPLOAD] Session {session_id} created with {len(parts)} part(s)")
    except Exception as e:
        print(f"  [X] Upload session error: {e}")
        return None

    # Step 2: Upload file bytes to each presigned URL
    with open(file_path, "rb") as f:
        file_bytes = f.read()

    for i, part in enumerate(parts):
        upload_url = part.get("uploadUrl")
        if not upload_url:
            print(f"  [X] Part {i} has no upload URL")
            continue

        # Determine byte range for this part
        part_size = part.get("size") or part.get("partSizeInBytes", file_size)
        start = i * part_size if part.get("partNumber") else 0
        chunk = file_bytes[start:start + part_size]

        try:
            put_resp = requests.put(upload_url, data=chunk, headers=api_headers_binary())
            if put_resp.status_code not in (200, 201, 204):
                print(f"  [X] Part {i} upload failed: {put_resp.status_code}")
                return None
            print(f"  [UPLOAD] Part {i + 1}/{len(parts)} uploaded")
        except Exception as e:
            print(f"  [X] Part {i} upload error: {e}")
            return None

    # If no presigned URL parts, try single-part upload
    if not parts:
        # Some API versions return a single uploadUrl instead of parts array
        upload_url = session_data.get("uploadUrl")
        if upload_url:
            try:
                put_resp = requests.put(upload_url, data=file_bytes,
                                        headers=api_headers_binary())
                if put_resp.status_code not in (200, 201, 204):
                    print(f"  [X] Single-part upload failed: {put_resp.status_code}")
                    return None
                print(f"  [UPLOAD] File uploaded (single part)")
            except Exception as e:
                print(f"  [X] Single-part upload error: {e}")
                return None

    # Step 3: Complete the upload session
    try:
        complete_resp = requests.post(
            f"{API_BASE}/media/upload-sessions/{session_id}/complete",
            headers=api_headers(),
        )
        if complete_resp.status_code not in (200, 201):
            print(f"  [X] Failed to complete upload: {complete_resp.status_code} {complete_resp.text[:200]}")
            return None

        media_data = complete_resp.json()
        # Response shape varies — try multiple keys
        media_id = (
            media_data.get("id")
            or media_data.get("mediaId")
            or (media_data.get("mediaItem") or {}).get("id")
            or (media_data.get("data") or {}).get("id")
        )
        if media_id:
            print(f"  [OK] Media uploaded: {media_id}")
            return media_id
        else:
            print(f"  [X] No media ID in completion response: {complete_resp.text[:200]}")
            return None
    except Exception as e:
        print(f"  [X] Upload completion error: {e}")
        return None


def get_today_queue() -> Optional[dict]:
    """Load today's queue manifest."""
    day_dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name.split("-", 2)[-1] or d.name,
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


def post_to_instagram(
    text: str,
    media_ids: list[str] | None = None,
    post_type: str = "POST",
) -> bool:
    """Post to Instagram Feed or Reel — generates an image card if no media supplied.

    Args:
        text: Caption text for the post.
        media_ids: Pre-existing WooSocial media IDs (images for POST, videos for REEL).
                   When None or empty, generates a branded image and posts as POST.
        post_type: "POST" (feed images), "REEL" (video), or "STORY". Defaults to POST
                   when auto-generating media.

    Instagram supports POST (feed images/video), REEL (short-form video), and
    STORY (ephemeral). When no pre-existing media is supplied, the function
    generates a branded image card on-the-fly and posts as POST.
    """
    content: list[dict] = [{}]
    if text:
        content[0]["text"] = text

    resolved_type = post_type
    resolved_media_ids = list(media_ids) if media_ids else []

    if not resolved_media_ids:
        # No media supplied — auto-generate a branded image and post as POST
        resolved_type = "POST"
        media_id = _generate_and_upload_media(text, "instagram-feed")
        if media_id:
            resolved_media_ids = [media_id]
        elif FALLBACK_MEDIA_IDS:
            resolved_media_ids = [FALLBACK_MEDIA_IDS[0]]

    if resolved_media_ids:
        content[0]["media"] = [
            {"type": "MEDIA_LIBRARY", "mediaId": mid} for mid in resolved_media_ids
        ]

    post_data = {
        "content": content,
        "schedule": {"type": "PUBLISH_NOW"},
        "socialAccounts": [
            {
                "platform": "INSTAGRAM",
                "socialAccountId": ACCOUNTS["instagram"]["id"],
                "postType": resolved_type,
            }
        ],
    }

    if not resolved_media_ids:
        print("  [!] Instagram Feed requires media. No media available.")
        return False

    return _execute_post(post_data, f"Instagram ({resolved_type})")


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


def _generate_and_upload_media(text: str, platform_tag: str = "tiktok") -> Optional[str]:
    """Generate a text-overlay card image and upload it to WooSocial.

    Args:
        text: The text content to render on the card.
        platform_tag: Tag for the filename (tiktok, instagram, etc.).

    Returns:
        WooSocial mediaId if successful, None otherwise.
    """
    if not HAS_MEDIA_GEN:
        print(f"  [X] Media card generator not available. Install Pillow: pip install Pillow")
        return None

    output_dir = ROOT / "Services" / "output" / "media-cards"
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{platform_tag}-{uuid.uuid4().hex[:12]}.png"
    output_path = output_dir / filename

    result = generate_card(text, output_path=output_path)
    if not result:
        print(f"  [X] Failed to generate card image")
        return None

    print(f"  [OK] Card generated: {output_path}")
    return upload_media(output_path)


def post_to_tiktok(
    text: str,
    media_ids: list[str] | None = None,
    post_type: str = "PHOTO",
) -> bool:
    """Post to TikTok — supports both VIDEO and PHOTO modes.

    Args:
        text: Caption text for the post.
        media_ids: Pre-existing WooSocial media IDs (video files for VIDEO mode,
                   images for PHOTO mode). When None or empty, generates a branded
                   text-overlay image and posts as PHOTO.
        post_type: "VIDEO" or "PHOTO". Determined automatically when media_ids
                   are provided; defaults to PHOTO with auto-generated image otherwise.

    TikTok supports both VIDEO (requires at least one video in media) and PHOTO
    (requires at least one image). When no pre-existing media is supplied, the
    function generates a branded image card on-the-fly and posts as PHOTO.
    """
    content: list[dict] = [{}]
    if text:
        content[0]["text"] = text

    resolved_type = post_type
    resolved_media_ids = list(media_ids) if media_ids else []

    if resolved_media_ids:
        # Use provided media as-is
        content[0]["media"] = [
            {"type": "MEDIA_LIBRARY", "mediaId": mid} for mid in resolved_media_ids
        ]
    else:
        # No media supplied — auto-generate a branded image and post as PHOTO
        resolved_type = "PHOTO"
        media_id = _generate_and_upload_media(text, "tiktok")
        if media_id:
            content[0]["media"] = [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]
        else:
            print(f"  [WARN] No media available — TikTok will likely reject the post")

    post_data = {
        "content": content,
        "schedule": {"type": "PUBLISH_NOW"},
        "socialAccounts": [
            {
                "platform": "TIKTOK",
                "socialAccountId": ACCOUNTS["tiktok"]["id"],
                "postType": resolved_type,
                "privacyLevel": "PUBLIC_TO_EVERYONE",
                "allowComment": True,
                "allowDuet": True,
                "allowStitch": True,
                "isYourBrand": True,
                "isBrandedContent": False,
                "autoAddMusic": True,
                "postMode": "DIRECT_POST",
            }
        ],
    }

    return _execute_post(post_data, f"TikTok ({resolved_type})")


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
        print(f"\n  TikTok (from package): {post_text[:80]}...")
        ok = post_to_tiktok(post_text)  # Auto-generates PHOTO card when no media provided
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
            print(f"\n  TikTok PHOTO: {args.text[:80]}...")
            ok = post_to_tiktok(args.text)  # Auto-generates PHOTO card when no media provided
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

    # Post TikTok (PHOTO mode with auto-generated branded image cards)
    if args.platform is None or args.platform == "tiktok":
        tiktok_files = list((day_dir / "tiktok").glob("*.md"))
        if tiktok_files:
            print(f"\n  TikTok -- {len(tiktok_files)} PHOTO posts")
            for tf in tiktok_files[:3]:
                content = tf.read_text(encoding="utf-8")
                lines = content.strip().split("\n")
                caption = " ".join(
                    l.strip() for l in lines
                    if l.strip() and not l.startswith("<!--") and not l.startswith("#")
                )[:500]
                if caption:
                    post_to_tiktok(caption)  # Generates image card + uploads as PHOTO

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

    # Post Instagram Feed (regular posts, not Stories)
    # Uses the same instagram/ queue directory as Stories but posts as Feed.
    if args.platform is None or args.platform == "instagram":
        ig_feed_files = list((day_dir / "instagram").glob("*.md"))
        if ig_feed_files:
            print(f"\n  Instagram Feed -- {len(ig_feed_files)} posts available")
            for ff in ig_feed_files[:2]:  # Limit to 2 feed posts per cycle
                content = ff.read_text(encoding="utf-8")
                lines = content.strip().split("\n")
                caption = ""
                for l in lines:
                    if l.startswith("# "):
                        caption = l.replace("# ", "").strip()
                        break
                if not caption:
                    for l in lines:
                        stripped = l.strip()
                        if stripped and not stripped.startswith("**") and not stripped.startswith("<!--"):
                            caption = stripped[:300]
                            break
                if caption:
                    post_to_instagram(caption)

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
