"""Business-OS Distribution Engine -- Auto-posts content to social platforms.

Called by orchestrator.py Phase 4, or standalone:
  python distribution.py                     # Post today's scheduled content
  python distribution.py --day 1             # Post specific day's content
  python distribution.py --platform tiktok   # Post to specific platform only
  python distribution.py --check             # Check what's queued to post
  python distribution.py --dry-run           # Show what would post, don't actually post
"""

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parent.parent.parent.parent
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
TRACKER_SCRIPT = ROOT / "Systems" / "Execution-Engine" / "tracker.py"
POST_LOG = ROOT / "Tracking" / "post-log.csv"

# Platforms WooSocial MCP supports
WOOSOCIAL_PLATFORMS = [
    "instagram", "tiktok", "twitter", "linkedin",
    "facebook", "youtube", "pinterest",
]

# Platforms needing manual post (no MCP available yet)
MANUAL_PLATFORMS = ["reddit", "quora", "medium", "bluesky"]

# Cache for WooSocial data (loaded once)
_social_accounts_cache = None
_pinterest_boards_cache = {}
_media_upload_cache = {}


def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")


def get_woosocial_client():
    """Get a fresh WooSocial MCP client."""
    sys.path.insert(0, str(ROOT / "Systems" / "Execution-Engine"))
    from mcp_client import woosocial, load_env
    load_env()
    return woosocial()


def load_social_accounts() -> list:
    """Load and cache social accounts from WooSocial."""
    global _social_accounts_cache
    if _social_accounts_cache is not None:
        return _social_accounts_cache

    try:
        client = get_woosocial_client()
        result = client.call_tool("social_accounts_list", {})
        if result.get("success"):
            raw = result.get("text", "[]")
            try:
                accounts = json.loads(raw) if isinstance(raw, str) else raw
            except json.JSONDecodeError:
                accounts = []
            _social_accounts_cache = accounts
            log(f"  Loaded {len(accounts)} connected social accounts")
            return accounts
        else:
            log(f"  [WARN] Failed to load social accounts: {result.get('error')}")
            return []
    except Exception as e:
        log(f"  [WARN] Error loading social accounts: {e}")
        return []


def get_platform_account(platform: str) -> Optional[dict]:
    """Find the connected social account for a given platform."""
    accounts = load_social_accounts()
    platform_upper = platform.upper()
    for acc in accounts:
        if acc.get("platform", "").upper() == platform_upper:
            return acc
    return None


def get_pinterest_boards(social_account_id: str) -> list:
    """Get Pinterest boards for a social account. Cached."""
    if social_account_id in _pinterest_boards_cache:
        return _pinterest_boards_cache[social_account_id]

    try:
        client = get_woosocial_client()
        result = client.call_tool("social_accounts_get_platform_inputs", {
            "socialAccountId": social_account_id,
        })
        if result.get("success"):
            data = result.get("data", {})
            inputs = data.get("platformSpecificInputs", {})
            boards = inputs.get("boards", [])
            _pinterest_boards_cache[social_account_id] = boards
            return boards
    except Exception as e:
        log(f"  [WARN] Error loading Pinterest boards: {e}")
    return []


def upload_media(file_path: str, project_id: str = "137078984872558592") -> Optional[str]:
    """Upload a file to WooSocial media library. Returns mediaId or None."""
    file_path = str(file_path)
    if file_path in _media_upload_cache:
        return _media_upload_cache[file_path]

    if not os.path.isfile(file_path):
        log(f"    [WARN] File not found: {file_path}")
        return None

    file_size = os.path.getsize(file_path)
    file_name = os.path.basename(file_path)
    ext = Path(file_name).suffix.lower()
    mime_map = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
                ".gif": "image/gif", ".mp4": "video/mp4"}
    mime_type = mime_map.get(ext, "application/octet-stream")

    try:
        client = get_woosocial_client()

        # Step 1: Create upload session
        log(f"    Creating upload session for {file_name}...")
        result = client.call_tool("media_uploads_create_session", {
            "fileSizeInBytes": file_size,
            "projectId": project_id,
        })
        if not result.get("success"):
            log(f"    [WARN] Upload session failed: {result.get('error')}")
            return None

        session_data = result.get("data", {})
        upload_session_id = session_data.get("uploadSessionId")
        parts = session_data.get("parts", [])
        if not upload_session_id or not parts:
            log(f"    [WARN] Invalid upload session response")
            return None

        # Step 2: Upload file content to presigned URL
        part = parts[0]
        upload_url = part.get("uploadUrl")
        log(f"    Uploading to CDN...")
        with open(file_path, "rb") as f:
            file_data = f.read()

        import urllib.request
        req = urllib.request.Request(upload_url, data=file_data, method="PUT")
        req.add_header("Content-Type", mime_type)
        with urllib.request.urlopen(req, timeout=60) as resp:
            if resp.status != 200:
                log(f"    [WARN] Upload failed: HTTP {resp.status}")
                return None

        # Step 3: Complete upload session
        log(f"    Completing upload session...")
        result = client.call_tool("media_uploads_complete_session", {
            "uploadSessionId": upload_session_id,
        })
        if not result.get("success"):
            log(f"    [WARN] Complete session failed: {result.get('error')}")
            return None

        media_id = result.get("data", {}).get("mediaId")
        if media_id:
            _media_upload_cache[file_path] = media_id
            log(f"    Media uploaded: {media_id}")
            return media_id
    except Exception as e:
        log(f"    [WARN] Media upload error: {e}")

    return None


# --- Content Discovery ---

def find_content_for_today() -> list:
    """Find all content queued for today across all day directories."""
    day_dirs = sorted(
        [d for d in QUEUE_DIR.iterdir() if d.is_dir() and (d.name.startswith("day-") or d.name.startswith("DAY-"))]
    )
    if not day_dirs:
        log("  No day directories found in Queue/")
        return []

    content_items = []
    for day_dir in day_dirs:
        manifest = day_dir / "manifest.json"
        if not manifest.exists():
            continue
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            for platform, items in data.get("platforms", {}).items():
                for item in items:
                    # Support both string-item and dict-item formats
                    if isinstance(item, str):
                        file_path = day_dir / item
                        category = "education"
                    elif isinstance(item, dict):
                        file_path = day_dir / item["file"]
                        category = item.get("category", "education")
                    else:
                        continue
                    content_items.append({
                        "platform": platform,
                        "file": file_path,
                        "category": category,
                        "day": day_dir.name,
                        "posted": False,
                    })
        except (json.JSONDecodeError, KeyError) as e:
            log(f"  [!] Error reading {manifest.name}: {e}")

    return content_items


def filter_by_platform(items: list, platform: str = None) -> list:
    """Filter content items by platform."""
    if not platform:
        return items
    platform_lower = platform.lower()
    return [i for i in items if i["platform"].lower() == platform_lower]


def get_auto_postable(items: list) -> list:
    """Get items that can be auto-posted (WooSocial-supported platforms)."""
    return [i for i in items if i["platform"].lower() in WOOSOCIAL_PLATFORMS]


def get_manual_items(items: list) -> list:
    """Get items that need manual posting."""
    return [i for i in items if i["platform"].lower() in MANUAL_PLATFORMS]


def read_content_text(file_path: Path, max_chars: int = 2000) -> str:
    """Read content from a file, truncate if needed."""
    if not file_path.exists():
        log(f"    [WARN] File not found: {file_path}")
        return ""
    try:
        text = file_path.read_text(encoding="utf-8")
        return text[:max_chars]
    except Exception as e:
        log(f"    [WARN] Error reading {file_path}: {e}")
        return ""


def is_already_posted(platform: str, content_hash: str) -> bool:
    """Check if similar content was already posted (dedup)."""
    if not POST_LOG.exists():
        return False
    try:
        now = datetime.now()
        today = now.strftime("%Y-%m-%d")
        with open(POST_LOG, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get("platform") == platform and row.get("date") == today:
                    existing_preview = row.get("content_preview", "")
                    if existing_preview and content_hash.startswith(existing_preview[:30]):
                        return True
    except Exception:
        pass
    return False


def log_post(platform: str, content_type: str, preview: str, status: str = "auto-posted"):
    """Log a posted item using the tracker."""
    try:
        subprocess.run(
            [sys.executable, str(TRACKER_SCRIPT)],
            capture_output=True, text=True, timeout=30
        )
    except Exception as e:
        log(f"    [WARN] Tracker error: {e}")


# --- Platform-specific posting logic ---

def post_via_woosocial(platform: str, content_text: str,
                       image_path: str = None) -> dict:
    """Post content via WooSocial MCP.

    Handles:
      - Automatic social account lookup by platform
      - Pinterest board selection (chooses first available board)
      - Media upload for platforms that require images
      - Platform-specific parameters

    Returns dict with success/error info.
    """
    platform_lower = platform.lower()

    # Look up the social account
    account = get_platform_account(platform_lower)
    if not account:
        return {"success": False,
                "error": f"No connected {platform} account found on WooSocial"}

    social_account_id = account.get("id")
    platform_upper = account.get("platform", platform).upper()

    # Build content item
    content_item = {"text": content_text}

    # Handle media for platforms that need images
    needs_image = platform_upper in ("PINTEREST", "INSTAGRAM", "FACEBOOK")
    if needs_image and image_path:
        log(f"    Uploading media for {platform}...")
        media_id = upload_media(image_path)
        if media_id:
            content_item["media"] = [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]
        else:
            log(f"    [WARN] Could not upload media for {platform}")

    # Build social account config
    social_account = {
        "socialAccountId": social_account_id,
        "platform": platform_upper,
    }

    # Platform-specific parameters
    if platform_upper == "PINTEREST":
        boards = get_pinterest_boards(social_account_id)
        if boards:
            # Use the first board (most relevant)
            social_account["pinterestBoardId"] = boards[0]["id"]
        else:
            return {"success": False,
                    "error": "No Pinterest boards found for this account"}
    elif platform_upper == "TIKTOK":
        social_account.update({
            "postType": "VIDEO",
            "privacyLevel": "PUBLIC_TO_EVERYONE",
            "allowComment": True,
            "allowDuet": True,
            "allowStitch": True,
            "isYourBrand": True,
            "isBrandedContent": False,
            "autoAddMusic": False,
        })
    elif platform_upper == "INSTAGRAM":
        social_account["postType"] = "CAROUSEL"
    elif platform_upper == "YOUTUBE":
        social_account.update({
            "title": content_text[:100],
            "privacy": "PUBLIC",
            "madeForKids": False,
        })

    # Call WooSocial MCP
    try:
        client = get_woosocial_client()
        result = client.call_tool("posts_create", {
            "content": [content_item],
            "schedule": {"type": "PUBLISH_NOW"},
            "socialAccounts": [social_account],
        })
        return result
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Main Execution ---

def run_distribution(dry_run: bool = False, platform: str = None, max_posts: int = 10):
    """Run the distribution cycle."""
    log("=" * 60)
    log("DISTRIBUTION ENGINE")
    log(f"Dry run: {'[YES]' if dry_run else '[NO]'} | Platform filter: {platform or 'all'}")
    log("=" * 60)

    # Find content
    all_content = find_content_for_today()
    if not all_content:
        log("No content found in queue.")
        return {"status": "empty", "posted": 0}

    # Filter by platform
    content = filter_by_platform(all_content, platform)
    if not content:
        log(f"No content for platform: {platform}")
        return {"status": "empty", "posted": 0}

    auto = get_auto_postable(content)
    manual = get_manual_items(content)

    log(f"\nContent found: {len(content)} items")
    log(f"  Auto-postable (WooSocial): {len(auto)}")
    log(f"  Manual (review needed):    {len(manual)}")

    # Show content breakdown
    platform_counts = {}
    for item in content:
        p = item["platform"]
        platform_counts[p] = platform_counts.get(p, 0) + 1
    log(f"\n  Per platform:")
    for p, c in sorted(platform_counts.items()):
        flag = "[AUTO]" if p.lower() in WOOSOCIAL_PLATFORMS else "[MANUAL]"
        log(f"    {flag} {p}: {c} items")

    if dry_run:
        log("\n[TEST] DRY RUN -- No posts will be sent.")
        log("Would post:")
        for item in auto[:max_posts]:
            log(f"  -> {item['platform']}: {item['file'].name}")
        return {"status": "dry_run", "would_post": len(auto), "manual": len(manual)}

    # Auto-post
    posted_count = 0
    failed_count = 0

    if auto:
        log(f"\n{'--'*20}")
        log("AUTO-POSTING...")
        log(f"{'--'*20}")

        for item in auto[:max_posts]:
            platform = item["platform"]
            content_text = read_content_text(item["file"])

            if not content_text:
                continue

            # Check dedup
            if is_already_posted(platform, content_text[:50]):
                log(f"  [SKIP] {platform}: already posted (dedup)")
                continue

            # Post
            log(f"  Posting to {platform}...")
            result = post_via_woosocial(platform, content_text)

            if result.get("success"):
                posted_count += 1
                post_id = result.get("data", {}).get("id", "unknown")
                log(f"    [OK] Posted to {platform} (post ID: {post_id})")
            else:
                failed_count += 1
                err = result.get("error", "unknown error")
                log(f"    [FAIL] {err}")

                # Check if it's an auth failure
                if "401" in err or "Unauthorized" in err or "auth" in err.lower():
                    log(f"    Auth failure detected. Check your WOOP_API_KEY in .env")

            # Rate limiting: small delay between posts
            time.sleep(2)

    # Summary
    log(f"\n{'--'*20}")
    log("POSTING SUMMARY")
    log(f"{'--'*20}")
    log(f"  Posted:   {posted_count}")
    log(f"  Failed:   {failed_count}")
    log(f"  Manual:   {len(manual)} (review in Queue/)")

    if manual:
        log(f"\nManual posting required for:")
        for item in manual[:5]:
            log(f"  [MANUAL] {item['platform']}: {item['file']}")
        if len(manual) > 5:
            log(f"  ... and {len(manual)-5} more")

    return {
        "status": "completed",
        "posted": posted_count,
        "failed": failed_count,
        "manual": len(manual),
    }


def check_queue():
    """Show what's queued for distribution."""
    all_content = find_content_for_today()
    if not all_content:
        print("\nQueue is empty -- nothing to distribute.")
        return

    print(f"\nContent Queue: {len(all_content)} items")
    auto = get_auto_postable(all_content)
    manual = get_manual_items(all_content)
    print(f"  Auto-postable: {len(auto)}")
    print(f"  Manual review: {len(manual)}")

    print(f"\n  Platform breakdown:")
    platform_counts = {}
    for item in all_content:
        p = item["platform"]
        platform_counts[p] = platform_counts.get(p, 0) + 1
    for p, c in sorted(platform_counts.items()):
        flag = "[AUTO]" if p.lower() in WOOSOCIAL_PLATFORMS else "[MANUAL]"
        print(f"    {flag} {p}: {c}")

    # Show connected social accounts
    print(f"\n  Connected WooSocial accounts:")
    accounts = load_social_accounts()
    if accounts:
        for acc in accounts:
            print(f"    {acc.get('platform', '?')}: {acc.get('username', '?')} (ID: {acc.get('id', '?')[:8]}...)")
    else:
        print(f"    None connected")

    # Show Pinterest boards if available
    pinterest_account = get_platform_account("pinterest")
    if pinterest_account:
        boards = get_pinterest_boards(pinterest_account["id"])
        if boards:
            print(f"\n  Pinterest boards:")
            for b in boards:
                print(f"    - {b['name']} (ID: {b['id']})")


def main():
    parser = argparse.ArgumentParser(description="Business-OS Distribution Engine")
    parser.add_argument("--platform", type=str, default=None, help="Platform filter")
    parser.add_argument("--dry-run", action="store_true", help="Show what would post")
    parser.add_argument("--check", action="store_true", help="Check queued content")
    parser.add_argument("--max", type=int, default=10, help="Max posts per run")
    args = parser.parse_args()

    if args.check:
        check_queue()
        return

    run_distribution(
        dry_run=args.dry_run,
        platform=args.platform,
        max_posts=args.max,
    )


if __name__ == "__main__":
    main()
