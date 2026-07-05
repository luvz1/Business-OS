"""
Pinterest Generator — vertical pins with keyword-rich descriptions.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class PinterestGenerator(PlatformGenerator):
    platform = PlatformType.PINTEREST
    platform_key = "pinterest"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"{topic} Guide — Science-Backed Steps for Instant Calm"

    def _get_content_type(self) -> str:
        return "pin"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"{core_message[:150]}\n\n"
            f"Pin this to your anxiety relief board for quick access. "
            f"Perfect for {topic.lower()} practice."
        )

    def _build_seo_title(self, hook: str, topic: str) -> str:
        base = hook[:70].rstrip(".!")
        return f"{base} — {topic} | Calm Mind Blueprint"

    def _build_seo_description(self, core_message: str) -> str:
        return core_message[:300]

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return [
            MediaAssetPrompt(
                asset_type="image",
                platform="pinterest",
                purpose="product_pin",
                dimensions="1000×1500",
                style_reference="vertical pin, text overlay, teal+amber palette, aspirational",
                text_overlay=None,
                prompt_text=(
                    f"Pinterest pin: warm teal gradient background with large white serif headline. "
                    f"Clean, aspirational, 2:3 vertical. Keyword-rich title overlaid. "
                    f"Brand accent in amber. Topic: {topic}."
                ),
            ),
        ]
