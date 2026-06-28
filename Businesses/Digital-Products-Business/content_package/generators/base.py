"""
PlatformGenerator — Abstract base class for all platform-specific generators.

Each generator produces a self-contained PlatformPackage with:
  - Hook (platform-appropriate, from content-hooks.md or fallback)
  - Body/Caption (platform-specific format and length)
  - CTA (from CTA_PATTERNS rotation)
  - Media prompts (distinct per platform)
  - PublishConfig (platform-appropriate defaults)
"""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional

from ..schema import PlatformType, PlatformPackage, MediaAssetPrompt, PublishConfig

# ── CTA Patterns (shared across generators) ──────────────────────────

CTA_PATTERNS: dict[str, list[str]] = {
    "tiktok": [
        "Follow @thecalmmindz for more science-backed anxiety tips.",
        "Save this for your next anxious moment. Follow for more.",
        "Try this next time your mind races. More techniques at the link in bio.",
    ],
    "instagram_carousel": [
        "Save this carousel for your anxiety toolkit. Which step will you try first?",
        "Tag someone who needs this technique today. Save for later.",
        "Drop a 🌿 if you're ready to break the anxiety cycle.",
    ],
    "instagram_reel": [
        "Follow @thecalmmindz for more 30-second anxiety relief techniques.",
        "Save this reel — your future calm self will thank you.",
        "Share this with someone who needs to see it today.",
    ],
    "pinterest": [
        "Save this pin for your anxiety relief toolkit.",
        "Pin this for later — your future calm self will thank you.",
        "Add this to your 'Anxiety Tools' board. Share with someone who needs it.",
    ],
    "facebook": [
        "What technique works for you? Drop it in the comments.",
        "Tag a friend who could use this today. Share your experience below.",
        "Save this post — come back to it when you need a reset.",
    ],
    "reddit": [""],  # Reddit: no CTA in post body (platform rules)
    "quora": [
        "For more science-backed techniques, check out my profile for the full guide.",
        "I cover this in more detail in my free guide — link on my profile.",
    ],
    "medium": [
        "Ready to go deeper? The full 21-technique blueprint is available here.",
        "This is one of 21 techniques in The Calm Mind Blueprint. Get the complete system.",
        "If this helped, consider following for more evidence-based anxiety tools.",
    ],
    "bluesky": [
        "Follow @calmmindz.bsky.social for daily anxiety relief techniques.",
        "Repost if this helps. More techniques at the link in my profile.",
        "Save this for your next spiral. You've got this.",
    ],
    "youtube_short": [
        "Subscribe for more 60-second anxiety relief techniques.",
        "Like and follow for daily calm. Drop a comment with your experience.",
        "Share this with someone who needs to hear it. Subscribe for more.",
    ],
    "youtube_longform": [
        "Subscribe and hit the bell for weekly science-backed anxiety techniques.",
        "Full 21-technique blueprint linked in the description. Like if this helped.",
        "Comment below: which technique are you going to try first? Subscribe for more.",
    ],
    "email": [
        "Ready to go deeper? The Calm Mind Blueprint covers 21 techniques in full detail.",
        "Reply to this email and tell me — which technique resonated most with you?",
        "For more daily techniques, follow @thecalmmindz on Instagram.",
    ],
}


def _load_hooks_database(path: str | Path) -> dict[str, list[str]]:
    """Parse content-hooks.md into {section_name: [hook, hook, ...]}."""
    path = Path(path)
    if not path.exists():
        return {}
    text = path.read_text(encoding="utf-8")
    sections: dict[str, list[str]] = {}
    current_section = "general"
    current_hooks: list[str] = []

    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("## ") or stripped.startswith("### "):
            if current_hooks:
                sections[current_section] = current_hooks
                current_hooks = []

            # ### sub-sections always inherit their parent ## section key
            if stripped.startswith("### "):
                continue

            heading = stripped.lstrip("#").strip().lower()
            if "tiktok" in heading or "reels" in heading:
                current_section = "tiktok"
            elif "carousel" in heading:
                current_section = "instagram_carousel"
            elif "pinterest" in heading:
                current_section = "pinterest"
            elif "facebook" in heading:
                current_section = "facebook"
            elif "reddit" in heading:
                current_section = "reddit"
            elif "quora" in heading:
                current_section = "quora"
            elif "bluesky" in heading:
                current_section = "bluesky"
            elif "longform" in heading or "first 15" in heading:
                current_section = "youtube_longform"
            elif "youtube short" in heading or "first 2 seconds" in heading:
                current_section = "youtube_short"
            elif "email" in heading:
                current_section = "email"
            else:
                current_section = heading.replace(" ", "_").replace("/", "_")
            continue
        if stripped and re.match(r"^\d+[\.\)]\s", stripped):
            hook_text = re.sub(r"^\d+[\.\)]\s*", "", stripped).strip()
            if hook_text and len(hook_text) > 10:
                current_hooks.append(hook_text)

    if current_hooks:
        sections[current_section] = current_hooks

    return sections


def _select_cta(platform: str, topic: str, rotation: int = 0) -> str:
    """Select a platform-appropriate CTA from patterns dict."""
    patterns = CTA_PATTERNS.get(platform, [])
    if not patterns:
        return ""
    idx = (hash(topic) + rotation) % len(patterns)
    return patterns[idx]


class PlatformGenerator(ABC):
    """Abstract base for all platform-specific generators.

    Subclasses must define:
      - platform (class-level PlatformType)
      - platform_key (str, e.g. "pinterest")

    Subclasses must implement:
      - _build_body() → str
      - _build_media_requirements() → list[MediaAssetPrompt]
      - _get_fallback_hook() → str
    """

    # Subclasses set these
    platform: PlatformType = None  # type: ignore
    platform_key: str = ""

    def __init__(
        self,
        brand_style_path: str | Path = "brand_style.json",
        hooks_path: str | Path = "content-hooks.md",
    ):
        self._brand_style: dict = {}
        self._brand_path = Path(brand_style_path)
        self._hooks_path = Path(hooks_path)

        # Load brand style
        if self._brand_path.exists():
            self._brand_style = json.loads(self._brand_path.read_text(encoding="utf-8"))

        # Load hooks
        self._hooks_sections: dict[str, list[str]] = {}
        if self._hooks_path.exists():
            self._hooks_sections = _load_hooks_database(self._hooks_path)

        self._hook_rotation: int = 0

    # ── Brand / voice helpers ────────────────────────────────────────

    @property
    def brand(self) -> dict:
        return self._brand_style.get("brand", {})

    @property
    def voice(self) -> dict:
        return self._brand_style.get("voice", {})

    @property
    def platform_adaptation(self) -> dict:
        return self._brand_style.get("platform_adaptations", {}).get(self.platform_key, {})

    # ── Hook selection ────────────────────────────────────────────────

    def _get_hook(self, topic: str) -> str:
        """Get a platform-appropriate hook from hooks library or fallback."""
        pool = self._hooks_sections.get(self.platform_key, [])
        if pool:
            idx = self._hook_rotation % len(pool)
            self._hook_rotation += 1
            return pool[idx]
        return self._get_fallback_hook(topic)

    @abstractmethod
    def _get_fallback_hook(self, topic: str) -> str:
        """Return fallback hook text when hooks library has no entries."""
        ...

    # ── CTA selection ─────────────────────────────────────────────────

    def _get_cta(self, topic: str) -> str:
        """Get a platform-appropriate CTA."""
        return _select_cta(self.platform_key, topic)

    # ── Abstract methods ──────────────────────────────────────────────

    @abstractmethod
    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        """Build platform-specific body/caption text."""
        ...

    @abstractmethod
    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        """Build platform-specific media asset prompts."""
        ...

    # ── SEO helpers (override if platform has SEO) ────────────────────

    def _build_seo_title(self, hook: str, topic: str) -> str:
        """Build SEO title — override in platforms that need it.
        Default: empty string (no SEO title for most platforms).
        """
        return ""

    def _build_seo_description(self, core_message: str) -> str:
        """Build SEO description — override if needed.
        Default: the core message.
        """
        return core_message[:300]

    def _build_hashtags(self, topic: str) -> list[str]:
        """Build hashtags — override if platform uses them.
        Default: empty list.
        """
        return []

    # ── Public API ────────────────────────────────────────────────────

    def generate(self, topic: str, core_message: str = "") -> PlatformPackage:
        """Generate a complete PlatformPackage for this platform.

        This is the main entry point. Subclasses should NOT override
        this method — instead override _build_body, _build_media_requirements,
        and _get_fallback_hook.
        """
        if not core_message:
            core_message = f"A simple technique to help with {topic.lower()}."

        hook = self._get_hook(topic)
        cta = self._get_cta(topic)
        body = self._build_body(hook, core_message, topic)

        publish_config = PublishConfig(
            platform=self.platform_key,
            publish_now=True,
        )

        return PlatformPackage(
            platform=self.platform_key,
            source_topic=topic,
            content_type=self._get_content_type(),
            hook=hook,
            body=body,
            cta=cta,
            seo_title=self._build_seo_title(hook, topic),
            seo_description=self._build_seo_description(core_message),
            hashtags=self._build_hashtags(topic),
            media_requirements=self._build_media_requirements(topic),
            publish_config=publish_config,
        )

    def _get_content_type(self) -> str:
        """Return the content type string for this platform.
        Override in generators that produce non-standard content types.
        """
        if self.platform and self.platform.is_video_first:
            return "video"
        if self.platform and self.platform.is_text_first:
            return "post"
        return "post"
