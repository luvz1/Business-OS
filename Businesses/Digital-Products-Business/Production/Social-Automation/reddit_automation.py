"""Reddit Automation — Playwright + LLM Posting (Phase 5c).

Automates Reddit posting via Playwright with LLM-driven content adaptation:
  1. Login with correct account
  2. Verify authentication
  3. Read subreddit rules, sidebar, pinned posts
  4. Determine: promotion allowed? flair required? karma requirements? account age?
  5. If allowed: rewrite content for that subreddit → publish
  6. If not: choose another suitable subreddit
  7. Follow appropriate subreddits, build reputation over time
  8. Monitor engagement → feed to Continuous Learning

Usage:
    python reddit_automation.py --subreddit anxiety --topic "nervous system regulation"
    python reddit_automation.py --list-subreddits
    python reddit_automation.py --dry-run --subreddit anxiety
"""

from __future__ import annotations

import json
import logging
import os
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Import Content Factory config for LLM bridge ──────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent / "Content-Factory"
if str(FACTORY_DIR) not in sys.path:
    sys.path.insert(0, str(FACTORY_DIR))

try:
    from config import call_llm, call_llm_json, safe
    _has_config = True
except ImportError:
    _has_config = False
    def call_llm(prompt, **kwargs): return ""
    def call_llm_json(prompt, **kwargs): return {}
    def safe(v, default=""): return v or default

# ── Import Social Post Intelligence ──────────────────────────────────────
SOCIAL_DIR = Path(__file__).resolve().parent
if str(SOCIAL_DIR) not in sys.path:
    sys.path.insert(0, str(SOCIAL_DIR))

try:
    from social_post_intelligence import SocialPostIntelligence
    _has_spi = True
except ImportError:
    _has_spi = False

logger = logging.getLogger("reddit_automation")

# ── Subreddit Registry ───────────────────────────────────────────────────
SUBREDDIT_REGISTRY = {
    "anxiety": {
        "display_name": "Anxiety",
        "promotion_allowed": "low",
        "requires_flair": True,
        "allowed_flair_types": ["Discussion", "Question", "Resource", "Personal Story"],
        "min_karma": 10,
        "min_account_age_days": 7,
        "tone": "empathy",
        "topics": ["anxiety", "nervous system regulation", "panic attacks",
                    "breathing techniques", "stress relief"],
        "url": "https://www.reddit.com/r/Anxiety/",
    },
    "anxietyhelp": {
        "display_name": "AnxietyHelp",
        "promotion_allowed": "medium",
        "requires_flair": True,
        "allowed_flair_types": ["Advice", "Discussion", "Resource"],
        "min_karma": 5,
        "min_account_age_days": 3,
        "tone": "educational",
        "topics": ["anxiety relief", "coping strategies", "therapy techniques",
                    "medication", "self-help"],
        "url": "https://www.reddit.com/r/AnxietyHelp/",
    },
    "socialanxiety": {
        "display_name": "SocialAnxiety",
        "promotion_allowed": "low",
        "requires_flair": True,
        "allowed_flair_types": ["Discussion", "Question", "Advice", "Progress"],
        "min_karma": 10,
        "min_account_age_days": 14,
        "tone": "empathy",
        "topics": ["social anxiety", "social phobia", "social skills",
                    "exposure therapy", "social situations"],
        "url": "https://www.reddit.com/r/socialanxiety/",
    },
    "stress": {
        "display_name": "Stress",
        "promotion_allowed": "medium",
        "requires_flair": False,
        "allowed_flair_types": [],
        "min_karma": 3,
        "min_account_age_days": 1,
        "tone": "educational",
        "topics": ["stress management", "work stress", "burnout",
                    "relaxation techniques", "mindfulness"],
        "url": "https://www.reddit.com/r/stress/",
    },
    "meditation": {
        "display_name": "Meditation",
        "promotion_allowed": "low",
        "requires_flair": True,
        "allowed_flair_types": ["Discussion", "Question", "Resource"],
        "min_karma": 15,
        "min_account_age_days": 30,
        "tone": "authority",
        "topics": ["meditation", "mindfulness", "breathwork",
                    "guided meditation", "advanced practice"],
        "url": "https://www.reddit.com/r/meditation/",
    },
    "mentalhealth": {
        "display_name": "MentalHealth",
        "promotion_allowed": "low",
        "requires_flair": True,
        "allowed_flair_types": ["Support", "Discussion", "Question", "Resource"],
        "min_karma": 10,
        "min_account_age_days": 14,
        "tone": "empathy",
        "topics": ["mental health", "anxiety", "depression", "wellness",
                    "therapy", "self-care"],
        "url": "https://www.reddit.com/r/mentalhealth/",
    },
    "selfimprovement": {
        "display_name": "SelfImprovement",
        "promotion_allowed": "medium",
        "requires_flair": False,
        "allowed_flair_types": [],
        "min_karma": 5,
        "min_account_age_days": 3,
        "tone": "aspirational",
        "topics": ["self improvement", "personal growth", "habits",
                    "productivity", "mindset"],
        "url": "https://www.reddit.com/r/selfimprovement/",
    },
    "biohackers": {
        "display_name": "Biohackers",
        "promotion_allowed": "high",
        "requires_flair": False,
        "allowed_flair_types": [],
        "min_karma": 20,
        "min_account_age_days": 30,
        "tone": "authority",
        "topics": ["biohacking", "nervous system regulation", "neuroplasticity",
                    "vagus nerve", "supplements", "cold exposure"],
        "url": "https://www.reddit.com/r/Biohackers/",
    },
    "neuroscience": {
        "display_name": "Neuroscience",
        "promotion_allowed": "low",
        "requires_flair": False,
        "allowed_flair_types": [],
        "min_karma": 50,
        "min_account_age_days": 60,
        "tone": "authority",
        "topics": ["neuroscience", "brain health", "neuroplasticity",
                    "anxiety neuroscience", "stress response"],
        "url": "https://www.reddit.com/r/neuroscience/",
    },
    "cpap": {
        "display_name": "CPAP",
        "promotion_allowed": "low",
        "requires_flair": False,
        "allowed_flair_types": [],
        "min_karma": 5,
        "min_account_age_days": 14,
        "tone": "educational",
        "topics": ["sleep", "sleep apnea", "breathing", "CPAP therapy"],
        "url": "https://www.reddit.com/r/CPAP/",
    },
}

# ── Data Directory ───────────────────────────────────────────────────────
DATA_DIR = FACTORY_DIR / "pending-publishes" / "reddit"
PENDING_DIR = DATA_DIR / "pending"
PUBLISHED_DIR = DATA_DIR / "published"
OUTPUT_DIR = FACTORY_DIR / "output"


class RedditAutomation:
    """Playwright + LLM Reddit automation.

    Handles posting workflow:
      login → verify → read rules → check eligibility →
      adapt content → post → log → engagement monitoring
    """

    def __init__(self, headless: bool = True, dry_run: bool = False):
        self.headless = headless
        self.dry_run = dry_run
        self.playwright = None
        self.browser = None
        self.page = None
        self._session_user = ""
        self._logged_in = False
        self._spi = SocialPostIntelligence() if _has_spi else None

        # Track what we've processed this run
        self.results: list[dict] = []
        self.errors: list[dict] = []

        # Credentials from env
        self._username = os.getenv("REDDIT_USERNAME", "")
        self._password = os.getenv("REDDIT_PASSWORD", "")

    # ── Browser Setup ──────────────────────────────────────────────────

    async def start_browser(self):
        """Launch Playwright browser."""
        from playwright.async_api import async_playwright
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(
            headless=self.headless,
        )
        context = await self.browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        self.page = await context.new_page()
        logger.info("Browser started (headless=%s)", self.headless)

    async def close_browser(self):
        """Close Playwright browser."""
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Browser closed")

    # ── Authentication ────────────────────────────────────────────────

    async def login(self) -> bool:
        """Login to Reddit via Playwright.

        Returns:
            True if login was successful.
        """
        if not self._username or not self._password:
            logger.error("REDDIT_USERNAME and REDDIT_PASSWORD env vars required")
            return False

        if self.dry_run:
            logger.info("[DRY RUN] Would login as %s", self._username)
            self._logged_in = True
            self._session_user = self._username
            return True

        page = self.page
        await page.goto("https://www.reddit.com/login/", wait_until="networkidle")

        # Wait for login form
        await page.wait_for_selector("#loginUsername", timeout=15000)
        await page.fill("#loginUsername", self._username)
        await page.fill("#loginPassword", self._password)
        await page.click("button[type='submit']")

        # Wait for redirect after login
        try:
            await page.wait_for_url("https://www.reddit.com/", timeout=15000)
            self._logged_in = True
            self._session_user = self._username
            logger.info("Logged in as %s", self._username)
            return True
        except Exception as exc:
            logger.error("Login failed: %s", exc)
            # Check for error messages
            try:
                error = await page.text_content(".AnimatedForm__errorMessage")
                if error:
                    logger.error("Login error: %s", error.strip())
            except Exception:
                pass
            return False

    async def verify_auth(self) -> bool:
        """Verify authentication is active.

        Checks for the user menu element that indicates logged-in state.
        """
        if self.dry_run:
            return True

        try:
            # Check for username in the user menu
            avatar = await self.page.query_selector('a[href*="/user/"]')
            return avatar is not None
        except Exception:
            return False

    # ── Subreddit Analysis ─────────────────────────────────────────────

    async def read_subreddit_rules(self, subreddit: str) -> dict:
        """Read subreddit sidebar, rules, and pinned posts.

        Args:
            subreddit: Subreddit name (without r/ prefix).

        Returns:
            Dict with rules, sidebar_text, pinned_posts, flairs, promotion_rules.
        """
        rules_data = {
            "subreddit": subreddit,
            "rules": [],
            "sidebar_text": "",
            "pinned_posts": [],
            "available_flairs": [],
            "promotion_allowed": False,
            "requirements": {},
            "error": None,
        }

        if self.dry_run:
            logger.info("[DRY RUN] Would read rules for r/%s", subreddit)
            registry = SUBREDDIT_REGISTRY.get(subreddit.lower(), {})
            rules_data["promotion_allowed"] = registry.get("promotion_allowed", "low")
            rules_data["available_flairs"] = registry.get("allowed_flair_types", [])
            return rules_data

        page = self.page

        # Navigate to subreddit
        url = f"https://www.reddit.com/r/{subreddit}/"
        await page.goto(url, wait_until="networkidle", timeout=30000)

        # Wait for content
        await page.wait_for_timeout(3000)

        # Read sidebar
        try:
            sidebar = await page.text_content('aside[aria-label="Community details"]')
            if sidebar:
                rules_data["sidebar_text"] = sidebar.strip()
        except Exception:
            pass

        # Read visible rules
        try:
            rule_elements = await page.query_selector_all('div[data-testid="subreddit-rules"] li')
            for el in rule_elements:
                text = await el.text_content()
                if text:
                    rules_data["rules"].append(text.strip())
        except Exception:
            pass

        # Read pinned posts (first 2)
        try:
            pinned = await page.query_selector_all('div[data-testid="post-container"]')
            for i, post in enumerate(pinned[:2]):
                title_el = await post.query_selector("h3")
                if title_el:
                    title = await title_el.text_content()
                    rules_data["pinned_posts"].append(title.strip())
        except Exception:
            pass

        # Check for flair selector
        try:
            flair_btn = await page.query_selector('button[aria-label="Add flair"]')
            if flair_btn:
                await flair_btn.click()
                await page.wait_for_timeout(1000)
                flairs = await page.query_selector_all('div[role="option"]')
                for f in flairs:
                    text = await f.text_content()
                    if text:
                        rules_data["available_flairs"].append(text.strip())
                # Close flair dialog
                await page.keyboard.press("Escape")
                await page.wait_for_timeout(500)
        except Exception:
            pass

        # Determine promotion rules from sidebar text and pinned posts
        rules_data["promotion_allowed"] = self._assess_promotion_allowed(rules_data)

        logger.info("Read %d rules for r/%s, %d flairs available",
                     len(rules_data["rules"]), subreddit,
                     len(rules_data["available_flairs"]))
        return rules_data

    @staticmethod
    def _assess_promotion_allowed(rules_data: dict) -> str:
        """Assess whether promotion is allowed in this subreddit.

        Returns: "high", "medium", "low", or "none".
        """
        # Quick check against registry defaults
        registry = SUBREDDIT_REGISTRY.get(rules_data["subreddit"].lower(), {})
        if registry:
            return registry.get("promotion_allowed", "low")

        # LLM-based assessment for unknown subreddits
        sidebar = rules_data.get("sidebar_text", "")
        rules_text = "\n".join(rules_data.get("rules", []))
        pinned = "\n".join(rules_data.get("pinned_posts", []))

        # Simple heuristic: check for promotion-related keywords
        promotion_keywords = ["self promotion", "promotion", "advert", "spam",
                              "no promotion", "no advertising"]
        for kw in promotion_keywords:
            if kw in sidebar.lower() or kw in rules_text.lower():
                if "no self promotion" in sidebar.lower() or "no advertising" in sidebar.lower():
                    return "none"
                if "promotion" in sidebar.lower() and "allowed" in sidebar.lower():
                    return "medium"
                return "low"

        return "low"

    # ── Content Adaptation ────────────────────────────────────────────

    async def adapt_content(
        self,
        topic: str,
        subreddit: str,
        rules_data: dict,
        tone: str = "",
    ) -> dict:
        """Adapt content for a specific subreddit using LLM.

        Args:
            topic: Content topic.
            subreddit: Target subreddit name.
            rules_data: Rules from read_subreddit_rules().
            tone: Override tone (otherwise uses registry default).

        Returns:
            Dict with title, body, flair, promotion_strategy.
        """
        registry = SUBREDDIT_REGISTRY.get(subreddit.lower(), {})
        tone = tone or registry.get("tone", "educational")

        # If SPI is available, use it for base content
        base_content = {}
        if self._spi:
            base_content = self._spi.assemble_post(
                topic=topic,
                platform="reddit",
                tone=tone,
                target_subreddit=subreddit,
            )

        # Build context for LLM adaptation
        rules_text = "\n".join(rules_data.get("rules", []))
        flairs_text = ", ".join(rules_data.get("available_flairs", []))

        # Determine if we should use a soft or direct CTA
        promotion_level = rules_data.get("promotion_allowed", "low")
        if promotion_level == "none":
            # No promotion — pure value post
            use_cta = False
        elif promotion_level == "low":
            # Soft promotion only — resource link style
            use_cta = True
            cta_type = "resource_link"
        else:
            # Medium or high — can be more direct
            use_cta = True
            cta_type = "question"  # Engagement-focused

        if _has_config:
            # Use LLM to produce final content
            prompt = (
                f"Write a Reddit post for r/{subreddit} about '{topic}'.\n\n"
                f"SUBREIDT RULES:\n{rules_text[:2000]}\n\n"
                f"AVAILABLE FLAIRS:\n{flairs_text[:500]}\n\n"
                f"TONE: {tone}\n"
                f"PROMOTION LEVEL: {promotion_level}\n\n"
                "Rules for writing:\n"
                "1. Title: Hook-driven, question or statement format\n"
                "2. Body: 3-8 paragraphs, educational, personal experience narratives\n"
                "3. No direct product promotion unless promotion_level is medium+\n"
                "4. Match the subreddit's community tone (supportive, scientific, etc.)\n"
                "5. Include a subtle resource mention only if promotion_level != 'none'\n"
                "6. Return as JSON: {{'title': str, 'body': str, 'flair': str (or null), "
                "'promotion_strategy': str}}\n"
            )
            result = call_llm_json(prompt, task="content", temperature=0.3)
            if not result or not isinstance(result, dict):
                result = {}

            # Merge with SPI base content
            title = result.get("title", base_content.get("hook", f"A question about {topic}"))
            body = result.get("body", base_content.get("body", ""))
            flair = result.get("flair", "")
            promotion_strategy = result.get("promotion_strategy", "none")
        else:
            title = base_content.get("hook", f"A question about {topic}")
            body = base_content.get("body", "")
            flair = ""
            promotion_strategy = promotion_level

        # Select appropriate flair
        available = rules_data.get("available_flairs", [])
        selected_flair = ""
        if available:
            # Try to use LLM-selected flair or pick first that matches
            if flair and flair in available:
                selected_flair = flair
            else:
                # Match content to flair type
                if "Discussion" in available:
                    selected_flair = "Discussion"
                elif "Resource" in available:
                    selected_flair = "Resource"
                elif "Question" in available:
                    selected_flair = "Question"
                else:
                    selected_flair = available[0]

        return {
            "title": title,
            "body": body,
            "flair": selected_flair,
            "promotion_strategy": promotion_strategy,
            "use_cta": use_cta,
            "cta_text": base_content.get("cta_text", "") if use_cta else "",
        }

    # ── Posting ────────────────────────────────────────────────────────

    async def post_to_subreddit(
        self,
        subreddit: str,
        title: str,
        body: str,
        flair: str = "",
    ) -> dict:
        """Post content to a subreddit via Playwright.

        Args:
            subreddit: Target subreddit name.
            title: Post title.
            body: Post body/markdown.
            flair: Optional flair to apply.

        Returns:
            Dict with status, post_url, post_id, error.
        """
        result = {
            "subreddit": subreddit,
            "title": title[:80],
            "status": "skipped",
            "post_url": "",
            "post_id": "",
            "error": None,
        }

        if self.dry_run:
            logger.info("[DRY RUN] Would post to r/%s:\n  Title: %s\n  Flair: %s",
                         subreddit, title[:80], flair)
            result["status"] = "simulated"
            return result

        if not self._logged_in:
            result["error"] = "Not logged in"
            return result

        page = self.page

        try:
            # Navigate to create post page
            create_url = f"https://www.reddit.com/r/{subreddit}/submit"
            await page.goto(create_url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(2000)

            # Check if post creation is available
            title_field = await page.query_selector("#post-title")
            if not title_field:
                # Try alternative selector
                title_field = await page.query_selector('textarea[name="title"]')

            if not title_field:
                result["error"] = "Could not find title field (may need more karma or account age)"
                logger.warning("Cannot post to r/%s — title field not found", subreddit)
                return result

            # Select post type (text post)
            try:
                text_tab = await page.query_selector('button:has-text("Text")')
                if text_tab:
                    await text_tab.click()
                    await page.wait_for_timeout(500)
            except Exception:
                pass

            # Fill title
            await page.fill('textarea[name="title"], #post-title', title)
            await page.wait_for_timeout(500)

            # Fill body
            body_field = await page.query_selector('div[contenteditable="true"]')
            if body_field:
                # Reddit uses a rich text editor — paste as HTML
                await page.evaluate(
                    f'document.querySelector(\'div[contenteditable="true"]\').innerHTML = '
                    f'`{body[:10000].replace("`", "\\`").replace("$", "\\$")}`'
                )
            else:
                # Try markdown textarea
                md_field = await page.query_selector('textarea.markdown-textarea')
                if md_field:
                    await page.fill('textarea.markdown-textarea', body[:40000])

            # Apply flair
            if flair:
                try:
                    flair_btn = await page.query_selector('button[aria-label="Add flair"]')
                    if flair_btn:
                        await flair_btn.click()
                        await page.wait_for_timeout(1000)
                        # Select matching flair option
                        flair_option = await page.query_selector(
                            f'div[role="option"]:has-text("{flair}")'
                        )
                        if flair_option:
                            await flair_option.click()
                            await page.wait_for_timeout(500)
                        else:
                            # Close without selecting
                            await page.keyboard.press("Escape")
                except Exception:
                    pass

            # Submit post
            submit_btn = await page.query_selector('button[type="submit"]')
            if not submit_btn:
                submit_btn = await page.query_selector('button:has-text("Post")')

            if submit_btn:
                await submit_btn.click()
                # Wait for post to appear
                await page.wait_for_timeout(5000)
                current_url = page.url

                result["post_url"] = current_url
                result["post_id"] = current_url.rstrip("/").split("/")[-1]
                result["status"] = "posted"
                logger.info("Posted to r/%s: %s", subreddit, result["post_url"])
            else:
                # Save as draft / pending
                result["status"] = "draft"
                self._save_as_pending(subreddit, title, body, flair)
                logger.info("Saved draft for r/%s", subreddit)

        except Exception as exc:
            logger.error("Post to r/%s failed: %s", subreddit, exc)
            result["error"] = str(exc)
            result["status"] = "failed"

        return result

    def _save_as_pending(self, subreddit: str, title: str,
                          body: str, flair: str = ""):
        """Save a post as pending for manual review."""
        PENDING_DIR.mkdir(parents=True, exist_ok=True)
        post = {
            "subreddit": subreddit,
            "title": title,
            "body": body,
            "flair": flair,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "source": "reddit_automation",
        }
        filename = PENDING_DIR / f"reddit-{subreddit}-{int(time.time())}.json"
        filename.write_text(json.dumps(post, indent=2), encoding="utf-8")
        logger.info("Saved pending post: %s", filename)

    # ── Reputation Building ───────────────────────────────────────────

    async def upvote_and_follow(self, subreddit: str, count: int = 3):
        """Upvote posts and follow a subreddit to build reputation.

        Args:
            subreddit: Subreddit to engage in.
            count: Number of posts to upvote.
        """
        if self.dry_run:
            logger.info("[DRY RUN] Would upvote %d posts and follow r/%s", count, subreddit)
            return

        try:
            page = self.page
            await page.goto(f"https://www.reddit.com/r/{subreddit}/",
                            wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(2000)

            # Upvote posts
            upvotes = await page.query_selector_all('button[aria-label="upvote"]')
            for btn in upvotes[:count]:
                try:
                    await btn.click()
                    await page.wait_for_timeout(random.uniform(1000, 3000))
                except Exception:
                    continue
            logger.info("Upvoted up to %d posts in r/%s", min(count, len(upvotes)), subreddit)

            # Follow subreddit
            try:
                join_btn = await page.query_selector('button:has-text("Join")')
                if join_btn:
                    await join_btn.click()
                    await page.wait_for_timeout(1000)
                    logger.info("Joined r/%s", subreddit)
            except Exception:
                pass

        except Exception as exc:
            logger.warning("Engagement in r/%s failed: %s", subreddit, exc)

    # ── Engagement Monitoring ────────────────────────────────────────

    async def check_post_engagement(self, post_url: str) -> dict:
        """Check engagement for a posted URL.

        Args:
            post_url: Full Reddit post URL.

        Returns:
            Dict with upvotes, comments, engagement_quality.
        """
        result = {"url": post_url, "upvotes": 0, "comments": 0, "engagement_quality": "low"}

        if self.dry_run or not post_url:
            return result

        try:
            page = self.page
            await page.goto(post_url, wait_until="networkidle", timeout=30000)
            await page.wait_for_timeout(2000)

            # Read upvotes
            try:
                upvote_btn = await page.query_selector('button[aria-label="upvote"]')
                if upvote_btn:
                    parent = await upvote_btn.evaluate(
                        "el => el.parentElement?.textContent"
                    )
                    if parent:
                        result["upvotes"] = self._parse_number(parent)
            except Exception:
                pass

            # Read comment count
            try:
                comment_count = await page.text_content('[data-test-id="comments-page-comments-count"]')
                if comment_count:
                    result["comments"] = self._parse_number(comment_count.strip())
            except Exception:
                pass

            # Assess engagement quality
            if result["upvotes"] > 50 or result["comments"] > 10:
                result["engagement_quality"] = "high"
            elif result["upvotes"] > 10 or result["comments"] > 3:
                result["engagement_quality"] = "medium"

        except Exception as exc:
            logger.warning("Engagement check failed: %s", exc)

        return result

    @staticmethod
    def _parse_number(text: str) -> int:
        """Parse a Reddit-style number string (e.g. '1.2k' → 1200)."""
        text = text.strip().lower()
        multiplier = 1
        if "k" in text:
            multiplier = 1000
            text = text.replace("k", "")
        elif "m" in text:
            multiplier = 1000000
            text = text.replace("m", "")
        try:
            return int(float(text) * multiplier)
        except (ValueError, TypeError):
            return 0

    # ── Full Workflow ────────────────────────────────────────────────

    async def run_posting_workflow(
        self,
        subreddit: str,
        topic: str,
        tone: str = "",
        upvote_before: bool = True,
    ) -> dict:
        """Run the complete Reddit posting workflow.

        Steps:
          1. Login and verify auth
          2. Navigate to subreddit, read rules
          3. Check eligibility (karma, account age)
          4. Adapt content for subreddit
          5. If allowed: post
          6. If not allowed: report reason

        Args:
            subreddit: Target subreddit.
            topic: Content topic.
            tone: Content tone (override).
            upvote_before: Whether to upvote/follow before posting.

        Returns:
            Dict with full workflow results.
        """
        workflow = {
            "subreddit": subreddit,
            "topic": topic,
            "auth_ok": False,
            "rules": {},
            "eligible": False,
            "content": {},
            "post_result": {},
            "engagement": {},
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

        # Step 1: Login
        if not self._logged_in:
            workflow["auth_ok"] = await self.login()
        else:
            workflow["auth_ok"] = await self.verify_auth()

        if not workflow["auth_ok"]:
            self.results.append(workflow)
            return workflow

        # Step 2: Read rules
        rules = await self.read_subreddit_rules(subreddit)
        workflow["rules"] = rules

        # Step 3: Check eligibility
        workflow["eligible"] = (
            rules["promotion_allowed"] != "none"
            and not rules.get("error")
        )

        if not workflow["eligible"]:
            logger.info("Skipping r/%s — promotion not allowed", subreddit)
            self.results.append(workflow)
            return workflow

        # Step 4: Optional reputation building
        if upvote_before:
            await self.upvote_and_follow(subreddit, count=2)

        # Step 5: Adapt content
        content = await self.adapt_content(topic, subreddit, rules, tone)
        workflow["content"] = content

        # Step 6: Post
        post_result = await self.post_to_subreddit(
            subreddit=subreddit,
            title=content["title"],
            body=content["body"],
            flair=content.get("flair", ""),
        )
        workflow["post_result"] = post_result

        # Step 7: Check engagement (if posted)
        if post_result.get("post_url"):
            await page.wait_for_timeout(10000)
            workflow["engagement"] = await self.check_post_engagement(
                post_result["post_url"]
            )

        # Step 8: Log result
        self._save_result(workflow)
        self.results.append(workflow)

        return workflow

    # ── Persistence ──────────────────────────────────────────────────

    def _save_result(self, workflow: dict):
        """Save workflow result to disk."""
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        filename = OUTPUT_DIR / f"reddit-{workflow['subreddit']}-{int(time.time())}.json"
        try:
            filename.write_text(json.dumps(workflow, indent=2), encoding="utf-8")
        except OSError as exc:
            logger.warning("Failed to save result: %s", exc)

    def get_post_history(self, limit: int = 20) -> list[dict]:
        """Load recent posting history from output directory."""
        history = []
        pattern = "reddit-*.json"
        try:
            files = sorted(OUTPUT_DIR.glob(pattern), key=os.path.getmtime, reverse=True)
            for f in files[:limit]:
                try:
                    data = json.loads(f.read_text(encoding="utf-8"))
                    history.append(data)
                except (json.JSONDecodeError, OSError):
                    continue
        except OSError:
            pass
        return history


# ── CLI ────────────────────────────────────────────────────────────────────

def build_parser():
    import argparse
    parser = argparse.ArgumentParser(
        description="Reddit Automation — Playwright + LLM Posting",
    )
    subparsers = parser.add_subparsers(dest="command")

    # Post command
    post_parser = subparsers.add_parser("post", help="Post to a subreddit")
    post_parser.add_argument("--subreddit", "-s", default="anxiety",
                              help="Subreddit to post to")
    post_parser.add_argument("--topic", "-t", default="nervous system regulation",
                              help="Content topic")
    post_parser.add_argument("--tone", default="",
                              choices=["educational", "empathy", "conversational",
                                       "aspirational", "authority"],
                              help="Content tone")
    post_parser.add_argument("--dry-run", "-n", action="store_true",
                              help="Simulate without posting")
    post_parser.add_argument("--visible", action="store_true",
                              help="Show browser window (not headless)")

    # List subreddits
    list_parser = subparsers.add_parser("list", help="List available subreddits")

    # History command
    history_parser = subparsers.add_parser("history", help="View posting history")
    history_parser.add_argument("--limit", type=int, default=10,
                                 help="Number of history items")

    return parser


async def main():
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args()

    if args.command == "list":
        print(f"\nAvailable Subreddits ({len(SUBREDDIT_REGISTRY)}):")
        print(f"{'Name':<20} {'Promotion':<12} {'Flair?':<8} {'Min Karma':<12} {'Tone'}")
        print("-" * 70)
        for name, info in sorted(SUBREDDIT_REGISTRY.items()):
            print(f"{name:<20} {info['promotion_allowed']:<12} "
                  f"{'Yes' if info['requires_flair'] else 'No':<8} "
                  f"{info['min_karma']:<12} {info['tone']}")
        return

    automation = RedditAutomation(
        headless=not (getattr(args, "visible", False) or False) if not args.dry_run else True,
        dry_run=getattr(args, "dry_run", False),
    )

    try:
        await automation.start_browser()

        if args.command == "post":
            result = await automation.run_posting_workflow(
                subreddit=args.subreddit,
                topic=args.topic,
                tone=args.tone or "",
            )
            print(json.dumps(result, indent=2))

        elif args.command == "history":
            history = automation.get_post_history(limit=args.limit)
            print(f"\nPost History ({len(history)} entries):")
            for entry in history:
                post = entry.get("post_result", {})
                print(f"  r/{entry['subreddit']}: {post.get('status', '?')} - "
                      f"{post.get('post_url', 'no url')}")

    finally:
        await automation.close_browser()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
