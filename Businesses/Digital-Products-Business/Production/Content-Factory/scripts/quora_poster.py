"""Quora Auto-Poster — intelligent posting with NVIDIA LLM.

Uses NVIDIA LLM (via Creative/provider.py chain) to adapt content into
authoritative Quora-format answers and posts them via Playwright.

Pipeline:
  1. Read approved JSON from output/pending-publishes/quora/approved/
     (content must pass Decision Gate first — see scripts/decision_gate.py)
  2. LLM adapts content into Quora post/answer format
  3. Post via Playwright to quora.com
  4. Archive or error-tag the entry

Quora format rules (enforced by LLM prompt):
  - Authoritative, value-first tone with credibility markers
  - Conversational but detailed (500-1500 chars ideal)
  - NO hashtags, NO social handles, NO explicit product links
  - Format: hook → value body → natural closing

Usage:
    python scripts/quora_poster.py --process           # Post all pending
    python scripts/quora_poster.py --process --dry-run  # Preview only
    python scripts/quora_poster.py --list-pending       # Show pending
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

# ── LLM Imports ─────────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm_json, now_iso

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = FACTORY_DIR / "output"
APPROVED_DIR = OUTPUT_DIR / "pending-publishes" / "quora" / "approved"
ARCHIVED_DIR = OUTPUT_DIR / "pending-publishes" / "quora" / "archived"
ERROR_DIR = OUTPUT_DIR / "pending-publishes" / "quora" / "errors"

for d in [ARCHIVED_DIR, ERROR_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Credentials ───────────────────────────────────────────────────────────────
if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)

QUORA_EMAIL = os.getenv("QUORA_EMAIL", "")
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
    """List all approved Quora post JSON files (passed decision gate)."""
    return sorted([
        p for p in APPROVED_DIR.glob("*.json")
        if p.is_file() and "archived" not in p.parts and "errors" not in p.parts
    ])


# ── LLM-Powered Content Adaptation ──────────────────────────────────────────


def adapt_content_for_quora(content: dict) -> str:
    """Use NVIDIA LLM to adapt content into a Quora post/answer.

    Quora is a Q&A platform — content should read like an authoritative,
    helpful answer written by someone with genuine experience.

    Returns the adapted text string.
    """
    hook = content.get("hook", "")[:300]
    formatted_caption = (content.get("formatted_caption", "") or
                         content.get("body", "") or
                         content.get("full_script", ""))[:1500]
    hashtags = content.get("hashtags", [])
    cta = content.get("cta", "")[:200]

    prompt = f"""You are a Quora content specialist. Transform this mental-wellness
content into a high-quality Quora post — written as an authoritative, helpful answer
that provides genuine value.

Source content:
Hook: {hook}
Body: {formatted_caption}
CTA: {cta}

QUORA FORMAT RULES — STRICTLY ENFORCED:
1. Write as a valuable, peer-to-peer answer (NOT promotional)
2. Open with a hook that validates the reader's experience ("If you've ever felt...")
3. Include 1-2 credibility markers naturally ("After working with hundreds of..." or "Research shows...")
4. Provide actionable steps or insights in the middle
5. Close with a brief wrap-up — no call-to-action
6. NO self-promotion, product links, or "link in bio"
7. NO hashtags, NO social media handles (@mentions)
8. NO referral codes, NO "check out my" language
9. Keep the body under 3000 characters
10. Use natural paragraph breaks for readability

Output JSON:
{{"adapted_text": "The complete Quora post text following all rules above."}}

Return ONLY valid JSON, no markdown."""

    result = call_llm_json(prompt, task="strategy", temperature=0.4, max_tokens=1024)
    if result and "adapted_text" in result:
        text = result["adapted_text"]
        # Strip any leftover hashtags
        if hashtags:
            for tag in hashtags:
                text = text.replace(f"#{tag}", "")
                text = text.replace(f"#{tag.capitalize()}", "")
        print(f"  [LLM] Adapted content ({len(text)} chars)")
        return text.strip()

    # Fallback: use source content, just strip hashtags and handles
    text = hook or formatted_caption
    if hashtags:
        for tag in hashtags:
            text = text.replace(f" #{tag}", "")
    if cta:
        # Strip promotional language from CTA
        text = text.replace(cta, "I hope this helps someone.")
    print(f"  [FALLBACK] Using raw content ({len(text)} chars)")
    return text.strip()


# ── Playwright Quora Submission ─────────────────────────────────────────────


def _login(page) -> bool:
    """Log in to Quora with robust selector coverage.

    Returns True if login appears successful.
    """
    print("  [QUORA] Logging in...")
    page.goto("https://www.quora.com/", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    # Check if already logged in
    if "login" not in page.url.lower() and "sign" not in page.url.lower():
        try:
            feed = page.locator("div[class*='feed'], div[class*='Feed'], nav")
            feed.wait_for(state="visible", timeout=5000)
            print("  [QUORA] Already logged in")
            return True
        except PTimeout:
            pass

    page.goto("https://www.quora.com/login", wait_until="domcontentloaded")
    page.wait_for_timeout(3000)

    email_input = page.locator(
        "input[name='email'], "
        "input[type='email'], "
        "input[autocomplete='username'], "
        "input[placeholder*='email'], "
        "input[placeholder*='Email'], "
        "input[data-testid*='email']"
    )
    try:
        email_input.wait_for(state="visible", timeout=10000)
        page.wait_for_timeout(500)
        email_input.click()
        email_input.fill(QUORA_EMAIL)
        print("  [QUORA] Email filled")
    except PTimeout:
        print("  [QUORA] Could not find email field")
        return False

    page.wait_for_timeout(500)

    password_input = page.locator(
        "input[name='password'], "
        "input[type='password'], "
        "input[autocomplete='current-password'], "
        "input[data-testid*='password']"
    )
    try:
        password_input.wait_for(state="visible", timeout=5000)
        password_input.click()
        password_input.fill(QUORA_PASSWORD)
        print("  [QUORA] Password filled")
    except PTimeout:
        print("  [QUORA] Could not find password field")
        return False

    page.wait_for_timeout(500)

    submit_btn = page.locator(
        "button[type='submit'], "
        "input[type='submit'], "
        "button:has-text('Sign in'), "
        "button:has-text('Login'), "
        "button:has-text('Log In')"
    )
    try:
        submit_btn.wait_for(state="visible", timeout=5000)
        submit_btn.click()
        print("  [QUORA] Submitted login form")
    except PTimeout:
        print("  [QUORA] Could not find submit button")
        return False

    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except PTimeout:
        pass
    page.wait_for_timeout(3000)

    if "login" in page.url.lower() or "sign" in page.url.lower():
        print("  [QUORA] Login failed — still on login page")
        return False

    print("  [QUORA] Login successful")
    return True


def _get_text(page) -> str:
    """Extract page text for debugging."""
    try:
        text = page.evaluate("() => document.body.innerText.substring(0, 500)")
        return text.replace("\n", " ").strip()
    except Exception:
        return ""


def _click_submit_handler(page) -> bool:
    """Try all known submit button selectors."""
    submit_selectors = [
        "button[type='submit']:has-text('Submit')",
        "button[type='submit']:has-text('Post')",
        "button[type='submit']:has-text('Add')",
        "button:has-text('Submit')",
        "button:has-text('Post')",
        "button:has-text('Add Answer')",
        "button[data-testid*='submit']",
        "button[data-testid*='Submit']",
        "button[class*='submit']",
        "button[class*='Submit']",
        "button[class*='post']",
        "button[class*='Post']",
    ]
    for sel in submit_selectors:
        try:
            btn = page.locator(sel)
            btn.wait_for(state="visible", timeout=2000)
            btn.scroll_into_view_if_needed()
            page.wait_for_timeout(500)
            btn.click()
            print(f"  [QUORA] Clicked submit: {sel}")
            return True
        except PTimeout:
            continue
    return False


def post_to_quora(
    text: str,
    topic: str = "",
    dry_run: bool = False,
) -> dict:
    """Post content to Quora via Playwright.

    Args:
        text: LLM-adapted content text to post.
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
        print(f"  [DRY-RUN] Would post to Quora (topic: {topic or 'general'}):")
        print(f"            Content: {text[:300]}...")
        return {"status": "dry_run", "topic": topic, "text_preview": text[:100]}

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

            # Step 1: Log in
            if not _login(page):
                browser.close()
                return {"status": "error", "error": "Quora login failed"}

            # Step 2: Navigate to answer/create page
            print("  [QUORA] Navigating to answer page...")
            page.goto("https://www.quora.com/answer", wait_until="domcontentloaded")
            page.wait_for_timeout(3000)

            # Debug page state
            page_text = _get_text(page)
            print(f"  [QUORA] Page loaded: {page_text[:100]}")

            # Step 3: Find and fill the text editor
            editors = [
                "div[contenteditable='true'][role='textbox']",
                "div[contenteditable='true']",
                "div.q-text.qu-editor",
                "div[role='textbox']",
                "[data-slate-editor='true']",
                "div[class*='editor']",
                "div[class*='Editor']",
                "div[class*='answer'] div[contenteditable='true']",
                "div[class*='Answer'] div[contenteditable='true']",
            ]

            editor_found = False
            for sel in editors:
                try:
                    editor = page.locator(sel)
                    editor.wait_for(state="visible", timeout=2000)
                    editor.click()
                    page.wait_for_timeout(500)
                    editor.fill(text)
                    print(f"  [QUORA] Content filled via '{sel}' ({len(text)} chars)")
                    editor_found = True
                    break
                except PTimeout:
                    continue

            if not editor_found:
                print("  [QUORA] Could not find editor — trying home feed share box")

                page.goto("https://www.quora.com/", wait_until="domcontentloaded")
                page.wait_for_timeout(3000)

                share_boxes = [
                    "div[role='textbox']",
                    "div[contenteditable='true']",
                    "div[class*='CreatePost'] div[contenteditable='true']",
                    "div[class*='createPost'] div[contenteditable='true']",
                    "div[data-testid*='create']",
                    "div[class*='share'] div[contenteditable='true']",
                ]
                for sel in share_boxes:
                    try:
                        box = page.locator(sel)
                        box.wait_for(state="visible", timeout=2000)
                        box.click()
                        page.wait_for_timeout(500)
                        box.fill(text)
                        print(f"  [QUORA] Content filled in home feed box")
                        editor_found = True
                        break
                    except PTimeout:
                        continue

            if not editor_found:
                print("  [QUORA] Could not find any text editor")
                browser.close()
                return {"status": "error", "error": "Could not find Quora text editor"}

            page.wait_for_timeout(1000)

            # Step 4: Submit the post
            if not _click_submit_handler(page):
                print("  [QUORA] Could not find submit button")
                browser.close()
                return {"status": "error", "error": "Submit button not found"}

            # Wait for post-submission confirmation
            try:
                page.wait_for_load_state("networkidle", timeout=15000)
            except PTimeout:
                pass
            page.wait_for_timeout(3000)

            final_url = page.url
            browser.close()

            return {
                "status": "published",
                "platform": "quora",
                "url": final_url,
            }

    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── Processing Pipeline ─────────────────────────────────────────────────────


def _log_dispatch(entry_id: str, result: dict) -> None:
    """Log a dispatch event to the pipeline log."""
    log_file = FACTORY_DIR / "output" / "publishing" / "dispatch_log.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "source": "quora_poster",
            "pipeline": "quora-auto-post",
            "entry_id": entry_id,
            "status": result.get("status", "unknown"),
            "url": result.get("url", ""),
            "error": result.get("error", ""),
            "timestamp": now_iso(),
        }) + "\n")


def process_entry(entry_path: Path, dry_run: bool = False) -> dict:
    """Process a single pending Quora entry with LLM intelligence.

    1. Load the pending JSON
    2. LLM adapts content for Quora (authoritative answer format)
    3. Post via Playwright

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
    entry_id = data.get("id", entry_path.stem)
    topic = content.get("topic", data.get("topic", "anxiety relief"))

    print(f"\n  [QUORA] Processing: {entry_path.name}")

    # Step 1: Adapt content for Quora via LLM
    adapted_text = adapt_content_for_quora(content)

    # Step 2: Post
    result = post_to_quora(text=adapted_text, topic=topic, dry_run=dry_run)

    # Step 3: Log dispatch
    result["topic"] = topic
    result["content_length"] = len(adapted_text)
    _log_dispatch(entry_id, result)

    # Step 4: Archive or error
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
    """Process all pending Quora entries with LLM intelligence.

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

    print(f"\n  [QUORA] Found {len(pending)} pending entries — using NVIDIA LLM")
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
        description="Quora Auto-Poster — intelligent NVIDIA LLM-powered posting"
    )
    parser.add_argument("--process", action="store_true", help="Process all pending entries with LLM")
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
