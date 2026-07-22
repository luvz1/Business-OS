"""Quora Auto-Poster — BOS-compliant with question discovery engine.

Pipeline (per BOS spec — Quora automation §5d):
  1. Read approved JSON from output/pending-publishes/quora/approved/
  2. LLM extracts topics/niches from content
  3. Login to Quora, verify authentication
  4. Follow relevant topics & authoritative writers (reputation building)
  5. Discover unanswered questions in the content's niche
  6. Score questions by relevance + opportunity
  7. See if product recommendation is appropriate (LLM decides)
  8. Adapt content as a natural answer to the chosen question
  9. Post via Playwright
  10. Log engagement data → Continuous Learning pipeline
  11. Archive or error-tag the entry

Quora format rules (enforced by LLM):
  - Authoritative, value-first tone with credibility markers
  - Conversational but detailed (500-1500 chars ideal)
  - NO hashtags, NO social handles, NO explicit product links unless appropriate
  - Format: acknowledge question → share knowledge → natural closing

Usage:
    python scripts/quora_poster.py --process            # Post all pending
    python scripts/quora_poster.py --process --dry-run   # Preview only
    python scripts/quora_poster.py --list-pending        # Show pending
    python scripts/quora_poster.py --process --skip-discovery  # Skip question search, post direct
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

# ── LLM Imports ─────────────────────────────────────────────────────────────────
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from config import call_llm_json, now_iso

logger = logging.getLogger(__name__)

# ── Paths ─────────────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = FACTORY_DIR / "output"
APPROVED_DIR = OUTPUT_DIR / "pending-publishes" / "quora" / "approved"
ARCHIVED_DIR = OUTPUT_DIR / "pending-publishes" / "quora" / "archived"
ERROR_DIR = OUTPUT_DIR / "pending-publishes" / "quora" / "errors"
DISPATCH_LOG = FACTORY_DIR / "output" / "publishing" / "dispatch_log.jsonl"

for d in [ARCHIVED_DIR, ERROR_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Credentials ───────────────────────────────────────────────────────────────
if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)

QUORA_EMAIL = os.getenv("QUORA_EMAIL", "")
QUORA_PASSWORD = os.getenv("QUORA_PASSWORD", "")
QUORA_USER_ID = os.getenv("QUORA_USER_ID", "")

# Optional: comma-separated topics to follow on login
QUORA_TOPICS = os.getenv("QUORA_TOPICS", "")

# ── Playwright Check ──────────────────────────────────────────────────────────

PLAYWRIGHT_AVAILABLE = False
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    pass


# ── Data Classes ──────────────────────────────────────────────────────────────

@dataclass
class QuoraQuestion:
    """A discovered Quora question with opportunity score."""
    title: str
    url: str = ""
    answer_count: int = 0
    follower_count: int = 0
    relevance_score: float = 0.0  # 0.0 to 1.0
    can_recommend_product: bool = False
    recommendation_notes: str = ""

    def to_prompt(self) -> str:
        return (
            f"Question: {self.title}\n"
            f"Answers: {self.answer_count} | Followers: {self.follower_count}\n"
            f"Relevance: {self.relevance_score:.1f}/1.0\n"
            f"Recommend product: {'Yes' if self.can_recommend_product else 'No - only if natural'}"
        )


# ── Helpers ───────────────────────────────────────────────────────────────────


def list_pending() -> list[Path]:
    """List all approved Quora post JSON files (passed decision gate)."""
    return sorted([
        p for p in APPROVED_DIR.glob("*.json")
        if p.is_file() and "archived" not in p.parts and "errors" not in p.parts
    ])


def _call_llm_safe(prompt: str, task: str = "strategy", temperature: float = 0.3,
                   max_tokens: int = 1024) -> Optional[dict]:
    """Wrapper for call_llm_json with error handling."""
    try:
        return call_llm_json(prompt, task=task, temperature=temperature, max_tokens=max_tokens)
    except Exception as e:
        logger.warning(f"LLM call failed: {e}")
        return None


# ── Step 1: Extract Topics from Content ──────────────────────────────────────


def extract_discovery_topics(content: dict) -> list[str]:
    """Use LLM to extract search topics for Quora question discovery.

    Returns list of search queries to find relevant unanswered questions.
    """
    topic = (content.get("topic", "") or "")[:200]
    hook = (content.get("hook", "") or "")[:200]
    niche = (content.get("niche", "") or "")[:100]
    keywords = content.get("keywords", [])
    kw_str = ", ".join(str(k) for k in keywords[:5]) if keywords else ""

    prompt = f"""Based on this content, suggest 2-3 search queries for finding
relevant unanswered questions on Quora.

Content topic: {topic}
Content hook: {hook}
Niche: {niche}
Keywords: {kw_str}

Rules:
- Each query should be a question people would ask on Quora
- Queries should be in natural language, like what someone would type in Quora search
- Cover different angles: problem, solution, and comparison
- Avoid overly broad queries — be specific to the niche

Output JSON:
{{"queries": ["query 1", "query 2", "query 3"]}}

Return ONLY valid JSON, no markdown."""

    result = _call_llm_safe(prompt, task="strategy", temperature=0.3, max_tokens=512)
    if result and isinstance(result.get("queries"), list):
        queries = [q.strip() for q in result["queries"] if q.strip()]
        print(f"  [LLM] Discovery queries: {queries}")
        return queries[:3]

    # Fallback: use the content's topic directly
    if topic:
        print(f"  [LLM] No queries — using topic as search")
        return [topic]
    return []


# ── Step 2: Discover Questions on Quora ─────────────────────────────────────


def discover_questions(page, queries: list[str], max_per_query: int = 5) -> list[QuoraQuestion]:
    """Search Quora for unanswered/relevant questions in the content's niche.

    Uses Quora search to find questions, then extracts details from search results.

    Args:
        page: Playwright page (must be logged in).
        queries: List of search queries relevant to the content.
        max_per_query: Maximum questions to collect per query.

    Returns:
        List of QuoraQuestion objects found.
    """
    all_questions: list[QuoraQuestion] = []
    seen_titles = set()

    for query in queries:
        print(f"  [DISCOVER] Searching: \"{query}\"...")
        try:
            search_url = f"https://www.quora.com/search?q={_url_encode(query)}&type=question"
            page.goto(search_url, wait_until="domcontentloaded", timeout=30000)
            page.wait_for_timeout(3000)

            # Extract question cards from search results
            # Quora renders question results as links in search
            question_links = page.locator(
                "a[href*='/answer'], "
                "a[href*='/questions/'], "
                "div[class*='qtext'] a, "
                "a[class*='question_link'], "
                "a[data-testid*='question'], "
                "div[role='listitem'] a[href*='/']"
            )

            count = question_links.count()
            print(f"  [DISCOVER] Found {count} results")

            collected = 0
            for i in range(min(count, max_per_query * 3)):
                if collected >= max_per_query:
                    break

                try:
                    link_text = question_links.nth(i).inner_text(timeout=2000)
                    link_href = question_links.nth(i).get_attribute("href", timeout=2000) or ""

                    if not link_text.strip():
                        continue

                    # Deduplicate
                    title_lower = link_text.strip().lower()
                    if title_lower in seen_titles:
                        continue
                    seen_titles.add(title_lower)

                    # Resolve relative URL
                    if link_href.startswith("/"):
                        link_href = f"https://www.quora.com{link_href}"

                    # Scrape answer count from the result card
                    ans_count = 0
                    try:
                        parent = question_links.nth(i).locator("xpath=..")
                        parent_text = parent.inner_text(timeout=1000)
                        ans_match = re.search(r'(\d+)\s*answer', parent_text, re.IGNORECASE)
                        if ans_match:
                            ans_count = int(ans_match.group(1))
                    except Exception:
                        pass

                    q = QuoraQuestion(
                        title=link_text.strip()[:300],
                        url=link_href,
                        answer_count=ans_count,
                    )
                    all_questions.append(q)
                    collected += 1
                    print(f"  [DISCOVER] [{collected}] {q.title[:80]}... ({ans_count} answers)")

                except Exception:
                    continue

        except Exception as e:
            print(f"  [DISCOVER] Error searching \"{query}\": {e}")
            continue

    print(f"  [DISCOVER] Total unique questions found: {len(all_questions)}")
    return all_questions


def _url_encode(text: str) -> str:
    """Simple URL encoding for Quora search queries."""
    return text.replace(" ", "+").replace("?", "").replace("!", "")


# ── Step 3: Score Questions by Opportunity ──────────────────────────────────


def score_questions(questions: list[QuoraQuestion], content: dict) -> list[QuoraQuestion]:
    """Use LLM to score discovered questions by relevance to the content.

    Selects the best question(s) to answer, and determines if a natural product
    recommendation is appropriate in the answer.

    Args:
        questions: Discovered Quora questions.
        content: Content dict with topic/hook/body.

    Returns:
        Scored questions sorted by relevance (best first).
    """
    if not questions:
        return []

    topic = (content.get("topic", "") or "")[:200]
    hook = (content.get("hook", "") or "")[:200]
    niche = (content.get("niche", "") or "")[:100]

    # Format questions for LLM
    qs_text = "\n".join(
        f"[{i}] \"{q.title}\" ({q.answer_count} answers)"
        for i, q in enumerate(questions[:10])  # Max 10 per call
    )

    prompt = f"""You are a Quora opportunity analyst. Score these questions by how
well our content can answer them naturally and valuably.

Our content is about:
Topic: {topic}
Niche: {niche}
Hook: {hook}

Available questions:
{qs_text}

Scoring criteria (each 0.0-1.0):
- Relevance: How well does the content address the question's core need?
- Opportunity: Lower answer counts = higher opportunity to be seen
- Natural fit: Can we answer without forcing the content?

Also determine: Would a natural, context-appropriate product recommendation
feel helpful in this answer, or would it seem forced/spammy?
Only recommend if the product genuinely solves the question's problem.

Output JSON:
{{"ranked": [
  {{"index": 0, "relevance_score": 0.9, "can_recommend_product": true,
    "recommendation_notes": "Briefly explain why/not recommend"}},
  ...
]}}

Return ONLY valid JSON, no markdown. Rank by best fit first."""

    result = _call_llm_safe(prompt, task="strategy", temperature=0.2, max_tokens=1024)
    if result and isinstance(result.get("ranked"), list):
        for entry in result["ranked"]:
            idx = entry.get("index")
            if idx is not None and 0 <= idx < len(questions):
                questions[idx].relevance_score = min(1.0, max(0.0, entry.get("relevance_score", 0.0)))
                questions[idx].can_recommend_product = entry.get("can_recommend_product", False)
                questions[idx].recommendation_notes = entry.get("recommendation_notes", "")

        # Sort by relevance score descending
        questions.sort(key=lambda q: q.relevance_score, reverse=True)
        questions = [q for q in questions if q.relevance_score >= 0.3]

    return questions[:5]  # Return top 5 at most


# ── Step 4: Follow Topics & Writers (Reputation) ────────────────────────────


def follow_quora_topics(page, topics: list[str]) -> list[str]:
    """Follow relevant Quora topics to build account reputation.

    Searches for each topic and clicks the follow button.

    Args:
        page: Playwright page (logged in).
        topics: List of topic names to follow.

    Returns:
        List of topics successfully followed.
    """
    followed = []
    for topic in topics[:5]:  # Max 5 per session
        try:
            search_url = f"https://www.quora.com/search?q={_url_encode(topic)}&type=topic"
            page.goto(search_url, wait_until="domcontentloaded", timeout=20000)
            page.wait_for_timeout(2000)

            # Click "Follow" button if present
            follow_btn = page.locator(
                "button:has-text('Follow'), "
                "button[class*='follow'], "
                "span:has-text('Follow') button, "
                "div[class*='follow'] button"
            )
            if follow_btn.is_visible(timeout=3000):
                follow_btn.click()
                page.wait_for_timeout(1000)
                print(f"  [FOLLOW] Followed topic: {topic}")
                followed.append(topic)
            else:
                # May already be following
                unfollow_btn = page.locator(
                    "button:has-text('Following'), "
                    "button[class*='following']"
                )
                if unfollow_btn.is_visible(timeout=1000):
                    print(f"  [FOLLOW] Already following topic: {topic}")
                    followed.append(topic)
                else:
                    print(f"  [FOLLOW] No follow button for topic: {topic}")
        except Exception as e:
            print(f"  [FOLLOW] Error following topic '{topic}': {e}")
            continue
    return followed


# ── Step 5: Adapt Content as Answer ─────────────────────────────────────────


def adapt_content_as_answer(
    content: dict,
    question: Optional[QuoraQuestion] = None,
) -> str:
    """Use LLM to adapt content into a natural Quora answer.

    The LLM receives the discovered question (if any) and transforms the
    content into a helpful, authoritative answer. If no question was found,
    creates a general Quora-style post.

    Args:
        content: Content dict with hook, body, hashtags.
        question: The specific question being answered (optional).

    Returns:
        Adapted answer text.
    """
    hook = (content.get("hook", "") or "")[:300]
    formatted_caption = (content.get("formatted_caption", "") or
                         content.get("body", "") or
                         content.get("full_script", ""))[:1500]
    hashtags = content.get("hashtags", [])
    cta = content.get("cta", "")[:200]
    topic = (content.get("topic", "") or "")[:200]

    # Build question context
    question_context = ""
    recommend_note = ""
    if question:
        question_context = (
            f"\nQuestion being answered: \"{question.title}\"\n"
            f"Question followers: {question.follower_count}\n"
        )
        if question.can_recommend_product:
            recommend_note = (
                "\nA subtle, context-appropriate product recommendation MAY be included "
                "at the end IF it directly and naturally solves the problem. "
                "Only if it feels helpful — never forced."
            )
        elif question.recommendation_notes:
            recommend_note = (
                f"\nNote on recommendations: {question.recommendation_notes}"
            )

    prompt = f"""You are a Quora content specialist. Transform this content into a
high-quality Quora answer that provides genuine value.

{question_context}

Source content:
Topic: {topic}
Hook: {hook}
Body: {formatted_caption}
CTA reference: {cta}

QUORA FORMAT RULES — STRICTLY ENFORCED:
1. Write as a valuable, peer-to-peer answer (NOT promotional)
2. Start by directly acknowledging the question or topic
3. Include 1-2 credibility markers naturally ("After working with..." or "Research shows...")
4. Provide actionable steps or insights in the middle
5. Close with a brief wrap-up
6. NO hashtags, NO social media handles (@mentions)
7. NO referral codes, NO "link in bio", NO "check out my" language{recommend_note}
8. Keep the body under 3000 characters
9. Use natural paragraph breaks for readability
10. Format as a genuine answer, not a blog post

Output JSON:
{{"adapted_text": "The complete Quora answer text following all rules above."}}

Return ONLY valid JSON, no markdown."""

    result = _call_llm_safe(prompt, task="strategy", temperature=0.4, max_tokens=1536)
    if result and "adapted_text" in result:
        text = result["adapted_text"]
        # Strip any leftover hashtags
        if hashtags:
            for tag in hashtags:
                text = text.replace(f"#{tag}", "")
                text = text.replace(f"#{tag.capitalize()}", "")
        print(f"  [LLM] Adapted answer ({len(text)} chars)")
        return text.strip()

    # Fallback: use source content
    text = hook or formatted_caption
    if hashtags:
        for tag in hashtags:
            text = text.replace(f" #{tag}", "")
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
    question_url: str = "",
    topic: str = "",
    dry_run: bool = False,
) -> dict:
    """Post content to Quora via Playwright.

    If question_url is provided, navigates to that question to post an answer.
    Otherwise, uses the general answer page.

    Args:
        text: LLM-adapted content text to post.
        question_url: Specific question URL to answer (optional).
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
        q_info = f" (question: {question_url})" if question_url else ""
        print(f"  [DRY-RUN] Would post to Quora{q_info}:")
        print(f"            Content: {text[:300]}...")
        return {"status": "dry_run", "topic": topic, "question_url": question_url, "text_preview": text[:100]}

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

            # Step 2: Navigate to question or general answer page
            if question_url:
                print(f"  [QUORA] Navigating to question: {question_url[:80]}...")
                page.goto(question_url, wait_until="domcontentloaded", timeout=30000)
                page.wait_for_timeout(3000)

                # Try to find and click "Answer" button on the question page
                try:
                    answer_btn = page.locator(
                        "button:has-text('Answer'), "
                        "button:has-text('Write an answer'), "
                        "button[class*='writeAnswer'], "
                        "a:has-text('Answer'), "
                        "div[class*='answer'] button"
                    )
                    if answer_btn.is_visible(timeout=3000):
                        answer_btn.click()
                        page.wait_for_timeout(2000)
                        print("  [QUORA] Clicked 'Answer' button")
                except PTimeout:
                    print("  [QUORA] No 'Answer' button found, trying editor directly")
            else:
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
                "question_url": question_url,
            }

    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── Processing Pipeline ─────────────────────────────────────────────────────


def _log_dispatch(
    entry_id: str,
    result: dict,
    question: Optional[QuoraQuestion] = None,
    followed_topics: Optional[list[str]] = None,
) -> None:
    """Log a dispatch event to the pipeline + CL ingestion log."""
    DISPATCH_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "source": "quora_poster",
        "pipeline": "quora-auto-post",
        "entry_id": entry_id,
        "status": result.get("status", "unknown"),
        "url": result.get("url", ""),
        "question_url": result.get("question_url", ""),
        "question_title": question.title if question else "",
        "relevance_score": question.relevance_score if question else 0,
        "recommended_product": question.can_recommend_product if question else False,
        "followed_topics": followed_topics or [],
        "error": result.get("error", ""),
        "timestamp": now_iso(),
        "datetime_utc": datetime.now(timezone.utc).isoformat(),
    }
    with open(DISPATCH_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def process_entry(
    entry_path: Path,
    dry_run: bool = False,
    skip_discovery: bool = False,
) -> dict:
    """Process a single pending Quora entry with full pipeline.

    Pipeline:
      1. Load pending JSON
      2. Extract topics from content
      3. Login to Quora
      4. Follow relevant topics (reputation building)
      5. Discover unanswered questions in niche
      6. Score questions by opportunity
      7. Adapt content as answer to best question
      8. Post to Quora
      9. Log dispatch → CL
      10. Archive or error-tag

    Args:
        entry_path: Path to the pending JSON file.
        dry_run: If True, simulate without posting.
        skip_discovery: If True, skip question discovery and post as general content.

    Returns:
        Dict with status and details.
    """
    try:
        data = json.loads(entry_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        return {"status": "error", "error": f"Failed to parse: {e}", "file": str(entry_path)}

    content = data.get("content", {})
    entry_id = data.get("id", entry_path.stem)
    topic = (content.get("topic", "") or data.get("topic", "") or
             content.get("niche", "") or "general")

    print(f"\n{'='*60}")
    print(f"  [QUORA] Processing: {entry_path.name}")
    print(f"{'='*60}")

    # Step 1: Extract discovery topics
    discovery_queries = extract_discovery_topics(content)
    if not discovery_queries:
        print(f"  [QUORA] No discovery queries — using topic directly")
        discovery_queries = [topic]

    # Step 2: Login & reputation building
    chosen_question: Optional[QuoraQuestion] = None
    followed_topics: list[str] = []

    if not dry_run and PLAYWRIGHT_AVAILABLE and QUORA_EMAIL and QUORA_PASSWORD:
        try:
            pw = sync_playwright()
            p = pw.start()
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

            if not _login(page):
                browser.close()
                pw.stop()
                return {"status": "error", "error": "Quora login failed"}

            # Follow relevant topics for reputation
            to_follow = [topic] + discovery_queries[:2]
            followed_topics = follow_quora_topics(page, to_follow)

            # Discover questions (unless skip_discovery)
            if not skip_discovery:
                questions = discover_questions(page, discovery_queries, max_per_query=5)
                scored = score_questions(questions, content)
                if scored:
                    chosen_question = scored[0]
                    print(f"\n  [QUORA] Best question: \"{chosen_question.title[:100]}\" "
                          f"(score: {chosen_question.relevance_score:.1f})")

            # Adapt content
            adapted_text = adapt_content_as_answer(content, chosen_question)

            # Post
            q_url = chosen_question.url if chosen_question else ""
            result = post_to_quora(
                text=adapted_text,
                question_url=q_url,
                topic=topic,
                dry_run=dry_run,
            )
            result["topic"] = topic
            result["content_length"] = len(adapted_text)
            result["question_found"] = chosen_question is not None
            if chosen_question:
                result["question_title"] = chosen_question.title
                result["relevance_score"] = chosen_question.relevance_score

            _log_dispatch(entry_id, result, chosen_question, followed_topics)

            # Archive or error
            if result.get("status") == "published":
                archive_path = ARCHIVED_DIR / entry_path.name
                shutil.move(str(entry_path), str(archive_path))
                print(f"  [ARCHIVED] {entry_path.name}")
            elif result.get("status") == "error":
                error_path = ERROR_DIR / entry_path.name
                shutil.move(str(entry_path), str(error_path))
                print(f"  [ERROR] Moved to errors/: {entry_path.name}")

            browser.close()
            pw.stop()
            result["file"] = str(entry_path)
            return result

        except Exception as e:
            print(f"  [QUORA] Pipeline error: {e}")
            try:
                browser.close()
                pw.stop()
            except Exception:
                pass
            return {"status": "error", "error": str(e), "file": str(entry_path)}

    else:
        # Dry run or no Playwright
        if skip_discovery:
            print(f"  [QUORA] Skip-discovery mode (no question search)")

        adapted_text = adapt_content_as_answer(content, None)
        result = post_to_quora(
            text=adapted_text,
            topic=topic,
            dry_run=dry_run,
        )
        result["topic"] = topic
        result["content_length"] = len(adapted_text)
        result["question_found"] = False

        _log_dispatch(entry_id, result, None, followed_topics)

        if result.get("status") in ("published",):
            archive_path = ARCHIVED_DIR / entry_path.name
            shutil.move(str(entry_path), str(archive_path))
        elif result.get("status") == "error":
            error_path = ERROR_DIR / entry_path.name
            shutil.move(str(entry_path), str(error_path))

        result["file"] = str(entry_path)
        return result


def process_all(dry_run: bool = False, skip_discovery: bool = False) -> list[dict]:
    """Process all pending Quora entries with BOS-compliant pipeline.

    Args:
        dry_run: If True, simulate without posting.
        skip_discovery: If True, skip question discovery and post as general content.

    Returns:
        List of result dicts.
    """
    pending = list_pending()
    if not pending:
        print("  [QUORA] No pending entries.")
        return []

    if not QUORA_EMAIL or not QUORA_PASSWORD:
        print("  [QUORA] Credentials not configured (QUORA_EMAIL/PASSWORD in .env)")
        return [{"status": "error",
                 "error": "QUORA_EMAIL or QUORA_PASSWORD not set"}]

    mode = "with question discovery" if not skip_discovery else "direct post (no discovery)"
    print(f"\n  [QUORA] Found {len(pending)} pending entries — {mode}")
    results = []

    for entry_path in pending:
        result = process_entry(entry_path, dry_run=dry_run, skip_discovery=skip_discovery)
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
        description=(
            "Quora Auto-Poster — BOS-compliant with question discovery engine. "
            "Discovers unanswered questions, scores opportunities, and posts "
            "natural answers via Playwright."
        )
    )
    parser.add_argument("--process", action="store_true",
                        help="Process all pending entries with LLM")
    parser.add_argument("--dry-run", action="store_true",
                        help="Simulate without posting")
    parser.add_argument("--list-pending", action="store_true",
                        help="List pending entries")
    parser.add_argument("--skip-discovery", action="store_true",
                        help="Skip question search, post content as general post")
    parser.add_argument("--file", type=str,
                        help="Process a specific file only")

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
                topic = data.get("content", {}).get("topic", "")
                print(f"  {p.name} — [{topic}] {hook[:80]}")
            except (json.JSONDecodeError, OSError):
                print(f"  {p.name} [PARSE ERROR]")
        return

    if args.file:
        file_path = Path(args.file)
        if file_path.exists():
            process_entry(file_path, dry_run=args.dry_run,
                          skip_discovery=args.skip_discovery)
        else:
            print(f"File not found: {args.file}")
        return

    if args.process:
        process_all(dry_run=args.dry_run, skip_discovery=args.skip_discovery)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
