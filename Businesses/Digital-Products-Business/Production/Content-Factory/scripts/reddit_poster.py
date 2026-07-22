"""Reddit Auto-Poster — BOS-compliant with subreddit safety checks.

Pipeline (per BOS spec — Reddit automation §5c):
  1. Read approved JSON from output/pending-publishes/reddit/approved/
  2. LLM selects candidate subreddit(s) from content's topic/hook/body
  3. Playwright scrapes subreddit rules, sidebar info, pinned posts
  4. LLM evaluates: promotion allowed? flair required? karma/age minimums?
  5. If posting denied → select alternative subreddit, re-evaluate
  6. LLM adapts content per subreddit culture & rules
  7. Post via Playwright to old.reddit.com (stable HTML form selectors)
  8. Follow subreddit (reputation building)
  9. Monitor engagement, log to dispatch + Continuous Learning pipeline
  10. Archive success / error-tag failures

Usage:
    python scripts/reddit_poster.py --process           # Post all pending with safety checks
    python scripts/reddit_poster.py --process --dry-run  # Preview only
    python scripts/reddit_poster.py --list-pending       # Show pending
"""

from __future__ import annotations

import json
import logging
import os
import re
import shutil
import sys
import time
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
APPROVED_DIR = OUTPUT_DIR / "pending-publishes" / "reddit" / "approved"
ARCHIVED_DIR = OUTPUT_DIR / "pending-publishes" / "reddit" / "archived"
ERROR_DIR = OUTPUT_DIR / "pending-publishes" / "reddit" / "errors"
DISPATCH_LOG = FACTORY_DIR / "output" / "publishing" / "dispatch_log.jsonl"

for d in [ARCHIVED_DIR, ERROR_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Credentials ───────────────────────────────────────────────────────────────
if load_dotenv:
    load_dotenv(FACTORY_DIR.parent.parent.parent / ".env", override=True)

# Primary Reddit account
REDDIT_USERNAME = os.getenv("REDDIT_USERNAME", "")
REDDIT_PASSWORD = os.getenv("REDDIT_PASSWORD", "")

# Optional secondary accounts for different subreddit types
# Format: JSON string of {"label": {"username": "...", "password": "..."}}
REDDIT_ACCOUNTS_JSON = os.getenv("REDDIT_ACCOUNTS_JSON", "{}")

# ── Playwright Check ──────────────────────────────────────────────────────────

PLAYWRIGHT_AVAILABLE = False
try:
    from playwright.sync_api import sync_playwright, TimeoutError as PTimeout
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    pass


# ── Data Classes ──────────────────────────────────────────────────────────────

@dataclass
class SubredditRules:
    """Scraped information about a subreddit."""
    name: str
    rules: list[str] = field(default_factory=list)
    sidebar: str = ""
    pinned_titles: list[str] = field(default_factory=list)
    flair_required: bool = False
    available_flairs: list[str] = field(default_factory=list)
    error: str = ""

    def to_prompt(self) -> str:
        """Format for LLM prompt consumption."""
        parts = [f"Subreddit: r/{self.name}"]
        if self.rules:
            parts.append("Rules:")
            for i, r in enumerate(self.rules, 1):
                parts.append(f"  {i}. {r}")
        if self.sidebar:
            parts.append(f"Sidebar: {self.sidebar[:500]}")
        if self.pinned_titles:
            parts.append("Pinned posts:")
            for t in self.pinned_titles:
                parts.append(f"  - {t}")
        if self.flair_required:
            parts.append(f"Flair required. Available: {', '.join(self.available_flairs) if self.available_flairs else 'unknown'}")
        return "\n".join(parts)


@dataclass
class AccountInfo:
    """Reddit account state after login."""
    username: str
    link_karma: int = 0
    comment_karma: int = 0
    account_age_days: int = 0

    def to_prompt(self) -> str:
        return (
            f"Username: u/{self.username}\n"
            f"Link karma: {self.link_karma}\n"
            f"Comment karma: {self.comment_karma}\n"
            f"Account age: {self.account_age_days} days"
        )


# ── Helpers ───────────────────────────────────────────────────────────────────


def list_pending() -> list[Path]:
    """List all approved Reddit post JSON files (passed decision gate)."""
    return sorted([
        p for p in APPROVED_DIR.glob("*.json")
        if p.is_file() and "archived" not in p.parts and "errors" not in p.parts
    ])


def _log_dispatch(
    entry_id: str,
    subreddit: str,
    result: dict,
    rules_evaluation: Optional[dict] = None,
    engagement: Optional[dict] = None,
) -> None:
    """Log a dispatch event to the pipeline + CL ingestion log."""
    DISPATCH_LOG.parent.mkdir(parents=True, exist_ok=True)
    entry = {
        "source": "reddit_poster",
        "pipeline": "reddit-auto-post",
        "entry_id": entry_id,
        "subreddit": subreddit,
        "status": result.get("status", "unknown"),
        "url": result.get("url", ""),
        "title": result.get("title", ""),
        "error": result.get("error", ""),
        "rules_evaluation": rules_evaluation or {},
        "engagement": engagement or {},
        "timestamp": now_iso(),
        "datetime_utc": datetime.now(timezone.utc).isoformat(),
    }
    with open(DISPATCH_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def _call_llm_safe(prompt: str, task: str = "strategy", temperature: float = 0.3,
                   max_tokens: int = 1024) -> Optional[dict]:
    """Wrapper for call_llm_json with error handling."""
    try:
        return call_llm_json(prompt, task=task, temperature=temperature, max_tokens=max_tokens)
    except Exception as e:
        logger.warning(f"LLM call failed: {e}")
        return None


# ── Step 1: LLM-Powered Subreddit Selection ──────────────────────────────────


def select_subreddits(content: dict, max_candidates: int = 3) -> list[str]:
    """Use LLM to select the best subreddits for this content, ranked.

    The LLM evaluates the content's topic, hook, and body to find relevant
    subreddits. No hardcoded defaults — purely content-driven.

    Returns list of subreddit names (without r/ prefix), best first.
    """
    topic = (content.get("topic", "") or "")[:200]
    hook = (content.get("hook", "") or "")[:200]
    body = (content.get("formatted_caption", "") or
            content.get("body", "") or
            content.get("full_script", ""))[:500]
    niche = (content.get("niche", "") or "")[:100]

    prompt = f"""You are a Reddit community specialist. Choose the best subreddits
for this piece of content.

Content topic: {topic}
Content hook: {hook}
Content niche: {niche}
Body preview: {body}

Rules:
- Recommend up to {max_candidates} subreddits, ranked by relevance (best first)
- Return subreddit names WITHOUT the r/ prefix
- Choose subreddits where this content is genuinely valuable and on-topic
- Consider real, active subreddits relevant to the content's niche/topic
- Do NOT invent or hallucinate subreddit names — use well-known ones
- If the topic is very specific, suggest general alternatives too

Output JSON:
{{"subreddits": ["subreddit1", "subreddit2", "subreddit3"]}}

Return ONLY valid JSON, no markdown."""

    result = _call_llm_safe(prompt, task="strategy", temperature=0.3, max_tokens=256)
    if result and isinstance(result.get("subreddits"), list):
        subs = [s.strip().lstrip("r/") for s in result["subreddits"] if s.strip()]
        if subs:
            print(f"  [LLM] Selected subreddits: r/{', r/'.join(subs)}")
            return subs[:max_candidates]

    print("  [LLM] No subreddit recommendations — trying general fallback")
    return []


def select_alternative_subreddit(
    content: dict,
    excluded: list[str],
    max_candidates: int = 2,
) -> list[str]:
    """When a candidate is rejected, find alternative subreddits.

    Args:
        content: Content dict with topic/hook.
        excluded: Subreddits already evaluated and rejected.
        max_candidates: Maximum alternatives to return.

    Returns:
        List of alternative subreddit name(s), best first.
    """
    topic = (content.get("topic", "") or "")[:200]
    hook = (content.get("hook", "") or "")[:200]
    excluded_str = ", ".join(f"r/{s}" for s in excluded)

    prompt = f"""Find alternative subreddits for posting this content.

The following subreddits were already considered but are not suitable:
{excluded_str}

Content topic: {topic}
Content hook: {hook}

Rules:
- Suggest up to {max_candidates} DIFFERENT subreddits not in the excluded list
- Consider subreddits relevant to the content's specific topic/niche
- Each should be a real, existing subreddit
- Return subreddit names WITHOUT the r/ prefix

Output JSON:
{{"subreddits": ["subreddit1", "subreddit2"]}}

Return ONLY valid JSON."""

    result = _call_llm_safe(prompt, task="strategy", temperature=0.4, max_tokens=256)
    if result and isinstance(result.get("subreddits"), list):
        subs = [
            s.strip().lstrip("r/") for s in result["subreddits"]
            if s.strip() and s.strip().lstrip("r/") not in excluded
        ]
        if subs:
            print(f"  [LLM] Alternative subreddits: r/{', r/'.join(subs)}")
            return subs[:max_candidates]

    return []


# ── Step 2: Scrape Subreddit Environment ────────────────────────────────────


def read_subreddit_environment(page, subreddit: str) -> SubredditRules:
    """Scrape subreddit rules, sidebar, and pinned posts via Playwright.

    Reads from old.reddit.com for stable HTML structure, then supplements
    with www.reddit.com/about/rules when needed.

    Args:
        page: Playwright page object (must be logged in).
        subreddit: Subreddit name without r/ prefix.

    Returns:
        SubredditRules dataclass with scraped info.
    """
    info = SubredditRules(name=subreddit)
    base_url = f"https://old.reddit.com/r/{subreddit}"

    try:
        # ── Visit subreddit front page ──
        page.goto(base_url, wait_until="networkidle", timeout=30000)
        page.wait_for_timeout(2000)

        # ── Scrape sidebar ──
        try:
            sidebar_el = page.locator("div.side, div#side, div.side-content")
            if sidebar_el.is_visible(timeout=3000):
                sidebar_text = sidebar_el.inner_text(timeout=5000)
                # Extract rules section from sidebar (typically in <ol> or <ul> inside sidebar)
                rules_section = ""
                # Rules are often listed in a <ul class="flat-list"> after "rules" heading
                rules_list = page.locator("div.side div.md ol, div.side div.md ul")
                if rules_list.is_visible(timeout=2000):
                    rules_section = rules_list.inner_text(timeout=3000)
                    info.rules = [
                        line.strip() for line in rules_section.split("\n")
                        if line.strip() and len(line.strip()) > 3
                    ]
                info.sidebar = sidebar_text[:2000]
        except (PTimeout, Exception):
            info.sidebar = ""

        # ── Extract rules from sidebar text if list didn't work ──
        if not info.rules and info.sidebar:
            # Many subreddits list rules with numbers: "1. Rule name" in sidebar
            rule_lines = re.findall(
                r'(?:^|\n)\s*(?:\d+[\.\)]\s*|[-*]\s*|Rule\s+\d+[:\s])([^\n]+)',
                info.sidebar[:1500],
            )
            if rule_lines:
                info.rules = [r.strip() for r in rule_lines[:15]]

        # ── Check for pinned/stickied posts ──
        try:
            # old.reddit.com stickied posts have a "stickied" class or "tagline" with "sticky"
            stickied = page.locator(
                "div.stickied a.title, "
                "div.thing.stickied a.title, "
                "div.link.stickied a.title, "
                "a.title[data-event-action='title']"
            )
            count = stickied.count()
            pin_titles = []
            for i in range(min(count, 3)):
                try:
                    t = stickied.nth(i).inner_text(timeout=2000)
                    if t.strip():
                        pin_titles.append(t.strip()[:200])
                except Exception:
                    pass

            # If sticky detection failed, get top 2-3 post titles as context
            if not pin_titles:
                all_titles = page.locator("a.title")
                for i in range(min(all_titles.count(), 3)):
                    try:
                        t = all_titles.nth(i).inner_text(timeout=2000)
                        if t.strip():
                            pin_titles.append(t.strip()[:200])
                    except Exception:
                        pass
            info.pinned_titles = pin_titles[:3]
        except Exception:
            info.pinned_titles = []

        # ── Check flair requirements ──
        try:
            flair_warning = page.locator(
                "div:has-text('flair'), "
                "span:has-text('flair'), "
                "div:has-text('Flair'), "
                "span:has-text('assign post flair')"
            )
            if flair_warning.is_visible(timeout=2000):
                info.flair_required = True
                # Try to get available flairs from the submit form
                try:
                    submit_url = f"https://old.reddit.com/r/{subreddit}/submit"
                    page.goto(submit_url, wait_until="networkidle", timeout=20000)
                    page.wait_for_timeout(2000)
                    flair_options = page.locator(
                        "select[name='flair'] option, "
                        "div.flairselector option, "
                        "select.flair option"
                    )
                    flairs = []
                    for i in range(flair_options.count()):
                        try:
                            text = flair_options.nth(i).inner_text(timeout=1000)
                            if text.strip() and "no flair" not in text.lower():
                                flairs.append(text.strip())
                        except Exception:
                            pass
                    info.available_flairs = flairs[:10]
                    # Navigate back
                    page.goto(base_url, wait_until="networkidle", timeout=20000)
                    page.wait_for_timeout(1000)
                except Exception:
                    pass
        except Exception:
            pass

    except PTimeout as e:
        info.error = f"Timeout loading r/{subreddit}: {e}"
        print(f"  [REDDIT] {info.error}")
    except Exception as e:
        info.error = f"Error scraping r/{subreddit}: {e}"
        print(f"  [REDDIT] {info.error}")

    # Log what we found
    print(f"  [RULES] r/{subreddit}: {len(info.rules)} rules, "
          f"flair={'yes' if info.flair_required else 'no'}, "
          f"{len(info.pinned_titles)} pinned posts")
    return info


# ── Step 3: Evaluate Posting Conditions ─────────────────────────────────────


def evaluate_posting_allowed(
    rules_data: SubredditRules,
    account: AccountInfo,
    content: dict,
) -> dict:
    """Use LLM to evaluate whether this account can post in this subreddit.

    Checks:
    - Promotion allowed (explicit self-promotion rules?)
    - Flair required (can we use one?)
    - Karma minimums (does account qualify?)
    - Account age requirements (if mentioned)
    - Content type allowed?

    Args:
        rules_data: Scraped subreddit info.
        account: Account info.
        content: Content dict.

    Returns:
        Dict with: allowed (bool), reason (str), suggested_flair (str|None),
                   content_warnings (list[str]).
    """
    topic = (content.get("topic", "") or "")[:200]
    hook = (content.get("hook", "") or "")[:200]
    body = (content.get("formatted_caption", "") or
            content.get("body", "") or "")[:300]

    rules_text = rules_data.to_prompt()
    account_text = account.to_prompt()

    prompt = f"""You are a Reddit community compliance auditor. Determine if this account
can post content in this subreddit safely.

--- ACCOUNT ---
{account_text}

--- SUBREDDIT ---
{rules_text}

--- CONTENT ---
Topic: {topic}
Hook: {hook}
Body preview: {body}

Evaluate:
1. Do the subreddit rules explicitly prohibit self-promotion or plugging products?
2. Are there karma minimums (link or comment) that this account doesn't meet?
3. Is account age mentioned as a requirement? (Use common sense: most subs don't list
   an explicit age, but newer accounts may be restricted for 30 days — note this.)
4. Is flair required? If yes, does one of the available flairs fit?
5. Is this content genuinely on-topic for the subreddit?
6. Any specific flair or tag needed for promotional/educational content?

Be conservative: if in doubt, recommend against posting.

Output JSON:
{{"allowed": true/false,
  "reason": "Short explanation of the decision",
  "suggested_flair": "best matching flair name or null if none/not required",
  "content_warnings": ["Any adjustments needed to comply", "..."]}}

Return ONLY valid JSON, no markdown."""

    result = _call_llm_safe(prompt, task="strategy", temperature=0.2, max_tokens=512)
    if result is None:
        print(f"  [EVAL] LLM unavailable — defaulting to cautious 'not allowed'")
        return {"allowed": False, "reason": "LLM unavailable, cannot evaluate safely"}
    if "allowed" not in result:
        return {"allowed": False, "reason": "Incomplete evaluation from LLM"}

    verdict = "✅ ALLOWED" if result["allowed"] else "❌ BLOCKED"
    print(f"  [EVAL] {verdict} — {result.get('reason', '')[:120]}")
    return result


# ── Step 4: Account Check ───────────────────────────────────────────────────


def check_reddit_account(page) -> AccountInfo:
    """Check Reddit account state after login.

    Scrapes the user profile page for karma and account age.

    Args:
        page: Playwright page (must be logged in).

    Returns:
        AccountInfo with karma and age.
    """
    info = AccountInfo(username=REDDIT_USERNAME)

    if not REDDIT_USERNAME:
        return info

    try:
        page.goto(
            f"https://www.reddit.com/user/{REDDIT_USERNAME}/",
            wait_until="networkidle", timeout=20000,
        )
        page.wait_for_timeout(2000)

        # Try old.reddit.com for stable HTML
        page.goto(
            f"https://old.reddit.com/user/{REDDIT_USERNAME}/",
            wait_until="networkidle", timeout=20000,
        )
        page.wait_for_timeout(2000)

        # Scrape karma from old.reddit user page
        try:
            karma_els = page.locator("span.karma")
            if karma_els.count() >= 1:
                link_karma_text = karma_els.nth(0).inner_text(timeout=3000)
                info.link_karma = _parse_karma(link_karma_text)
            if karma_els.count() >= 2:
                comment_karma_text = karma_els.nth(1).inner_text(timeout=3000)
                info.comment_karma = _parse_karma(comment_karma_text)
        except Exception:
            pass

        # Scrape account age
        try:
            # old.reddit user page shows "redditor for X years"
            page_content = page.locator("body").inner_text(timeout=5000)
            age_match = re.search(
                r'redditor\s+for\s+(\d+)\s+(year|month|day)s?',
                page_content,
                re.IGNORECASE,
            )
            if age_match:
                val = int(age_match.group(1))
                unit = age_match.group(2).lower()
                if unit == "year":
                    info.account_age_days = val * 365
                elif unit == "month":
                    info.account_age_days = val * 30
                else:
                    info.account_age_days = val
        except Exception:
            pass

        print(f"  [ACCOUNT] u/{info.username}: {info.link_karma} link karma, "
              f"{info.comment_karma} comment karma, {info.account_age_days}d old")
    except Exception as e:
        print(f"  [ACCOUNT] Could not fetch account info: {e}")

    return info


def _parse_karma(text: str) -> int:
    """Parse karma text like '1,234' or '12k' into int."""
    text = text.strip().replace(",", "").lower()
    if text.endswith("k"):
        try:
            return int(float(text[:-1]) * 1000)
        except ValueError:
            return 0
    try:
        return int(text)
    except ValueError:
        return 0


# ── Step 5: Follow Subreddit ──────────────────────────────────────────────────


def follow_subreddit(page, subreddit: str) -> bool:
    """Click the subscribe/follow button on a subreddit to build reputation.

    Args:
        page: Playwright page (must be on subreddit page or navigate there).
        subreddit: Subreddit name without r/ prefix.

    Returns:
        True if follow was successful or already followed.
    """
    try:
        page.goto(
            f"https://old.reddit.com/r/{subreddit}/",
            wait_until="networkidle", timeout=20000,
        )
        page.wait_for_timeout(1500)

        # On old.reddit.com, the subscribe button is a link or span with class "subscribe"
        # If already subscribed, it shows "unsubscribe"
        sub_btn = page.locator(
            "a.subscribe:not(.active), "
            "span.subscribe:not(.active), "
            "a.subscribe:not(.unsubscribe)"
        )
        if sub_btn.is_visible(timeout=3000):
            sub_btn.click()
            page.wait_for_timeout(1000)
            print(f"  [FOLLOW] Subscribed to r/{subreddit}")
            return True
        else:
            # Check if already subscribed
            unsub_btn = page.locator(
                "a.subscribe.active, "
                "a.unsubscribe, "
                "span.subscribe.active"
            )
            if unsub_btn.is_visible(timeout=1000):
                print(f"  [FOLLOW] Already subscribed to r/{subreddit}")
                return True
            print(f"  [FOLLOW] Could not find subscribe button for r/{subreddit}")
            return False
    except Exception as e:
        print(f"  [FOLLOW] Error following r/{subreddit}: {e}")
        return False


# ── Step 6: Content Adaptation ───────────────────────────────────────────────


def adapt_content_for_reddit(
    content: dict,
    subreddit: str,
    rules_data: Optional[SubredditRules] = None,
    suggested_flair: Optional[str] = None,
) -> dict:
    """Use LLM to adapt content into a subreddit-compliant Reddit post.

    The LLM receives the subreddit's rules and culture (from scraped data)
    and adapts the content accordingly.

    Args:
        content: Content dict with hook, body, hashtags.
        subreddit: Target subreddit name.
        rules_data: Scraped subreddit rules/sidebar/pinned context.
        suggested_flair: Pre-selected flair tag if required.

    Returns:
        Dict with 'title' and 'body' keys.
    """
    hook = (content.get("hook", "") or "")[:300]
    formatted_caption = (content.get("formatted_caption", "") or
                         content.get("body", "") or
                         content.get("full_script", ""))[:1500]
    hashtags = content.get("hashtags", [])
    topic = (content.get("topic", "") or "")[:200]
    niche = (content.get("niche", "") or "")[:100]

    # Build rules context
    rules_context = ""
    if rules_data:
        rules_context = rules_data.to_prompt()[:1500]
    flair_context = f"\nRequired flair: {suggested_flair}" if suggested_flair else ""

    prompt = f"""You are a Reddit content specialist. Transform this content into a
high-quality, subreddit-compliant Reddit post.

--- TARGET: r/{subreddit} ---
{rules_context}{flair_context}

--- SOURCE CONTENT ---
Topic: {topic}
Niche: {niche}
Hook: {hook}
Body: {formatted_caption}

REDDIT RULES — YOU MUST FOLLOW:
1. NO self-promotion or direct links to products/services
2. NO affiliate links, referral codes, or spam
3. NO explicit call-to-action ("get my guide", "check out my", "sign up")
4. Write in a conversational, helpful, peer-to-peer tone
5. Be authentic — share valuable insights without selling
6. Do NOT include hashtags (Reddit doesn't use them in text posts)
7. Strip any social media handles (@handles) from the body
8. The title should be compelling but not clickbait
9. Keep body under 2000 characters for readability
10. If the subreddit has specific formatting rules (listed above), follow them
11. If flair is required, mention which flair applies in the output

Output JSON:
{{"title": "Post title (100-200 chars, engaging but accurate, no self-promotion)",
  "body": "Post body text (conversational, no self-promotion, no hashtags)"}}

Return ONLY valid JSON, no markdown."""

    result = _call_llm_safe(prompt, task="strategy", temperature=0.4, max_tokens=1024)
    if result and "title" in result and "body" in result:
        # Clean out any stray hashtags or handles
        body = result.get("body", "")
        if hashtags:
            for tag in hashtags:
                body = body.replace(f"#{tag}", "")
                body = body.replace(f"#{tag.capitalize()}", "")
        result["body"] = body.strip()
        print(f"  [LLM] Adapted for r/{subreddit} — title: {result['title'][:80]}...")
        return result

    # Fallback: construct manually
    title = hook[:200] if hook else topic[:200] or "Interesting insight"
    body = formatted_caption
    for tag in hashtags:
        body = body.replace(f"#{tag}", "")
    print("  [FALLBACK] Using raw content")
    return {"title": title, "body": body.strip()}


# ── Step 7: Post to Reddit ──────────────────────────────────────────────────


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
    flair_id: Optional[str] = None,
    dry_run: bool = False,
) -> dict:
    """Post a text submission to Reddit via old.reddit.com.

    Uses old.reddit.com for reliable HTML form-based submission with
    stable selectors. Supports optional flair selection.

    Args:
        title: Post title.
        text: Post body text.
        subreddit: Target subreddit name.
        flair_id: Optional flair ID for subreddits that require flair.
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
                return {"status": "error",
                        "error": "Title field not found on old.reddit.com"}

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

            # Step 5b: Set flair if required
            if flair_id:
                try:
                    flair_select = page.locator("select[name='flair']")
                    if flair_select.is_visible(timeout=3000):
                        flair_select.select_option(flair_id)
                        print(f"  [REDDIT] Flair selected: {flair_id}")
                except Exception:
                    print(f"  [REDDIT] Could not set flair: {flair_id}")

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
                    "title": title,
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
                    "title": title,
                }

            if "submit" not in page.url:
                browser.close()
                return {
                    "status": "submitted",
                    "platform": "reddit",
                    "note": "Post submitted, URL not confirmed",
                    "title": title,
                }

            browser.close()
            return {
                "status": "error",
                "error": "Post submission did not complete",
            }

    except Exception as e:
        return {"status": "error", "error": str(e)}


# ── Step 8: Engagement Monitoring ────────────────────────────────────────────


def monitor_post(page, post_url: str) -> dict:
    """Visit a published post and scrape engagement metrics.

    Args:
        page: Playwright page (logged in).
        post_url: Full URL of the published post.

    Returns:
        Dict with upvotes, upvote_ratio, comment_count, and any replies content.
    """
    if not post_url:
        return {"error": "No URL provided"}

    try:
        page.goto(post_url, wait_until="networkidle", timeout=20000)
        page.wait_for_timeout(3000)

        metrics = {"url": post_url}

        # Scrape from old.reddit.com
        try:
            # Upvote count — on old.reddit, score is in a div with class "score"
            score_el = page.locator("div.score.unvoted, span.score.unvoted, div.score")
            if score_el.is_visible(timeout=3000):
                score_text = score_el.inner_text(timeout=2000)
                metrics["score"] = _parse_karma(score_text)
        except Exception:
            pass

        # Comment count
        try:
            comment_area = page.locator("div.commentarea a:has-text('comments')")
            if comment_area.is_visible(timeout=2000):
                cc_text = comment_area.inner_text(timeout=2000)
                cc_match = re.search(r'(\d+)\s+comment', cc_text, re.IGNORECASE)
                if cc_match:
                    metrics["comment_count"] = int(cc_match.group(1))
        except Exception:
            pass

        # Upvote ratio (new.reddit shows this)
        try:
            # Check new reddit for upvote ratio
            page.goto(
                post_url.replace("old.reddit.com", "www.reddit.com"),
                wait_until="networkidle", timeout=15000,
            )
            page.wait_for_timeout(2000)
            ratio_el = page.locator("div[data-testid='upvote-ratio'], span:has-text('% upvoted')")
            if ratio_el.is_visible(timeout=3000):
                ratio_text = ratio_el.inner_text(timeout=2000)
                ratio_match = re.search(r'(\d+)%', ratio_text)
                if ratio_match:
                    metrics["upvote_ratio"] = int(ratio_match.group(1)) / 100.0
        except Exception:
            pass

        print(f"  [MONITOR] Post engagement: {metrics.get('score', '?')} score, "
              f"{metrics.get('comment_count', '?')} comments, "
              f"{metrics.get('upvote_ratio', '?')} ratio")
        return metrics

    except Exception as e:
        print(f"  [MONITOR] Error monitoring {post_url}: {e}")
        return {"url": post_url, "error": str(e)}


# ── Processing Pipeline ─────────────────────────────────────────────────────


def process_entry(entry_path: Path, dry_run: bool = False) -> dict:
    """Process a single pending Reddit post entry with full safety pipeline.

    Pipeline:
      1. Load pending JSON
      2. LLM selects candidate subreddits from content topic
      3. Log in and check account info
      4. For each candidate: scrape rules → evaluate → if allowed, adapt & post
      5. If all candidates blocked, skip with reason
      6. On success: follow subreddit, monitor engagement, log to CL
      7. Archive or error-tag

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

    print(f"\n{'='*60}")
    print(f"  [REDDIT] Processing: {entry_path.name}")
    print(f"{'='*60}")

    # ── Step 1: Select candidate subreddits ──
    candidates = select_subreddits(content, max_candidates=3)
    if not candidates:
        # No LLM recommendations — try a broad approach based on topic
        topic = (content.get("topic", "") or content.get("niche", "") or "")[:100]
        if topic:
            print(f"  [REDDIT] No LLM recommendations, trying topic-based")
            # Let the LLM try once more with a direct prompt
            prompt = f"""Suggest ONE general subreddit for posting about "{topic}".
Return only the subreddit name (no r/ prefix) in JSON: {{"subreddit": "..."}}"""
            result = _call_llm_safe(prompt, task="strategy", temperature=0.5, max_tokens=128)
            if result and "subreddit" in result:
                candidates = [result["subreddit"].strip().lstrip("r/")]
        if not candidates:
            result = {
                "status": "error",
                "error": "Could not select any candidate subreddits from content",
                "file": str(entry_path),
            }
            _log_dispatch(entry_id, "unknown", result)
            error_path = ERROR_DIR / entry_path.name
            shutil.move(str(entry_path), str(error_path))
            return result

    # ── Step 2: Log in and check account — only if not dry_run ──
    account = AccountInfo(username=REDDIT_USERNAME)
    browser_instance = None

    if not dry_run and PLAYWRIGHT_AVAILABLE and REDDIT_USERNAME and REDDIT_PASSWORD:
        try:
            pw = sync_playwright()
            p = pw.start()
            browser_instance = p.chromium.launch(headless=True)
            context = browser_instance.new_context(
                viewport={"width": 1280, "height": 900},
                user_agent=(
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/120.0.0.0 Safari/537.36"
                ),
            )
            page = context.new_page()

            if not _login(page):
                pw.stop()
                return {"status": "error", "error": "Reddit login failed"}

            account = check_reddit_account(page)
        except Exception as e:
            if browser_instance:
                browser_instance.close()
            pw.stop()
            return {"status": "error", "error": f"Playwright setup failed: {e}"}
    elif dry_run:
        print(f"  [DRY-RUN] Skipping login & account check")
    else:
        print(f"  [REDDIT] Playwright or credentials not available")
        # We'll still try to evaluate but can't scrape

    # ── Step 3: Try candidates until one works ──
    posting_result = None
    used_account = account
    used_page = page if not dry_run and PLAYWRIGHT_AVAILABLE else None
    tried_subreddits = []
    evaluation = None

    for candidate in candidates:
        if candidate in tried_subreddits:
            continue
        tried_subreddits.append(candidate)

        print(f"\n  ── Evaluating r/{candidate} ──")

        # Scrape subreddit rules
        rules_data = SubredditRules(name=candidate)
        if used_page and not dry_run:
            rules_data = read_subreddit_environment(used_page, candidate)
        else:
            print(f"  [DRY-RUN] Would scrape rules for r/{candidate}")

        # Evaluate posting conditions
        eval_result = evaluate_posting_allowed(rules_data, used_account, content)

        if eval_result.get("allowed"):
            # Could also try to map suggested_flair to flair_id
            suggested_flair = eval_result.get("suggested_flair")

            # Adapt content
            adapted = adapt_content_for_reddit(
                content, candidate, rules_data, suggested_flair,
            )
            title = adapted.get("title", content.get("hook", "")[:200])
            body = adapted.get("body", "")

            # Post
            posting_result = post_to_reddit(
                title=title,
                text=body,
                subreddit=candidate,
                flair_id=None,  # We'd need to map flair name → ID
                dry_run=dry_run,
            )
            posting_result["title"] = title
            posting_result["subreddit"] = candidate
            posting_result["content_length"] = len(body)
            posting_result["rules_evaluation"] = {
                "rules_count": len(rules_data.rules),
                "flair_required": rules_data.flair_required,
                "eval_reason": eval_result.get("reason", ""),
            }
            evaluation = eval_result

            print(f"  {'='*60}")
            if posting_result.get("status") in ("published", "submitted"):
                print(f"  ✅ Posted to r/{candidate}")
            elif posting_result.get("status") == "dry_run":
                print(f"  🔍 Dry-run: would post to r/{candidate}")
            break
        else:
            print(f"  ❌ Skipping r/{candidate}: {eval_result.get('reason', '')[:100]}")
            continue

    # ── Step 4: If all candidates blocked ──
    if posting_result is None:
        print(f"\n  ❌ All {len(candidates)} candidate(s) blocked by rules evaluation")
        result = {
            "status": "blocked",
            "error": f"All subreddits blocked: {', '.join(tried_subreddits)}",
            "tried_subreddits": tried_subreddits,
            "file": str(entry_path),
        }
        _log_dispatch(entry_id, tried_subreddits[0] if tried_subreddits else "unknown", result)
        error_path = ERROR_DIR / entry_path.name
        shutil.move(str(entry_path), str(error_path))
        if browser_instance:
            browser_instance.close()
        if not dry_run and PLAYWRIGHT_AVAILABLE:
            pw.stop()
        return result

    # ── Step 5: On success — follow subreddit & monitor ──
    engagement = {}
    if posting_result.get("status") in ("published", "submitted") and used_page and not dry_run:
        # Follow subreddit for reputation building
        follow_subreddit(used_page, candidate)

        # Monitor engagement
        post_url = posting_result.get("url", "")
        if post_url:
            engagement = monitor_post(used_page, post_url)
            posting_result["engagement"] = engagement

    # ── Step 6: Log dispatch ──
    _log_dispatch(
        entry_id, candidate, posting_result,
        rules_evaluation=evaluation,
        engagement=engagement,
    )

    # ── Step 7: Archive or error ──
    if posting_result.get("status") in ("published", "submitted"):
        archive_path = ARCHIVED_DIR / entry_path.name
        shutil.move(str(entry_path), str(archive_path))
        print(f"  [ARCHIVED] {entry_path.name}")
    elif posting_result.get("status") in ("error", "blocked"):
        error_path = ERROR_DIR / entry_path.name
        shutil.move(str(entry_path), str(error_path))
        print(f"  [ERROR] Moved to errors/: {entry_path.name}")

    # Cleanup
    if browser_instance:
        browser_instance.close()
    if not dry_run and PLAYWRIGHT_AVAILABLE:
        try:
            pw.stop()
        except Exception:
            pass

    posting_result["file"] = str(entry_path)
    return posting_result


def process_all(dry_run: bool = False) -> list[dict]:
    """Process all pending Reddit posting entries with full safety pipeline.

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
        return [{"status": "error",
                 "error": "REDDIT_USERNAME or REDDIT_PASSWORD not set"}]

    print(f"\n  [REDDIT] Found {len(pending)} pending entries — BOS-compliant pipeline")
    results = []

    for entry_path in pending:
        result = process_entry(entry_path, dry_run=dry_run)
        results.append(result)

    published = sum(1 for r in results if r.get("status") in ("published", "submitted"))
    blocked = sum(1 for r in results if r.get("status") == "blocked")
    failed = sum(1 for r in results if r.get("status") == "error")
    print(f"\n  [REDDIT] Summary: {published} posted, {blocked} blocked, {failed} failed")
    return results


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(
        description=(
            "Reddit Auto-Poster — BOS-compliant with subreddit safety checks. "
            "Reads rules, sidebar, pinned posts before posting."
        )
    )
    parser.add_argument("--process", action="store_true",
                        help="Process all pending entries with LLM safety checks")
    parser.add_argument("--dry-run", action="store_true",
                        help="Simulate without posting")
    parser.add_argument("--list-pending", action="store_true",
                        help="List pending entries")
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
            process_entry(file_path, dry_run=args.dry_run)
        else:
            print(f"File not found: {args.file}")
        return

    if args.process:
        process_all(dry_run=args.dry_run)
        return

    parser.print_help()


if __name__ == "__main__":
    main()
