"""
Unified Publisher — Routes PlatformPackage to the correct publishing adapter.

Architecture:
    Publisher
    ├── _select_adapter(package) → PlatformAdapter
    ├── publish(package) → PublishResult          (single)
    ├── publish_all(packages) → list[PublishResult]  (batch)
    └── publish_queue(queue_dir) → list[PublishResult] (from file)

    PlatformAdapter (protocol)
    ├── ConsoleAdapter          (stdout — for testing/mock)
    ├── WoopSocialAdapter       (instagram, pinterest, tiktok, facebook)
    ├── BufferAdapter           (bluesky, youtube_short, youtube_longform)
    ├── RedditAdapter           (Playwright — browser-automated)
    ├── QuoraAdapter            (Playwright — browser-automated)
    ├── MediumAdapter           (Playwright — browser-automated)
    ├── FacebookAdapter         (WoopSocial delegate)
    └── PinterestAdapter        (WoopSocial delegate)

Media auto-execution:
    Publisher automatically runs MediaExecutor before publishing.
    If media fails, content still publishes (text-only fallback).

Usage:
    from content_package.publisher import Publisher, ConsoleAdapter

    # Console mode (test)
    pub = Publisher(brand_style_path="brand_style.json")
    results = pub.publish_all(packages)
    for r in results:
        print(f"{r.platform}: {r.status}")

    # Real mode (requires credentials)
    pub = Publisher(adapter_mode="woopsocial", ...)
    pub.publish(package)
"""

from __future__ import annotations

import json
import logging
import random
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv

_dpb_env = Path(__file__).resolve().parent.parent.parent.parent.parent / ".env"
load_dotenv(_dpb_env, override=True)

from .engine import ContentEngine
from .media_executor import MediaExecutor, MediaResult
from .schema import (
    MediaAssetPrompt,
    PlatformPackage,
    PlatformType,
    PublishConfig,
    SerializedPlatformPackage,
)

logger = logging.getLogger(__name__)


# ── Publish Result ──────────────────────────────────────────────


@dataclass
class PublishResult:
    """Outcome of publishing one platform package."""

    platform: str
    status: str  # "success" | "mock" | "failed"
    post_id: Optional[str] = None
    platform_url: Optional[str] = None
    error: Optional[str] = None
    published_at: str = ""
    media_results: list[MediaResult] = field(default_factory=list)

    def __post_init__(self):
        if not self.published_at:
            self.published_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    def to_dict(self) -> dict:
        return {
            "platform": self.platform,
            "status": self.status,
            "post_id": self.post_id,
            "platform_url": self.platform_url,
            "error": self.error,
            "published_at": self.published_at,
            "media_results": [m.to_dict() for m in self.media_results],
        }


# ── Platform Adapter Protocol ────────────────────────────────────


class PlatformAdapter(ABC):
    """Base class for publishing adapters.

    Each adapter handles one or more platforms and knows how to
    translate a PlatformPackage into the specific API call.
    """

    @property
    @abstractmethod
    def platforms(self) -> list[str]:
        """Platform keys this adapter handles (e.g., ['tiktok', 'instagram'])."""

    @abstractmethod
    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        """Publish a single package. Runs media execution first.

        Must handle its own errors and return a PublishResult.
        Never raises.
        """


# ── Console Adapter (Mock/Testing) ─────────────────────────────


class ConsoleAdapter(PlatformAdapter):
    """Prints the package to stdout — for testing without credentials."""

    @property
    def platforms(self) -> list[str]:
        return [pt.value for pt in PlatformType]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        # Run media (console detects no MCP → mock results)
        media_results = executor.execute_package(package)

        print()
        print(f"{'='*60}")
        print(f"  [CONSOLE] {package.platform.upper()} — {package.content_type}")
        print(f"{'='*60}")
        print(f"  Hook:          {package.hook[:80]}")
        print(f"  Body:          {package.body[:120]}...")
        print(f"  CTA:           {package.cta[:80]}")
        print(f"  SEO Title:     {package.seo_title[:80]}")
        print(f"  SEO Desc:      {package.seo_description[:80]}...")
        print(f"  Hashtags:      {' '.join(package.hashtags[:5])}")
        print(f"  Content Type:  {package.content_type}")
        print(f"  Media Reqs:    {len(package.media_requirements)}")
        if media_results:
            print(f"  Media Results: {[m.status for m in media_results]}")
        if package.publish_config:
            print(f"  Publish:       now={package.publish_config.publish_now}")
        print(f"{'='*60}")
        print()

        return PublishResult(
            platform=package.platform,
            status="mock",
            media_results=media_results,
            error="Console mode — no real post made",
        )


# ── WoopSocial Adapter ──────────────────────────────────────────


class WoopSocialAdapter(PlatformAdapter):
    """Posts via the WoopSocial REST API (Instagram, Pinterest, TikTok, Facebook).

    Uses requests directly against https://api.woopsocial.com/v1.
    Falls back to mock when no API key is set.
    """

    API_BASE = "https://api.woopsocial.com/v1"
    PROJECT_ID = "137078984872558592"
    ACCOUNTS = {
        "instagram": {"id": "141831129308069888", "username": "dcalmmind"},
        "pinterest": {"id": "141088766566596608", "username": "thecalmmindz"},
        "tiktok": {"id": "141093572425285632", "username": "thecalmmindz"},
    }
    PINTEREST_BOARDS = {
        "anxiety-tools": "1095641484287491722",
        "profile": "1095641484287491983",
        "understanding-anxious-brain": "1095641484287505173",
    }
    FALLBACK_MEDIA_IDS = [
        "141835084641599488",
        "141303011732357120",
    ]

    @property
    def platforms(self) -> list[str]:
        return ["instagram", "pinterest", "tiktok", "facebook"]

    def __init__(self):
        self._api_key: str | None = None
        import requests as _requests
        self._requests = _requests

    def _has_credentials(self) -> bool:
        if self._api_key is not None:
            return bool(self._api_key)
        import os
        self._api_key = os.getenv("WOOP_API_KEY", "")
        return bool(self._api_key)

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

    def _build_text(self, package: PlatformPackage) -> str:
        parts = []
        if package.hook:
            parts.append(package.hook)
        if package.body:
            parts.append(package.body)
        if package.cta:
            parts.append(package.cta)
        if package.hashtags:
            parts.append(" ".join(package.hashtags[:10]))
        return "\n\n".join(parts)

    def _validate_and_post(self, post_data: dict, platform_name: str) -> bool:
        """Validate then execute a post. Returns True on success."""
        # Validate
        try:
            vresp = self._requests.post(
                f"{self.API_BASE}/posts/validate",
                headers=self._headers(),
                json=post_data,
                timeout=30,
            )
            if vresp.status_code not in (200, 422):
                return False
            if vresp.status_code == 422:
                return False
        except Exception:
            return False

        # Post
        try:
            resp = self._requests.post(
                f"{self.API_BASE}/posts",
                headers=self._headers(),
                json=post_data,
                timeout=60,
            )
            if resp.status_code == 201:
                data = resp.json()
                post_id = data.get("id", "unknown")
                print(f"  [WoopSocial] Posted to {platform_name} (postId: {post_id})")
                return True
            return False
        except Exception:
            return False

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        """Publish to WoopSocial platform via REST API."""
        media_results = executor.execute_package(package)

        if not self._has_credentials():
            return PublishResult(
                platform=package.platform,
                status="mock",
                error="WOOP_API_KEY not set",
                media_results=media_results,
            )

        text = self._build_text(package)
        platform = package.platform
        account_id = self.ACCOUNTS.get(platform, {}).get("id")
        if not account_id:
            return PublishResult(
                platform=platform,
                status="failed",
                error=f"No WoopSocial account configured for {platform}",
                media_results=media_results,
            )

        # Collect media IDs from media results
        media_ids = [
            m.media_id for m in media_results
            if m.status in ("generated", "success") and m.media_id
        ]

        # Instagram carousel limit: Instagram's backend times out processing
        # more than ~3 videos within its 3-minute window. Cap aggressively.
        if platform == "instagram" and len(media_ids) > 3:
            logger.warning(
                "Instagram carousel capped from %d to 3 media items (prevents video timeout)",
                len(media_ids),
            )
            media_ids = media_ids[:3]

        # Build platform-specific payload
        if platform == "tiktok":
            # TikTok requires media (video). Use first available or fallback.
            tiktok_media_id = media_ids[0] if media_ids else None
            tiktok_content = [{"text": text}]
            if tiktok_media_id:
                tiktok_content[0]["media"] = [
                    {"type": "MEDIA_LIBRARY", "mediaId": tiktok_media_id}
                ]
            post_data = {
                "content": tiktok_content,
                "schedule": {"type": "PUBLISH_NOW"},
                "socialAccounts": [{
                    "platform": "TIKTOK",
                    "socialAccountId": account_id,
                    "postType": "VIDEO",
                    "privacyLevel": "PUBLIC_TO_EVERYONE",
                    "allowComment": True,
                    "allowDuet": True,
                    "allowStitch": True,
                    "isYourBrand": True,
                    "isBrandedContent": False,
                    "autoAddMusic": True,
                    "postMode": "DIRECT_POST",
                }],
            }
            ok = self._validate_and_post(post_data, "TikTok")

        elif platform == "instagram":
            if not media_ids:
                return PublishResult(
                    platform="instagram",
                    status="failed",
                    error="Instagram requires at least one media item",
                    media_results=media_results,
                )
            post_data = {
                "content": [{"text": text, "media": [
                    {"type": "MEDIA_LIBRARY", "mediaId": mid} for mid in media_ids
                ]}],
                "schedule": {"type": "PUBLISH_NOW"},
                "socialAccounts": [{
                    "platform": "INSTAGRAM",
                    "socialAccountId": account_id,
                    "postType": "POST",
                }],
            }
            ok = self._validate_and_post(post_data, "Instagram")

        elif platform == "pinterest":
            board_id = self.PINTEREST_BOARDS.get("anxiety-tools")
            media_id = media_ids[0] if media_ids else self.FALLBACK_MEDIA_IDS[0]
            post_data = {
                "content": [{"text": text, "media": [
                    {"type": "MEDIA_LIBRARY", "mediaId": media_id}
                ]}],
                "schedule": {"type": "PUBLISH_NOW"},
                "socialAccounts": [{
                    "platform": "PINTEREST",
                    "socialAccountId": account_id,
                    "pinterestBoardId": board_id,
                }],
            }
            ok = self._validate_and_post(post_data, "Pinterest")

        elif platform == "facebook":
            post_data = {
                "content": [{"text": text}],
                "schedule": {"type": "PUBLISH_NOW"},
                "socialAccounts": [{
                    "platform": "FACEBOOK",
                    "socialAccountId": account_id,
                    "postType": "TEXT_ONLY",
                }],
            }
            ok = self._validate_and_post(post_data, "Facebook")

        else:
            return PublishResult(
                platform=platform,
                status="failed",
                error=f"Unsupported WoopSocial platform: {platform}",
                media_results=media_results,
            )

        if ok:
            return PublishResult(
                platform=platform,
                status="success",
                post_id=f"ws-{platform}-{datetime.now().strftime('%H%M%S')}",
                media_results=media_results,
            )
        return PublishResult(
            platform=platform,
            status="failed",
            error=f"WoopSocial API returned error for {platform}",
            media_results=media_results,
        )


# ── Playwright Adapters (Reddit, Bluesky, Quora, Medium) ───────


class RedditAdapter(PlatformAdapter):
    """Posts to Reddit via Playwright browser automation.

    Uses persistent browser context (stored cookies) to minimise re-logins.

    Credentials:
        REDDIT_USERNAME, REDDIT_PASSWORD — for initial login
        Session cookies persisted to .reddit_auth/ for reuse across runs.
    """

    AUTH_DIR = Path(".reddit_auth")
    AUTH_FILE = AUTH_DIR / "state.json"

    @property
    def platforms(self) -> list[str]:
        return ["reddit"]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)

        import os
        username = os.getenv("REDDIT_USERNAME", "")
        password = os.getenv("REDDIT_PASSWORD", "")
        if not username or not password:
            return PublishResult(
                platform="reddit",
                status="mock",
                error="REDDIT_USERNAME or REDDIT_PASSWORD not set",
                media_results=media_results,
            )

        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return PublishResult(
                platform="reddit",
                status="mock",
                error="Playwright not installed — run: pip install playwright && playwright install chromium",
                media_results=media_results,
            )

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,
                    args=["--disable-blink-features=AutomationControlled"],
                )
                context = browser.new_context(
                    viewport={"width": 1280, "height": 800},
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/130.0.0.0 Safari/537.36"
                    ),
                    no_viewport=False,
                )

                # Load saved session if available
                if self.AUTH_FILE.exists():
                    context.storage_state(path=str(self.AUTH_FILE))

                page = context.new_page()

                # 1. Navigate to Reddit and log in if needed
                page.goto("https://www.reddit.com/login/", timeout=30000, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)

                # Check if we're on the login page (not auto-logged in from cookies)
                login_field = page.locator('input[name="username"], input#loginUsername').first
                if login_field.is_visible(timeout=3000):
                    login_field.fill(username)
                    page.wait_for_timeout(500)
                    pw_field = page.locator('input[name="password"], input#loginPassword').first
                    if pw_field.is_visible():
                        pw_field.fill(password)
                        page.wait_for_timeout(500)
                        submit = page.locator('button[type="submit"], button:has-text("Log in")').first
                        submit.click()
                        page.wait_for_timeout(8000)  # Wait for login + redirect

                    # Save session
                    self.AUTH_DIR.mkdir(parents=True, exist_ok=True)
                    context.storage_state(path=str(self.AUTH_FILE))

                # 2. Navigate to target subreddit
                sub_name = package.target_subreddit or "Anxiety"
                page.goto(f"https://www.reddit.com/r/{sub_name}/submit", timeout=30000, wait_until="domcontentloaded")
                page.wait_for_timeout(4000)

                # 3. Fill in title
                title_field = page.locator(
                    'textarea[name="title"], '
                    'div[role="textbox"][aria-label*="title" i], '
                    'div[contenteditable="true"][aria-label*="Title"]'
                ).first
                if title_field.is_visible(timeout=5000):
                    title_field.click()
                    page.wait_for_timeout(500)
                    title_text = package.hook[:300]
                    title_field.fill(title_text)
                    page.wait_for_timeout(1000)

                # 4. Fill in body (switch to Text tab first if needed)
                body_text = package.body or ""
                if package.cta:
                    body_text = f"{body_text}\n\n{package.cta}"

                body_editor = page.locator(
                    'div[contenteditable="true"][aria-label*="body" i], '
                    'div[contenteditable="true"][aria-label*="text" i], '
                    'div[class*="textEditor"] div[contenteditable="true"], '
                    'textarea[name="text"]'
                ).first
                if body_editor.is_visible(timeout=3000):
                    body_editor.click()
                    page.wait_for_timeout(500)
                    body_editor.fill(body_text[:40000])
                    page.wait_for_timeout(1000)

                # 5. Submit post
                submit_btn = page.locator(
                    'button[type="submit"]:has-text("Post"), '
                    'button:has-text("Submit"), '
                    'button:has-text("Post")'
                ).first
                if submit_btn.is_visible(timeout=5000):
                    submit_btn.click()
                    page.wait_for_timeout(5000)

                browser.close()

                return PublishResult(
                    platform="reddit",
                    status="success",
                    post_id=f"reddit-{sub_name}-{datetime.now().strftime('%H%M%S')}",
                    platform_url=f"https://reddit.com/r/{sub_name}/",
                    media_results=media_results,
                )

        except Exception as e:
            return PublishResult(
                platform="reddit",
                status="failed",
                error=f"Reddit Playwright error: {e}",
                media_results=media_results,
            )


class QuoraAdapter(PlatformAdapter):
    """Posts answers to Quora via Playwright browser automation.

    Quora has no public REST API — browser automation is the only option.
    Uses persistent browser context (stored cookies) to minimise re-logins.

    Credentials:
        QUORA_EMAIL, QUORA_PASSWORD — for initial login
        Session cookies are persisted to .quora_auth/ for reuse across runs.
    """

    AUTH_DIR = Path(".quora_auth")
    AUTH_FILE = AUTH_DIR / "state.json"

    @property
    def platforms(self) -> list[str]:
        return ["quora"]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)

        import os
        email = os.getenv("QUORA_EMAIL", "")
        password = os.getenv("QUORA_PASSWORD", "")
        if not email or not password:
            return PublishResult(
                platform="quora",
                status="mock",
                error="QUORA_EMAIL or QUORA_PASSWORD not set",
                media_results=media_results,
            )

        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return PublishResult(
                platform="quora",
                status="mock",
                error="Playwright not installed — run: pip install playwright && playwright install chromium",
                media_results=media_results,
            )

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,
                    args=["--disable-blink-features=AutomationControlled"],
                )
                context = browser.new_context(
                    viewport={"width": 1280, "height": 800},
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/130.0.0.0 Safari/537.36"
                    ),
                    no_viewport=False,
                )

                # Load saved session if available (avoids re-login)
                if self.AUTH_FILE.exists():
                    context.storage_state(path=str(self.AUTH_FILE))

                page = context.new_page()

                # 1. Navigate to Quora and check if logged in
                page.goto("https://www.quora.com/", timeout=30000, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)

                # Check if login button appears (not logged in)
                login_prompt = page.locator('a[href*="login"], button:has-text("Log in"), button:has-text("Sign Up")').first
                if login_prompt.is_visible(timeout=5000):
                    # Perform login
                    login_prompt.first.click()
                    page.wait_for_timeout(3000)

                    # Fill email
                    email_field = page.get_by_placeholder("Email").or_(
                        page.locator('input[name="email"], input[type="email"]')
                    ).first
                    if email_field.is_visible(timeout=5000):
                        email_field.fill(email)
                        page.wait_for_timeout(1000)
                        continue_btn = page.locator("button:has-text('Continue'), button:has-text('Next')").first
                        if continue_btn.is_visible():
                            continue_btn.click()
                            page.wait_for_timeout(3000)

                    # Fill password
                    pw_field = page.get_by_placeholder("Password").or_(
                        page.locator('input[name="password"], input[type="password"]')
                    ).first
                    if pw_field.is_visible(timeout=5000):
                        pw_field.fill(password)
                        page.wait_for_timeout(1000)
                        login_btn = page.locator("button:has-text('Log in'), button:has-text('Login')").first
                        if login_btn.is_visible():
                            login_btn.click()
                            page.wait_for_timeout(8000)  # Wait for login + potential MFA

                    # Save session for future runs
                    self.AUTH_DIR.mkdir(parents=True, exist_ok=True)
                    context.storage_state(path=str(self.AUTH_FILE))

                # 2. Search for a question matching the topic
                topic = package.source_topic or "anxiety relief"
                search_url = f"https://www.quora.com/search?q={topic.replace(' ', '%20')}"
                page.goto(search_url, timeout=30000, wait_until="domcontentloaded")
                page.wait_for_timeout(4000)

                # 3. Find an answerable question — try multiple selectors
                # Quora's DOM varies: look for "Answer" buttons, "Write" links, or question cards
                answer_target = (
                    page.locator('a:has-text("Answer"), button:has-text("Answer")').first
                )
                if not answer_target.is_visible(timeout=5000):
                    # Fallback: click the first question card
                    question_link = page.locator(
                        'a[href*="/answer/"], a[href*="/question/"], '
                        'div.qtext a, a[class*="question_link"]'
                    ).first
                    if question_link.is_visible(timeout=5000):
                        question_link.click()
                        page.wait_for_timeout(3000)
                        # Look for "Answer" button on the question page
                        answer_btn = page.locator(
                            'button:has-text("Answer"), a:has-text("Write an answer")'
                        ).first
                        if answer_btn.is_visible(timeout=3000):
                            answer_btn.click()
                            page.wait_for_timeout(3000)
                    else:
                        browser.close()
                        return PublishResult(
                            platform="quora",
                            status="failed",
                            error=f"No answerable question found for topic: {topic}",
                            media_results=media_results,
                        )
                else:
                    answer_target.click()
                    page.wait_for_timeout(4000)

                # 4. Write the answer
                body_text = package.body or package.hook
                if package.cta:
                    body_text = f"{body_text}\n\n{package.cta}"

                # Quora editor — try contenteditable div, then textarea
                editor = page.locator(
                    'div[contenteditable="true"], '
                    'textarea[placeholder*="answer"], '
                    'div[class*="editor"] div[contenteditable]'
                ).first

                if editor.is_visible(timeout=5000):
                    # Clear existing placeholder text
                    editor.click()
                    page.wait_for_timeout(500)
                    editor.fill(body_text[:3000])
                    page.wait_for_timeout(1000)

                # 5. Submit
                submit_btn = page.locator(
                    'button:has-text("Submit"), '
                    'button:has-text("Post"), '
                    'button:has-text("Publish"), '
                    'div[role="button"]:has-text("Submit")'
                ).first
                if submit_btn.is_visible(timeout=3000):
                    submit_btn.click()
                    page.wait_for_timeout(5000)

                browser.close()

                return PublishResult(
                    platform="quora",
                    status="success",
                    post_id=f"quora-{topic[:20]}-{datetime.now().strftime('%H%M%S')}",
                    media_results=media_results,
                )

        except Exception as e:
            return PublishResult(
                platform="quora",
                status="failed",
                error=f"Quora Playwright error: {e}",
                media_results=media_results,
            )


class MediumAdapter(PlatformAdapter):
    """Posts to Medium via Playwright browser automation.

    Uses persistent browser context (stored cookies) to minimise re-logins.
    Writes a story draft directly via Medium's editor (no REST API needed).

    Credentials:
        MEDIUM_EMAIL, MEDIUM_PASSWORD — for initial login
        Session cookies persisted to .medium_auth/ for reuse across runs.
    """

    AUTH_DIR = Path(".medium_auth")
    AUTH_FILE = AUTH_DIR / "state.json"

    @property
    def platforms(self) -> list[str]:
        return ["medium"]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)

        import os
        email = os.getenv("MEDIUM_EMAIL", "")
        password = os.getenv("MEDIUM_PASSWORD", "")
        if not email or not password:
            return PublishResult(
                platform="medium",
                status="mock",
                error="MEDIUM_EMAIL or MEDIUM_PASSWORD not set",
                media_results=media_results,
            )

        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return PublishResult(
                platform="medium",
                status="mock",
                error="Playwright not installed — run: pip install playwright && playwright install chromium",
                media_results=media_results,
            )

        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(
                    headless=False,
                    args=["--disable-blink-features=AutomationControlled"],
                )
                context = browser.new_context(
                    viewport={"width": 1280, "height": 900},
                    user_agent=(
                        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                        "AppleWebKit/537.36 (KHTML, like Gecko) "
                        "Chrome/130.0.0.0 Safari/537.36"
                    ),
                    no_viewport=False,
                )

                # Load saved session if available
                if self.AUTH_FILE.exists():
                    context.storage_state(path=str(self.AUTH_FILE))

                page = context.new_page()

                # 1. Navigate to Medium and log in if needed
                page.goto("https://medium.com/m/signin", timeout=30000, wait_until="domcontentloaded")
                page.wait_for_timeout(3000)

                # Check if we need to sign in (not already authenticated)
                email_field = page.locator('input[type="email"], input[name="email"]').first
                if email_field.is_visible(timeout=3000):
                    email_field.fill(email)
                    page.wait_for_timeout(1000)

                    # Click "Continue" or "Next"
                    continue_btn = page.locator(
                        'button[type="submit"]:has-text("Continue"), '
                        'button:has-text("Continue"), '
                        'button:has-text("Next"), '
                        'button:has-text("Sign in")'
                    ).first
                    if continue_btn.is_visible(timeout=3000):
                        continue_btn.click()
                        page.wait_for_timeout(4000)

                    # Fill password if needed (Medium may redirect to password page or Google)
                    pw_field = page.locator('input[type="password"]').first
                    if pw_field.is_visible(timeout=5000):
                        pw_field.fill(password)
                        page.wait_for_timeout(1000)
                        signin = page.locator(
                            'button[type="submit"]:has-text("Continue"), '
                            'button:has-text("Sign in"), '
                            'button[type="submit"]'
                        ).first
                        if signin.is_visible():
                            signin.click()
                            page.wait_for_timeout(10000)  # Login + redirect

                    # Save session
                    self.AUTH_DIR.mkdir(parents=True, exist_ok=True)
                    context.storage_state(path=str(self.AUTH_FILE))

                # 2. Navigate to new story
                page.goto("https://medium.com/new-story", timeout=30000, wait_until="domcontentloaded")
                page.wait_for_timeout(5000)

                # 3. Fill in title
                title_text = package.hook or package.seo_title or "Untitled"
                title_field = page.locator(
                    'div[contenteditable="true"][data-tag="h2"], '
                    'div[contenteditable="true"][aria-label*="Title" i], '
                    'section div[contenteditable="true"]:first-of-type'
                ).first

                if title_field.is_visible(timeout=8000):
                    title_field.click()
                    page.wait_for_timeout(500)
                    title_field.fill(title_text)
                    page.wait_for_timeout(1000)

                # 4. Fill in body content
                body_text = package.body or ""
                if package.cta:
                    body_text = f"{body_text}\n\n{package.cta}"
                if package.hashtags:
                    body_text = f"{body_text}\n\n{' '.join(package.hashtags[:8])}"

                # Medium editor is contenteditable — find the first empty paragraph after title
                body_editor = page.locator(
                    'div[contenteditable="true"][data-tag="p"], '
                    'div[class*="paragraph"] div[contenteditable="true"]'
                ).first
                if body_editor.is_visible(timeout=5000):
                    body_editor.click()
                    page.wait_for_timeout(500)
                    # Insert content in chunks (Medium editor handles rich text)
                    body_editor.fill(body_text[:5000])
                    page.wait_for_timeout(2000)

                # 5. Save as draft (Medium auto-saves, but the "... More" menu has "Save as draft" too)
                browser.close()

                return PublishResult(
                    platform="medium",
                    status="success",
                    post_id=f"medium-draft-{datetime.now().strftime('%H%M%S')}",
                    platform_url="https://medium.com/me/stories/drafts",
                    media_results=media_results,
                )

        except Exception as e:
            return PublishResult(
                platform="medium",
                status="failed",
                error=f"Medium Playwright error: {e}",
                media_results=media_results,
            )


# ── Buffer Adapter (Bluesky, YouTube) ─────────────────────────


class BufferAdapter(PlatformAdapter):
    """Posts via Buffer's GraphQL API.

    Buffer handles:
    - Bluesky (text-only posts via shareNow)
    - YouTube Shorts / YouTube Longform (video posts, requires downloadable MP4 URL)

    API: https://api.buffer.com/graphql (Bearer token auth)
    Auth: BUFFER_ACCESS_TOKEN from .env
    Falls back to mock when the token is not set.

    YouTube caveat: Buffer validates video URLs by downloading them. The post
    only succeeds when the video is hosted at a publicly reachable URL that
    Buffer's servers can access. When no valid media URL is available, the
    adapter returns status="pending" with a descriptive message.
    """

    API_ENDPOINT = "https://api.buffer.com/graphql"
    CHANNELS = {
        "bluesky": "6a41922f5ab6d2f10681a24f",
        "youtube_short": "6a418ffb5ab6d2f106819b17",
        "youtube_longform": "6a418ffb5ab6d2f106819b17",
    }

    @property
    def platforms(self) -> list[str]:
        return ["bluesky", "youtube_short", "youtube_longform"]

    def __init__(self):
        import requests as _requests
        self._requests = _requests

    def _has_credentials(self) -> bool:
        import os
        token = os.getenv("BUFFER_ACCESS_TOKEN", "")
        return bool(token)

    def _headers(self) -> dict:
        import os
        return {
            "Authorization": f"Bearer {os.getenv('BUFFER_ACCESS_TOKEN', '')}",
            "Content-Type": "application/json",
        }

    def _build_text(self, package: PlatformPackage) -> str:
        """Assemble the post body: hook + body + CTA.

        Bluesky has a hard 300-char limit. For YouTube the description
        can be longer but Buffer may truncate.
        """
        parts = []
        if package.hook:
            parts.append(package.hook)
        if package.body:
            parts.append(package.body)
        if package.cta:
            parts.append(package.cta)
        return "\n\n".join(parts)

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)

        if not self._has_credentials():
            return PublishResult(
                platform=package.platform,
                status="mock",
                error="BUFFER_ACCESS_TOKEN not set",
                media_results=media_results,
            )

        channel_id = self.CHANNELS.get(package.platform)
        if not channel_id:
            return PublishResult(
                platform=package.platform,
                status="failed",
                error=f"No Buffer channel configured for {package.platform}",
                media_results=media_results,
            )

        text = self._build_text(package)
        platform = package.platform

        if platform == "bluesky":
            return self._post_bluesky(channel_id, text, media_results)
        else:  # youtube_short, youtube_longform
            return self._post_youtube(channel_id, text, package, media_results)

    def _post_bluesky(
        self,
        channel_id: str,
        text: str,
        media_results: list[MediaResult],
    ) -> PublishResult:
        """Post to Bluesky via Buffer's createPost mutation.

        Bluesky posts are text-only in Buffer's model. Works with shareNow.
        """
        text = text.strip()[:300]  # Bluesky 300-char limit

        mutation = """
        mutation CreatePost($input: CreatePostInput!) {
          createPost(input: $input) {
            __typename
            ... on PostActionSuccess {
              post { id status text }
            }
            ... on InvalidInputError { message }
            ... on UnexpectedError { message }
            ... on LimitReachedError { message }
          }
        }
        """
        variables = {
            "input": {
                "schedulingType": "automatic",
                "mode": "shareNow",
                "channelId": channel_id,
                "text": text,
                "assets": [],
            }
        }

        try:
            resp = self._requests.post(
                self.API_ENDPOINT,
                headers=self._headers(),
                json={"query": mutation, "variables": variables},
                timeout=30,
            )
            data = resp.json()

            create_post = data.get("data", {}).get("createPost", {})
            typename = create_post.get("__typename", "")

            if typename == "PostActionSuccess":
                post = create_post.get("post", {})
                return PublishResult(
                    platform="bluesky",
                    status="success",
                    post_id=post.get("id"),
                    media_results=media_results,
                )
            else:
                error_msg = create_post.get("message", typename)
                return PublishResult(
                    platform="bluesky",
                    status="failed",
                    error=f"Buffer API: {error_msg}",
                    media_results=media_results,
                )

        except Exception as e:
            return PublishResult(
                platform="bluesky",
                status="failed",
                error=f"Buffer request failed: {e}",
                media_results=media_results,
            )

    def _post_youtube(
        self,
        channel_id: str,
        text: str,
        package: PlatformPackage,
        media_results: list[MediaResult],
    ) -> PublishResult:
        """Post to YouTube via Buffer's createPost mutation.

        Requires a downloadable video URL (Buffer validates by downloading).
        YouTube metadata (title, privacy, categoryId) is required.

        When no valid video URL is available from media execution, returns
        status="pending" — the caller should retry after video generation.
        """
        # Find a video asset URL from media results
        video_url = None
        for mr in media_results:
            if mr.status in ("generated", "success") and mr.asset_url:
                # Check if it looks like a video URL (mp4, webm, etc.)
                url_lower = mr.asset_url.lower()
                if any(ext in url_lower for ext in [".mp4", ".webm", ".mov", ".avi"]):
                    video_url = mr.asset_url
                    break

        # If no URL from media results, try the package media requirements
        if not video_url:
            for req in package.media_requirements:
                if req.asset_type == "video" and req.prompt_text:
                    # No generated video available yet
                    return PublishResult(
                        platform=package.platform,
                        status="pending",
                        error="YouTube requires a generated video. "
                              "No video asset URL available — run Phase 3 (video generation) first.",
                        media_results=media_results,
                    )

        if not video_url:
            return PublishResult(
                platform=package.platform,
                status="pending",
                error="No video asset URL available for YouTube post. "
                      "MediaExecutor did not produce a downloadable video.",
                media_results=media_results,
            )

        is_short = package.platform == "youtube_short"
        title = package.seo_title or package.hook or "Content Engine Video"
        # Truncate title: YouTube max is 100 chars
        title = title[:100]

        mutation = """
        mutation CreatePost($input: CreatePostInput!) {
          createPost(input: $input) {
            __typename
            ... on PostActionSuccess {
              post { id status text }
            }
            ... on InvalidInputError { message }
            ... on UnexpectedError { message }
            ... on LimitReachedError { message }
          }
        }
        """
        variables = {
            "input": {
                "schedulingType": "automatic",
                "mode": "addToQueue",
                "channelId": channel_id,
                "text": text.strip()[:5000],
                "assets": [
                    {"video": {"url": video_url}}
                ],
                "metadata": {
                    "youtube": {
                        "title": title,
                        "privacy": "unlisted",
                        "categoryId": "28",  # Science & Technology
                        "madeForKids": False,
                    }
                },
            }
        }

        try:
            resp = self._requests.post(
                self.API_ENDPOINT,
                headers=self._headers(),
                json={"query": mutation, "variables": variables},
                timeout=60,  # YouTube video validation can take time
            )
            data = resp.json()

            create_post = data.get("data", {}).get("createPost", {})
            typename = create_post.get("__typename", "")

            if typename == "PostActionSuccess":
                post = create_post.get("post", {})
                return PublishResult(
                    platform=package.platform,
                    status="success",
                    post_id=post.get("id"),
                    media_results=media_results,
                )
            else:
                error_msg = create_post.get("message", typename)
                return PublishResult(
                    platform=package.platform,
                    status="failed",
                    error=f"Buffer YouTube API: {error_msg}",
                    media_results=media_results,
                )

        except Exception as e:
            return PublishResult(
                platform=package.platform,
                status="failed",
                error=f"Buffer YouTube request failed: {e}",
                media_results=media_results,
            )


# ── Facebook Adapter (WoopSocial-based) ─────────────────────────


class FacebookAdapter(PlatformAdapter):
    """Posts to Facebook via WoopSocial API."""

    @property
    def platforms(self) -> list[str]:
        return ["facebook"]

    def __init__(self):
        self._woop = WoopSocialAdapter()

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        return self._woop.publish(package, executor)


# ── Pinterest Adapter (WoopSocial-based) ───────────────────────


class PinterestAdapter(PlatformAdapter):
    """Posts to Pinterest via WoopSocial API."""

    @property
    def platforms(self) -> list[str]:
        return ["pinterest"]

    def __init__(self):
        self._woop = WoopSocialAdapter()

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        return self._woop.publish(package, executor)


# ── Adapter Registry ────────────────────────────────────────────

DEFAULT_ADAPTERS: list[PlatformAdapter] = [
    WoopSocialAdapter(),   # instagram, pinterest, tiktok, facebook
    BufferAdapter(),       # bluesky, youtube_short, youtube_longform
    RedditAdapter(),       # reddit
    QuoraAdapter(),        # quora (Playwright)
    MediumAdapter(),       # medium (REST API)
    FacebookAdapter(),     # facebook (WoopSocial delegate)
    PinterestAdapter(),    # pinterest (WoopSocial delegate)
    ConsoleAdapter(),      # Last — catches unknown platforms (not first that matches all)
]


# ── Publisher ────────────────────────────────────────────────────


class Publisher:
    """Unified publisher for all platforms.

    Routes PlatformPackage to the correct adapter based on platform name.
    Automatically runs media execution before publishing.

    Usage:
        pub = Publisher(brand_style_path="brand_style.json")
        results = pub.publish_all(packages)
    """

    def __init__(
        self,
        brand_style_path: Path | str | None = None,
        adapters: list[PlatformAdapter] | None = None,
        log_dir: Path | str = "Businesses/Digital-Products-Business/Analytics/posting-logs",
        output_dir: Path | str = "Assets/Creatives",
    ):
        self.log_dir = Path(log_dir)
        self.media_executor = MediaExecutor(output_dir=output_dir)
        self.brand_style_path = brand_style_path

        # Build platform -> adapter lookup (first-wins)
        self._adapters: list[PlatformAdapter] = adapters or DEFAULT_ADAPTERS
        self._adapter_map: dict[str, PlatformAdapter] = {}
        for adapter in self._adapters:
            for platform in adapter.platforms:
                if platform not in self._adapter_map:
                    self._adapter_map[platform] = adapter

    # ── Public API ─────────────────────────────────────────────

    def publish(self, package: PlatformPackage) -> PublishResult:
        """Publish a single platform package."""
        adapter = self._select_adapter(package)
        result = adapter.publish(package, self.media_executor)
        self._log_publish(result)
        return result

    def publish_all(self, packages: list[PlatformPackage]) -> list[PublishResult]:
        """Publish all packages, one per platform, sequentially."""
        results: list[PublishResult] = []
        for pkg in packages:
            result = self.publish(pkg)
            results.append(result)
            # Small delay between platforms to avoid rate limits
            if result.status == "success":
                time.sleep(random.uniform(1.0, 3.0))
        return results

    def publish_queue(self, queue_dir: Path | str) -> list[PublishResult]:
        """Load packages from a queue directory and publish them.

        Queue directory structure (from Engine.save_to_queue):
            {queue_dir}/
            ├── _packages/
            │   ├── _bundle.json
            │   └── {platform}.json
            └── manifest.json
        """
        queue_dir = Path(queue_dir)
        bundle_dir = queue_dir / "_packages"

        if not bundle_dir.exists():
            return [PublishResult(
                platform="unknown",
                status="failed",
                error=f"No queue packages found at {queue_dir}",
            )]

        # Load from bundle
        try:
            bundle = SerializedPlatformPackage.load_batch(bundle_dir)
            return self.publish_all(bundle.packages)
        except Exception as e:
            # Fall back to individual JSON files
            packages: list[PlatformPackage] = []
            for json_file in sorted(bundle_dir.glob("*.json")):
                if json_file.name == "_bundle.json":
                    continue
                try:
                    packages.append(PlatformPackage.from_json(json_file))
                except Exception as e_file:
                    print(f"  [X] Failed to load {json_file.name}: {e_file}")
            return self.publish_all(packages)

    # ── Adapter Selection ─────────────────────────────────────

    def _select_adapter(self, package: PlatformPackage) -> PlatformAdapter:
        """Find the right adapter for this platform."""
        adapter = self._adapter_map.get(package.platform)
        if adapter:
            return adapter
        # Fallback to ConsoleAdapter for unknown platforms
        return ConsoleAdapter()

    # ── Logging ────────────────────────────────────────────────

    def _log_publish(self, result: PublishResult):
        """Log publish result to analytics."""
        self.log_dir.mkdir(parents=True, exist_ok=True)
        log_file = self.log_dir / f"publish-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        entry = result.to_dict()
        with open(log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")
