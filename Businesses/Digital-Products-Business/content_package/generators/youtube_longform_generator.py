"""
YouTube Longform Generator — full-length video with timestamps and SEO title.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class YouTubeLongformGenerator(PlatformGenerator):
    platform = PlatformType.YOUTUBE_LONGFORM
    platform_key = "youtube_longform"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"The Complete Guide to {topic}: Science, Practice, and Results"

    def _get_content_type(self) -> str:
        return "video"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"In this video, we're diving deep into {topic.lower()} — "
            f"what the science says, exactly how to do it, and when it works best.\n\n"
            f"{core_message}\n\n"
            f"📌 Timestamps:\n"
            f"0:00 — What we're covering\n"
            f"1:30 — The science behind {topic.lower()}\n"
            f"4:00 — Step-by-step tutorial\n"
            f"8:00 — Common mistakes\n"
            f"10:00 — When to use this technique\n"
            f"12:00 — Summary & next steps"
        )

    def _build_seo_title(self, hook: str, topic: str) -> str:
        base = hook[:60].rstrip(".!")
        return f"{base} | {topic} Anxiety Relief"

    def _build_seo_description(self, core_message: str) -> str:
        return core_message[:500]

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return [
            MediaAssetPrompt(
                asset_type="video",
                platform="youtube_longform",
                purpose="longform_intro",
                dimensions="1920×1080",
                style_reference="cinematic, warm lighting, talking head or B-roll",
                duration_seconds=30.0,
                prompt_text=(
                    f"Video intro: 16:9 horizontal. Warm lighting, calm environment. "
                    f"Talking head introducing {topic.lower()}. Hook viewer in first 15 seconds."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="youtube_longform",
                purpose="longform_explanation",
                dimensions="1920×1080",
                style_reference="educational graphics, brain diagrams, calm narration",
                duration_seconds=300.0,
                prompt_text=(
                    f"Educational segment: clean graphics showing the science behind {topic.lower()}. "
                    f"Brain/nervous system diagrams on teal background. Calm narration. Key terms appear as text overlays."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="youtube_longform",
                purpose="longform_demo",
                dimensions="1920×1080",
                style_reference="step-by-step demonstration, on-screen timer",
                duration_seconds=180.0,
                prompt_text=(
                    f"Technique demonstration: show {topic.lower()} step-by-step with on-screen timer. "
                    f"Calm demo, clear instructions. Warm lighting."
                ),
            ),
            MediaAssetPrompt(
                asset_type="video",
                platform="youtube_longform",
                purpose="longform_end_card",
                dimensions="1920×1080",
                style_reference="brand end screen, subscribe + product link",
                duration_seconds=20.0,
                prompt_text=(
                    "End screen: dark teal with subscribe button, video suggestions, "
                    "product link overlay. Brand logo. 'Subscribe for more anxiety relief techniques.'"
                ),
            ),
        ]
