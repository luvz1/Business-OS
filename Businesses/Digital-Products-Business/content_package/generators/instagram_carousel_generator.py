"""
Instagram Carousel Generator — multi-slide swipeable how-to content.
"""

from __future__ import annotations

from ..schema import PlatformType, MediaAssetPrompt
from .base import PlatformGenerator


class InstagramCarouselGenerator(PlatformGenerator):
    platform = PlatformType.INSTAGRAM_CAROUSEL
    platform_key = "instagram_carousel"

    def _get_fallback_hook(self, topic: str) -> str:
        return f"Your {topic.lower()} toolkit: step by step. 💫"

    def _get_content_type(self) -> str:
        return "carousel"

    def _build_body(self, hook: str, core_message: str, topic: str) -> str:
        return (
            f"{hook}\n\n{core_message}\n\n"
            f"✨ Step-by-step in the slides above. Save this post for your next anxious moment.\n\n"
            f"Slide 1: What is {topic}?\n"
            f"Slide 2: Why it works\n"
            f"Slide 3-6: Step-by-step guide\n"
            f"Slide 7: Pro tips\n"
            f"Slide 8: Your turn\n\n"
            f"Which technique works for you? Drop it in the comments."
        )

    def _build_media_requirements(self, topic: str) -> list[MediaAssetPrompt]:
        return [
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="title_slide",
                dimensions="1080×1350",
                style_reference="clean minimal, warm off-white, teal accent heading",
                prompt_text=f"Title slide: '{topic}' on warm off-white background, calm teal heading in serif font. Minimalist.",
            ),
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="problem_slide",
                dimensions="1080×1350",
                style_reference="relatable, warm, empathetic tone",
                prompt_text=f"Problem slide: name the struggle with {topic.lower()}. Warm off-white background, soft amber accent. One short line centered.",
            ),
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="science_slide",
                dimensions="1080×1350",
                style_reference="clean data visualization, teal + white",
                prompt_text="Science slide: one key fact. Clean layout, teal numbers, brief explanation. Brand colors.",
            ),
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="step_slides",
                dimensions="1080×1350",
                style_reference="step-by-step, numbered, teal accents",
                prompt_text=f"Step slide: numbered {topic.lower()} instruction. Calm teal number, short instruction. Clean sans-serif.",
            ),
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="step_slides",
                dimensions="1080×1350",
                style_reference="step-by-step, numbered, teal accents",
                prompt_text=f"Step slide: second technique step for {topic.lower()}. Numbered, calm design.",
            ),
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="step_slides",
                dimensions="1080×1350",
                style_reference="step-by-step, numbered, teal accents",
                prompt_text=f"Step slide: third technique step. Clean sans-serif instruction with teal accent number.",
            ),
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="tip_slide",
                dimensions="1080×1350",
                style_reference="tip box, warm amber accent, teal background detail",
                prompt_text=f"Pro tip slide: one advanced tip for {topic.lower()}. Amber accent box on off-white background.",
            ),
            MediaAssetPrompt(
                asset_type="carousel_slide",
                platform="instagram_carousel",
                purpose="cta_slide",
                dimensions="1080×1350",
                style_reference="brand CTA, dark teal background, white text",
                prompt_text="CTA slide: dark teal background, white 'Save this post' text, brand logo. Minimal.",
            ),
        ]
