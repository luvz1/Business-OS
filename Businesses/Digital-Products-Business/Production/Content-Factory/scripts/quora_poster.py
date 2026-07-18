"""Quora Auto-Poster — publishes pending content via Playwright browser automation.

Reads pending entries from output/pending-publishes/quora/ (created by the
PublishingBridge) and posts them to Quora using browser automation with
proper Playwright wait strategies (no time.sleep).

Requires: playwright (pip install playwright && playwright install chromium)

Usage:
    python scripts/quora_poster.py --process          # Post all pending
    python scripts/quora_poster.py --process --dry-run # Preview only
    python scripts/quora_poster.py --list-pending      # Show pending
"""

from __future__ import annotations

import json
import logging
import os
import shutil
import sys
import time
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
PENDING_DIR = OUTPUT_DIR / "pending-publishes" / "quora"
ARCHIVED_DIR = PENDING_DIR / "archived"
ERROR_DIR = PENDING_DIR / "errors"

for d in [ARCHIVED_DIR, ERROR_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Credentials ───────────────────────────────────────────────────────────────
if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)

QUORA_EMAIL = os.getenv("QUORA_EMAIL", "")
QUORA_USERNAME = os.getenv("QUORA_USERNAME", "")
QUORA_PASSWORD = os.getenv("QUORA_PASSWORD", "")

# ── Playwright Check ──────────────────────────────────────────────────────────

PLAYWRIGHT_AVAILABLE = False
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    pass


# ── Helpers ───────────────────────────────────────────────────────────────────


def list_pending() -> list[Path]:
    """List all pending Quora post JSON files."""
    return sorted([
        p for p in PENDING_DIR.glob("*.json")
        if p.is_file() and "archived" not in p.parts and "errors" not in p.parts
    ])


def _login(page) -> bool:
    """Log in to Quora with proper wait strategies.

    Returns True if login appears successful.
    """
    print("  [QUORA] Logging in...")
    page.goto("https://www.quora.com/", wait_until="networkidle")

    # Check if already logged in (homepage loaded with feed)
    try:
        page.wait_for_url("https://www.quora.com/**", timeout=5000)
        if "login" not in page.url.lower():
            print("  [QUORA] Already logged in")
            return True
    except PTimeout:
        pass

    # Click "Login" or "Log In" button to open the login form
    try:
        login_btn = page.locator("a:has-text('Login'), button:has-text('Log In')")
        login_btn.wait_for(state="visible", timeout=8000)
        login_btn.click()
    except PTimeout:
        # Might already be on login page
        pass

    # Fill email/username — Quora may show email or username field
    email_input = page.locator("input[name='email'], input[type='email']")
    try:
        email_input.wait_for(state="visible", timeout=10000)
        email_input.fill(QUORA_EMAIL)
    except PTimeout:
        # Try alternative text field (Quora sometimes uses a generic text input)
        try:
            alt_input = page.locator("input[type='text'], input[placeholder*='Email']")
            alt_input.wait_for(state="visible", timeout=5000)
            alt_input.fill(QUORA_EMAIL)
        except PTimeout:
            return False

    # Fill password
    password_input = page.locator("input[name='password'], input[type='password']")
    try:
        password_input.wait_for(state="visible", timeout=5000)
        password_input.fill(QUORA_PASSWORD)
    except PTimeout:
        pass

    # Click submit
    submit_btn = page.locator(
        "button[type='submit'], input[type='submit'], button:has-text('Login')"
    )
    try:
        submit_btn.wait_for(state="visible", timeout=5000)
        submit_btn.click()
    except PTimeout:
        pass

    # Wait for navigation away from login page
    try:
        page.wait_for_url("https://www.quora.com/**", timeout=15000)
    except PTimeout:
        pass

    # Verify login success
    if "login" in page.url.lower():
        print("  [QUORA] Login failed — still on login page")
        return False

    print("  [QUORA] Login successful")
    return True


def post_to_quora(
    text: str,
    topic: str = "",
    dry_run: bool = False,
) -> dict:
    """Post content to Quora as an answer via Playwright.

    Uses proper Playwright wait strategies (locator auto-waiting,
    wait_for_url, wait_for_selector) rather than fixed time.sleep calls.

    Args:
        text: Content text to post.
        topic: Topic/context for the post.
        dry_run: If True, simulate without posting.

    Returns:
        Dict with status and URL if successful.
    """
    if not PLAYWRIGHT_AVAILABLE:
        return {
            "status": "error",
            "error": "playwright not installed. Run: pip install playwright && playwright install chromium",
        }

    if not QUORA_EMAIL or not QUORA_PASSWORD:
        return {
            "status": "error",
            "error": "QUORA_EMAIL or QUORA_PASSWORD not set in .env",
        }

    if dry_run:
        print(f"  [DRY-RUN] Would post to Quora:")
        print(f"            Content: {text[:200]}...")
        return {"status": "dry_run", "text_preview": text[:100]}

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
                return {"status": "error", "error": "Quora login failed"}

            # Step 2: Navigate to answer page
            print("  [QUORA] Navigating to answer page...")
            page.goto("https://www.quora.com/answer", wait_until="networkidle")

            # Step 3: Wait for and fill the editor
            # Quora uses contenteditable div for answers
            editor = page.locator(
                "div[contenteditable='true'], "
                "div.q-text.qu-editor, "
                "div[role='textbox']"
            )
            try:
                editor.wait_for(state="visible", timeout=10000)
                editor.click()
                editor.fill(text)
                print(f"  [QUORA] Content filled ({len(text)} chars)")
            except PTimeout:
                # Try alternative editor selector
                try:
                    editor_alt = page.locator(".q-box .q_text")
                    editor_alt.wait_for(state="visible", timeout=5000)
                    editor_alt.click()
                    editor_alt.fill(text)
                    print(f"  [QUORA] Content filled (alt editor)")
                except PTimeout:
                    print("  [QUORA] Warning: could not find editor, continuing")

            # Step 4: Click Submit/Post button
            submit_btn = page.locator(
                "button:has-text('Submit'), "
                "button:has-text('Post'), "
                "button[type='submit']"
            )
            try:
                submit_btn.wait_for(state="visible", timeout=8000)
                submit_btn.click()
                print("  [QUORA] Content submitted")
            except PTimeout:
                print("  [QUORA] Warning: could not find submit button")
                page.close()
                browser.close()
                return {
                    "status": "error",
                    "error": "Submit button not found",
                }

            # Wait for navigation after posting
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except PTimeout:
                pass

            final_url = page.url
            page.close()
            browser.close()

            return {
                "status": "published",
                "platform": "quora",
                "url": final_url,
            }

    except Exception as e:
        return {"status": "error", "error": str(e)}


def process_entry(entry_path: Path, dry_run: bool = False) -> dict:
    """Process a single pending Quora entry.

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

    text = hook or formatted_caption
    topic = content.get("topic", data.get("topic", "anxiety relief"))

    print(f"\n  [QUORA] Processing: {entry_path.name}")
    print(f"           Text: {text[:80]}")

    result = post_to_quora(text=text, topic=topic, dry_run=dry_run)

    if result.get("status") == "published":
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
    """Process all pending Quora entries.

    Args:
        dry_run: If True, simulate without posting.

    Returns:
        List of result dicts.
    """
    pending = list_pending()
    if not pending:
        print("  [QUORA] No pending entries.")
        return []

    if not QUORA_EMAIL or not QUORA_PASSWORD:
        print("  [QUORA] Credentials not configured (QUORA_EMAIL/PASSWORD in .env)")
        return [{"status": "error", "error": "QUORA_EMAIL or QUORA_PASSWORD not set"}]

    print(f"\n  [QUORA] Found {len(pending)} pending entries")
    results = []

    for entry_path in pending:
        result = process_entry(entry_path, dry_run=dry_run)
        results.append(result)

    published = sum(1 for r in results if r.get("status") == "published")
    failed = sum(1 for r in results if r.get("status") == "error")
    print(f"\n  [QUORA] Summary: {published} posted, {failed} failed")
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Quora Auto-Poster — publish pending content to Quora"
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
