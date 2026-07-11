#!/usr/bin/env python3
"""
Buffer Outbox Consumer — Automated Buffer MCP publish from outbox files.

Reads pending JSON files from the Content Factory's buffer-outbox/ directory
and publishes them via the Buffer MCP HTTP endpoint (JSON-RPC over HTTP).

Also serves as a CLI gateway for Claude Code to interactively review and
approve outbox items before publishing.

Supports:
  - YouTube Shorts uploads (video asset + metadata)
  - Bluesky text posts (with optional image)
  - Dry-run mode (preview only)
  - Archive management
  - Interactive review mode for Claude Code sessions

Flow:
  1. Reads each outbox JSON file
  2. Constructs the Buffer MCP createPost payload
  3. POSTs via JSON-RPC to the Buffer MCP endpoint
  4. Moves processed files to archive/ on success, errors/ on failure

Usage:
    python Scripts/executive/buffer_outbox_consumer.py              # Auto-publish all
    python Scripts/executive/buffer_outbox_consumer.py --dry-run    # Preview only
    python Scripts/executive/buffer_outbox_consumer.py --status     # Show pending items
    python Scripts/executive/buffer_outbox_consumer.py --interactive  # Review one by one
    python Scripts/executive/buffer_outbox_consumer.py --retry      # Retry failed items
"""

import argparse
import json
import os
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

# ── Paths ───────────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent
CONTENT_FACTORY_DIR = (
    ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "Content-Factory"
)
BUFFER_OUTBOX_DIR = CONTENT_FACTORY_DIR / "output" / "buffer-outbox"
ARCHIVE_DIR = BUFFER_OUTBOX_DIR / "archived"
ERRORS_DIR = BUFFER_OUTBOX_DIR / "errors"
LOG_DIR = ROOT / "Analytics" / "publishing-logs"

# ── Buffer API Configuration ────────────────────────────────────────────────
BUFFER_MCP_URL = "https://mcp.buffer.com/mcp"
BUFFER_TOKEN = os.getenv(
    "BUFFER_ACCESS_TOKEN",
    "ZrtrFEtMA4BdVpchNaY6mlAVcqecUchHFBmsdN1uFGs",
)

# Known channel IDs (from buffer_publish_workflow.md)
CHANNEL_IDS = {
    "youtube": "6a418ffb5ab6d2f106819b17",
    "bluesky": "6a41922f5ab6d2f10681a24f",
}

# Ensure directories exist
for d in [ARCHIVE_DIR, ERRORS_DIR, LOG_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── JSON-RPC Call ───────────────────────────────────────────────────────────

def _json_rpc_call(method: str, params: dict) -> dict:
    """Make a JSON-RPC v2 call to the Buffer MCP endpoint.

    Args:
        method: The MCP method (e.g. "tools/call").
        params: The parameters object.

    Returns:
        The parsed JSON-RPC response result, or raises on error.
    """
    payload = {
        "jsonrpc": "2.0",
        "id": str(uuid.uuid4())[:8],
        "method": method,
        "params": params,
    }

    headers = {
        "Authorization": f"Bearer {BUFFER_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }

    resp = requests.post(
        BUFFER_MCP_URL,
        json=payload,
        headers=headers,
        timeout=60,
    )
    resp.raise_for_status()

    data = resp.json()

    if "error" in data:
        err = data["error"]
        raise RuntimeError(f"Buffer MCP error [{err.get('code', '?')}]: {err.get('message', '?')}")

    return data.get("result", {})


def call_create_post(payload: dict) -> dict:
    """Call the Buffer MCP use_buffer_api action=createPost.

    Args:
        payload: The createPost payload dict (channelId, text, etc.).

    Returns:
        The result from the MCP server.
    """
    return _json_rpc_call("tools/call", {
        "name": "use_buffer_api",
        "arguments": {
            "action": "createPost",
            "payload": payload,
        },
    })


# ── Outbox Processing ───────────────────────────────────────────────────────

def get_pending_items() -> list[dict]:
    """List all pending outbox items (non-archived, non-error files)."""
    if not BUFFER_OUTBOX_DIR.exists():
        return []

    items = []
    for f in sorted(BUFFER_OUTBOX_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            items.append({
                "path": str(f),
                "filename": f.name,
                "data": data,
                "platform": data.get("platform", "unknown"),
                "timestamp": data.get("timestamp", "unknown"),
            })
        except (json.JSONDecodeError, OSError) as e:
            items.append({
                "path": str(f),
                "filename": f.name,
                "data": None,
                "platform": "unknown",
                "timestamp": "unknown",
                "error": str(e),
            })
    return items


def build_buffer_payload(outbox: dict) -> Optional[dict]:
    """Build the Buffer createPost payload from an outbox entry.

    Args:
        outbox: The parsed outbox JSON dict.

    Returns:
        Buffer createPost payload dict, or None if unsupported.
    """
    platform = outbox.get("platform", "")
    content = outbox.get("content", {})
    media = outbox.get("media", {})
    bmcp = outbox.get("buffer_mcp", {})

    channel_id = CHANNEL_IDS.get(platform)
    if not channel_id:
        return None

    text = content.get("text", "") or content.get("caption", "") or ""

    # Common payload structure
    payload: dict[str, Any] = {
        "channelId": channel_id,
        "text": text,
        "schedulingType": "automatic",
        "mode": "addToQueue",
    }

    # ── YouTube ───────────────────────────────────────────────────────────
    if platform == "youtube":
        # Title is required for YouTube
        title = content.get("title", "") or text[:80]
        metadata_youtube = {
            "title": title,
            "categoryId": content.get("category", "22"),
            "privacy": content.get("privacy", "public"),
        }
        payload["metadata"] = {"youtube": metadata_youtube}

        # Video asset (requires public URL)
        video_url = media.get("public_url") or media.get("url")
        if video_url:
            payload["assets"] = [{"video": {"url": video_url}}]

    # ── Bluesky ───────────────────────────────────────────────────────────
    elif platform == "bluesky":
        # Image asset if public URL available
        image_url = media.get("public_url") or media.get("url")
        if image_url:
            payload["assets"] = [{"image": {"url": image_url}}]

    else:
        return None

    return payload


def process_item(
    item: dict,
    dry_run: bool = False,
    interactive: bool = False,
) -> str:
    """Process a single outbox item.

    Args:
        item: Outbox item dict from get_pending_items().
        dry_run: If True, print what would happen without calling API.
        interactive: If True, prompt for confirmation before each post.

    Returns:
        Status string: "published", "skipped", "failed", or "error".
    """
    filepath = item["path"]
    filename = item["filename"]
    platform = item["platform"]
    data = item["data"]

    if data is None:
        _log(item, "error", f"Unparseable JSON: {item.get('error', 'unknown')}")
        if not dry_run:
            _move_to(item, ERRORS_DIR)
        return "error"

    # Build payload
    payload = build_buffer_payload(data)
    if payload is None:
        reason = f"Unsupported platform: {platform}"
        _log(item, "skipped", reason)
        return "skipped"

    # Preview
    text_preview = payload.get("text", "")[:80].replace("\n", " ")
    has_media = bool(payload.get("assets"))
    print(f"\n  [{platform}] {filename}")
    print(f"    Text: {text_preview}...")
    print(f"    Media: {'Yes' if has_media else 'No'}")

    if dry_run:
        _log(item, "dry_run", "Would publish (dry-run)")
        return "dry_run"

    if interactive:
        ans = input("    Publish? [Y/n/skip] ").strip().lower()
        if ans in ("n", "no", "skip"):
            _log(item, "skipped", "Skipped by user")
            return "skipped"

    # Execute
    try:
        result = call_create_post(payload)
        post_id = ""
        # Extract post_id from result if present
        if isinstance(result, dict):
            for key in ("id", "postId", "post_id", "_id"):
                if key in result:
                    post_id = str(result[key])
                    break

        _log(item, "success", f"Published | post_id={post_id}")
        if not dry_run:
            # Add publish metadata to the outbox file before archiving
            data["_published_at"] = datetime.now(timezone.utc).isoformat()
            data["_post_id"] = post_id
            data["_buffer_response"] = result
            Path(filepath).write_text(json.dumps(data, indent=2), encoding="utf-8")
            _move_to(item, ARCHIVE_DIR)

        return "published"

    except requests.RequestException as exc:
        err_msg = f"HTTP error: {exc}"
        _log(item, "failed", err_msg)
        if not dry_run:
            _move_to(item, ERRORS_DIR)
        return "failed"

    except RuntimeError as exc:
        err_msg = f"API error: {exc}"
        _log(item, "failed", err_msg)
        if not dry_run:
            data["_error"] = err_msg
            data["_failed_at"] = datetime.now(timezone.utc).isoformat()
            Path(filepath).write_text(json.dumps(data, indent=2), encoding="utf-8")
            _move_to(item, ERRORS_DIR)
        return "failed"


def _log(item: dict, status: str, detail: str):
    """Write a structured log entry and print to console."""
    entry = {
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "filename": item["filename"],
        "platform": item["platform"],
        "status": status,
        "detail": detail,
    }
    log_file = LOG_DIR / f"outbox-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

    icon = {
        "success": "OK", "published": "OK",
        "failed": "FAIL", "error": "ERR",
        "skipped": "SKIP", "dry_run": "DRY",
    }.get(status, "INFO")
    print(f"  [{icon:4s}] [{item['platform']:12s}] {detail}")


def _move_to(item: dict, target_dir: Path):
    """Move the outbox file to the target directory."""
    src = Path(item["path"])
    dst = target_dir / item["filename"]
    if src.exists():
        src.rename(dst)


# ── Status ──────────────────────────────────────────────────────────────────

def show_status():
    """Print the status of the buffer outbox system."""
    pending = get_pending_items()
    archived = sorted(ARCHIVE_DIR.glob("*.json"), reverse=True)[:20]
    errors = sorted(ERRORS_DIR.glob("*.json"), reverse=True)
    archived_ok = sum(1 for _ in ARCHIVE_DIR.glob("*.json"))
    error_count = len(errors)

    print(f"\n{'='*60}")
    print(f"  [BUFFER] BUFFER OUTBOX STATUS")
    print(f"{'='*60}")

    print(f"\n  Pending:  {len(pending)} items")
    for item in pending:
        print(f"    - {item['filename']:<55} [{item['platform']}]")

    print(f"\n  Archived: {archived_ok} items successfully published")
    for f in archived[:5]:
        print(f"    - {f.name}")

    if error_count:
        print(f"\n  Failed:   {error_count} items")
        for f in errors[:5]:
            print(f"    - {f.name}")

    # Today's stats
    today = datetime.now().strftime("%Y-%m-%d")
    log_file = LOG_DIR / f"outbox-{today}.jsonl"
    if log_file.exists():
        lines = [l for l in log_file.read_text(encoding="utf-8").strip().split("\n") if l]
        successes = sum(1 for l in lines if '"success"' in l)
        failures = sum(1 for l in lines if '"failed"' in l)
        skips = sum(1 for l in lines if '"skipped"' in l)
        print(f"\n  Today: {len(lines)} total ({successes} ok, {failures} failed, {skips} skipped)")

    print()
    return pending


def retry_failed():
    """Move failed items back to the outbox for retry."""
    errors = sorted(ERRORS_DIR.glob("*.json"))
    if not errors:
        print("  No failed items to retry.")
        return 0

    for f in errors:
        dst = BUFFER_OUTBOX_DIR / f.name
        f.rename(dst)
        print(f"  Retrying: {f.name}")

    return len(errors)


# ── Main ────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Buffer Outbox Consumer — Publish Buffer outbox items"
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview only, no API calls")
    parser.add_argument("--status", action="store_true", help="Show pending/archived status")
    parser.add_argument("--interactive", action="store_true", help="Confirm each item before posting")
    parser.add_argument("--retry", action="store_true", help="Retry all failed items")
    parser.add_argument("--file", type=str, default="", help="Process a single file path")
    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.retry:
        count = retry_failed()
        print(f"\n  {count} files moved back to outbox for retry.")
        if count > 0:
            print("  Run without --retry to process them.")
        return

    # Get items to process
    if args.file:
        path = Path(args.file)
        if not path.exists():
            print(f"  File not found: {path}")
            sys.exit(1)
        items = [{
            "path": str(path),
            "filename": path.name,
            "data": json.loads(path.read_text(encoding="utf-8")),
            "platform": path.stem.split("_")[0] if "_" in path.stem else "unknown",
            "timestamp": "manual",
        }]
    else:
        items = get_pending_items()

    if not items:
        print("  No pending outbox items.")
        return

    print(f"\n  Processing {len(items)} outbox item(s)...\n")

    results = {"total": len(items), "published": 0, "skipped": 0, "failed": 0, "error": 0}

    for item in items:
        status = process_item(item, dry_run=args.dry_run, interactive=args.interactive or args.dry_run)
        if status in ("published", "dry_run"):
            results["published"] += 1
        elif status == "skipped":
            results["skipped"] += 1
        elif status == "failed":
            results["failed"] += 1
        else:
            results["error"] += 1

    print(f"\n{'='*60}")
    print(f"  BUFFER OUTBOX CONSUMER SUMMARY")
    print(f"  OK={results['published']}  SKIP={results['skipped']}  "
          f"FAIL={results['failed']}  ERR={results['error']}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
