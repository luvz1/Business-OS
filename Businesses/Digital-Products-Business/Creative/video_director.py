"""
Video Director Agent — LLM-powered production format selector.

Replaces the keyword-based CreativeDirector with an intelligent agent that:
    1. Uses the provider chain (NVIDIA → OpenRouter → Gemini) to decide
       among 9 production formats for each topic+platform+audience combo
    2. Falls back to the keyword-based CreativeDirector when no LLM is available
    3. Outputs a structured ProductionStrategy with confidence scores
    4. Provides format-specific asset requirements and production advice

9 Production Formats:
    Talking Head, AI Avatar, UGC Style, Animation, Motion Graphics,
    B-Roll Documentary, Slideshow, Text-on-Screen, Hybrid

Usage:
    from .video_director import VideoDirectorAgent, ProductionStrategy

    agent = VideoDirectorAgent()
    strategy = agent.decide(
        topic="Physiological Sigh Technique",
        platform="tiktok",
        content_type="educational",
        audience="beginners",
    )
    print(strategy.format_name)   # "text_on_screen"
    print(strategy.confidence)    # 0.92
    print(strategy.rationale)     # "Quick demonstration of a breathing..."
"""

from __future__ import annotations

import json
import logging
from dataclasses import dataclass, field
from typing import Optional

from .styles import VisualStyle
from .director import CreativeDirector, CreativeDecision
from .provider import call_llm_for_task, get_available_providers

logger = logging.getLogger(__name__)

# ── Production Format Definitions ──────────────────────────────────────

PRODUCTION_FORMATS = {
    "talking_head": {
        "label": "Talking Head",
        "visual_style": VisualStyle.TALKING_HEAD,
        "description": "Real person on camera presenting to audience",
        "assets_required": ["video_capture", "microphone", "lighting"],
        "external_services": [],
        "best_for": ["authority", "expertise", "personal_stories"],
        "platform_fit": {
            "youtube_longform": 10,
            "instagram_reel": 7,
            "tiktok": 5,
            "youtube_short": 6,
            "pinterest": 0,
        },
    },
    "ai_avatar": {
        "label": "AI Avatar",
        "visual_style": VisualStyle.AI_AVATAR,
        "description": "AI-generated digital avatar presenting content",
        "assets_required": ["avatar_script", "avatar_style_ref"],
        "external_services": ["kie.ai"],
        "best_for": ["faceless_channels", "scalable_content", "no_camera"],
        "platform_fit": {
            "youtube_longform": 6,
            "instagram_reel": 7,
            "tiktok": 8,
            "youtube_short": 9,
            "pinterest": 0,
        },
    },
    "ugc_style": {
        "label": "UGC Style",
        "visual_style": VisualStyle.UGC_STYLE,
        "description": "User-generated content aesthetic — hand-held, casual",
        "assets_required": ["stock_footage", "casual_text_overlays"],
        "external_services": [],
        "best_for": ["relatable", "authentic", "testimonials"],
        "platform_fit": {
            "youtube_longform": 4,
            "instagram_reel": 9,
            "tiktok": 10,
            "youtube_short": 7,
            "pinterest": 0,
        },
    },
    "animation": {
        "label": "Animation",
        "visual_style": VisualStyle.MOTION_GRAPHICS,
        "description": "Animated illustrations and motion graphics",
        "assets_required": ["motion_graphics", "illustrations"],
        "external_services": [],
        "best_for": ["explainer", "complex_concepts", "visual_learning"],
        "platform_fit": {
            "youtube_longform": 7,
            "instagram_reel": 8,
            "tiktok": 7,
            "youtube_short": 9,
            "pinterest": 0,
        },
    },
    "motion_graphics": {
        "label": "Motion Graphics",
        "visual_style": VisualStyle.MOTION_GRAPHICS,
        "description": "Charts, diagrams, data visualization with animated elements",
        "assets_required": ["data_assets", "charts"],
        "external_services": [],
        "best_for": ["science", "statistics", "comparisons", "data"],
        "platform_fit": {
            "youtube_longform": 8,
            "instagram_reel": 7,
            "tiktok": 6,
            "youtube_short": 8,
            "pinterest": 5,
        },
    },
    "b_roll_documentary": {
        "label": "B-Roll Documentary",
        "visual_style": VisualStyle.B_ROLL_DOCUMENTARY,
        "description": "Narrative documentary with footage + voiceover + text",
        "assets_required": ["stock_footage", "archival_clips", "voiceover"],
        "external_services": [],
        "best_for": ["storytelling", "case_studies", "narrative"],
        "platform_fit": {
            "youtube_longform": 10,
            "instagram_reel": 6,
            "tiktok": 4,
            "youtube_short": 7,
            "pinterest": 0,
        },
    },
    "slideshow": {
        "label": "Slideshow",
        "visual_style": VisualStyle.SLIDESHOW,
        "description": "Sequential slides with one idea per slide",
        "assets_required": ["images", "screenshots", "graphics"],
        "external_services": [],
        "best_for": ["tutorials", "step_by_step", "listicles"],
        "platform_fit": {
            "youtube_longform": 4,
            "instagram_reel": 5,
            "tiktok": 5,
            "youtube_short": 5,
            "pinterest": 10,
        },
    },
    "text_on_screen": {
        "label": "Text-on-Screen",
        "visual_style": VisualStyle.TEXT_ON_SCREEN,
        "description": "Centered text on gradient background",
        "assets_required": [],
        "external_services": [],
        "best_for": ["hooks", "quick_tips", "quotes", "technique_demos"],
        "platform_fit": {
            "youtube_longform": 2,
            "instagram_reel": 6,
            "tiktok": 9,
            "youtube_short": 7,
            "pinterest": 3,
        },
    },
    "hybrid": {
        "label": "Hybrid",
        "visual_style": VisualStyle.HYBRID,
        "description": "Mixed production: talking head + B-roll + text + graphics",
        "assets_required": ["multiple_types"],
        "external_services": [],
        "best_for": ["deep_dives", "comprehensive", "high_production"],
        "platform_fit": {
            "youtube_longform": 9,
            "instagram_reel": 5,
            "tiktok": 3,
            "youtube_short": 4,
            "pinterest": 0,
        },
    },
}


@dataclass
class ProductionStrategy:
    """Structured output from the Video Director Agent."""

    format_name: str
    """Selected format key (e.g., 'text_on_screen', 'ugc_style')"""

    visual_style: VisualStyle
    """The corresponding VisualStyle enum"""

    confidence: float
    """Confidence score 0.0-1.0"""

    rationale: str
    """Why this format was selected"""

    assets_summary: list[str]
    """What assets are needed for this format"""

    alternative_formats: list[str] = field(default_factory=list)
    """Other viable formats, ordered by suitability"""

    production_notes: str = ""
    """Additional production advice"""

    is_llm_decided: bool = False
    """Whether the LLM made this decision (False = fallback to keyword)"""

    def to_dict(self) -> dict:
        return {
            "format_name": self.format_name,
            "visual_style": self.visual_style.value,
            "confidence": self.confidence,
            "rationale": self.rationale,
            "assets_summary": self.assets_summary,
            "alternative_formats": self.alternative_formats,
            "production_notes": self.production_notes,
            "is_llm_decided": self.is_llm_decided,
        }


# ── LLM Prompt Template ───────────────────────────────────────────────

_FORMAT_SELECTION_PROMPT = """You are a Video Director choosing a production format for a social media video.

CONTEXT:
- Topic: {topic}
- Platform: {platform}
- Content Type: {content_type}
- Target Audience: {audience}
- Core Message: {core_message}

AVAILABLE FORMATS:
{format_options}

RULES:
1. Choose the SINGLE best format for this combination
2. Consider the platform's audience and typical content style
3. Consider the topic type (educational, entertaining, technical, etc.)
4. Consider what assets are realistically available
5. When in doubt, prefer simpler formats over complex ones

RESPOND WITH VALID JSON ONLY:
{{
    "format": "format_key",
    "confidence": 0.0-1.0,
    "rationale": "2-3 sentence explanation",
    "alternative_formats": ["format_key_2", "format_key_3"],
    "production_notes": "specific production advice for this format on this platform"
}}

Do NOT include markdown fences or any other text — return ONLY the JSON object."""


def _build_format_options() -> str:
    """Build the available formats section for the prompt."""
    lines = []
    for key, fmt in PRODUCTION_FORMATS.items():
        fit_score = fmt.get("platform_fit", {}).get("tiktok", 5)
        lines.append(
            f'- {key}: {fmt["label"]} — {fmt["description"]}. '
            f'Best for: {", ".join(fmt["best_for"])}. '
            f'Assets needed: {", ".join(fmt["assets_required"]) or "none"}'
        )
    return "\n".join(lines)


class VideoDirectorAgent:
    """LLM-powered agent that selects the optimal production format.

    Uses the provider chain (NVIDIA → OpenRouter → Gemini) to decide
    among 9 production formats. Falls back to the keyword-based
    CreativeDirector when no LLM is available.
    """

    def __init__(self):
        self._fallback_director = CreativeDirector()
        self._format_options = _build_format_options()

    def decide(
        self,
        topic: str,
        platform: str,
        content_type: str = "educational",
        audience: str = "new",
        core_message: str = "",
        force_llm: bool = False,
    ) -> ProductionStrategy:
        """Select the best production format for the content.

        Args:
            topic: Content topic (e.g., "Physiological Sigh")
            platform: Target platform (tiktok, instagram_reel, youtube_short, etc.)
            content_type: Type of content (educational, entertaining, technical, etc.)
            audience: Target audience segment (new, struggling, advanced)
            core_message: Optional core message / hook
            force_llm: If True, only use LLM (no fallback)

        Returns:
            ProductionStrategy with format selection, confidence, and rationale
        """
        # Try LLM-powered decision first
        if get_available_providers() or force_llm:
            llm_strategy = self._decide_with_llm(
                topic=topic,
                platform=platform,
                content_type=content_type,
                audience=audience,
                core_message=core_message,
            )
            if llm_strategy is not None:
                logger.info(
                    "Video Director (LLM): %s for %s on %s (conf=%.2f)",
                    llm_strategy.format_name, topic, platform, llm_strategy.confidence,
                )
                return llm_strategy

        # Fallback: use keyword-based CreativeDirector
        logger.info("Video Director: falling back to keyword-based director for %s", topic)
        decision = self._fallback_director.decide(
            topic=topic,
            platform=platform,
            core_message=core_message,
            audience=audience,
        )

        # Map CreativeDecision visual style to format name
        format_name = self._style_to_format(decision.style)
        fmt = PRODUCTION_FORMATS.get(format_name, PRODUCTION_FORMATS["text_on_screen"])

        return ProductionStrategy(
            format_name=format_name,
            visual_style=decision.style,
            confidence=0.6,  # Moderate confidence for rule-based
            rationale=f"Keyword classification '{decision.category}' matched to {decision.style.value}",
            assets_summary=fmt["assets_required"],
            alternative_formats=self._get_alternatives(format_name),
            production_notes=f"Platform: {platform}, Duration: {decision.max_duration}s",
            is_llm_decided=False,
        )

    def _decide_with_llm(
        self,
        topic: str,
        platform: str,
        content_type: str,
        audience: str,
        core_message: str,
    ) -> ProductionStrategy | None:
        """Try to get an LLM-powered format decision."""
        prompt = _FORMAT_SELECTION_PROMPT.format(
            topic=topic,
            platform=platform,
            content_type=content_type,
            audience=audience,
            core_message=core_message or topic,
            format_options=self._format_options,
        )

        response = call_llm_for_task(
            prompt=prompt,
            task="strategy",
            temperature=0.3,
            max_tokens=1024,
        )

        if not response:
            return None

        # Parse JSON response
        try:
            data = self._extract_json(response)
            if not data:
                return None

            format_name = data.get("format", "text_on_screen")
            if format_name not in PRODUCTION_FORMATS:
                logger.warning(
                    "LLM returned unknown format %s, falling back", format_name
                )
                return None

            fmt = PRODUCTION_FORMATS[format_name]
            return ProductionStrategy(
                format_name=format_name,
                visual_style=fmt["visual_style"],
                confidence=min(max(float(data.get("confidence", 0.7)), 0.0), 1.0),
                rationale=data.get("rationale", "LLM-selected format"),
                assets_summary=fmt["assets_required"],
                alternative_formats=data.get("alternative_formats", []),
                production_notes=data.get("production_notes", ""),
                is_llm_decided=True,
            )
        except (json.JSONDecodeError, KeyError, ValueError, TypeError) as exc:
            logger.warning("Failed to parse LLM response: %s", exc)
            return None

    def _extract_json(self, text: str) -> dict | None:
        """Extract JSON object from response text."""
        text = text.strip()
        # Strip markdown fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[-1]
            text = text.rsplit("```", 1)[0]
            text = text.strip()

        # Find first { and last }
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            text = text[start : end + 1]

        return json.loads(text)

    def _style_to_format(self, style: VisualStyle) -> str:
        """Map a VisualStyle back to a format key."""
        style_format_map = {
            VisualStyle.TEXT_ON_SCREEN: "text_on_screen",
            VisualStyle.MOTION_GRAPHICS: "motion_graphics",
            VisualStyle.SLIDESHOW: "slideshow",
            VisualStyle.SPLIT_SCREEN: "motion_graphics",
            VisualStyle.ANIMATED_TYPOGRAPHY: "text_on_screen",
            VisualStyle.TALKING_HEAD: "talking_head",
            VisualStyle.UGC_STYLE: "ugc_style",
            VisualStyle.AI_ACTOR: "ai_avatar",
            VisualStyle.B_ROLL_DOCUMENTARY: "b_roll_documentary",
            VisualStyle.AI_AVATAR: "ai_avatar",
            VisualStyle.HYBRID: "hybrid",
        }
        return style_format_map.get(style, "text_on_screen")

    def _get_alternatives(self, format_name: str) -> list[str]:
        """Get alternative format suggestions."""
        all_formats = list(PRODUCTION_FORMATS.keys())
        alternatives = [f for f in all_formats if f != format_name]
        return alternatives[:3]
