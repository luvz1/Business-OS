#!/usr/bin/env python3
"""Buffer Poster — publish content to Buffer-connected platforms (YouTube).

Uses Buffer GraphQL API at api.buffer.com.
Buffer handles publishing to YouTube (video links).

Note: Bluesky now uses direct_bluesky_poster.py (AT Protocol API).

Usage:
    # List connected profiles
    python Scripts/posting/buffer_poster.py --list-profiles

    # Post to YouTube (video link)
    python Scripts/posting/buffer_poster.py --platform youtube --title "My Video" --link "https://youtu.be/abc123"

    # Schedule a post
    python Scripts/posting/buffer_poster.py --platform youtube --title "Video" --schedule "2026-07-15T09:00:00Z"

    # Post immediately
    python Scripts/posting/buffer_poster.py --platform youtube --title "Now!" --now
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

# ── Credentials ────────────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    _dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(_dpb_env, override=True)
except ImportError:
    pass

BUFFER_TOKEN = os.getenv("BUFFER_ACCESS_TOKEN", "")
BUFFER_API = "https://api.buffer.com"

# ── GraphQL Helpers ────────────────────────────────────────────────────────────

GRAPHQL_ACCOUNT = """
query GetAccount {
  account {
    id
    organizations {
      id
    }
  }
}
"""

GRAPHQL_LIST_CHANNELS = """
query ListChannels($orgId: OrganizationId!) {
  channels(input: { organizationId: $orgId }) {
    id
    service
  }
}
"""

GRAPHQL_CREATE_POST = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess {
      post {
        id
        text
        dueAt
      }
    }
    ... on MutationError {
      message
    }
  }
}
"""


def _graphql_call(query: str, variables: Optional[dict] = None) -> dict:
    """Make an authenticated GraphQL call to the Buffer API."""
    if not BUFFER_TOKEN:
        return {"error": "BUFFER_ACCESS_TOKEN not set", "success": False}

    headers = {
        "Authorization": f"Bearer {BUFFER_TOKEN}",
        "Content-Type": "application/json",
    }

    body = json.dumps({"query": query, "variables": variables or {}}).encode()

    req = Request(f"{BUFFER_API}/graphql", data=body, headers=headers, method="POST")

    try:
        with urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            result = json.loads(raw)
            if "errors" in result:
                error_msg = result["errors"][0].get("message", str(result["errors"]))
                return {"success": False, "error": error_msg}
            result["success"] = True
            return result
    except HTTPError as e:
        error_body = e.read().decode("utf-8", errors="replace")
        return {"success": False, "error": f"HTTP {e.code}: {error_body}"}
    except URLError as e:
        return {"success": False, "error": f"Connection failed: {e.reason}"}
    except json.JSONDecodeError as e:
        return {"success": False, "error": f"JSON parse error: {e}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# ── Channel Discovery ──────────────────────────────────────────────────────────

# Populated at runtime via --list-profiles or discover_channels()
PLATFORM_CHANNELS: dict[str, list[str]] = {
    "youtube": [],
    "bluesky": [],
}


def _get_org_id() -> Optional[str]:
    """Get the first organization ID from the authenticated account."""
    result = _graphql_call(GRAPHQL_ACCOUNT)
    if not result.get("success"):
        return None
    try:
        orgs = result["data"]["account"]["organizations"]
        return orgs[0]["id"] if orgs else None
    except (KeyError, IndexError, TypeError):
        return None


def discover_channels() -> dict[str, list[str]]:
    """Auto-discover Buffer channels and populate PLATFORM_CHANNELS."""
    org_id = _get_org_id()
    if not org_id:
        print("  [FAIL] Could not determine organization ID", file=sys.stderr)
        return {"youtube": []}

    result = _graphql_call(GRAPHQL_LIST_CHANNELS, {"orgId": org_id})
    mapping: dict[str, list[str]] = {"youtube": [], "bluesky": []}

    if not result.get("success"):
        print(f"  [FAIL] {result.get('error')}", file=sys.stderr)
        return mapping

    try:
        channels = result["data"]["channels"]
    except (KeyError, TypeError):
        print("  [FAIL] Unexpected GraphQL response shape", file=sys.stderr)
        return mapping

    for ch in channels:
        sid = ch.get("id", "")
        service = (ch.get("service") or "").lower()

        service_map = {
            "youtube": "youtube",
            "bluesky": "bluesky",
        }
        platform = service_map.get(service)
        if platform:
            mapping[platform].append(sid)
            print(f"  [DISC] {platform}: {sid} ({service}) [org:{org_id}]")

    return mapping


def list_channels_raw() -> list[dict]:
    """Fetch all Buffer channels and return raw list."""
    org_id = _get_org_id()
    if not org_id:
        print("  [FAIL] Could not determine organization ID", file=sys.stderr)
        return []

    result = _graphql_call(GRAPHQL_LIST_CHANNELS, {"orgId": org_id})
    if not result.get("success"):
        print(f"  [FAIL] Failed to fetch channels: {result.get('error')}", file=sys.stderr)
        return []

    channels = []
    try:
        raw = result["data"]["channels"]
        for ch in raw:
            ch["organizationId"] = org_id
            channels.append(ch)
    except (KeyError, TypeError):
        pass
    return channels


# ── Posting ────────────────────────────────────────────────────────────────────

def post_to_platform(
    platform: str,
    text: str,
    link: str = "",
    schedule: Optional[str] = None,
    now: bool = False,
    title: str = "",
    dry_run: bool = False,
) -> dict:
    """Post content to a Buffer-connected platform via GraphQL API.

    Args:
        platform: 'youtube'
        text: Post body text / video description
        link: URL to attach (video link for YouTube)
        schedule: ISO 8601 timestamp (None = add to queue)
        now: If True, post immediately (shareNow)
        title: Title (used for YouTube videos)
        dry_run: If True, only preview without posting

    Returns:
        Dict with success status and details.
    """
    if dry_run:
        print(f"  [DRY-RUN] Buffer {platform}: {text[:80]}...")
        return {"success": True, "dry_run": True, "platform": platform}

    # Get channel IDs for this platform
    chs = PLATFORM_CHANNELS.get(platform, [])
    if not chs:
        mapping = discover_channels()
        chs = mapping.get(platform, [])
        if not chs:
            return {
                "success": False,
                "error": f"No Buffer channel found for {platform}. "
                         f"Run --list-profiles to see connected accounts.",
            }

    channel_id = chs[0]

    # Build the GraphQL input
    post_text = text or title or ""

    # Determine scheduling mode (ShareMode enum values)
    if now:
        mode = "shareNow"
    elif schedule:
        mode = "customScheduled"
    else:
        mode = "addToQueue"

    input_data: dict[str, Any] = {
        "channelId": channel_id,
        "schedulingType": "automatic",
        "mode": mode,
        "assets": [],
    }

    if schedule:
        input_data["dueAt"] = schedule

    if platform == "youtube":
        input_data["text"] = title or post_text
        # YouTube via Buffer requires an actual video file URL as a video asset.
        # Text-only posts won't work — the Buffer GraphQL API rejects them.
        if link:
            # Provide link as a video asset (needs a direct video file URL)
            input_data["assets"] = [
                {"link": {"url": link, "title": title or "", "description": text}}
            ]
        elif now:
            # YouTube requires either a video asset or a video file URL.
            # For now, attempt a text-only post — the API may accept it
            # if the channel allows link-based posts.
            pass

        # Add YouTube-specific metadata
        meta: dict[str, Any] = {}
        if title:
            meta["title"] = title
        meta["privacy"] = "public"
        meta["categoryId"] = "22"  # People & Blogs
        input_data["metadata"] = {"youtube": meta}
    else:
        # Text-only post (Bluesky, etc.)
        input_data["text"] = post_text
        if link:
            input_data["assets"] = [
                {"link": {"url": link, "title": title or "", "description": text}}
            ]

    result = _graphql_call(GRAPHQL_CREATE_POST, {"input": input_data})

    if result.get("success"):
        post_data = result.get("data", {}).get("createPost", {})
        if "post" in post_data:
            post = post_data["post"]
            return {
                "success": True,
                "platform": platform,
                "buffer_id": post.get("id", ""),
                "due_at": post.get("dueAt", ""),
                "status": "created",
            }
        elif "message" in post_data:
            return {
                "success": False,
                "platform": platform,
                "error": post_data["message"],
            }
        else:
            return {
                "success": True,
                "platform": platform,
                "status": "created",
            }
    else:
        return {
            "success": False,
            "platform": platform,
            "error": result.get("error", "Unknown error"),
        }


def publish_youtube(
    title: str = "",
    description: str = "",
    video_link: str = "",
    schedule: Optional[str] = None,
    now: bool = True,
    dry_run: bool = False,
) -> dict:
    """Publish a YouTube video via Buffer (requires a video file URL).

    The Buffer GraphQL API requires an actual video file URL (not a YouTube
    link) for YouTube posts. Use the YouTube Data API directly to publish
    video links as community posts or notifications.
    """
    return post_to_platform(
        platform="youtube",
        text=description,
        link=video_link,
        schedule=schedule,
        now=now,
        title=title,
        dry_run=dry_run,
    )


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def _cli():
    global PLATFORM_CHANNELS
    import argparse

    parser = argparse.ArgumentParser(
        description="Buffer Poster — publish to YouTube, Bluesky via Buffer GraphQL API"
    )

    parser.add_argument("--list-profiles", action="store_true",
                        help="List all connected Buffer channels")
    parser.add_argument("--platform", type=str, choices=["youtube", "bluesky"],
                        help="Target platform")
    parser.add_argument("--text", type=str, default="",
                        help="Post text / video description")
    parser.add_argument("--title", type=str, default="",
                        help="Video title (YouTube)")
    parser.add_argument("--link", type=str, default="",
                        help="URL to attach (video link)")
    parser.add_argument("--schedule", type=str, default=None,
                        help="ISO 8601 schedule time (default: buffer queue)")
    parser.add_argument("--now", action="store_true",
                        help="Post immediately (bypasses buffer queue)")
    parser.add_argument("--dry-run", action="store_true",
                        help="Preview without posting")

    args = parser.parse_args()

    if args.list_profiles:
        print("\nBuffer Connected Channels:")
        channels = list_channels_raw()
        if not channels:
            print("  No channels found or API unreachable.")
            return
        for ch in channels:
            cid = ch.get("id", "?")
            service = ch.get("service", "?")
            org_id = ch.get("organizationId", "?")
            print(f"  [{service:<12}] {cid} — {service} (org:{org_id})")
        return

    if not args.platform:
        print("Error: Provide --platform or --list-profiles", file=sys.stderr)
        parser.print_help()
        sys.exit(1)

    # Discover channels if not configured
    if not any(PLATFORM_CHANNELS.values()):
        PLATFORM_CHANNELS = discover_channels()

    print(f"\n-- Buffer: {args.platform.upper()} --")
    text = args.text or args.title or ""

    if args.platform == "youtube":
        result = publish_youtube(
            title=args.title or text,
            description=args.text,
            video_link=args.link,
            schedule=args.schedule,
            now=args.now,
            dry_run=args.dry_run,
        )
    else:
        # Fallback — direct text post
        result = post_to_platform(
            platform=args.platform,
            text=text,
            link=args.link,
            schedule=args.schedule,
            now=args.now,
            title=args.title,
            dry_run=args.dry_run,
        )

    if result.get("success"):
        if args.dry_run:
            print(f"  [OK] Buffer {args.platform}: {text[:60]}... (dry-run)")
        else:
            print(f"  [OK] Buffer {args.platform}: {text[:60]}...")
            if result.get("buffer_id"):
                print(f"       Buffer ID: {result['buffer_id']}")
    else:
        print(f"  [FAIL] {result.get('error', 'Unknown error')}")
        sys.exit(1)


if __name__ == "__main__":
    _cli()
