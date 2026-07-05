"""
Email Generator — nurture sequence content for email subscribers.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class EmailGenerator(PlatformGenerator):
    platform = PlatformType.EMAIL
    platform_key = "email"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"Your {topic} technique for today"

    def _get_content_type(self) -> str:
        return "email"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"Hi there,\n\n"
            f"Today I want to share {topic.lower()} with you — "
            f"one of the most effective techniques I've found for managing anxiety.\n\n"
            f"{core_message}\n\n"
            f"Here's how to practice it:\n\n"
            f"1. Find a quiet space where you won't be disturbed\n"
            f"2. Follow the technique step by step\n"
            f"3. Take a moment to notice how you feel afterward\n"
            f"4. Repeat daily for best results\n\n"
            f"The more you practice, the more natural it becomes. "
            f"Even 30 seconds a day makes a difference.\n\n"
            f"Talk soon,\n"
            f"The Calm Mind Blueprint Team"
        )

    def _build_seo_title(self, hook: str, topic: str) -> str:
        """Use as email subject line."""
        return hook[:120]

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return []
