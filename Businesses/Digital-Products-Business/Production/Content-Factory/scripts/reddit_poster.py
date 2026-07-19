"""Reddit Auto-Poster — intelligent posting with NVIDIA LLM.

Uses NVIDIA LLM (via Creative/provider.py chain) to select the best
subreddit for each piece of content, adapt it to subreddit rules, and
generate a well-crafted Reddit post (title + body) with no manual review.

Pipeline:
  1. Read approved JSON from output/pending-publishes/reddit/approved/
     (content must pass Decision Gate first — see scripts/decision_gate.py)
  2. LLM selects best subreddit & adapts content
  3. Post via Playwright to old.reddit.com (stable HTML form selectors)
  4. Archive or error-tag the entry

Requires: playwright (pip install playwright && playwright install chromium)

Usage:
    python scripts/reddit_poster.py --process           # Post all pending
    python scripts/reddit_poster.py --process --dry-run  # Preview only
    python scripts/reddit_poster.py --list-pending       # Show pending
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
# Use config.call_llm_json which routes through NVIDIA → OpenRouter → Gemini
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import call_llm_json, now_iso

# ── Default Subreddit Recommendations (topic -> subreddit) ──────────────────────
DEFAULT_SUBREDDITS = {
    "anxiety": "anxietyrelief",
    "nervous system": "nervoussystem",
    "stress": "stress",
    "overthinking": "overthinking",
    "sleep": "insomnia",
    "meditation": "meditation",
    "mindfulness": "meditation",
    "breathing": "breathwork",
    "cbt": "CBT",
    "ptsd": "CPTSD",
    "panic": "panicdisorder",
}

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = FACTORY_DIR / "output"
APPROVED_DIR = OUTPUT_DIR / "pending-publishes" / "reddit" / "approved"
ARCHIVED_DIR = OUTPUT_DIR / "pending-publishes" / "reddit" / "archived"
ERROR_DIR = OUTPUT_DIR / "pending-publishes" / "reddit" / "errors"

for d in [ARCHIVED_DIR, ERROR_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Credentials ───────────────────────────────────────────────────────────────
if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)

REDDIT_USERNAME = os.getenv("REDDIT_USERNAME", "")
REDDIT_PASSWORD = os.getenv("REDDIT_PASSWORD", "")

# ── Playwright Check ──────────────────────────────────────────────────────────

PLAYWRIGHT_AVAILABLE = False
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    pass


# ── Helpers ───────────────────────────────────────────────────────────────────


def list_pending() -> list[Path]:
    """List all approved Reddit post JSON files (passed decision gate)."""
    return sorted([
        p for p in APPROVED_DIR.glob("*.json")
        if p.is_file() and "archived" not in p.parts and "errors" not in p.parts
    ])


# ── LLM-Powered Subreddit Selection & Content Adaptation ────────────────────


def select_subreddit(content: dict) -> str:
    """Use NVIDIA LLM to choose the best subreddit for this content.

    Falls back to DEFAULT_SUBREDDITS topic match if LLM call fails.
    """
    topic = content.get("topic", content.get("hook", ""))[:200]
    hook = content.get("hook", "")[:200]
    body = (content.get("formatted_caption", "") or
            content.get("body", "") or
            content.get("full_script", ""))[:500]

    prompt = f"""You are a Reddit community specialist. Choose the single best
subreddit for this mental-wellness / nervous-system content.

Content hook: {hook}
Body preview: {body}

Rules:
- Choose ONE subreddit name (without r/ prefix)
- Prefer mental-health, anxiety, neuroscience, or self-improvement subs
- Consider content tone and audience (educational vs personal)
- Return only the subreddit name, no explanation

Output JSON:
{{"subreddit": "subreddit_name"}}

Return ONLY valid JSON, no markdown."""

    result = call_llm_json(prompt, task="strategy", temperature=0.3, max_tokens=128)
    if result and "subreddit" in result:
        sub = result["subreddit"].strip().lstrip("r/")
        print(f"  [LLM] Selected subreddit: r/{sub}")
        return sub

    # Fallback: topic match
    topic_lower = topic.lower()
    for keyword, sub in DEFAULT_SUBREDDITS.items():
        if keyword in topic_lower:
            print(f"  [FALLBACK] Topic match: r/{sub}")
            return sub

    # Last resort
    print("  [FALLBACK] Default: r/anxietyrelief")
    return "anxietyrelief"


def adapt_content_for_reddit(content: dict) -> dict:
    """Use NVIDIA LLM to adapt content into a Reddit-compliant post.

    Returns dict with 'title' and 'body' keys.
    """
    hook = content.get("hook", "")[:300]
    formatted_caption = (content.get("formatted_caption", "") or
                         content.get("body", "") or
                         content.get("full_script", ""))[:1500]
    hashtags = content.get("hashtags", [])

    prompt = f"""You are a Reddit content specialist. Transform this mental-wellness
content into a high-quality Reddit post that follows Reddit's rules and will
perform well in the subreddit.

Source content:
Hook: {hook}
Body: {formatted_caption}

REDDIT RULES - YOU MUST FOLLOW:
1. NO self-promotion or links to products/services
2. NO referral links, affiliate codes, or spam
3. NO explicit call-to-action (no "get my free guide", "check out", etc.)
4. Write in a conversational, helpful, peer-to-peer tone
5. Be authentic — share value without selling
6. Do NOT include hashtags (Reddit doesn't use them in text posts)
7. Strip any social media handles (@handles) from the body
8. The title should be compelling but not clickbait
9. Keep body under 2000 characters for readability

Output JSON:
{{"title": "Post title (100-200 chars, engaging but accurate)",
  "body": "Post body text (conversational, no self-promotion, no hashtags)"}}

Return ONLY valid JSON, no markdown."""

    result = call_llm_json(prompt, task="strategy", temperature=0.4, max_tokens=1024)
    if result and "title" in result and "body" in result:
        # Clean out any stray hashtags or handles
        body = result["body"]
        if hashtags:
            for tag in hashtags:
                body = body.replace(f"#{tag}", "")
                body = body.replace(f"#{tag.capitalize()}", "")
        result["body"] = body.strip()
        print(f"  [LLM] Adapted content - title: {result['title'][:80]}...")
        return result

    # Fallback: construct manually from source
    title = hook[:200] if hook else "From The Calm Mind"
    body = formatted_caption
    # Strip hashtags
    for tag in hashtags:
        body = body.replace(f"#{tag}", "")
    print("  [FALLBACK] Using raw content")
    return {"title": title, "body": body.strip()}


# ── Playwright Reddit Submission ────────────────────────────────────────────


def _login(page) -> bool:
    """Log in to Reddit via www.reddit.com/login.

    Returns True if login appears successful.
    """
    print("  [REDDIT] Logging in...")
    page.goto("https://www.reddit.com/login/", wait_until="networkidle")

    username_input = page.locator(
        "input[name='username'], "
        "input[name='email'], "
        "input[type='text']"
    )
    try:
        username_input.wait_for(state="visible", timeout=15000)
        page.wait_for_timeout(500)
        username_input.fill(REDDIT_USERNAME)
    except PTimeout:
        print("  [REDDIT] Could not find username field")
        return False

    password_input = page.locator("input[name='password']")
    try:
        password_input.wait_for(state="visible", timeout=5000)
        password_input.fill(REDDIT_PASSWORD)
    except PTimeout:
        print("  [REDDIT] Could not find password field")
        return False

    submit_btn = page.locator("button[type='submit']")
    try:
        submit_btn.wait_for(state="visible", timeout=5000)
        submit_btn.click()
    except PTimeout:
        print("  [REDDIT] Could not find submit button")
        return False

    try:
        page.wait_for_url("https://www.reddit.com/?**", timeout=15000)
    except PTimeout:
        pass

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
    """Post a text submission to Reddit via old.reddit.com.

    Uses old.reddit.com for reliable HTML form-based submission with
    stable selectors.

    Args:
        title: Post title.
        text: Post body text.
        subreddit: Target subreddit name.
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
        print(f"            Title: {title[:120]}")
        print(f"            Body: {text[:300]}...")
        return {"status": "dry_run", "subreddit": subreddit, "title": title[:120]}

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
                return {"status": "error", "error": "Reddit login failed"}

            # Step 2: Navigate to old.reddit.com submit page
            submit_url = f"https://old.reddit.com/r/{subreddit}/submit"
            print(f"  [REDDIT] Navigating to {submit_url}...")
            page.goto(submit_url, wait_until="networkidle")
            page.wait_for_timeout(2000)

            # Step 3: Fill title
            title_input = page.locator("input[name='title']")
            try:
                title_input.wait_for(state="visible", timeout=10000)
                title_input.fill(title)
                print(f"  [REDDIT] Title filled: {title[:80]}")
            except PTimeout:
                print("  [REDDIT] Could not find title input")
                browser.close()
                return {"status": "error", "error": "Title field not found on old.reddit.com"}

            # Step 4: Select "text" post type
            try:
                text_tab = page.locator(
                    "a[href*='text'], "
                    "a:has-text('text'), "
                    "a:has-text('Text')"
                )
                text_tab.wait_for(state="visible", timeout=3000)
                text_tab.click()
                page.wait_for_timeout(1000)
                print("  [REDDIT] Selected text post type")
            except PTimeout:
                pass

            # Step 5: Fill body text
            text_area = page.locator(
                "textarea[name='text'], "
                "textarea[name='body'], "
                "textarea"
            )
            try:
                text_area.wait_for(state="visible", timeout=5000)
                text_area.click()
                text_area.fill(text)
                print(f"  [REDDIT] Body filled ({len(text)} chars)")
            except PTimeout:
                print("  [REDDIT] Could not find body textarea")
                browser.close()
                return {"status": "error", "error": "Body textarea not found"}

            # Step 6: Handle reCAPTCHA if present
            try:
                recaptcha = page.locator("div.recaptcha-checkbox")
                recaptcha.wait_for(state="visible", timeout=2000)
                recaptcha.click()
                print("  [REDDIT] Clicked reCAPTCHA (may need human intervention)")
                page.wait_for_timeout(5000)
            except PTimeout:
                pass

            # Step 7: Click submit
            submit_btn = page.locator(
                "button[accesskey='s'], "
                "button[type='submit'], "
                "input[type='submit'][name='submit'], "
                "input[type='submit']"
            )
            try:
                submit_btn.wait_for(state="visible", timeout=5000)
                submit_btn.scroll_into_view_if_needed()
                page.wait_for_timeout(500)
                submit_btn.click()
                print("  [REDDIT] Post submitted")
            except PTimeout:
                print("  [REDDIT] Could not find submit button")
                browser.close()
                return {"status": "error", "error": "Submit button not found"}

            # Step 8: Wait for post confirmation
            try:
                page.wait_for_url(
                    "https://old.reddit.com/r/**/comments/**",
                    timeout=30000,
                )
                current_url = page.url
                print(f"  [REDDIT] Published: {current_url}")
                browser.close()
                return {
                    "status": "published",
                    "platform": "reddit",
                    "subreddit": subreddit,
                    "url": current_url,
                }
            except PTimeout:
                pass

            if "comments" in page.url:
                browser.close()
                return {
                    "status": "published",
                    "platform": "reddit",
                    "subreddit": subreddit,
                    "url": page.url,
                }

            if "submit" not in page.url:
                browser.close()
                return {
                    "status": "submitted",
                    "platform": "reddit",
                    "note": "Post submitted, URL not confirmed",
                }

            browser.close()
            return {
                "status": "error",
                "error": "Post submission did not complete",
            }

    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── Processing Pipeline ─────────────────────────────────────────────────────


def _log_dispatch(entry_id: str, subreddit: str, result: dict) -> None:
    """Log a dispatch event to the pipeline log."""
    log_file = FACTORY_DIR / "output" / "publishing" / "dispatch_log.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "source": "reddit_poster",
            "pipeline": "reddit-auto-post",
            "entry_id": entry_id,
            "subreddit": subreddit,
            "status": result.get("status", "unknown"),
            "url": result.get("url", ""),
            "error": result.get("error", ""),
            "timestamp": now_iso(),
        }) + "\n")


def process_entry(entry_path: Path, dry_run: bool = False) -> dict:
    """Process a single pending Reddit post entry with LLM intelligence.

    1. Load the pending JSON
    2. LLM selects the best subreddit
    3. LLM adapts content for Reddit (title + body, no self-promotion)
    4. Post via Playwright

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

    print(f"\n  [REDDIT] Processing: {entry_path.name}")

    # Step 1: Select the best subreddit via LLM
    subreddit = select_subreddit(content)

    # Step 2: Adapt content for Reddit via LLM
    adapted = adapt_content_for_reddit(content)
    title = adapted.get("title", content.get("hook", "")[:200])
    body = adapted.get("body", "")

    # Step 3: Post
    result = post_to_reddit(
        title=title,
        text=body,
        subreddit=subreddit,
        dry_run=dry_run,
    )

    # Step 4: Log dispatch
    result["subreddit"] = subreddit
    result["content_length"] = len(body)
    _log_dispatch(entry_id, subreddit, result)

    # Step 5: Archive or error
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
    """Process all pending Reddit posting entries with LLM intelligence.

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

    print(f"\n  [REDDIT] Found {len(pending)} pending entries — using NVIDIA LLM")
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
        description="Reddit Auto-Poster — intelligent NVIDIA LLM-powered posting"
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
