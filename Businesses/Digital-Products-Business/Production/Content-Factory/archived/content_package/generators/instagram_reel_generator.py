"""
Instagram Reel Generator — short-form vertical video content.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class InstagramReelGenerator(PlatformGenerator):
    platform = PlatformType.INSTAGRAM_REEL
    platform_key = "instagram_reel"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"POV: You just discovered {topic.lower()} for anxiety relief 🧠"

    def _get_content_type(self) -> str:
        return "reel"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"{hook}\n\n{core_message[:150]}\n\n"
            f"🔥 Try this right now — it takes 10 seconds.\n\n"
            f"#AnxietyRelief #CalmMind #{topic.replace(' ', '')} "
            f"#MentalHealth #Mindfulness #SelfCare #AnxietySupport "
            f"#CalmTechnique #Breathwork #StressRelief"
        )

    def _build_hashtags(self, topic: str) -> list[str]:
        tag = topic.replace(" ", "")
        return [
            "AnxietyRelief", "CalmMind", tag, "MentalHealth",
            "Mindfulness", "SelfCare", "AnxietySupport",
            "CalmTechnique", "Breathwork", "StressRelief",
        ]

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return [
            MediaAssetPrompt(
                asset_type="video",
                platform="instagram_reel",
                purpose="hook_and_intro",
                dimensions="1080×1920",
                style_reference="fast-paced, bold text on screen, warm teal background",
                duration_seconds=5.0,
                prompt_text=(
                    f"Reel hook: bold white text on warm teal background. "
                    f"Quick cuts showing '{topic}' technique preview. High energy intro."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="instagram_reel",
                purpose="main_content",
                dimensions="1080×1920",
                style_reference="talking head or text overlay, calm teal tones, soft music",
                duration_seconds=20.0,
                prompt_text=(
                    f"Reel content: demonstrate {topic.lower()} step-by-step. "
                    f"Text overlays for each step. Warm teal + off-white colors. Trendy audio."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="instagram_reel",
                purpose="end_card_cta",
                dimensions="1080×1920",
                style_reference="brand end card, dark teal, logo bottom-right",
                duration_seconds=5.0,
                prompt_text=(
                    "Reel end card: dark teal background with technique summary, "
                    "'Follow @thecalmmindz' text, brand logo bottom-right corner."
                ),
            ),
        ]
