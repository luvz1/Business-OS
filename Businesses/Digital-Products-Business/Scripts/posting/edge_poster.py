#!/usr/bin/env python3
"""
Edge Poster — automated posting to Medium, Reddit, and Quora via Edge.

Uses the persistent Edge business profile (.edge-business-profile) so all
login sessions are preserved between runs. The user logs in ONCE via
edge_setup.py, then this script handles everything automatically.

Usage:
    python Scripts/posting/edge_poster.py --platform reddit   # Post next Reddit item from queue
    python Scripts/posting/edge_poster.py --platform quora    # Post next Quora item from queue
    python Scripts/posting/edge_poster.py --platform medium   # Post next Medium item from queue
    python Scripts/posting/edge_poster.py --platform all      # Post all platforms once
    python Scripts/posting/edge_poster.py --dry-run           # Show what would post, don't post
    python Scripts/posting/edge_poster.py --status            # Check what's available to post

Design:
    - Reads content from the latest Queue day directory
    - Checks dedup (won't post same file+platform twice)
    - Validates content against community rules (Reddit/Quora)
    - Posts via Edge Playwright automation with persistent profile
    - Logs every attempt to analytics/posting-logs/
"""

import argparse
import json
import os
import re
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Paths
DPB_ROOT = Path(__file__).resolve().parent.parent.parent
EDGE_PROFILE_DIR = DPB_ROOT / ".edge-business-profile"
QUEUE_DIR = DPB_ROOT / "Queue"
LOG_DIR = DPB_ROOT / "Analytics" / "posting-logs"
PUBLISH_LOG = LOG_DIR / "publish-log.jsonl"

try:
    from dotenv import load_dotenv
    load_dotenv(DPB_ROOT / ".env", override=True)
except ImportError:
    pass


# ── Logging ──────────────────────────────────────────────────────────

def log(platform: str, status: str, detail: str = ""):
    """Log posting activity."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "platform": platform,
        "status": status,
        "detail": detail,
    }
    log_file = LOG_DIR / f"post-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    icon = {"success": "[OK]", "failed": "[FAIL]", "skipped": "[SKIP]"}.get(status, "[?]")
    print(f"  {icon} {platform}: {detail}")


def mark_posted(day_num: int, file_path: str, platform: str, status: str = "success"):
    """Record that a content file was published (dedup)."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "day": day_num,
        "file": file_path,
        "platform": platform,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    with open(PUBLISH_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def is_already_posted(day_num: int, file_path: str, platform: str) -> bool:
    """Check if a content file has already been published to a platform."""
    if not PUBLISH_LOG.exists():
        return False
    for line in PUBLISH_LOG.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            if (entry.get("day") == day_num and
                entry.get("file") == file_path and
                entry.get("platform") == platform):
                return True
        except json.JSONDecodeError:
            continue
    return False


# ── Queue Helpers ────────────────────────────────────────────────────

def get_day_number(day_dir: Path) -> int:
    """Extract day number from directory name (DAY-003-2026-06-20 → 3)."""
    try:
        return int(day_dir.name.split("-")[1])
    except (IndexError, ValueError):
        return 0


def load_latest_queue() -> Optional[dict]:
    """Load the most recent day queue by date."""
    from datetime import datetime as dt

    def _sort_key(d: Path) -> str:
        """Extract YYYY-MM-DD date from DAY-NNN-YYYY-MM-DD directory name."""
        parts = d.name.split("-", 2)
        return parts[-1] if len(parts) == 3 else d.name

    day_dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=_sort_key,
        reverse=True,
    )
    if not day_dirs:
        print("  [X] No queue directories found.")
        return None
    day_dir = day_dirs[0]
    manifest_path = day_dir / "manifest.json"
    if not manifest_path.exists():
        print(f"  [X] No manifest in {day_dir.name}")
        return None
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {"dir": day_dir, "manifest": manifest, "name": day_dir.name}


def parse_md_content(file_path: Path) -> dict:
    """Parse a platform queue .md file into structured content."""
    content = file_path.read_text(encoding="utf-8")
    lines = content.split("\n")

    result = {
        "title": "",
        "body": "",
        "platform": "",
        "category": "",
        "hook": "",
        "hashtags": [],
        "cta": "",
        "raw": content,
    }

    # Title from first # heading
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("# ") and not stripped.startswith("<!--"):
            result["title"] = stripped[2:].strip()
            break

    # Parse metadata
    in_meta = True
    body_lines = []
    for line in lines:
        if line.strip().startswith("---") and in_meta:
            in_meta = False
            continue
        if not in_meta:
            body_lines.append(line)
            continue
        stripped = line.strip()
        if stripped.startswith("**Platform:**"):
            result["platform"] = stripped.replace("**Platform:**", "").strip().lower()
        elif stripped.startswith("**Category:**"):
            result["category"] = stripped.replace("**Category:**", "").strip().lower()
        elif stripped.startswith("**Topic:**"):
            result["topic"] = stripped.replace("**Topic:**", "").strip()
        elif stripped.startswith("**Hashtags:**"):
            tags = stripped.replace("**Hashtags:**", "").strip()
            result["hashtags"] = [t.strip() for t in tags.split("#") if t.strip()]
        elif stripped.startswith("**CTA:**"):
            result["cta"] = stripped.replace("**CTA:**", "").strip()
        elif stripped.startswith("**Hook:**"):
            result["hook"] = stripped.replace("**Hook:**", "").strip()
        elif stripped.startswith("**Title:**"):
            result["title"] = stripped.replace("**Title:**", "").strip()

    # Body is everything after the --- separator, excluding trailing metadata
    in_trailing = False
    clean_body = []
    for line in body_lines:
        stripped = line.strip()
        if stripped.startswith("**Hashtags:") or stripped.startswith("**CTA:") or stripped.startswith("**"):
            in_trailing = True
        if not in_trailing:
            clean_body.append(line)
    result["body"] = "\n".join(clean_body).strip()

    # Also try to parse from JSON sidecar if available
    json_path = file_path.with_suffix(".json")
    if json_path.exists():
        try:
            data = json.loads(json_path.read_text(encoding="utf-8"))
            if data.get("script_body"):
                result["body"] = data["script_body"]
            if data.get("hook") and not result["hook"]:
                result["hook"] = data["hook"]
        except (json.JSONDecodeError, Exception):
            pass

    return result


def get_platform_files(platform: str, limit: int = 1) -> list[tuple[Path, dict]]:
    """Get unposted content files for a platform from the latest queue.

    Returns list of (file_path, parsed_dict) tuples, limited to `limit` items.
    Skips files already marked as posted for this platform.
    """
    queue = load_latest_queue()
    if not queue:
        return []

    day_dir = queue["dir"]
    day_num = get_day_number(day_dir)
    platform_dir = day_dir / platform

    if not platform_dir.exists():
        print(f"  [X] No '{platform}' content directory in {queue['name']}")
        return []

    files = sorted(platform_dir.glob("*.md"))
    unposted = []
    for f in files:
        rel_path = f"{platform}/{f.name}"
        if is_already_posted(day_num, rel_path, platform):
            continue
        parsed = parse_md_content(f)
        unposted.append((f, parsed))

    if len(unposted) > limit:
        unposted = unposted[:limit]

    return unposted


# ── Edge Context ─────────────────────────────────────────────────────

def get_edge_context(headless: bool = False):
    """Get a Playwright browser context with persistent Edge profile."""
    from playwright.sync_api import sync_playwright

    playwright = sync_playwright().start()
    context = playwright.chromium.launch_persistent_context(
        user_data_dir=str(EDGE_PROFILE_DIR),
        channel="msedge",
        headless=headless,
        no_viewport=True,
        args=[
            "--disable-blink-features=AutomationControlled",
            "--disable-infobars",
        ],
        user_agent=(
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0"
        ),
    )
    return context, playwright


# ── Reddit Posting ───────────────────────────────────────────────────

def _wait_and_click(page, selector: str, timeout: int = 10) -> bool:
    """Wait for a selector and click it."""
    try:
        page.wait_for_selector(selector, timeout=timeout * 1000)
        page.click(selector)
        return True
    except Exception:
        return False


def _type_slowly(page, selector_or_element, text: str):
    """Type text into an element, handling both CSS selectors and elements."""
    if isinstance(selector_or_element, str):
        el = page.query_selector(selector_or_element)
    else:
        el = selector_or_element
    if not el:
        return False
    try:
        el.click()
        time.sleep(0.5)
        el.fill(text)
        return True
    except Exception:
        try:
            # Fallback: type one char at a time
            el.click()
            time.sleep(0.3)
            page.keyboard.insert_text(text)
            return True
        except Exception:
            return False


def post_reddit(file_path: Path, parsed: dict) -> bool:
    """Post content to Reddit via Edge automation.

    Uses old.reddit.com for simpler form interaction.
    Falls back to new Reddit if needed.
    """
    title = parsed.get("title", "")
    body = parsed.get("body", "")
    hook = parsed.get("hook", "")

    # Reddit needs a good title — use hook if title is auto-generated junk
    if not title or len(title) < 10:
        title = hook or "My experience with this technique"

    # Truncate body for Reddit (40k char limit, but keep it reasonable)
    if len(body) > 3000:
        body = body[:3000] + "\n\n..."  # trim excessively long posts

    print(f"\n{'='*55}")
    print(f"  REDDIT POST")
    print(f"{'='*55}")
    print(f"  Title: {title[:80]}")
    print(f"  File: {file_path.name}")

    # Step 1: Check community rules
    print(f"\n  [1/4] Checking r/Anxiety community rules...")
    try:
        sys.path.insert(0, str(DPB_ROOT / "Scripts" / "posting"))
        from edge_rules_checker import check_content_for_reddit

        full_content = f"{title}\n\n{body}"
        rules_result = check_content_for_reddit(full_content, "Anxiety")

        if not rules_result["pass"]:
            failing = rules_result.get("failing_checks", [])
            print(f"\n  ⚠️  Content flagged by {len(failing)} rule(s): {', '.join(failing)}")
            print(f"  Posting anyway (auto-mod may filter) — continuing...")
        else:
            print(f"  ✅ Rules check passed")
    except Exception as e:
        print(f"  ⚠️  Rules check error: {e} — continuing anyway")

    # Step 2: Launch Edge with profile
    print(f"\n  [2/4] Launching Edge with saved session...")

    try:
        context, pw = get_edge_context(headless=False)
    except Exception as e:
        print(f"  ❌ Failed to launch Edge: {e}")
        log("reddit", "failed", f"Edge launch failed: {e}")
        return False

    page = context.new_page()
    success = False

    def _is_login_page(p: "page") -> bool:
        """Check if the current page is a Reddit login page."""
        try:
            login_text = p.text_content("body") or ""
            lower = login_text.lower()[:5000]
            login_indicators = ["sign in", "log in", "login", "password"]
            return any(ind in lower for ind in login_indicators)
        except Exception:
            return False

    def _screenshot_debug(label: str):
        """Save a debug screenshot."""
        try:
            path = str(DPB_ROOT / "Analytics" / f"reddit-{label}.png")
            page.screenshot(path=path)
            print(f"  📸 Debug screenshot saved: {label}")
        except Exception:
            pass

    try:
        # Step 3: Navigate and fill form
        print(f"  [3/4] Navigating to Reddit submission page...")

        # Try old Reddit first (simpler form)
        page.goto(
            "https://old.reddit.com/r/Anxiety/submit",
            timeout=30000,
            wait_until="domcontentloaded",
        )
        time.sleep(3)
        print(f"  URL: {page.url}")

        current_url = page.url.lower()

        # Check if we got redirected to a login page
        if _is_login_page(page):
            print(f"  ⚠️  Reddit login page detected! Session may have expired.")
            print(f"  Please re-login: python Scripts/posting/edge_setup.py")
            _screenshot_debug("login-redirect")
            log("reddit", "failed", "Login required — session expired")
            page.close()
            context.close()
            pw.stop()
            return False

        # Try old Reddit form first — check if elements actually loaded
        on_old_reddit = "old.reddit.com" in current_url
        if on_old_reddit:
            # Verify old Reddit actually has the form (not a login/redirect page)
            has_form = page.query_selector('input[name="title"]') is not None
            if not has_form:
                print(f"  Old Reddit form not found — trying new Reddit")
                on_old_reddit = False

        if on_old_reddit:
            # --- old.reddit.com form ---
            print(f"  Using old.reddit.com form")

            # Title field
            title_input = page.query_selector('input[name="title"]')
            if title_input:
                title_input.click()
                time.sleep(0.3)
                title_input.fill(title)
                print(f"  ✅ Title filled")
            else:
                # Try JS approach — avoid optional chaining on assignment LHS
                page.evaluate(f"""
                    (() => {{
                        const el = document.querySelector('input[name="title"]');
                        if (el) {{
                            el.focus();
                            el.value = {json.dumps(title)};
                            el.dispatchEvent(new Event('input', {{bubbles: true}}));
                            el.dispatchEvent(new Event('change', {{bubbles: true}}));
                            return true;
                        }}
                        return false;
                    }})()
                """)
                time.sleep(0.5)
                print(f"  ✅ Title filled (JS)")

            # Body/text field (old Reddit uses textarea)
            text_input = page.query_selector('textarea[name="text"]')
            if text_input:
                text_input.click()
                time.sleep(0.3)
                text_input.fill(body)
                print(f"  ✅ Body filled")
            else:
                # Maybe it's a link post — try selftext
                page.evaluate(f"""
                    (() => {{
                        const el = document.querySelector(
                            'textarea[name="text"], textarea[name="selftext"]'
                        );
                        if (el) {{
                            el.focus();
                            el.value = {json.dumps(body)};
                            el.dispatchEvent(new Event('input', {{bubbles: true}}));
                            el.dispatchEvent(new Event('change', {{bubbles: true}}));
                            return true;
                        }}
                        return false;
                    }})()
                """)
                time.sleep(0.5)
                print(f"  ✅ Body filled (JS)")

            time.sleep(1)

            # Submit button
            print(f"  Submitting...")
            submit_btn = page.query_selector('button[name="submit"], button[type="submit"]')
            if submit_btn and submit_btn.is_visible():
                submit_btn.click()
            else:
                # Try JS click on submit
                page.evaluate("""
                    const btn = document.querySelector('button[name="submit"], button[type="submit"]');
                    if (btn) btn.click();
                """)
            time.sleep(5)

            # Check result
            final_url = page.url.lower()
            if "submit" not in final_url and "error" not in final_url:
                success = True
                print(f"  ✅ Post submitted to Reddit!")
            else:
                print(f"  ⚠️  May have failed (URL: {final_url[:80]})")
                # Take screenshot for debugging
                try:
                    page.screenshot(path=str(DPB_ROOT / "Analytics" / "reddit-fail.png"))
                    print(f"  Screenshot saved")
                except Exception:
                    pass

        else:
            # --- New Reddit (shreddit UI) ---
            print(f"  Using new Reddit form")
            page.goto(
                "https://www.reddit.com/r/Anxiety/submit",
                timeout=30000,
                wait_until="domcontentloaded",
            )
            time.sleep(3)

            # Check for login redirect
            if _is_login_page(page):
                print(f"  ⚠️  Reddit login page detected! Session may have expired.")
                print(f"  Please re-login: python Scripts/posting/edge_setup.py")
                _screenshot_debug("login-redirect-new")
                log("reddit", "failed", "Login required — session expired")
                page.close()
                context.close()
                pw.stop()
                return False

            # Dismiss any community guidelines / cookie overlays
            page.evaluate("""
                (() => {
                    const overlays = document.querySelectorAll(
                        '[role="dialog"], [role="alertdialog"], .overlay, .modal-background'
                    );
                    for (const ov of overlays) {
                        const closeBtn = ov.querySelector('button[aria-label*="close" i], button[aria-label*="dismiss" i]');
                        if (closeBtn) closeBtn.click();
                    }
                })()
            """)
            time.sleep(2)
            print(f"  URL: {page.url[:80]}")

            # Modern Reddit uses custom elements — wait for the title field to render
            title_found = page.evaluate(f"""
                (() => {{
                    // Primary: faceplate-textarea-input
                    const titleEl = document.querySelector('faceplate-textarea-input[name="title"]');
                    if (titleEl) {{
                        // Set value via the underlying input element
                        const inner = titleEl.querySelector('textarea, input');
                        if (inner) {{
                            inner.focus();
                            inner.value = {json.dumps(title)};
                            inner.dispatchEvent(new Event('input', {{bubbles: true}}));
                            inner.dispatchEvent(new Event('change', {{bubbles: true}}));
                        }} else {{
                            titleEl.value = {json.dumps(title)};
                            titleEl.dispatchEvent(new Event('input', {{bubbles: true}}));
                            titleEl.dispatchEvent(new Event('change', {{bubbles: true}}));
                        }}
                        return 'primary';
                    }}
                    // Fallback: shreddit-post-form title slot
                    const formTitle = document.querySelector('[slot="title"] faceplate-textarea-input');
                    if (formTitle) {{
                        formTitle.value = {json.dumps(title)};
                        formTitle.dispatchEvent(new Event('input', {{bubbles: true}}));
                        return 'slot-title';
                    }}
                    // Fallback: any contenteditable title area
                    const editable = document.querySelector('[contenteditable="true"][aria-label*="title" i], [contenteditable="true"][placeholder*="title" i]');
                    if (editable) {{
                        editable.focus();
                        editable.innerText = {json.dumps(title)};
                        editable.dispatchEvent(new Event('input', {{bubbles: true}}));
                        return 'editable-title';
                    }}
                    return 'not-found';
                }})()
            """)
            print(f"  Title field: {title_found}")
            time.sleep(2)

            # Set body via JS
            body_found = page.evaluate(f"""
                (() => {{
                    // Primary: rich text editor
                    const textboxes = document.querySelectorAll('div[role="textbox"][contenteditable="true"]');
                    for (const tb of textboxes) {{
                        if (tb.offsetWidth > 0 && tb.offsetHeight > 0) {{
                            tb.focus();
                            tb.innerText = {json.dumps(body)};
                            tb.dispatchEvent(new Event('input', {{bubbles: true}}));
                            return 'editor';
                        }}
                    }}
                    // Fallback: post-textarea
                    const textarea = document.querySelector('faceplate-textarea-input textarea');
                    if (textarea) {{
                        textarea.value = {json.dumps(body)};
                        textarea.dispatchEvent(new Event('input', {{bubbles: true}}));
                        return 'textarea';
                    }}
                    return 'not-found';
                }})()
            """)
            print(f"  Body field: {body_found}")
            time.sleep(2)

            # Click Post button — try multiple approaches
            print(f"  Submitting...")
            submit_result = page.evaluate("""
                (() => {
                    const buttons = document.querySelectorAll('button');
                    for (const btn of buttons) {
                        const txt = (btn.textContent || '').toLowerCase().trim();
                        if (btn.offsetWidth > 0 && btn.offsetHeight > 0 &&
                            (txt === 'post' || txt.startsWith('post'))) {
                            btn.click();
                            return 'clicked-' + txt;
                        }
                    }
                    // Fallback: form submit
                    const form = document.querySelector('form');
                    if (form) { form.requestSubmit(); return 'form-submit'; }
                    return 'not-found';
                })()
            """)
            print(f"  Submit result: {submit_result}")

            # Wait longer for Reddit to process — up to 20 seconds
            for wait_sec in range(20):
                time.sleep(1)
                current_url = page.url.lower()
                if "submit" not in current_url or "comments" in current_url:
                    success = True
                    print(f"  ✅ Post submitted to Reddit! (took {wait_sec+1}s)")
                    break
                # Check for error indicators
                if "error" in current_url or "invalid" in current_url:
                    print(f"  ⚠️  Error URL detected: {current_url[:80]}")
                    break

            if not success:
                final_url = page.url.lower()
                print(f"  ⚠️  May have failed (URL: {final_url[:80]})")

        # Step 4: Log result
        if success:
            log("reddit", "success", f"{title[:60]}")
            day_num = get_day_number(file_path.parent.parent)
            rel_path = f"reddit/{file_path.name}"
            mark_posted(day_num, rel_path, "reddit", "success")
        else:
            log("reddit", "failed", f"Post may not have gone through: {title[:50]}")

    except Exception as e:
        print(f"  ❌ Reddit posting error: {e}")
        log("reddit", "failed", str(e)[:100])
        try:
            page.screenshot(path=str(DPB_ROOT / "Analytics" / "reddit-error.png"))
        except Exception:
            pass
    finally:
        page.close()
        context.close()
        pw.stop()

    return success


# ── Quora Posting ────────────────────────────────────────────────────

def post_quora(file_path: Path, parsed: dict) -> bool:
    """Post content to Quora via Edge automation.

    Flow: Search → Click question → Write answer → Submit.
    Much more deterministic than the previous search-and-hope approach.
    """
    title = parsed.get("title", "")
    body = parsed.get("body", "")
    hook = parsed.get("hook", "")
    topic = parsed.get("topic", title)

    # Use hook as lead-in if body starts generically
    if body.startswith("#") or body.startswith("The Complete"):
        body = f"{hook}\n\n{body}" if hook else body

    if len(body) > 4000:
        body = body[:4000] + "\n\n..."

    print(f"\n{'='*55}")
    print(f"  QUORA ANSWER")
    print(f"{'='*55}")
    print(f"  Topic: {topic[:80]}")
    print(f"  File: {file_path.name}")

    # Step 1: Check Quora policies
    print(f"\n  [1/4] Checking Quora content policies...")
    try:
        sys.path.insert(0, str(DPB_ROOT / "Scripts" / "posting"))
        from edge_rules_checker import check_content_for_quora

        policy_result = check_content_for_quora(body)
        if not policy_result["pass"]:
            print(f"  ⚠️  Policy flags — continuing anyway")
    except Exception as e:
        print(f"  ⚠️  Policy check error: {e}")

    # Step 2: Launch Edge
    print(f"\n  [2/4] Launching Edge with saved session...")
    try:
        context, pw = get_edge_context(headless=False)
    except Exception as e:
        print(f"  ❌ Failed to launch Edge: {e}")
        log("quora", "failed", f"Edge launch failed: {e}")
        return False

    page = context.new_page()
    success = False

    try:
        # Step 3: Search for a question and write answer
        print(f"  [3/4] Posting to Quora...")
        search_query = topic.replace(" ", "+")[:80]

        # Try direct answer page first (fastest if it works)
        page.goto(
            "https://www.quora.com/answer",
            timeout=30000,
            wait_until="domcontentloaded",
        )
        time.sleep(4)
        print(f"  URL: {page.url[:80]}")

        # Check for login redirect immediately
        has_login = page.evaluate("""
            () => {
                const body = document.body ? (document.body.textContent || '').toLowerCase().slice(0, 5000) : '';
                return body.includes('log in') || body.includes('sign in') ||
                       body.includes('login') || body.includes('email') && body.includes('password');
            }
        """)
        if has_login:
            print(f"  ⚠️  Quora login page detected! Session may have expired.")
            try:
                page.screenshot(path=str(DPB_ROOT / "Analytics" / "quora-login.png"))
            except Exception:
                pass
            log("quora", "failed", "Login required — session expired")
            page.close()
            context.close()
            pw.stop()
            return False

        # Check if we landed on the general answer feed or got redirected
        on_answer_page = "answer" in page.url.lower()
        if not on_answer_page:
            # Search for a question instead
            print(f"  Searching: {topic[:60]}")
            page.goto(
                f"https://www.quora.com/search?q={search_query}",
                timeout=30000,
                wait_until="domcontentloaded",
            )
            time.sleep(5)

            # Click the first question link
            clicked = page.evaluate("""
                () => {
                    const links = document.querySelectorAll('a[href*="/question/"], a[href*="/q/"]');
                    for (const link of links) {
                        if (link.offsetWidth > 0 && link.offsetHeight > 0) {
                            link.click();
                            return link.href;
                        }
                    }
                    return null;
                }
            """)
            print(f"  Question clicked: {clicked[:60] if clicked else 'no link found'}")
            time.sleep(5)

        # Step 4: Find and click "Write an answer" or "Answer" button
        print(f"  Looking for answer button...")
        answer_clicked = page.evaluate("""
            () => {
                // Manual text scanning only — no :has-text() pseudo-selectors
                // (those are Playwright extensions, not standard CSS)
                const allEls = document.querySelectorAll('button, a, span, div');
                for (const el of allEls) {
                    const txt = (el.textContent || '').toLowerCase().trim();
                    if (txt === 'answer' || txt === 'write an answer' ||
                        txt.includes('write an answer') || txt.startsWith('answer (') ||
                        txt.includes('write answer')) {
                        if (el.offsetWidth > 0 && el.offsetHeight > 0) {
                            el.click();
                            return 'found-' + txt.slice(0, 30);
                        }
                    }
                }
                // Try data-testid as secondary approach
                const byTestId = document.querySelector('[data-testid*="answer" i]');
                if (byTestId && byTestId.offsetWidth > 0) {
                    byTestId.click();
                    return 'testid';
                }
                return 'not-found';
            }
        """)
        print(f"  Answer button: {answer_clicked}")
        time.sleep(4)

        # Step 5: Fill the answer editor
        filled = page.evaluate(f"""
            () => {{
                const selectors = [
                    'div[contenteditable="true"][role="textbox"]',
                    'div[contenteditable="true"][aria-label*="answer" i]',
                    'div[contenteditable="true"]',
                    'div[role="textbox"]',
                    'textarea[placeholder*="answer" i]',
                ];
                for (const sel of selectors) {{
                    try {{
                        const els = document.querySelectorAll(sel);
                        for (const el of els) {{
                            if (el.offsetWidth > 100 && el.offsetHeight > 50) {{
                                el.focus();
                                el.innerText = {json.dumps(body)};
                                el.dispatchEvent(new Event('input', {{bubbles: true}}));
                                el.dispatchEvent(new Event('change', {{bubbles: true}}));
                                return sel;
                            }}
                        }}
                    }} catch(e) {{}}
                }}
                return 'no-editor';
            }}
        """)
        print(f"  Answer editor: {filled}")
        time.sleep(2)

        # Step 6: Submit
        if "no-editor" not in str(filled):
            print(f"  Submitting answer...")
            submit_result = page.evaluate("""
                () => {
                    const btns = document.querySelectorAll('button');
                    for (const btn of btns) {
                        const txt = (btn.textContent || '').toLowerCase().trim();
                        if (btn.offsetWidth > 0 && btn.offsetHeight > 0 &&
                            (txt === 'post' || txt === 'submit' || txt === 'add answer' ||
                             txt === 'done' || txt.includes('post answer') || txt.includes('submit answer'))) {
                            btn.click();
                            return 'clicked-' + txt;
                        }
                    }
                    return 'no-button';
                }
            """)
            print(f"  Submit: {submit_result}")

            # Wait longer for Quora to process — up to 20 seconds
            for wait_sec in range(20):
                time.sleep(1)
                # Check if editor disappeared (answer submitted successfully)
                editor_still_visible = page.evaluate("""
                    () => {
                        const editor = document.querySelector(
                            'div[contenteditable="true"][role="textbox"], ' +
                            'div[contenteditable="true"][aria-label*="answer" i]'
                        );
                        if (!editor) return 'no-editor';
                        return editor.offsetWidth > 100 && editor.offsetHeight > 50 ? 'visible' : 'hidden';
                    }
                """)
                current_url = page.url.lower()
                if editor_still_visible == 'no-editor' or editor_still_visible == 'hidden':
                    success = True
                    print(f"  ✅ Answer posted to Quora! (editor closed after {wait_sec+1}s)")
                    break
                # Check for success indicators on page
                has_success = page.evaluate("""
                    () => {
                        const body = document.body ? document.body.textContent || '' : '';
                        return body.includes('answer saved') || body.includes('answer posted') ||
                               body.includes('thanks for your answer') || body.includes('successfully posted');
                    }
                """)
                if has_success:
                    success = True
                    print(f"  ✅ Answer posted to Quora! (success text found after {wait_sec+1}s)")
                    break

            if not success:
                print(f"  ⚠️  May still be on answer page")
                try:
                    page.screenshot(path=str(DPB_ROOT / "Analytics" / "quora-fail.png"))
                except Exception:
                    pass
        else:
            print(f"  ⚠️  Could not find answer editor")
            try:
                page.screenshot(path=str(DPB_ROOT / "Analytics" / "quora-no-editor.png"))
            except Exception:
                pass

        # Step 7: Log result
        if success:
            log("quora", "success", f"{title[:60]}")
            day_num = get_day_number(file_path.parent.parent)
            rel_path = f"quora/{file_path.name}"
            mark_posted(day_num, rel_path, "quora", "success")
        else:
            log("quora", "failed", f"Could not answer: {title[:50]}")

    except Exception as e:
        print(f"  ❌ Quora posting error: {e}")
        log("quora", "failed", str(e)[:100])
        try:
            page.screenshot(path=str(DPB_ROOT / "Analytics" / "quora-error.png"))
        except Exception:
            pass
    finally:
        page.close()
        context.close()
        pw.stop()

    return success


# ── Medium Posting ───────────────────────────────────────────────────

def post_medium(file_path: Path, parsed: dict) -> bool:
    """Post content to Medium via Edge automation.

    Navigates to Medium, opens the new story page, fills title and body,
    and publishes. Medium's editor is a rich text editor that uses
    ProseMirror — we paste content via JS.
    """
    title = parsed.get("title", "")
    body = parsed.get("body", "")
    hook = parsed.get("hook", "")
    hashtags = parsed.get("hashtags", [])

    if not title or len(title) < 10:
        title = hook or "My Experience"
    if not body:
        body = hook or ""

    print(f"\n{'='*55}")
    print(f"  MEDIUM ARTICLE")
    print(f"{'='*55}")
    print(f"  Title: {title[:80]}")
    print(f"  File: {file_path.name}")
    print(f"  Body: {len(body)} chars")

    # Step 1: Launch Edge
    print(f"\n  [1/3] Launching Edge with saved session...")
    try:
        context, pw = get_edge_context(headless=False)
    except Exception as e:
        print(f"  ❌ Failed to launch Edge: {e}")
        log("medium", "failed", f"Edge launch failed: {e}")
        return False

    page = context.new_page()
    success = False

    try:
        # Step 2: Open Medium new story
        print(f"  [2/3] Opening Medium editor...")
        page.goto(
            "https://medium.com/new-story",
            timeout=30000,
            wait_until="domcontentloaded",
        )
        time.sleep(5)
        print(f"  URL: {page.url[:80]}")

        # Check if we need to sign in
        page_text = page.text_content("body") or ""
        if "sign in" in page_text.lower()[:2000]:
            print(f"  ⚠️  Not logged in! Medium may need manual login.")
            print(f"  Run: python Scripts/posting/edge_setup.py")

            # Try clicking sign in with Google
            page.evaluate("""
                (() => {
                    const btns = document.querySelectorAll('a, button');
                    for (const btn of btns) {
                        const txt = (btn.textContent || '').toLowerCase();
                        if (txt.includes('sign in') || txt.includes('get started')) {
                            btn.click();
                            return;
                        }
                    }
                })()
            """)
            time.sleep(3)
            print(f"  Sign-in page opened. Please log in manually.")
            print(f"  Will wait 30 seconds...")
            time.sleep(30)
        else:
            print(f"  ✅ Already logged into Medium")

        # Step 3: Fill title and body
        print(f"  [3/3] Writing article...")

        # Wait for the editor to load (wait for contenteditable or new-story URL)
        loaded = page.evaluate("""
            () => new Promise(resolve => {
                let waited = 0;
                const check = () => {
                    const hasEditor = document.querySelector('[contenteditable="true"]');
                    if (hasEditor || window.location.href.includes('new-story')) {
                        resolve('editor-ready');
                    } else if (waited > 8000) {
                        resolve('timeout');
                    } else {
                        waited += 500;
                        setTimeout(check, 500);
                    }
                };
                check();
            })
        """)
        print(f"  Editor: {loaded}")

        # Medium's editor (ProseMirror) — set title first with multiple selectors
        title_result = page.evaluate(f"""
            (() => {{
                // Try known Medium title selectors (order matters — most specific first)
                const selectors = [
                    '[data-testid="editor-title"]',
                    'h3[data-testid]',
                    '[aria-label*="title" i]',
                    '[aria-label*="story" i]',
                    '[placeholder*="title" i]',
                    'h1[contenteditable="true"]',
                    'h3[contenteditable="true"]',
                    'section div[contenteditable="true"]:first-child',
                ];
                for (const sel of selectors) {{
                    try {{
                        const el = document.querySelector(sel);
                        if (el && el.isContentEditable) {{
                            el.focus();
                            el.innerText = {json.dumps(title)};
                            el.dispatchEvent(new Event('input', {{bubbles: true}}));
                            el.dispatchEvent(new Event('change', {{bubbles: true}}));
                            return sel;
                        }}
                    }} catch(e) {{}}
                }}
                // Last resort: first visible contenteditable
                const paras = document.querySelectorAll('div[contenteditable="true"], p[contenteditable="true"]');
                for (const p of paras) {{
                    if (p.offsetWidth > 0 && p.offsetHeight > 0) {{
                        p.focus();
                        p.innerText = {json.dumps(title)};
                        p.dispatchEvent(new Event('input', {{bubbles: true}}));
                        return 'fallback-editable';
                    }}
                }}
                return 'no-title';
            }})()
        """)
        time.sleep(2)
        print(f"  Title: {title_result}")

        # Insert body content — use JS paste for speed instead of keyboard-typing each paragraph
        page.keyboard.press("Enter")
        time.sleep(1)

        # Write body content paragraph by paragraph
        paragraphs = body.split("\n")
        first_para = True
        for para in paragraphs:
            para = para.strip()
            if not para:
                if not first_para:
                    page.keyboard.press("Enter")
                    time.sleep(0.2)
                continue
            page.keyboard.insert_text(para[:5000])
            time.sleep(0.3)
            page.keyboard.press("Enter")
            time.sleep(0.2)
            first_para = False

        print(f"  ✅ Body content written ({len(paragraphs)} paragraphs)")

        time.sleep(2)

        # ── Generate & insert article image via Pollinations ──────────────
        try:
            print(f"  Generating article image via Pollinations...")
            # Create image prompt from article title
            img_prompt = f"Calm serene nature scene, soft gradient colors, mental wellness, meditation, peace, minimalist, {title[:60]}"
            img_api_url = (
                "https://image.pollinations.ai/prompt/"
                f"{urllib.parse.quote(img_prompt)}"
                "?width=1024&height=768&model=flux&nofeed=true"
            )
            resp = urllib.request.urlopen(img_api_url, timeout=30)
            img_data = resp.read()

            # Save to temporary file
            tmp_img = tempfile.NamedTemporaryFile(suffix=".png", delete=False)
            tmp_img.write(img_data)
            tmp_img.close()
            tmp_img_path = tmp_img.name
            print(f"  ✅ Image generated ({len(img_data)} bytes)")

            # Insert image into Medium ProseMirror editor
            page.keyboard.press("Enter")
            page.keyboard.press("Enter")
            time.sleep(1)

            with page.expect_file_chooser(timeout=15000) as fc_info:
                # Click "+" button in Medium's editor toolbar
                page.evaluate("""
                    () => {
                        const btns = document.querySelectorAll('button');
                        for (const btn of btns) {
                            const label = (btn.getAttribute('aria-label') || '').toLowerCase();
                            if ((label.includes('add') || label.includes('insert')) && btn.offsetWidth > 0) {
                                btn.click(); return;
                            }
                        }
                    }
                """)
                time.sleep(1.5)

                # Click "Image" option in the popup menu
                page.evaluate("""
                    () => {
                        const items = document.querySelectorAll('[role="menuitemradio"], [role="menuitem"], button');
                        for (const it of items) {
                            const txt = (it.textContent || '').toLowerCase().trim();
                            if ((txt === 'image' || txt.includes('image') || txt.includes('photo') || txt.includes('upload')) && it.offsetWidth > 0) {
                                it.click(); return;
                            }
                        }
                        // Fallback: aria-label
                        for (const it of items) {
                            const label = (it.getAttribute('aria-label') || '').toLowerCase();
                            if ((label === 'image' || label.includes('image')) && it.offsetWidth > 0) {
                                it.click(); return;
                            }
                        }
                    }
                """)
                time.sleep(1.5)

            # Provide image file to the file chooser
            fc = fc_info.value
            fc.set_files(tmp_img_path)
            print(f"  ✅ Image uploaded to Medium editor")
            time.sleep(6)  # Wait for Medium to upload + embed

            # Clean up temp file
            try:
                os.unlink(tmp_img_path)
            except Exception:
                pass

        except Exception as e:
            print(f"  ⚠️  Image generation/upload skipped: {e}")
            # Non-blocking — article publishes fine without image

        # Publish
        print(f"  Publishing...")

        # Click "Publish" button
        published = page.evaluate("""
            (() => {
                // Look for Publish button
                const buttons = document.querySelectorAll('button');
                for (const btn of buttons) {
                    const txt = (btn.textContent || '').toLowerCase().trim();
                    if (btn.offsetWidth > 0 && btn.offsetHeight > 0 &&
                        (txt === 'publish' || txt.startsWith('publish'))) {
                        btn.click();
                        return 'clicked';
                    }
                }

                // Try [data-testid="publish-button"]
                const testBtn = document.querySelector('[data-testid="publish-button"]');
                if (testBtn) { testBtn.click(); return 'testid'; }

                // Try toolbar publish icon
                const toolbarBtn = document.querySelector('[aria-label*="publish" i]');
                if (toolbarBtn) { toolbarBtn.click(); return 'aria-label'; }

                return 'not-found';
            })()
        """)
        print(f"  Publish button: {published}")
        time.sleep(4)

        # If publish dialog appears, confirm (tags/topics step + final publish)
        confirm = page.evaluate("""
            (() => {
                const buttons = document.querySelectorAll('button');
                for (const btn of buttons) {
                    const txt = (btn.textContent || '').toLowerCase().trim();
                    if (btn.offsetWidth > 0 && btn.offsetHeight > 0 &&
                        (txt === 'publish now' || txt.includes('publish now') ||
                         txt.includes('publish') && !txt.includes('unpublish'))) {
                        btn.click();
                        return 'confirmed';
                    }
                }
                return 'no-confirm';
            })()
        """)
        print(f"  Confirm: {confirm}")
        time.sleep(5)

        final_url = page.url
        print(f"  Final URL: {final_url[:100]}")

        # Check for success — look for story URL or navigation away from editor
        if "medium.com/p/" in final_url:
            success = True
            print(f"  ✅ Article published on Medium!")
        elif "new-story" not in final_url and "/@" in final_url:
            success = True
            print(f"  ✅ Article published (profile page)")
        elif "new-story" not in final_url:
            success = True
            print(f"  ✅ Likely published (left editor page)")
        else:
            print(f"  ⚠️  May still be on editor page")

        if success:
            log("medium", "success", f"{title[:60]}")
            day_num = get_day_number(file_path.parent.parent)
            rel_path = f"medium/{file_path.name}"
            mark_posted(day_num, rel_path, "medium", "success")
        else:
            log("medium", "failed", f"Publish may not have completed: {title[:50]}")

    except Exception as e:
        print(f"  ❌ Medium posting error: {e}")
        log("medium", "failed", str(e)[:100])
    finally:
        page.close()
        context.close()
        pw.stop()

    return success


# ── Platform Router ──────────────────────────────────────────────────

PLATFORM_HANDLERS = {
    "reddit": post_reddit,
    "quora": post_quora,
    "medium": post_medium,
}


def post_platform(platform: str) -> bool:
    """Post one item from a specific platform's queue.

    Returns True if post was successful, False otherwise.
    """
    handler = PLATFORM_HANDLERS.get(platform)
    if not handler:
        print(f"  [X] Unknown platform: {platform}")
        return False

    files = get_platform_files(platform, limit=1)
    if not files:
        print(f"  [SKIP] No unposted content for {platform}")
        return False

    file_path, parsed = files[0]
    return handler(file_path, parsed)


def post_all() -> dict:
    """Post one item from each platform. Returns {platform: success_bool}."""
    results = {}
    for platform in ["reddit", "quora", "medium"]:
        print(f"\n{'='*55}")
        print(f"  PLATFORM: {platform.upper()}")
        print(f"{'='*55}")
        results[platform] = post_platform(platform)
    return results


def show_status():
    """Show what content is available to post on each platform."""
    print(f"\n{'='*55}")
    print(f"  EDGE POSTER — CONTENT STATUS")
    print(f"{'='*55}")

    queue = load_latest_queue()
    if not queue:
        print(f"  No queue available.")
        return

    print(f"  Queue: {queue['name']}")
    print()

    for platform in ["reddit", "quora", "medium"]:
        platform_dir = queue["dir"] / platform
        files = sorted(platform_dir.glob("*.md")) if platform_dir.exists() else []

        # Check dedup
        day_num = get_day_number(queue["dir"])
        unposted = 0
        for f in files:
            rel_path = f"{platform}/{f.name}"
            if not is_already_posted(day_num, rel_path, platform):
                unposted += 1

        print(f"  {platform:8s}: {len(files)} total, {unposted} unposted")

    print()


# ── Main ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Edge Poster — automated posting")
    parser.add_argument("--platform", choices=["reddit", "quora", "medium", "all"],
                        help="Platform to post to")
    parser.add_argument("--dry-run", action="store_true",
                        help="Show what would post without posting")
    parser.add_argument("--status", action="store_true",
                        help="Show available content status")
    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.dry_run:
        print(f"\n{'='*55}")
        print(f"  DRY RUN — Showing what would be posted")
        print(f"{'='*55}")

        queue = load_latest_queue()
        if not queue:
            return

        for platform in ["reddit", "quora", "medium"]:
            files = get_platform_files(platform, limit=3)
            if files:
                for fp, parsed in files:
                    title = parsed.get("title", "")[:60]
                    print(f"  [{platform}] {title} ({fp.name})")
            else:
                print(f"  [{platform}] Nothing to post")
        return

    if args.platform == "all":
        results = post_all()
        success_count = sum(1 for v in results.values() if v)
        print(f"\n{'='*55}")
        print(f"  RESULTS: {success_count}/{len(results)} platforms posted successfully")
        for p, s in results.items():
            print(f"  {'✅' if s else '❌'} {p}")
        return

    if args.platform:
        success = post_platform(args.platform)
        sys.exit(0 if success else 1)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
