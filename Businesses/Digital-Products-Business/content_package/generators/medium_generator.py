"""
Medium Generator — long-form markdown article with science-backed content.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class MediumGenerator(PlatformGenerator):
    platform = PlatformType.MEDIUM
    platform_key = "medium"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"The Science of {topic}: What Research Says About This Anxiety Technique"

    def _get_content_type(self) -> str:
        return "article"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"# {hook}\n\n"
            f"{core_message}\n\n"
            f"## The Science Behind It\n\n"
            f"{core_message} This technique works because it directly "
            f"engages the parasympathetic nervous system.\n\n"
            f"## How to Practice\n\n"
            f"1. Find a comfortable position\n"
            f"2. Follow the technique step by step\n"
            f"3. Practice for 30-60 seconds\n"
            f"4. Notice the shift in your nervous system\n\n"
            f"## Key Takeaways\n\n"
            f"- This technique works because it targets the root cause\n"
            f"- Daily practice builds lasting change\n"
            f"- Combine with other techniques for best results"
        )

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return []
