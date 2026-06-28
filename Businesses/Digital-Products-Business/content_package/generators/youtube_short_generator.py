"""
YouTube Short Generator — short-form vertical video with SEO-optimized title.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class YouTubeShortGenerator(PlatformGenerator):
    platform = PlatformType.YOUTUBE_SHORT
    platform_key = "youtube_short"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"Try this RIGHT NOW for {topic.lower()}."

    def _get_content_type(self) -> str:
        return "video"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"{hook}\n\n"
            f"{core_message[:100]}\n\n"
            f"🔥 Try this right now — it takes 10 seconds."
        )

    def _build_seo_title(self, hook: str, topic: str) -> str:
        base = hook[:40].rstrip(".!")
        return f"{base} — {topic} Anxiety Relief"

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return [
            MediaAssetPrompt(
                asset_type="video",
                platform="youtube_short",
                purpose="short_hook",
                dimensions="1080×1920",
                style_reference="high energy, bold text, bright teal",
                duration_seconds=3.0,
                prompt_text=(
                    f"YouTube Short hook: bold text on bright teal background. "
                    f"High energy. First 2 seconds must grab attention. Topic: {topic}."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="youtube_short",
                purpose="short_content",
                dimensions="1080×1920",
                style_reference="fast-paced demo, text overlays, calm music",
                duration_seconds=42.0,
                prompt_text=(
                    f"Short content: demonstrate {topic.lower()} step-by-step. "
                    f"Text overlays for each step. Fast cuts, engaging. Warm teal + off-white colors."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="youtube_short",
                purpose="short_cta",
                dimensions="1080×1920",
                style_reference="subscribe end card, teal+white, logo",
                duration_seconds=5.0,
                prompt_text=(
                    "Subscribe end card: teal background, "
                    "'Subscribe for more' text, channel logo, bell icon."
                ),
            ),
        ]
