"""
Reddit Generator — text-post narrative, no CTA, community-focused.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class RedditGenerator(PlatformGenerator):
    platform = PlatformType.REDDIT
    platform_key = "reddit"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"I've been researching {topic.lower()} — here's what the science says"

    def _get_content_type(self) -> str:
        return "post"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"{hook}\n\n"
            f"I've been researching this pretty extensively, and here's what I found actually works.\n\n"
            f"{core_message}\n\n"
            f"Has anyone else tried this? What was your experience?\n\n"
            f"(Full disclosure: I run a resource site with more techniques — no pressure, "
            f"just sharing what's helped me.)"
        )

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return []
