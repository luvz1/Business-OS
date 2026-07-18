"""Buffer Outbox Publisher — reads buffer-outbox JSON files and posts via Buffer API.

Processes pending entries from output/buffer-outbox/ by pushing them through
Buffer's GraphQL API. Supports YouTube (video) and Bluesky (text) publishing.

Usage:
    # Process all pending items
    python buffer_publisher.py --process

    # Dry-run mode
    python buffer_publisher.py --process --dry-run

    # List what's pending
    python buffer_publisher.py --list-pending

    # Auto-discover Buffer channels
    python buffer_publisher.py --list-profiles
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = FACTORY_DIR / "output"
BUFFER_OUTBOX = OUTPUT_DIR / "buffer-outbox"
BUFFER_ARCHIVED = BUFFER_OUTBOX / "archived"
BUFFER_ERRORS = BUFFER_OUTBOX / "errors"

for d in [BUFFER_ARCHIVED, BUFFER_ERRORS]:
    d.mkdir(parents=True, exist_ok=True)

# ── Buffer API Config ─────────────────────────────────────────────────────────
load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)
BUFFER_TOKEN = os.getenv("BUFFER_ACCESS_TOKEN", "")
BUFFER_API = "https://api.buffer.com"

# ── GraphQL Queries ───────────────────────────────────────────────────────────

GRAPHQL_ACCOUNT = """
query GetAccount {
  account {
    id
    organizations { id }
  }
}
"""

GRAPHQL_LIST_CHANNELS = """
query ListChannels($orgId: OrganizationId!) {
  channels(input: { organizationId: $orgId }) {
    id
    service
    name
  }
}
"""

GRAPHQL_CREATE_POST = """
mutation CreatePost($input: CreatePostInput!) {
  createPost(input: $input) {
    ... on PostActionSuccess {
      post { id text dueAt }
    }
    ... on MutationError { message }
  }
}
"""


# ── API Helpers ──────────────────────────────────────────────────────────────


def _graphql_call(query: str, variables: Optional[dict] = None) -> dict:
    """Make an authenticated GraphQL call to the Buffer API."""
    if not BUFFER_TOKEN:
        return {"error": "BUFFER_ACCESS_TOKEN not set", "success": False}

    headers = {
        "Authorization": f"Bearer {BUFFER_TOKEN}",
        "Content-Type": "application/json",
    }
    body = json.dumps({"query": query, "variables": variables or {}}).encode()

    try:
        req = Request(f"{BUFFER_API}/graphql", data=body, headers=headers, method="POST")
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
    except (json.JSONDecodeError, OSError, ValueError) as e:
        return {"success": False, "error": str(e)}


# ── Channel Discovery ─────────────────────────────────────────────────────────


class BufferChannelManager:
    """Discovers and caches Buffer channel IDs by platform."""

    def __init__(self):
        self._channels: dict[str, list[str]] = {}
        self._org_id: Optional[str] = None

    def _get_org_id(self) -> Optional[str]:
        if self._org_id:
            return self._org_id
        result = _graphql_call(GRAPHQL_ACCOUNT)
        if not result.get("success"):
            return None
        try:
            orgs = result["data"]["account"]["organizations"]
            self._org_id = orgs[0]["id"] if orgs else None
            return self._org_id
        except (KeyError, IndexError, TypeError):
            return None

    def discover_channels(self) -> dict[str, list[str]]:
        """Fetch all Buffer channels and index by platform."""
        org_id = self._get_org_id()
        if not org_id:
            print("  [BUFFER] Could not determine organization ID")
            return {}

        result = _graphql_call(GRAPHQL_LIST_CHANNELS, {"orgId": org_id})
        if not result.get("success"):
            print(f"  [BUFFER] Failed to fetch channels: {result.get('error')}")
            return {}

        mapping: dict[str, list[str]] = {}
        try:
            channels = result["data"]["channels"]
        except (KeyError, TypeError):
            return mapping

        for ch in channels:
            sid = ch.get("id", "")
            service = (ch.get("service") or "").lower()
            name = ch.get("name", service)
            # Map Buffer service names to our platform keys
            service_map = {
                "youtube": "youtube",
                "bluesky": "bluesky",
            }
            platform = service_map.get(service)
            if platform:
                mapping.setdefault(platform, []).append(sid)
                print(f"  [BUFFER] Discovered {name} ({platform}): {sid}")

        self._channels = mapping
        return mapping

    def get_channel(self, platform: str) -> Optional[str]:
        """Get first channel ID for a given platform."""
        if platform not in self._channels:
            self.discover_channels()
        chs = self._channels.get(platform, [])
        return chs[0] if chs else None


# ── Buffered Entry Processing ────────────────────────────────────────────────


def list_pending() -> list[Path]:
    """List all pending buffer-outbox JSON files (not archived/errors)."""
    pendings = list(BUFFER_OUTBOX.glob("*.json"))
    # Filter to files that are actually JSON (not directories or temp)
    return sorted([p for p in pendings if p.is_file() and p.suffix == ".json"])


def process_entry(
    entry_path: Path,
    channel_mgr: BufferChannelManager,
    dry_run: bool = False,
) -> dict:
    """Process a single buffer-outbox entry: parse, post to Buffer, archive.

    Args:
        entry_path: Path to the buffer-outbox JSON file.
        channel_mgr: BufferChannelManager for channel discovery.
        dry_run: If True, simulate without posting.

    Returns:
        Dict with status, platform, and result details.
    """
    try:
        data = json.loads(entry_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return {"status": "error", "error": f"Failed to parse: {e}"}

    platform = data.get("platform", "unknown")
    content = data.get("content", {})
    media = data.get("media", {})
    bridger_id = data.get("bridger_id", "")

    # Normalise platform from buffer-outbox entries
    buffer_platform_map = {
        "youtube": "youtube",
        "youtube_short": "youtube",
        "bluesky": "bluesky",
    }
    buffer_platform = buffer_platform_map.get(platform, platform)

    print(f"\n  [BUFFER] Processing {entry_path.name}")
    print(f"           Platform: {platform} -> Buffer: {buffer_platform}")

    # Skip if platform not supported by Buffer
    if buffer_platform not in ("youtube", "bluesky"):
        return {"status": "skipped", "platform": platform, "reason": "unsupported_platform"}

    # Build the post payload
    text = content.get("text", "") or content.get("description", "") or content.get("title", "")
    title = content.get("title", "") or text[:100] if buffer_platform == "youtube" else ""
    public_url = media.get("public_url", "")

    if dry_run:
        print(f"  [DRY-RUN] Would post to Buffer ({buffer_platform}):")
        print(f"            Title: {title[:80]}")
        print(f"            URL: {public_url[:80]}")
        return {"status": "dry_run", "platform": platform, "buffer_platform": buffer_platform}

    # Get channel ID
    channel_id = channel_mgr.get_channel(buffer_platform)
    if not channel_id:
        return {
            "status": "error",
            "platform": platform,
            "error": f"No Buffer channel for {buffer_platform}. Run --list-profiles first.",
        }

    # Build GraphQL input
    input_data: dict[str, Any] = {
        "channelId": channel_id,
        "schedulingType": "automatic",
        "mode": "addToQueue",
        "assets": [],
    }

    if buffer_platform == "youtube" and public_url:
        input_data["text"] = title or text
        input_data["assets"] = [
            {"link": {"url": public_url, "title": title, "description": text}}
        ]
        input_data["metadata"] = {
            "youtube": {
                "title": title,
                "privacy": "public",
                "categoryId": "22",
            }
        }
    elif buffer_platform == "bluesky":
        input_data["text"] = text
    elif buffer_platform == "youtube" and not public_url:
        # Text-only YouTube post (rare)
        input_data["text"] = text
        input_data["metadata"] = {
            "youtube": {
                "title": title,
                "privacy": "public",
                "categoryId": "22",
            }
        }

    result = _graphql_call(GRAPHQL_CREATE_POST, {"input": input_data})

    if result.get("success"):
        post_data = result.get("data", {}).get("createPost", {})
        buffer_id = ""
        if "post" in post_data:
            buffer_id = post_data["post"].get("id", "")

        print(f"  [OK] Posted to Buffer: {entry_path.name}")
        if buffer_id:
            print(f"       Buffer ID: {buffer_id}")

        # Move to archived
        archive_path = BUFFER_ARCHIVED / entry_path.name
        shutil.move(str(entry_path), str(archive_path))
        print(f"  [ARCHIVED] {archive_path.name}")

        return {
            "status": "published",
            "platform": platform,
            "buffer_platform": buffer_platform,
            "buffer_id": buffer_id,
            "archived_to": str(archive_path),
        }
    else:
        error_msg = result.get("error", "Unknown error")
        print(f"  [FAIL] Buffer API error: {error_msg}")

        # Move to errors
        error_path = BUFFER_ERRORS / entry_path.name
        shutil.move(str(entry_path), str(error_path))
        print(f"  [ERROR] Moved to errors/: {error_path.name}")

        return {
            "status": "failed",
            "platform": platform,
            "error": error_msg,
            "error_path": str(error_path),
        }


# ── Main Processor ───────────────────────────────────────────────────────────


def process_all_pending(dry_run: bool = False) -> list[dict]:
    """Process all pending buffer-outbox entries.

    Args:
        dry_run: If True, simulate without posting.

    Returns:
        List of result dicts per processed entry.
    """
    pending = list_pending()
    if not pending:
        print("  [BUFFER] No pending entries in buffer-outbox.")
        return []

    print(f"\n  [BUFFER] Found {len(pending)} pending entries")
    channel_mgr = BufferChannelManager()
    results = []

    for entry_path in pending:
        result = process_entry(entry_path, channel_mgr, dry_run=dry_run)
        results.append(result)

    # Summary
    published = sum(1 for r in results if r.get("status") == "published")
    failed = sum(1 for r in results if r.get("status") == "failed")
    skipped = sum(1 for r in results if r.get("status") in ("skipped",))
    print(f"\n  [BUFFER] Summary: {published} published, {failed} failed, {skipped} skipped")
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Buffer Outbox Publisher — processes buffer-outbox JSON files"
    )
    parser.add_argument("--process", action="store_true", help="Process all pending entries")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without posting")
    parser.add_argument("--list-pending", action="store_true", help="List pending entries")
    parser.add_argument("--list-profiles", action="store_true", help="List Buffer channels")

    args = parser.parse_args()

    if args.list_profiles:
        print("\nBuffer Connected Channels:")
        mgr = BufferChannelManager()
        channels = mgr.discover_channels()
        if not channels:
            print("  No channels found or API unreachable.")
        return

    if args.list_pending:
        pending = list_pending()
        if not pending:
            print("No pending entries.")
            return
        print(f"\nPending entries ({len(pending)}):")
        for p in pending:
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                platform = data.get("platform", "?")
                text = data.get("content", {}).get("text", "")
                title = data.get("content", {}).get("title", "")
                preview = title or text
                print(f"  {p.name} [{platform}] {preview[:80]}")
            except (json.JSONDecodeError, OSError):
                print(f"  {p.name} [PARSE ERROR]")
        return

    if args.process:
        results = process_all_pending(dry_run=args.dry_run)
        total = len(results)
        if total:
            ok = sum(1 for r in results if r.get("status") == "published")
            fail = sum(1 for r in results if r.get("status") == "failed")
            print(f"\nDone: {ok}/{total} published, {fail}/{total} failed")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
