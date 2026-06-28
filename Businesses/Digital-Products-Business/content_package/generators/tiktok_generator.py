"""
TikTok Generator — short-form vertical video, fast-paced, text-on-screen.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class TikTokGenerator(PlatformGenerator):
    platform = PlatformType.TIKTOK
    platform_key = "tiktok"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"Try this 30-second brain reset for {topic.lower()}."

    def _get_content_type(self) -> str:
        return "video"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"{hook} {core_message[:80]}. "
            f"Try it now — 10 seconds, real relief. "
            f"#AnxietyRelief #CalmMind"
        )

    def _build_hashtags(self, topic: str) -> list[str]:
        return ["AnxietyRelief", "CalmMind", topic.replace(" ", "")]

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return [
            MediaAssetPrompt(
                asset_type="video",
                platform="tiktok",
                purpose="hook_and_intro",
                dimensions="1080×1920",
                style_reference="fast-paced text-on-screen, warm teal background, bold white text",
                duration_seconds=5.0,
                prompt_text=(
                    f"Hook intro: bold white text on warm teal background. "
                    f"Quick cuts, high energy. Text: '{topic} in 10 seconds' appears with typewriter effect."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="tiktok",
                purpose="main_content",
                dimensions="1080×1920",
                style_reference="talking head or text overlay, calm teal tones, soft ambient music",
                duration_seconds=25.0,
                prompt_text=(
                    f"Talking head or text-on-screen demonstration of {topic.lower()}. "
                    f"Warm lighting, calm teal color scheme, soft piano background."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="tiktok",
                purpose="end_card_cta",
                dimensions="1080×1920",
                style_reference="brand end card, dark teal, logo bottom-right",
                duration_seconds=5.0,
                prompt_text=(
                    "End card: dark teal background with technique summary, "
                    "'Follow for more' text, brand logo bottom-right corner."
                ),
            ),
        ]
