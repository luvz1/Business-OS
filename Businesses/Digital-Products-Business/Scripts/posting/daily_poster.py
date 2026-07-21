#!/usr/bin/env python3
"""Daily posting orchestrator — posts queue content to all platforms automatically.

Reads today's Queue manifest, then posts to:
  - TikTok, Pinterest, Instagram Stories via WoopSocial API
  - Reddit, Bluesky, Quora, Medium via Playwright browser automation

Usage:
    python Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py                    # Post today's queue
    python Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py --day 8            # Post specific day
    python Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py --platform tiktok  # Single platform
    python Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py --dry-run          # Show what would post
    python Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py --status           # Check posting status
"""

import json
import os
import sys
import argparse
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Load environment
try:
    from dotenv import load_dotenv
    _dpb_env = Path(__file__).resolve().parent.parent.parent / ".env"
    load_dotenv(_dpb_env, override=True)
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
LOG_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "posting-logs"
PUBLISH_LOG = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "posting-logs" / "publish-log.jsonl"
SCRIPTS_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts"

# WoopSocial posting engine
WOOP_POSTER = SCRIPTS_DIR / "posting" / "woopsocial_post.py"


def is_already_posted(day: int, file_path: str, platform: str) -> bool:
    """Check if a content file has already been published to a platform."""
    if not PUBLISH_LOG.exists():
        return False
    for line in PUBLISH_LOG.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            entry = json.loads(line)
            if (entry.get("day") == day and
                entry.get("file") == file_path and
                entry.get("platform") == platform):
                return True
        except json.JSONDecodeError:
            continue
    return False


def mark_posted(day: int, file_path: str, platform: str, status: str = "ok"):
    """Record that a content file was published."""
    PUBLISH_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "day": day,
        "file": file_path,
        "platform": platform,
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
    }
    with open(PUBLISH_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def log(status: str, platform: str, detail: str = ""):
    """Log posting activity."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    entry = {
        "timestamp": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "platform": platform,
        "status": status,
        "detail": detail,
    }
    # Write to legacy daily-post format
    log_file = LOG_DIR / f"daily-post-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")

    # ALSO write to post-log format so sync_post_metrics.py picks it up
    sync_file = LOG_DIR / f"post-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(sync_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
    icon = "[OK]" if status == "success" else "[SKIP]" if status == "skipped" else "[FAIL]"
    print(f"  {icon} {platform}: {detail}")


def load_queue(day: Optional[int] = None) -> Optional[dict]:
    """Load the queue manifest for a given day (or latest)."""
    day_dirs = sorted(
        [d for d in QUEUE_DIR.glob("DAY-*") if d.is_dir() and d.name.startswith("DAY-")],
        key=lambda d: d.name.split("-", 2)[-1] or d.name,
        reverse=True,
    )
    if not day_dirs:
        print("  [X] No queue directories found.")
        return None

    if day:
        target = [d for d in day_dirs if f"DAY-{day:03d}" in d.name]
        if not target:
            print(f"  [X] Day {day} not found.")
            return None
        day_dir = target[0]
    else:
        day_dir = day_dirs[0]

    manifest_path = day_dir / "manifest.json"
    if not manifest_path.exists():
        print(f"  [X] No manifest in {day_dir.name}")
        return None

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    return {"dir": day_dir, "manifest": manifest, "name": day_dir.name}


def post_via_woopsocial(args: list[str]) -> bool:
    """Run woopsocial_post.py with the given args."""
    cmd = [sys.executable, str(WOOP_POSTER)] + args
    print(f"\n  >>> Running: {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=False)
    return result.returncode == 0


def get_day_number(day_dir: Path) -> int:
    """Extract day number from directory name (DAY-003-2026-06-20 → 3)."""
    try:
        return int(day_dir.name.split("-")[1])
    except (IndexError, ValueError):
        return 0


def post_tiktok(day_dir: Path, dry_run: bool = False) -> int:
    """Post TikTok content from queue via WoopSocial."""
    tiktok_dir = day_dir / "tiktok"
    if not tiktok_dir.exists():
        log("skipped", "TikTok", "No content directory")
        return 0

    files = sorted(tiktok_dir.glob("*.md"))
    if not files:
        log("skipped", "TikTok", "No content files")
        return 0

    count = 0
    day_num = get_day_number(day_dir)
    for f in files:
        rel_path = f"tiktok/{f.name}"

        # Skip already-published
        if is_already_posted(day_num, rel_path, "tiktok"):
            log("skipped", "TikTok", f"{rel_path} (already published)")
            continue

        content = f.read_text(encoding="utf-8")
        lines = content.strip().split("\n")
        caption = " ".join(
            l.strip() for l in lines
            if l.strip() and not l.startswith("<!--") and not l.startswith("#")
        )[:500]

        # Extract hook for the text
        hook = ""
        for l in lines:
            if "**Hook" in l or "**hook" in l:
                hook = l.split(":")[-1].strip().strip("**").strip()
                break

        text = hook or caption
        if not text:
            continue

        if dry_run:
            print(f"  [DRY-RUN] Would post to TikTok: {text[:80]}...")
            count += 1
            continue

        result = post_via_woopsocial(["--platform", "tiktok", "--text", text])
        if result:
            log("success", "TikTok", f"{f.name}")
            mark_posted(day_num, rel_path, "tiktok", "success")
        else:
            log("failed", "TikTok", f"{f.name}")
            mark_posted(day_num, rel_path, "tiktok", "failed")
        count += 1

    return count


def _parse_pinterest_json(f: Path) -> list[dict]:
    """Parse Pinterest JSON file (array of pin objects)."""
    import json
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        if isinstance(data, list):
            return data
    except (json.JSONDecodeError, Exception):
        pass
    return []


def _parse_pinterest_md(f: Path) -> list[dict]:
    """Parse Pinterest markdown file (legacy format)."""
    content = f.read_text(encoding="utf-8")
    lines = content.strip().split("\n")
    title = ""
    for l in lines:
        if l.startswith("# "):
            title = l.replace("# ", "").strip()
            break
    body_lines = [l for l in lines if l.strip() and not l.startswith("#") and not l.startswith("<!--")]
    description = body_lines[0] if body_lines else ""
    if not title and not description:
        return []
    return [{"title": title, "description": description}]


def _parse_pinterest_items(f: Path) -> list[dict]:
    """Parse Pinterest content file (handles both .json and .md)."""
    if f.suffix == ".json":
        items = _parse_pinterest_json(f)
        if items:
            return items
    return _parse_pinterest_md(f)


def post_pinterest(day_dir: Path, manifest: dict, dry_run: bool = False) -> int:
    """Post Pinterest content from queue via WoopSocial."""
    pinterest_dir = day_dir / "pinterest"
    if not pinterest_dir.exists():
        log("skipped", "Pinterest", "No content directory")
        return 0

    files = sorted(pinterest_dir.glob("*.*"))
    # Filter to supported extensions
    files = [f for f in files if f.suffix in (".json", ".md")]
    count = 0
    day_num = get_day_number(day_dir)

    for f in files:
        rel_path = f"pinterest/{f.name}"
        pin_items = _parse_pinterest_items(f)

        for idx, pin in enumerate(pin_items):
            # Generate a unique key per pin
            pin_key = rel_path if len(pin_items) == 1 else f"{rel_path}#{idx}"
            title = pin.get("title", "").strip()
            description = pin.get("description", "").strip()
            text = f"{title} — {description}" if title else description
            if not text:
                continue

            if dry_run:
                print(f"  [DRY-RUN] Would post to Pinterest: {str(title)[:60]}...")
                count += 1
                continue

            result = post_via_woopsocial(["--platform", "pinterest", "--text", text[:500]])
            if result:
                log("success", "Pinterest", f"{str(title)[:50]}")
                mark_posted(day_num, pin_key, "pinterest", "success")
            else:
                log("failed", "Pinterest", f"{str(title)[:50]}")
                mark_posted(day_num, pin_key, "pinterest", "failed")
            count += 1

    return count


def post_instagram_stories(day_dir: Path, dry_run: bool = False) -> int:
    """Post Instagram Stories from queue via WoopSocial."""
    ig_dir = day_dir / "instagram"
    if not ig_dir.exists():
        log("skipped", "Instagram Stories", "No content directory")
        return 0

    # Use all instagram markdown files as story content
    story_files = sorted(ig_dir.glob("*.md"))

    count = 0
    day_num = get_day_number(day_dir)
    for f in story_files:
        rel_path = f"instagram/{f.name}"

        # Skip already-published
        if is_already_posted(day_num, rel_path, "instagram_stories"):
            log("skipped", "Instagram Stories", f"{rel_path} (already published)")
            continue

        content = f.read_text(encoding="utf-8")
        lines = content.strip().split("\n")
        # Extract caption from first # or ## heading, or **Caption:** line
        caption = ""
        for l in lines:
            stripped = l.strip()
            if stripped.startswith("# ") and not stripped.startswith("<!--"):
                caption = stripped.replace("# ", "").strip()
                break
            if stripped.startswith("## ") and not stripped.startswith("<!--"):
                caption = stripped.replace("## ", "").strip()
                break
            if stripped.startswith("**Caption:**"):
                caption = stripped.replace("**Caption:**", "").strip()
                break
        if not caption:
            # Try **Hook:** as fallback
            for l in lines:
                stripped = l.strip()
                if stripped.startswith("**Hook:**"):
                    caption = stripped.replace("**Hook:**", "").strip()
                    break
            continue

        if dry_run:
            print(f"  [DRY-RUN] Would post Instagram Story: {caption[:60]}...")
            count += 1
            continue

        result = post_via_woopsocial(["--platform", "story", "--text", caption[:500]])
        if result:
            log("success", "Instagram Stories", f"{f.name}")
            mark_posted(day_num, rel_path, "instagram_stories", "success")
        else:
            log("failed", "Instagram Stories", f"{f.name}")
            mark_posted(day_num, rel_path, "instagram_stories", "failed")
        count += 1

    return count


def post_reddit(day_dir: Path, dry_run: bool = False) -> int:
    """Post Reddit content via Playwright browser automation."""
    reddit_dir = day_dir / "reddit"
    if not reddit_dir.exists():
        log("skipped", "Reddit", "No content directory")
        return 0

    files = sorted(reddit_dir.glob("*.md"))
    count = 0

    for f in files:
        content = f.read_text(encoding="utf-8")
        lines = content.strip().split("\n")

        # Extract title (first # heading or **Title:** line)
        title = ""
        body_lines = []
        in_body = False
        for l in lines:
            stripped = l.strip()
            if stripped.startswith("# ") and not stripped.startswith("<!--"):
                title = stripped.replace("# ", "").strip()
            elif stripped.startswith("**Title:**"):
                title = stripped.replace("**Title:**", "").strip()
            elif stripped and not stripped.startswith("<!--") and not stripped.startswith("## "):
                in_body = True
                body_lines.append(l)

        body = "\n".join(body_lines)[:2000] if body_lines else ""
        if not title:
            log("skipped", "Reddit", f"No title in {f.name}")
            continue

        if dry_run:
            print(f"  [DRY-RUN] Would post to Reddit: {title[:60]}...")
            count += 1
            continue

        # Run the reddit_post.py script with dynamic content
        # Write a temp file with the post content, then run the browser script
        temp_post = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting" / "_temp_reddit_post.py"
        temp_post.write_text(f'''#!/usr/bin/env python3
"""Auto-generated Reddit post — {title}"""
import asyncio
from playwright.async_api import async_playwright

POST_TITLE = {json.dumps(title)}
POST_BODY = {json.dumps(body)}

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            storage_state=r"{ROOT}\\Businesses\\Digital-Products-Business\\sessions\\reddit_state.json",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()
        await page.goto("https://www.reddit.com/r/Anxiety/submit", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)
        print(f"REDDIT: Loaded - {{page.url}}")

        # Set title
        await page.evaluate("""(t) => {{const el = document.querySelector('faceplate-textarea-input[name="title"]'); if(!el) return "FAIL"; el.value = t; el.dispatchEvent(new Event('input', {{bubbles:true}})); return "OK";}}""", POST_TITLE)
        await asyncio.sleep(2)

        # Set body
        await page.evaluate("""(b) => {{const tbs = document.querySelectorAll('div[role="textbox"]'); for(const tb of tbs) {{if(tb.offsetWidth>0 && tb.offsetHeight>0) {{tb.focus(); tb.innerText = b; tb.dispatchEvent(new Event('input', {{bubbles:true}})); return "OK";}}}} return "FAIL";}}""", POST_BODY)
        await asyncio.sleep(2)

        # Click Post button
        await page.evaluate("""() => {{const btns = document.querySelectorAll('button'); for(const btn of btns) {{if(btn.offsetWidth>0 && btn.offsetHeight>0 && (btn.textContent||'').toLowerCase().includes('post')) {{btn.click(); return "Clicked";}}}} const form = document.querySelector('form'); if(form) {{form.requestSubmit(); return "Form submit";}} return "FAIL";}}""")
        await asyncio.sleep(8)

        print(f"REDDIT: Done - {{page.url}}")
        await browser.close()

asyncio.run(main())
''')
        result = subprocess.run([sys.executable, str(temp_post)], capture_output=True, text=True)
        output = (result.stdout + result.stderr)[:300]
        if result.returncode == 0:
            log("success", "Reddit", f"{title[:50]}")
        else:
            log("failed", "Reddit", f"{title[:50]}: {output}")
        temp_post.unlink(missing_ok=True)
        count += 1

    return count


def _parse_bluesky_items(f: Path) -> list[str]:
    """Parse Bluesky content file (handles both .json and .md)."""
    import json
    if f.suffix == ".json":
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            if isinstance(data, list) and all(isinstance(i, str) for i in data):
                return data
        except (json.JSONDecodeError, Exception):
            pass

    # Fallback: parse as markdown (legacy format)
    content = f.read_text(encoding="utf-8")
    lines_c = content.strip().split("\n")
    posts = []
    found_sep = False
    for l in lines_c:
        stripped = l.strip()
        if stripped == "---":
            found_sep = True
            continue
        if found_sep and stripped and not stripped.startswith("[") and not stripped.startswith("#"):
            posts.append(stripped)
            break
    if not posts:
        first_line = lines_c[0].strip() if lines_c else ""
        if first_line:
            posts.append(first_line)
    return posts


def post_bluesky(day_dir: Path, dry_run: bool = False) -> int:
    """Post Bluesky content via Playwright browser automation."""
    bluesky_dir = day_dir / "bluesky"
    if not bluesky_dir.exists():
        log("skipped", "Bluesky", "No content directory")
        return 0

    files = sorted(bluesky_dir.glob("*.*"))
    files = [f for f in files if f.suffix in (".json", ".md")]
    count = 0

    for f in files:
        try:
            posts = _parse_bluesky_items(f)
            for idx, post_text in enumerate(posts):
                post_text = post_text.strip()
                if not post_text:
                    continue

                if dry_run:
                    print(f"  [DRY-RUN] Would post to Bluesky: {post_text[:60]}...")
                    count += 1
                    continue

                # Run bluesky_post.py — it reads its POST_TEXT constant
                # We'll set it via env var and write a temp runner
                temp_post = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting" / "_temp_bluesky_post.py"
                temp_post.write_text(f'''#!/usr/bin/env python3
"""Auto-generated Bluesky post"""
import asyncio
from playwright.async_api import async_playwright

POST_TEXT = {json.dumps(post_text[:500])}

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            storage_state=r"{ROOT}\\Businesses\\Digital-Products-Business\\sessions\\bluesky_state.json",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()
        await page.goto("https://bsky.app/", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)

        # Find composer and post
        composer = await page.query_selector('div[aria-label*="post" i]')
        if composer:
            editable = await composer.query_selector('[contenteditable="true"]')
            if editable:
                await editable.click()
                await asyncio.sleep(1)
                await editable.type(POST_TEXT, delay=10)
                await asyncio.sleep(2)

                post_btn = await page.query_selector('button:has-text("Post")')
                if post_btn and await post_btn.is_visible():
                    await post_btn.click()
                    print("BLUESKY: Posted!")
                else:
                    await page.keyboard.press("Control+Enter")
                    print("BLUESKY: Used Ctrl+Enter")
                await asyncio.sleep(5)
            else:
                print("BLUESKY: No editable element")
        else:
            print("BLUESKY: No composer found")

        await browser.close()

asyncio.run(main())
''')
                result = subprocess.run([sys.executable, str(temp_post)], capture_output=True, text=True)
                if result.returncode == 0:
                    log("success", "Bluesky", f"{post_text[:40]}...")
                else:
                    log("failed", "Bluesky", f"{result.stdout[:100]}")
                temp_post.unlink(missing_ok=True)
                count += 1
        except Exception as e:
            log("failed", "Bluesky", f"Error in {f.name}: {e}")

    return count


def post_quora(day_dir: Path, dry_run: bool = False) -> int:
    """Post Quora answers via Playwright browser automation."""
    quora_dir = day_dir / "quora"
    if not quora_dir.exists():
        log("skipped", "Quora", "No content directory")
        return 0

    files = sorted(quora_dir.glob("*.md"))
    count = 0

    for f in files:
        content = f.read_text(encoding="utf-8")
        # Strip HTML comments
        lines = [l for l in content.split("\n") if not l.strip().startswith("<!--")]
        answer = "\n".join(lines).strip()

        if not answer:
            continue

        if dry_run:
            print(f"  [DRY-RUN] Would post Quora answer from {f.name}")
            count += 1
            continue

        temp_post = ROOT / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting" / "_temp_quora_post.py"
        # Extract question from filename
        topic = f.name.replace("answer-", "").replace(".md", "").replace("-", " ").title()
        temp_post.write_text(f'''#!/usr/bin/env python3
"""Auto-generated Quora answer — {topic}"""
import asyncio
from playwright.async_api import async_playwright

ANSWER_TEXT = {json.dumps(answer[:2500])}

async def main():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        ctx = await browser.new_context(
            storage_state=r"{ROOT}\\Businesses\\Digital-Products-Business\\sessions\\quora_state.json",
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        page = await ctx.new_page()
        await page.goto("https://www.quora.com/search?q={topic.replace(' ', '+')}+anxiety", timeout=60000, wait_until="domcontentloaded")
        await asyncio.sleep(5)
        print(f"QUORA: Loaded - {{page.url[:80]}}")

        # Look for answer box
        for sel in ['div[contenteditable="true"]', 'div[role="textbox"]', "textarea"]:
            box = await page.query_selector(sel)
            if box and await box.is_visible():
                await box.click()
                await asyncio.sleep(1)
                await box.type(ANSWER_TEXT, delay=5)
                await asyncio.sleep(2)
                print(f"QUORA: Filled answer box via {{sel}}")
                break

        # Try to submit
        post_btn = await page.query_selector('button:has-text("Post"), button:has-text("Submit"), button:has-text("Add Answer")')
        if post_btn and await post_btn.is_visible():
            await post_btn.click()
            await asyncio.sleep(5)
            print("QUORA: Posted!")

        await browser.close()

asyncio.run(main())
''')
        result = subprocess.run([sys.executable, str(temp_post)], capture_output=True, text=True)
        if result.returncode == 0:
            log("success", "Quora", f"{f.name}")
        else:
            log("failed", "Quora", f"{f.name}: {result.stdout[:100]}")
        temp_post.unlink(missing_ok=True)
        count += 1

    return count


def check_status():
    """Check posting status across all platforms."""
    print(f"\n{'='*60}")
    print(f"  DAILY POSTING STATUS")
    print(f"{'='*60}")

    # Check WoopSocial
    post_via_woopsocial(["--status"])

    # Check queue
    queue = load_queue()
    if queue:
        print(f"\n  -- Current Queue: {queue['name']}")
        manifest = queue["manifest"]
        print(f"     Items: {manifest.get('total_items', 0)}")
        print(f"     Topics: {', '.join(manifest.get('steps_covered', []))}")

    # Check today's logs
    today = datetime.now().strftime("%Y-%m-%d")
    for log_name in [f"daily-post-{today}.jsonl", f"post-log-{today}.jsonl"]:
        log_file = LOG_DIR / log_name
        if log_file.exists():
            lines = [l for l in log_file.read_text().strip().split("\n") if l]
            successes = sum(1 for l in lines if '"status": "success"' in l)
            failures = sum(1 for l in lines if '"status": "failed"' in l)
            skipped = sum(1 for l in lines if '"status": "skipped"' in l)
            print(f"\n  -- {log_name}: {len(lines)} entries ({successes} ok, {failures} failed, {skipped} skipped)")

    print()


def main():
    parser = argparse.ArgumentParser(description="Daily Posting Orchestrator")
    parser.add_argument("--day", type=int, default=None, help="Specific day number")
    parser.add_argument("--platform", choices=["tiktok", "pinterest", "story", "reddit", "bluesky", "quora", "all"],
                        default="all", help="Platform to post to")
    parser.add_argument("--dry-run", action="store_true", help="Show what would post without actually posting")
    parser.add_argument("--status", action="store_true", help="Check posting status")
    args = parser.parse_args()

    if args.status:
        check_status()
        return

    # Load queue
    queue = load_queue(args.day)
    if not queue:
        print("  [X] No queue to post.")
        return

    day_dir = queue["dir"]
    manifest = queue["manifest"]
    print(f"\n  >> Posting Queue: {queue['name']} ({manifest.get('total_items', 0)} items)")
    print(f"     Topics: {', '.join(manifest.get('steps_covered', []))}")

    if args.dry_run:
        print("\n  [DRY-RUN MODE] Showing what would be posted:\n")

    totals = {}

    # WoopSocial platforms (fully automated)
    if args.platform in ("tiktok", "all"):
        print(f"\n  {'='*40}")
        print(f"  TikTok Posts")
        print(f"  {'='*40}")
        totals["tiktok"] = post_tiktok(day_dir, args.dry_run)

    if args.platform in ("pinterest", "all"):
        print(f"\n  {'='*40}")
        print(f"  Pinterest Pins")
        print(f"  {'='*40}")
        totals["pinterest"] = post_pinterest(day_dir, manifest, args.dry_run)

    if args.platform in ("story", "all"):
        print(f"\n  {'='*40}")
        print(f"  Instagram Stories")
        print(f"  {'='*40}")
        totals["instagram_stories"] = post_instagram_stories(day_dir, args.dry_run)

    # Browser-automation platforms
    if args.platform in ("reddit", "all"):
        print(f"\n  {'='*40}")
        print(f"  Reddit Posts")
        print(f"  {'='*40}")
        totals["reddit"] = post_reddit(day_dir, args.dry_run)

    if args.platform in ("bluesky", "all"):
        print(f"\n  {'='*40}")
        print(f"  Bluesky Posts")
        print(f"  {'='*40}")
        totals["bluesky"] = post_bluesky(day_dir, args.dry_run)

    if args.platform in ("quora", "all"):
        print(f"\n  {'='*40}")
        print(f"  Quora Answers")
        print(f"  {'='*40}")
        totals["quora"] = post_quora(day_dir, args.dry_run)

    # Summary
    print(f"\n{'='*60}")
    print(f"  POSTING SUMMARY")
    print(f"{'='*60}")
    total_posts = sum(totals.values())
    for platform, count in totals.items():
        print(f"  {platform:20s}: {count} posts")
    if not args.dry_run:
        print(f"\n  Total: {total_posts} posts today")
        print(f"  Logs: {LOG_DIR}")
    else:
        print(f"\n  Total: {total_posts} posts would be made")
        print(f"  Run without --dry-run to execute")
    print()


if __name__ == "__main__":
    main()
