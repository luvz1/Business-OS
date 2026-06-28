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
    ├── RedditAdapter           (Playwright)
    ├── BlueskyAdapter          (Playwright)
    ├── QuoraAdapter            (Playwright)
    ├── MediumAdapter           (Playwright)
    └── YouTubeAdapter          (placeholder)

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
import random
import time
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from .engine import ContentEngine
from .media_executor import MediaExecutor, MediaResult
from .schema import (
    MediaAssetPrompt,
    PlatformPackage,
    PlatformType,
    PublishConfig,
    SerializedPlatformPackage,
)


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
    """Posts via the WoopSocial API (Instagram, Pinterest, TikTok, Facebook).

    Delegates to the existing woopsocial_post.py functions.
    Falls back to ConsoleAdapter when no API key is set.
    """

    @property
    def platforms(self) -> list[str]:
        return ["instagram", "pinterest", "tiktok", "facebook"]

    def __init__(self, script_path: Path | str | None = None):
        self.script_path = Path(script_path) if script_path else None
        self._api_key: str | None = None

    def _has_credentials(self) -> bool:
        """Check if WoopSocial API key is available."""
        if self._api_key is not None:
            return bool(self._api_key)
        import os
        self._api_key = os.getenv("WOOP_API_KEY", "")
        return bool(self._api_key)

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        # Run media
        media_results = executor.execute_package(package)

        if not self._has_credentials():
            return PublishResult(
                platform=package.platform,
                status="mock",
                error="WOOP_API_KEY not set — no real post made",
                media_results=media_results,
            )

        # Build the text from the PlatformPackage
        text_parts = []
        if package.hook:
            text_parts.append(package.hook)
        if package.body:
            text_parts.append(package.body)
        if package.hashtags:
            text_parts.append(" ".join(package.hashtags[:10]))
        text = "\n\n".join(text_parts)

        # Call the existing woopsocial_post functions via subprocess
        import subprocess
        import sys

        try:
            result = subprocess.run(
                [
                    sys.executable,
                    str(self._resolve_script()),
                    "--platform", package.platform,
                    "--text", text[:500],
                ],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if result.returncode == 0:
                return PublishResult(
                    platform=package.platform,
                    status="success",
                    post_id=f"woopsocial-{datetime.now().strftime('%H%M%S')}",
                    media_results=media_results,
                )
            return PublishResult(
                platform=package.platform,
                status="failed",
                error=result.stderr[:300] or f"Exit code {result.returncode}",
                media_results=media_results,
            )
        except Exception as e:
            return PublishResult(
                platform=package.platform,
                status="failed",
                error=f"Subprocess error: {e}",
                media_results=media_results,
            )

    def _resolve_script(self) -> Path:
        """Find the woopsocial_post.py script."""
        if self.script_path and self.script_path.exists():
            return self.script_path
        candidates = [
            Path("Businesses/Digital-Products-Business/Scripts/posting/woopsocial_post.py"),
            Path("Scripts/posting/woopsocial_post.py"),
            Path("../Scripts/posting/woopsocial_post.py"),
            Path(__file__).parent.parent.parent / "Scripts" / "posting" / "woopsocial_post.py",
            Path(__file__).parent.parent.parent / "Businesses" / "Digital-Products-Business" / "Scripts" / "posting" / "woopsocial_post.py",
        ]
        for c in candidates:
            if c.exists():
                return c
        # Fallback — let subprocess fail clearly
        return candidates[0]


# ── Playwright Adapters (Reddit, Bluesky, Quora, Medium) ───────


class RedditAdapter(PlatformAdapter):
    """Posts to Reddit via Playwright browser automation."""

    @property
    def platforms(self) -> list[str]:
        return ["reddit"]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)

        # Check for credentials
        import os
        email = os.getenv("REDDIT_EMAIL", "")
        password = os.getenv("REDDIT_PASSWORD", "")
        if not email or not password:
            return PublishResult(
                platform="reddit",
                status="mock",
                error="REDDIT_EMAIL or REDDIT_PASSWORD not set — no real post made",
                media_results=media_results,
            )

        # Reddit posting via Playwright
        import asyncio
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            return PublishResult(
                platform="reddit",
                status="mock",
                error="Playwright not installed (pip install playwright)",
                media_results=media_results,
            )

        async def _post():
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                # Login
                await page.goto("https://www.reddit.com/login/")
                await page.wait_for_load_state("networkidle")
                await page.fill('input[name="username"]', email)
                await page.fill('input[name="password"]', password)
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                # Check login
                if "login" in page.url:
                    await browser.close()
                    return PublishResult(
                        platform="reddit",
                        status="failed",
                        error="Reddit login failed",
                        media_results=media_results,
                    )

                # Post
                sub = "r/Anxiety"
                await page.goto(f"https://www.reddit.com/{sub}/submit")
                await page.wait_for_timeout(3000)
                title = package.hook[:300]
                await page.fill('textarea[name="title"]', title)
                await page.wait_for_timeout(1000)

                body_text = f"{package.body}\n\n{package.cta}" if package.cta else package.body
                await page.fill('div[role="textbox"]', body_text)
                await page.wait_for_timeout(1000)

                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)
                await browser.close()

                return PublishResult(
                    platform="reddit",
                    status="success",
                    post_id=title[:50],
                    media_results=media_results,
                )

        try:
            return asyncio.run(_post())
        except Exception as e:
            return PublishResult(
                platform="reddit",
                status="failed",
                error=f"Playwright error: {e}",
                media_results=media_results,
            )


class BlueskyAdapter(PlatformAdapter):
    """Posts to Bluesky via Playwright."""

    @property
    def platforms(self) -> list[str]:
        return ["bluesky"]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)

        import os
        password = os.getenv("BLUESKY_PASSWORD", "")
        handle = os.getenv("BLUESKY_HANDLE", "calmmindz.bsky.social")
        if not password:
            return PublishResult(
                platform="bluesky",
                status="mock",
                error="BLUESKY_PASSWORD not set",
                media_results=media_results,
            )

        try:
            import asyncio
            from playwright.async_api import async_playwright
        except ImportError:
            return PublishResult(
                platform="bluesky",
                status="mock",
                error="Playwright not installed",
                media_results=media_results,
            )

        async def _post():
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context()
                page = await context.new_page()

                await page.goto("https://bsky.app/login")
                await page.wait_for_load_state("networkidle")
                await page.fill('input[name="handle"]', handle)
                await page.fill('input[name="password"]', password)
                await page.click('button[type="submit"]')
                await page.wait_for_timeout(5000)

                await page.goto("https://bsky.app/")
                await page.wait_for_timeout(2000)
                # Compose post
                post_text = f"{package.hook}\n\n{package.body[:200]}"
                await page.click('div[data-testid="composeText"]')
                await page.wait_for_timeout(500)
                await page.fill('div[data-testid="composeText"]', post_text[:300])
                await page.wait_for_timeout(500)
                await page.click('button[data-testid="sendBtn"]')
                await page.wait_for_timeout(3000)
                await browser.close()

                return PublishResult(
                    platform="bluesky",
                    status="success",
                    post_id=post_text[:40],
                    media_results=media_results,
                )

        try:
            return asyncio.run(_post())
        except Exception as e:
            return PublishResult(
                platform="bluesky",
                status="failed",
                error=f"Bluesky Playwright error: {e}",
                media_results=media_results,
            )


class QuoraAdapter(PlatformAdapter):
    """Posts to Quora via Playwright (answer a question)."""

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

        # Quora posting is complex — return mock for now
        return PublishResult(
            platform="quora",
            status="mock",
            error="Quora adapter needs question targeting logic — posting manually for now",
            media_results=media_results,
        )


class MediumAdapter(PlatformAdapter):
    """Posts to Medium via Playwright."""

    @property
    def platforms(self) -> list[str]:
        return ["medium"]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)
        # Medium article posting is complex — return mock for now
        return PublishResult(
            platform="medium",
            status="mock",
            error="Medium adapter needs article formatting — posting manually for now",
            media_results=media_results,
        )


# ── YouTube Adapter (Placeholder) ──────────────────────────────


class YouTubeAdapter(PlatformAdapter):
    """YouTube upload adapter — placeholder for future YouTube Data API integration."""

    @property
    def platforms(self) -> list[str]:
        return ["youtube_short", "youtube_longform"]

    def publish(
        self,
        package: PlatformPackage,
        executor: MediaExecutor,
    ) -> PublishResult:
        media_results = executor.execute_package(package)
        return PublishResult(
            platform=package.platform,
            status="mock",
            error="YouTube Data API integration not yet implemented. Needs OAuth + upload endpoint.",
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
    ConsoleAdapter(),
    WoopSocialAdapter(),
    RedditAdapter(),
    BlueskyAdapter(),
    QuoraAdapter(),
    MediumAdapter(),
    YouTubeAdapter(),
    FacebookAdapter(),
    PinterestAdapter(),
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

        # Build platform → adapter lookup
        self._adapters: list[PlatformAdapter] = adapters or DEFAULT_ADAPTERS
        self._adapter_map: dict[str, PlatformAdapter] = {}
        for adapter in self._adapters:
            for platform in adapter.platforms:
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
