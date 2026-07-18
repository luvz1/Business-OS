"""Reddit Auto-Poster — publishes pending content via Playwright browser automation.

Reads pending entries from output/pending-publishes/reddit/ (created by the
PublishingBridge) and posts them to Reddit using browser automation with
proper Playwright wait strategies (no time.sleep).

Requires: playwright (pip install playwright && playwright install chromium)

Usage:
    python scripts/reddit_poster.py --process          # Post all pending
    python scripts/reddit_poster.py --process --dry-run # Preview only
    python scripts/reddit_poster.py --list-pending      # Show pending
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
from datetime import datetime, timezone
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
PENDING_DIR = OUTPUT_DIR / "pending-publishes" / "reddit"
ARCHIVED_DIR = PENDING_DIR / "archived"
ERROR_DIR = PENDING_DIR / "errors"

for d in [ARCHIVED_DIR, ERROR_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Credentials ───────────────────────────────────────────────────────────────
if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)

REDDIT_USERNAME = os.getenv("REDDIT_USERNAME", "")
REDDIT_PASSWORD = os.getenv("REDDIT_PASSWORD", "")
REDDIT_EMAIL = os.getenv("REDDIT_EMAIL", "")

# ── Playwright Check ──────────────────────────────────────────────────────────

PLAYWRIGHT_AVAILABLE = False
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    pass


# ── Helpers ───────────────────────────────────────────────────────────────────


def list_pending() -> list[Path]:
    """List all pending Reddit post JSON files."""
    return sorted([
        p for p in PENDING_DIR.glob("*.json")
        if p.is_file() and "archived" not in p.parts and "errors" not in p.parts
    ])


def _login(page) -> bool:
    """Log in to Reddit with proper wait strategies.

    Returns True if login appears successful.
    """
    print("  [REDDIT] Logging in...")
    page.goto("https://www.reddit.com/login/", wait_until="networkidle")

    # Wait for the username field to be visible
    username_input = page.locator("input[name='username']")
    username_input.wait_for(state="visible", timeout=15000)
    username_input.fill(REDDIT_USERNAME)

    # Fill password
    password_input = page.locator("input[name='password']")
    password_input.wait_for(state="visible", timeout=5000)
    password_input.fill(REDDIT_PASSWORD)

    # Click submit and wait for navigation away from login
    submit_btn = page.locator("button[type='submit']")
    submit_btn.wait_for(state="visible", timeout=5000)
    submit_btn.click()

    # Wait for the URL to leave the login page or for the homepage to load
    try:
        page.wait_for_url("https://www.reddit.com/**", timeout=15000)
    except PTimeout:
        # If URL didn't change, check for error message
        error_el = page.locator(".AnimatedForm__errorMessage")
        try:
            error_el.wait_for(state="visible", timeout=3000)
            print(f"  [REDDIT] Login error: {error_el.inner_text()}")
            return False
        except PTimeout:
            pass

    # Verify we actually left the login page
    if "login" in page.url:
        print("  [REDDIT] Login failed — still on login page")
        return False

    print("  [REDDIT] Login successful")
    return True


def post_to_reddit(
    title: str,
    text: str,
    subreddit: str = "anxietyrelief",
    dry_run: bool = False,
) -> dict:
    """Post a text submission to Reddit via Playwright browser automation.

    Uses proper Playwright wait strategies (page.locator auto-waiting,
    wait_for_url, wait_for_selector) rather than fixed time.sleep calls.

    Args:
        title: Post title (required by Reddit).
        text: Post body text.
        subreddit: Target subreddit name (without r/).
        dry_run: If True, simulate without posting.

    Returns:
        Dict with status and post URL if successful.
    """
    if not PLAYWRIGHT_AVAILABLE:
        return {
            "status": "error",
            "error": "playwright not installed. Run: pip install playwright && playwright install chromium",
        }

    if not REDDIT_USERNAME or not REDDIT_PASSWORD:
        return {
            "status": "error",
            "error": "REDDIT_USERNAME or REDDIT_PASSWORD not set in .env",
        }

    if dry_run:
        print(f"  [DRY-RUN] Would post to r/{subreddit}:")
        print(f"            Title: {title[:100]}")
        print(f"            Body: {text[:200]}...")
        return {"status": "dry_run", "subreddit": subreddit, "title": title[:100]}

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
            if not _login(page):
                page.close()
                browser.close()
                return {"status": "error", "error": "Reddit login failed"}

            # Step 2: Navigate to submit page
            print(f"  [REDDIT] Navigating to r/{subreddit}/submit...")
            page.goto(f"https://www.reddit.com/r/{subreddit}/submit", wait_until="networkidle")

            # Step 3: Fill in the post form
            # Try the title field — Reddit uses either textarea or rich-text title field
            title_input = page.locator("textarea[name='title'], input[name='title']")
            try:
                title_input.wait_for(state="visible", timeout=8000)
                title_input.fill(title)
                print(f"  [REDDIT] Title filled: {title[:80]}")
            except PTimeout:
                # Try the rich text editor title field
                try:
                    title_el = page.locator("[aria-label='Post title']")
                    title_el.wait_for(state="visible", timeout=5000)
                    title_el.fill(title)
                    print(f"  [REDDIT] Title filled (rich editor): {title[:80]}")
                except PTimeout:
                    print("  [REDDIT] Warning: could not find title field")

            # Fill body — Reddit uses contenteditable div or textarea
            body_area = page.locator(
                "div[role='textbox'][aria-label*='Text'], "
                "textarea[name='text'], "
                "[contenteditable='true']"
            )
            try:
                body_area.wait_for(state="visible", timeout=8000)
                body_area.fill(text)
                print(f"  [REDDIT] Body filled ({len(text)} chars)")
            except PTimeout:
                print("  [REDDIT] Warning: could not find body editor, continuing")

            # Step 4: Click Post/Submit button
            submit_btn = page.locator(
                "button[type='submit'], "
                "button[aria-label*='Post'], "
                "button:has-text('Post')"
            )
            try:
                submit_btn.wait_for(state="visible", timeout=8000)
                submit_btn.click()
                print("  [REDDIT] Post submitted")
            except PTimeout:
                print("  [REDDIT] Warning: could not find submit button")
                page.close()
                browser.close()
                return {
                    "status": "error",
                    "error": "Submit button not found",
                }

            # Wait for post confirmation — Reddit navigates to /comments/ page
            try:
                page.wait_for_url("**/comments/**", timeout=20000)
                current_url = page.url
                page.close()
                browser.close()
                return {
                    "status": "published",
                    "platform": "reddit",
                    "subreddit": subreddit,
                    "url": current_url,
                }
            except PTimeout:
                pass

            page.close()
            browser.close()
            return {
                "status": "submitted",
                "platform": "reddit",
                "note": "Post submitted but confirmation URL not captured",
            }

    except Exception as e:
        return {"status": "error", "error": str(e)}


def process_entry(entry_path: Path, dry_run: bool = False) -> dict:
    """Process a single pending Reddit post entry.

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
    hashtags = content.get("hashtags", [])
    hook = content.get("hook", "")

    # Build title and body
    title = hook or (formatted_caption[:120] if formatted_caption else "From The Calm Mind")
    # Strip hashtags from body for Reddit
    body = formatted_caption
    if hashtags:
        body = body.strip()
        for tag in hashtags:
            body = body.replace(f" #{tag}", "")

    print(f"\n  [REDDIT] Processing: {entry_path.name}")
    print(f"           Title: {title[:80]}")

    # Default subreddit — can be overridden in content
    subreddit = content.get("subreddit", "anxietyrelief")

    result = post_to_reddit(
        title=title,
        text=body,
        subreddit=subreddit,
        dry_run=dry_run,
    )

    if result.get("status") in ("published", "submitted"):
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
    """Process all pending Reddit posting entries.

    Args:
        dry_run: If True, simulate without posting.

    Returns:
        List of result dicts.
    """
    pending = list_pending()
    if not pending:
        print("  [REDDIT] No pending entries.")
        return []

    if not REDDIT_USERNAME or not REDDIT_PASSWORD:
        print("  [REDDIT] Credentials not configured (REDDIT_USERNAME/PASSWORD in .env)")
        return [{"status": "error", "error": "REDDIT_USERNAME or REDDIT_PASSWORD not set"}]

    print(f"\n  [REDDIT] Found {len(pending)} pending entries")
    results = []

    for entry_path in pending:
        result = process_entry(entry_path, dry_run=dry_run)
        results.append(result)

    published = sum(1 for r in results if r.get("status") in ("published", "submitted"))
    failed = sum(1 for r in results if r.get("status") == "error")
    print(f"\n  [REDDIT] Summary: {published} posted, {failed} failed")
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Reddit Auto-Poster — publish pending content to Reddit"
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
