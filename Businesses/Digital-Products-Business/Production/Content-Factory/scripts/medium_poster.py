"""Medium Auto-Poster — publishes pending content via REST API or Playwright fallback.

Reads pending entries from output/pending-publishes/medium/ (created by the
PublishingBridge) and posts them to Medium.  The REST API path is preferred;
Playwright browser automation is used as a fallback when the API token is
unavailable.

The Playwright fallback uses proper wait strategies (locator auto-waiting,
wait_for_url, wait_for_selector) rather than fixed time.sleep calls.

Requires: requests (API path) or playwright (Playwright fallback):
    pip install requests
    pip install playwright && playwright install chromium

Usage:
    python scripts/medium_poster.py --process           # Post all pending
    python scripts/medium_poster.py --process --dry-run # Preview only
    python scripts/medium_poster.py --list-pending      # Show pending
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
from pathlib import Path
from typing import Any, Optional

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = FACTORY_DIR / "output"
PENDING_DIR = OUTPUT_DIR / "pending-publishes" / "medium"
ARCHIVED_DIR = PENDING_DIR / "archived"
ERROR_DIR = PENDING_DIR / "errors"

for d in [ARCHIVED_DIR, ERROR_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Credentials ───────────────────────────────────────────────────────────────
if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)

MEDIUM_EMAIL = os.getenv("MEDIUM_EMAIL", "")
MEDIUM_PASSWORD = os.getenv("MEDIUM_PASSWORD", "")

# ═══════════════════════════════════════════════════════════════════════════════
# Medium API approach (preferred — Medium has a well-documented REST API).
# Fallback to Playwright if the API key isn't available.
# ═══════════════════════════════════════════════════════════════════════════════

MEDIUM_API_TOKEN = os.getenv("MEDIUM_API_TOKEN", "")
MEDIUM_AUTHOR_ID = os.getenv("MEDIUM_AUTHOR_ID", "")


try:
    import requests as req_lib
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False


# ── Helpers ───────────────────────────────────────────────────────────────────


def list_pending() -> list[Path]:
    """List all pending Medium post JSON files."""
    return sorted([
        p for p in PENDING_DIR.glob("*.json")
        if p.is_file() and "archived" not in p.parts and "errors" not in p.parts
    ])


# ═══════════════════════════════════════════════════════════════════════════════
# REST API PATH (preferred)
# ═══════════════════════════════════════════════════════════════════════════════


def publish_via_api(
    title: str,
    content_text: str,
    tags: Optional[list[str]] = None,
    publish_status: str = "draft",
    dry_run: bool = False,
) -> dict:
    """Publish to Medium via the official REST API.

    Requires MEDIUM_API_TOKEN and MEDIUM_AUTHOR_ID from .env.
    Medium API: POST /v1/users/:authorId/posts

    Args:
        title: Post title.
        content_text: Post body (markdown or plain text).
        tags: Optional list of tags (max 5).
        publish_status: 'draft', 'public', or 'unlisted'.
        dry_run: If True, simulate without posting.

    Returns:
        Dict with status and post URL if successful.
    """
    if not MEDIUM_API_TOKEN:
        return {"status": "skip", "reason": "MEDIUM_API_TOKEN not set — use Playwright fallback"}

    if dry_run:
        print(f"  [DRY-RUN] Would post to Medium via API:")
        print(f"            Title: {title[:100]}")
        return {"status": "dry_run", "title": title[:100]}

    if not REQUESTS_AVAILABLE:
        return {"status": "error", "error": "requests library not available"}

    headers = {
        "Authorization": f"Bearer {MEDIUM_API_TOKEN}",
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    # First, verify the token by getting user info
    try:
        me_resp = req_lib.get("https://api.medium.com/v1/me", headers=headers, timeout=10)
        if me_resp.status_code != 200:
            return {"status": "error", "error": f"API auth failed: {me_resp.status_code}"}
        me_data = me_resp.json()
        author_id = MEDIUM_AUTHOR_ID or me_data.get("data", {}).get("id", "")
        if not author_id:
            return {"status": "error", "error": "Could not determine Medium author ID"}
    except Exception as e:
        return {"status": "error", "error": f"API auth check failed: {e}"}

    # Create the post
    payload = {
        "title": title,
        "contentFormat": "markdown",
        "content": content_text,
        "publishStatus": publish_status,
    }
    if tags:
        payload["tags"] = tags[:5]  # Medium max 5 tags

    try:
        resp = req_lib.post(
            f"https://api.medium.com/v1/users/{author_id}/posts",
            headers=headers,
            json=payload,
            timeout=30,
        )
        if resp.status_code in (200, 201):
            data = resp.json()
            post_data = data.get("data", {})
            return {
                "status": "published",
                "platform": "medium",
                "url": post_data.get("url", ""),
                "post_id": post_data.get("id", ""),
                "method": "api",
            }
        else:
            return {
                "status": "error",
                "error": f"Medium API error {resp.status_code}: {resp.text[:200]}",
            }
    except Exception as e:
        return {"status": "error", "error": f"API post failed: {e}"}


# ═══════════════════════════════════════════════════════════════════════════════
# PLAYWRIGHT FALLBACK PATH (when API token unavailable)
# ═══════════════════════════════════════════════════════════════════════════════


def _medium_login(page) -> bool:
    """Log in to Medium via browser with proper wait strategies.

    Returns True if login appears successful.
    """
    print("  [MEDIUM] Logging in via Playwright...")
    page.goto("https://medium.com/m/signin", wait_until="networkidle")

    # Click "Sign in with email" link/button if present
    try:
        email_link = page.locator("a:has-text('Email'), button:has-text('Email')")
        email_link.wait_for(state="visible", timeout=8000)
        email_link.click()
    except PTimeout:
        pass

    # Fill email
    email_input = page.locator("input[type='email']")
    try:
        email_input.wait_for(state="visible", timeout=10000)
        email_input.fill(MEDIUM_EMAIL)
    except PTimeout:
        return False

    # Click "Continue" / submit
    submit_btn = page.locator("button[type='submit']")
    try:
        submit_btn.wait_for(state="visible", timeout=5000)
        submit_btn.click()
    except PTimeout:
        pass

    # Wait for password field to appear
    password_input = page.locator("input[type='password']")
    try:
        password_input.wait_for(state="visible", timeout=10000)
        password_input.fill(MEDIUM_PASSWORD)
    except PTimeout:
        return False

    # Submit password
    try:
        submit_btn.wait_for(state="visible", timeout=5000)
        submit_btn.click()
    except PTimeout:
        pass

    # Wait for login to complete — should navigate away from signin
    try:
        page.wait_for_url("https://medium.com/**", timeout=15000)
    except PTimeout:
        pass

    if "signin" in page.url:
        print("  [MEDIUM] Login failed — still on signin page")
        return False

    print("  [MEDIUM] Login successful")
    return True


def publish_via_playwright(
    title: str,
    content_text: str,
    tags: Optional[list[str]] = None,
    dry_run: bool = False,
) -> dict:
    """Publish to Medium via Playwright browser automation.

    Fallback when the Medium API token isn't available.
    Uses proper Playwright wait strategies (locator auto-waiting,
    wait_for_url, wait_for_selector) rather than fixed time.sleep calls.

    Args:
        title: Post title.
        content_text: Post body (markdown or plain text).
        tags: Optional tags for the post.
        dry_run: If True, simulate without posting.

    Returns:
        Dict with status and URL if successful.
    """
    if not PLAYWRIGHT_AVAILABLE:
        return {
            "status": "error",
            "error": "playwright not installed. Run: pip install playwright && playwright install chromium",
        }

    if not MEDIUM_EMAIL or not MEDIUM_PASSWORD:
        return {
            "status": "error",
            "error": "MEDIUM_EMAIL or MEDIUM_PASSWORD not set in .env",
        }

    if dry_run:
        print(f"  [DRY-RUN] Would post to Medium via Playwright:")
        print(f"            Title: {title[:100]}")
        return {"status": "dry_run", "title": title[:100]}

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(
                viewport={"width": 1280, "height": 900},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            )
            page = context.new_page()

            # Step 1: Log in with proper waits
            if not _medium_login(page):
                page.close()
                browser.close()
                return {"status": "error", "error": "Medium login failed"}

            # Step 2: Navigate to new story
            print("  [MEDIUM] Navigating to new story...")
            page.goto("https://medium.com/new-story", wait_until="networkidle")

            # Step 3: Fill title
            # Medium's title field: h3 with storyTitle data-testid
            title_input = page.locator(
                "h3[data-testid='storyTitle'], "
                "h3[aria-label*='title'], "
                "h3[data-selectable-paragraph]"
            )
            try:
                title_input.wait_for(state="visible", timeout=10000)
                title_input.click()
                title_input.fill(title)
                print(f"  [MEDIUM] Title filled: {title[:80]}")
            except PTimeout:
                print("  [MEDIUM] Warning: could not find title field, continuing anyway")

            # Step 4: Fill body — Medium uses contenteditable div
            body_el = page.locator(
                "div[data-testid='storyBody'], "
                "div[contenteditable='true']"
            )
            try:
                body_el.wait_for(state="visible", timeout=10000)
                body_el.click()
                body_el.fill(content_text)
                print(f"  [MEDIUM] Body filled ({len(content_text)} chars)")
            except PTimeout:
                print("  [MEDIUM] Warning: could not find body editor, continuing")

            # Step 5: Add tags if provided
            if tags:
                try:
                    tag_input = page.locator("input[placeholder*='tag']")
                    tag_input.wait_for(state="visible", timeout=5000)
                    for tag in tags[:3]:  # Max 3 via automation
                        tag_input.fill(tag)
                        tag_input.press("Enter")
                    print(f"  [MEDIUM] Tags added: {tags[:3]}")
                except PTimeout:
                    print("  [MEDIUM] Could not find tag input")
                    pass

            # Step 6: Publish or save as draft
            publish_btn = page.locator(
                "button:has-text('Publish'), "
                "button[aria-label*='Publish']"
            )
            try:
                publish_btn.wait_for(state="visible", timeout=10000)
                publish_btn.click()
                print("  [MEDIUM] Published!")
            except PTimeout:
                print("  [MEDIUM] Could not find Publish button — saved as draft")

            # Wait for post-publish navigation
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except PTimeout:
                pass

            final_url = page.url
            page.close()
            browser.close()

            return {
                "status": "published",
                "platform": "medium",
                "url": final_url,
                "method": "playwright",
            }

    except Exception as e:
        return {"status": "error", "error": str(e)}


def process_entry(entry_path: Path, dry_run: bool = False) -> dict:
    """Process a single pending Medium entry.

    First tries the Medium API. Falls back to Playwright if the API token
    isn't configured.

    Args:
        entry_path: Path to the pending JSON file.
        dry_run: If True, simulate without posting.

    Returns:
        Dict with status and details.
    """
    try:
        data = json.loads(entry_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return {"status": "error", "error": f"Failed to parse: {e}", "file": str(entry_path)}

    content = data.get("content", {})
    formatted_caption = content.get("formatted_caption", "")
    hook = content.get("hook", "")
    hashtags = content.get("hashtags", [])

    # Build title and body (Medium needs a proper title)
    title = hook or (formatted_caption[:100] if formatted_caption else "From The Calm Mind")
    body = formatted_caption or title

    # Extract tags from hashtags
    tags = [h.lstrip("#") for h in hashtags] if hashtags else []

    print(f"\n  [MEDIUM] Processing: {entry_path.name}")
    print(f"           Title: {title[:80]}")

    # Try API first, fall back to Playwright
    result = publish_via_api(
        title=title,
        content_text=body,
        tags=tags,
        publish_status="draft",  # Draft by default for review
        dry_run=dry_run,
    )

    if result.get("status") == "skip" and result.get("reason", "").startswith("MEDIUM_API_TOKEN"):
        # No API token — try Playwright
        print(f"  [MEDIUM] No API token, trying Playwright...")
        result = publish_via_playwright(
            title=title,
            content_text=body,
            tags=tags,
            dry_run=dry_run,
        )

    if result.get("status") in ("published",):
        archive_path = ARCHIVED_DIR / entry_path.name
        shutil.move(str(entry_path), str(archive_path))
        print(f"  [ARCHIVED] {entry_path.name}")
    elif result.get("status") == "error":
        error_path = ERROR_DIR / entry_path.name
        shutil.move(str(entry_path), str(error_path))
        print(f"  [ERROR] Moved to errors/: {entry_path.name}")

    result["file"] = str(entry_path)
    return result


def process_all(dry_run: bool = False) -> list[dict]:
    """Process all pending Medium entries.

    Args:
        dry_run: If True, simulate without posting.

    Returns:
        List of result dicts.
    """
    pending = list_pending()
    if not pending:
        print("  [MEDIUM] No pending entries.")
        return []

    if not MEDIUM_EMAIL or not MEDIUM_PASSWORD:
        print("  [MEDIUM] WARNING: MEDIUM_EMAIL/PASSWORD not set — may fail")
        if not MEDIUM_API_TOKEN:
            print("  [MEDIUM] Also no MEDIUM_API_TOKEN — cannot post at all")

    print(f"\n  [MEDIUM] Found {len(pending)} pending entries")
    results = []

    for entry_path in pending:
        result = process_entry(entry_path, dry_run=dry_run)
        results.append(result)

    published = sum(1 for r in results if r.get("status") == "published")
    failed = sum(1 for r in results if r.get("status") == "error")
    print(f"\n  [MEDIUM] Summary: {published} posted, {failed} failed")
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Medium Auto-Poster — publish pending content to Medium"
    )
    parser.add_argument("--process", action="store_true", help="Process all pending entries")
    parser.add_argument("--dry-run", action="store_true", help="Simulate without posting")
    parser.add_argument("--list-pending", action="store_true", help="List pending entries")

    args = parser.parse_args()

    if args.list_pending:
        pending = list_pending()
        if not pending:
            print("No pending entries.")
            return
        print(f"\nPending ({len(pending)}):")
        for p in pending:
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                hook = data.get("content", {}).get("hook", "")
                print(f"  {p.name} — {hook[:80]}")
            except (json.JSONDecodeError, OSError):
                print(f"  {p.name} [PARSE ERROR]")
        return

    if args.process:
        process_all(dry_run=args.dry_run)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
