#!/usr/bin/env python3
"""
Direct Bluesky Poster — posts to Bluesky via the AT Protocol API.

Replaces the Buffer integration for Bluesky. Uses the bluesky credentials
already stored in .env (BLUESKY_EMAIL, BLUESKY_PASSWORD, BLUESKY_HANDLE)
to authenticate and post directly.

Usage:
    python Scripts/posting/direct_bluesky_poster.py --text "Hello Bluesky!"
    python Scripts/posting/direct_bluesky_poster.py --text "Check this out!" --link "https://example.com"
    python Scripts/posting/direct_bluesky_poster.py --validate
"""

import json
import os
import sys
import argparse
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests
from dotenv import load_dotenv

# ── Config ──────────────────────────────────────────────────────────────────
_dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
load_dotenv(_dpb_env, override=True)

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
DPB_ROOT = ROOT / "Businesses" / "Digital-Products-Business"
QUEUE_DIR = DPB_ROOT / "Queue"
LOG_DIR = DPB_ROOT / "Analytics" / "posting-logs"

BLUESKY_EMAIL = os.getenv("BLUESKY_EMAIL", "")
BLUESKY_PASSWORD = os.getenv("BLUESKY_PASSWORD", "")
BLUESKY_HANDLE = os.getenv("BLUESKY_HANDLE", "calmmindz.bsky.social")

BSKY_API = "https://bsky.social/xrpc"

# ── Auth ────────────────────────────────────────────────────────────────────


def create_session() -> Optional[str]:
    """Authenticate with Bluesky and return an access JWT."""
    resp = requests.post(
        f"{BSKY_API}/com.atproto.server.createSession",
        json={"identifier": BLUESKY_EMAIL, "password": BLUESKY_PASSWORD},
        timeout=30,
    )
    if resp.status_code != 200:
        print(f"  [XX] Bluesky auth failed (HTTP {resp.status_code}): {resp.text[:200]}")
        return None
    data = resp.json()
    return data.get("accessJwt")


# ── Posting ─────────────────────────────────────────────────────────────────


def create_post(
    text: str,
    link: Optional[str] = None,
    link_title: Optional[str] = None,
    link_description: Optional[str] = None,
) -> Optional[dict]:
    """Create a Bluesky post (with optional link embed). Returns the API response."""
    if not BLUESKY_EMAIL or not BLUESKY_PASSWORD:
        print("  [XX] BLUESKY_EMAIL or BLUESKY_PASSWORD not set in .env")
        return None

    jwt = create_session()
    if not jwt:
        return None

    # Build the post record
    now = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    record: dict = {
        "$type": "app.bsky.feed.post",
        "text": text,
        "createdAt": now,
    }

    # Add link embed if provided
    if link:
        facets = _detect_urls(text, link)
        if facets:
            record["facets"] = facets

        record["embed"] = {
            "$type": "app.bsky.embed.external",
            "external": {
                "uri": link,
                "title": link_title or "",
                "description": link_description or "",
            },
        }

    # Post
    resp = requests.post(
        f"{BSKY_API}/com.atproto.repo.createRecord",
        headers={"Authorization": f"Bearer {jwt}"},
        json={
            "repo": BLUESKY_HANDLE,
            "collection": "app.bsky.feed.post",
            "record": record,
        },
        timeout=30,
    )

    if resp.status_code == 200:
        data = resp.json()
        uri = data.get("uri", "")
        cid = data.get("cid", "")
        post_id = uri.split("/")[-1] if "/" in uri else uri[:12]
        print(f"  [OK] Bluesky post created — {post_id}")
        return data
    else:
        print(f"  [XX] Bluesky post failed (HTTP {resp.status_code}): {resp.text[:300]}")
        return None


def _detect_urls(text: str, link: str) -> list:
    """Build Bluesky facets (URL detection) for the link in the text."""
    # Find where the URL is in the text
    idx = text.find(link)
    if idx == -1:
        # Link not in text — no facet needed
        return []

    return [
        {
            "index": {
                "byteStart": len(text[:idx].encode("utf-8")),
                "byteEnd": len(text[: idx + len(link)].encode("utf-8")),
            },
            "features": [
                {
                    "$type": "app.bsky.richtext.facet#link",
                    "uri": link,
                }
            ],
        }
    ]


def validate_credentials() -> bool:
    """Test authentication without posting."""
    if not BLUESKY_EMAIL or not BLUESKY_PASSWORD:
        print("  [XX] BLUESKY_EMAIL or BLUESKY_PASSWORD not set")
        return False

    jwt = create_session()
    if jwt:
        print(f"  [OK] Bluesky session created (handle: {BLUESKY_HANDLE})")
        return True
    return False


def verify_post(post_id: str) -> Optional[dict]:
    """Fetch a post by AT URI and return its content."""
    jwt = create_session()
    if not jwt:
        return None
    resp = requests.get(
        f"{BSKY_API}/app.bsky.feed.getPost",
        headers={"Authorization": f"Bearer {jwt}"},
        params={"uri": post_id},
        timeout=30,
    )
    if resp.status_code == 200:
        return resp.json()
    return None


# ── Queue Helpers ───────────────────────────────────────────────────────────


def log_post(platform: str, status: str, detail: str = ""):
    """Log a post result to the bluesky posting log."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "platform": platform,
        "status": status,
        "detail": detail,
    }
    log_file = LOG_DIR / "post-log-bluesky.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def load_latest_queue() -> Optional[dict]:
    """Load the most recent day queue."""
    day_dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name.split("-", 2)[-1] or d.name,
        reverse=True,
    )
    if not day_dirs:
        print("  [X] No queue directories found.")
        return None
    day_dir = day_dirs[0]
    return {"dir": day_dir, "name": day_dir.name}


def parse_bluesky_md(file_path: Path) -> dict:
    """Parse a bluesky .md queue file into post text."""
    content = file_path.read_text(encoding="utf-8")
    lines = content.split("\n")

    body_start = False
    body_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("---"):
            body_start = True
            continue
        if body_start:
            # Skip trailing metadata lines
            if stripped.startswith("**") and stripped != "**":
                break
            body_lines.append(line)

    text = "\n".join(body_lines).strip()

    # Prefer script_body from JSON sidecar
    json_path = file_path.with_suffix(".json")
    if json_path.exists():
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            if data.get("script_body"):
                text = data["script_body"]
        except (json.JSONDecodeError, Exception):
            pass

    return {"text": text, "raw": content}


def post_from_queue() -> int:
    """Post one bluesky item from the latest queue day."""
    queue = load_latest_queue()
    if not queue:
        return 1

    day_dir = queue["dir"]
    platform_dir = day_dir / "bluesky"
    if not platform_dir.exists():
        print(f"  [X] No bluesky content in {queue['name']}")
        return 1

    md_files = sorted(platform_dir.glob("*.md"))
    if not md_files:
        print(f"  [X] No bluesky .md files in {platform_dir}")
        return 1

    # Track already-posted files from the same log
    sent_log = LOG_DIR / "post-log-bluesky.jsonl"
    posted_names = set()
    if sent_log.exists():
        for line in sent_log.read_text(encoding="utf-8").strip().split("\n"):
            line = line.strip()
            if not line:
                continue
            try:
                entry = json.loads(line)
                if entry.get("detail", "").startswith("file:"):
                    posted_names.add(entry["detail"].replace("file:", ""))
            except json.JSONDecodeError:
                pass

    # Find first unposted file
    target_file = None
    for f in md_files:
        if f.name not in posted_names:
            target_file = f
            break

    if not target_file:
        print(f"  [OK] All {len(md_files)} bluesky items already posted from {queue['name']}")
        return 0

    parsed = parse_bluesky_md(target_file)
    post_text = parsed["text"]
    if not post_text:
        print(f"  [X] Empty content in {target_file.name}")
        return 1

    print(f"  File: {target_file.name}")
    # Truncate to Bluesky 300-char limit
    post_text = post_text[:300]

    result = create_post(text=post_text)
    if result:
        uri = result.get("uri", "")
        post_id = uri.split("/")[-1] if "/" in uri else ""
        print(f"  [OK] Posted: https://bsky.app/profile/{BLUESKY_HANDLE}/post/{post_id}")
        log_post("bluesky", "success", f"file:{target_file.name}")
        return 0
    else:
        log_post("bluesky", "failed", f"file:{target_file.name}")
        return 1


# ── CLI ─────────────────────────────────────────────────────────────────────


def main():
    parser = argparse.ArgumentParser(description="Direct Bluesky Poster")
    parser.add_argument("--text", help="Post text content")
    parser.add_argument("--link", help="Optional URL to attach")
    parser.add_argument("--link-title", help="Link preview title")
    parser.add_argument("--link-description", help="Link preview description")
    parser.add_argument("--validate", action="store_true", help="Check credentials only")
    parser.add_argument("--platform", choices=["bluesky"], help="Post from queue (reads latest DAY-*)")
    args = parser.parse_args()

    msg = "\n" + "=" * 55
    msg += "\n  BLUESKY DIRECT POSTER"
    msg += "\n" + "=" * 55 + "\n"

    # Queue mode: post next unposted item
    if args.platform == "bluesky":
        print(msg)
        return post_from_queue()

    if args.validate:
        print(msg)
        ok = validate_credentials()
        print(f"\n  {'[OK] Ready to post' if ok else '[XX] Not ready'}")
        return 0 if ok else 1

    if not args.text:
        print(msg)
        print("  [OK] Direct Bluesky poster available.")
        print(f"  Handle: {BLUESKY_HANDLE}")
        print(f"  Auth:   {'[OK] Credentials set' if BLUESKY_EMAIL and BLUESKY_PASSWORD else '[XX] Missing credentials'}")
        print("  Usage:  --text 'content' | --platform bluesky | --validate")
        return 0

    print(msg)
    print(f"  Text: {args.text[:80]}{'...' if len(args.text) > 80 else ''}")
    if args.link:
        print(f"  Link: {args.link}")

    result = create_post(
        text=args.text,
        link=args.link,
        link_title=args.link_title,
        link_description=args.link_description,
    )

    if result:
        uri = result.get("uri", "")
        print(f"\n  [OK] Posted: https://bsky.app/profile/{BLUESKY_HANDLE}/post/{uri.split('/')[-1]}")
        return 0
    else:
        print("\n  [XX] Post failed")
        return 1


if __name__ == "__main__":
    sys.exit(main())
