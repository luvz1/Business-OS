"""
Quora Generator — answer-style content with markdown formatting.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class QuoraGenerator(PlatformGenerator):
    platform = PlatformType.QUORA
    platform_key = "quora"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"How does {topic.lower()} work for anxiety?"

    def _get_content_type(self) -> str:
        return "answer"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"**Short answer:** Yes, {topic.lower()} is one of the most effective techniques.\n\n"
            f"{core_message}\n\n"
            f"The key is consistency — practicing daily for even 30 seconds builds the neural pathway."
        )

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return []
