"""
Bluesky Generator — short-form text posts (300 char limit).
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class BlueskyGenerator(PlatformGenerator):
    platform = PlatformType.BLUESKY
    platform_key = "bluesky"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"{topic}: 10 seconds that can change your nervous system."

    def _get_content_type(self) -> str:
        return "post"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return f"{hook}\n\n{core_message[:150]}"

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return []
