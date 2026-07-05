"""
Creative Director — The first decision layer in the Creative Department.

Purpose:
    Given a topic, audience, and platform, choose the optimal visual style
    for the video. This is the system's answer to:
        "Should this be talking head, animation, AI actor, UGC,
         motion graphics, or slideshow?"

    The Creative Director does NOT generate content. It SELECTS style.
    The Script Writer and Storyboard Creator execute the style choice.

Decision matrix:
    - Topic type (educational, technique_demo, science, personal_story)
    - Platform (TikTok, Instagram Reels, YouTube Shorts)
    - Audience segment (new, struggling, advanced)
    - Required production method (talking_head, animation, text_on_screen,
      motion_graphics, ugc_style, slideshow, ai_actor)
"""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Optional

from .styles import VisualStyle

logger = logging.getLogger(__name__)

# ── Style Selection Matrix ──────────────────────────────────────────────
# Maps (topic_category, platform) → recommended visual style

STYLE_MATRIX: dict[tuple[str, str], VisualStyle] = {
    # ── Educational / Science Explainer ──
    ("science", "tiktok"): VisualStyle.MOTION_GRAPHICS,
    ("science", "instagram_reel"): VisualStyle.MOTION_GRAPHICS,
    ("science", "youtube_short"): VisualStyle.TEXT_ON_SCREEN,
    ("science", "youtube_longform"): VisualStyle.TALKING_HEAD,

    # ── Technique Demo (breathing, grounding, etc.) ──
    ("technique_demo", "tiktok"): VisualStyle.TEXT_ON_SCREEN,
    ("technique_demo", "instagram_reel"): VisualStyle.SLIDESHOW,
    ("technique_demo", "youtube_short"): VisualStyle.TEXT_ON_SCREEN,
    ("technique_demo", "youtube_longform"): VisualStyle.TALKING_HEAD,

    # ── Personal Story / Relatable Content ──
    ("personal_story", "tiktok"): VisualStyle.TEXT_ON_SCREEN,
    ("personal_story", "instagram_reel"): VisualStyle.UGC_STYLE,
    ("personal_story", "youtube_short"): VisualStyle.TEXT_ON_SCREEN,

    # ── Hook-Driven / Viral Content ──
    ("hook", "tiktok"): VisualStyle.ANIMATED_TYPOGRAPHY,
    ("hook", "instagram_reel"): VisualStyle.SPLIT_SCREEN,
    ("hook", "youtube_short"): VisualStyle.ANIMATED_TYPOGRAPHY,

    # ── Authority / Credibility ──
    ("authority", "tiktok"): VisualStyle.TALKING_HEAD,
    ("authority", "instagram_reel"): VisualStyle.TALKING_HEAD,
    ("authority", "youtube_longform"): VisualStyle.TALKING_HEAD,

    # ── Step-by-Step Tutorial ──
    ("tutorial", "tiktok"): VisualStyle.SLIDESHOW,
    ("tutorial", "instagram_reel"): VisualStyle.SLIDESHOW,
    ("tutorial", "youtube_short"): VisualStyle.MOTION_GRAPHICS,
    ("tutorial", "youtube_longform"): VisualStyle.SPLIT_SCREEN,
}

# ── Platform-Specific Creative Strategies ──────────────────────────────

PLATFORM_STRATEGY: dict[str, dict] = {
    "tiktok": {
        "hook_seconds": 2,
        "max_duration_seconds": 60,
        "text_style": "bold, large, center-aligned",
        "transition_pace": "fast (every 2-4 seconds)",
        "music_vibe": "trending audio or lo-fi",
        "end_card_action": "follow + save",
        "notes": "First 2 seconds are critical. Text must be readable without sound. Vertical 9:16.",
    },
    "instagram_reel": {
        "hook_seconds": 3,
        "max_duration_seconds": 30,
        "text_style": "bold, medium-large, center-aligned with safe zone",
        "transition_pace": "moderate (every 3-5 seconds)",
        "music_vibe": "trending reel audio or ambient",
        "end_card_action": "follow + share",
        "notes": "Text must avoid bottom 15% (UI overlay). Vertical 9:16. Hashtag strategy in caption.",
    },
    "youtube_short": {
        "hook_seconds": 3,
        "max_duration_seconds": 60,
        "text_style": "bold, large, readable on mobile",
        "transition_pace": "moderate (every 3-6 seconds)",
        "music_vibe": "calm background or lo-fi",
        "end_card_action": "subscribe + like",
        "notes": "Title in first 40 chars for SEO. Vertical 9:16. Loop-friendly end card.",
    },
    "instagram_carousel": {
        "hook_seconds": None,
        "max_duration_seconds": None,
        "text_style": "clean, scannable, serif headings",
        "transition_pace": "scroll-based (user-controlled)",
        "music_vibe": None,
        "end_card_action": "save + share",
        "notes": "First slide is the hook. 4:5 portrait. 8 slide max. Brand-consistent throughout.",
    },
    "youtube_longform": {
        "hook_seconds": 15,
        "max_duration_seconds": 900,
        "text_style": "readable subtitles, clean lower-thirds",
        "transition_pace": "natural pacing",
        "music_vibe": "ambient throughout",
        "end_card_action": "subscribe + product link",
        "notes": "Horizontal 16:9. Chapters in description. Hook in first 15 seconds.",
    },
}


def _classify_topic(topic: str, core_message: str = "") -> str:
    """Classify a topic into one of the style-matrix categories.

    Uses keyword matching on the topic and optional core_message.
    """
    combined = f"{topic} {core_message}".lower()

    # Category classifiers (ordered most-specific first)
    classifiers = [
        ("technique_demo", ["breathe", "breathing", "sigh", "technique", "exercise",
                            "grounding", "5-4-3-2-1", "box breathing", "progressive",
                            "physiological", "stretch", "practice"]),
        ("science", ["science", "neuroscience", "research", "study", "brain",
                     "amygdala", "cortex", "neural", "cbt", "effect size"]),
        ("tutorial", ["step", "guide", "how to", "beginner", "complete",
                      "routine", "plan", "protocol", "printable"]),
        ("personal_story", ["story", "struggle", "experience", "i was", "my journey",
                            "suffered", "overcame", "what helped me"]),
        ("hook", ["stop", "try this", "right now", "worst mistake", "nobody tells",
                  "number one", "why you", "signal", "break", "trap"]),
        ("authority", ["research", "evidence", "proven", "study", "data",
                       "meta-analysis", "clinical"]),
    ]

    for category, keywords in classifiers:
        if any(kw in combined for kw in keywords):
            return category

    return "hook"  # default: hook-driven


def _get_production_method(style: VisualStyle) -> str:
    """Map a visual style to its production method description."""
    method_map = {
        VisualStyle.TEXT_ON_SCREEN: "pillow+moviepy gradient background with centered text overlays",
        VisualStyle.MOTION_GRAPHICS: "pillow+moviepy animated elements with transitions and motion",
        VisualStyle.SLIDESHOW: "pillow+moviepy sequential slides with crossfade transitions",
        VisualStyle.SPLIT_SCREEN: "pillow+moviepy split-frame with text left and visual right",
        VisualStyle.ANIMATED_TYPOGRAPHY: "pillow+moviepy bold typography with scale/fade animations",
        VisualStyle.TALKING_HEAD: "requires real video capture or AI actor (Higgsfield/B-roll)",
        VisualStyle.UGC_STYLE: "user-generated content aesthetic with hand-held camera feel",
        VisualStyle.AI_ACTOR: "requires Higgsfield or similar AI video generation MCP",
        VisualStyle.B_ROLL_DOCUMENTARY: "stock footage + text overlays + cinematic transitions",
        VisualStyle.AI_AVATAR: "Kie.ai or similar avatar generation service",
        VisualStyle.HYBRID: "mixed: talking head + B-roll + text + graphics compositing",
    }
    return method_map.get(style, "pillow+moviepy text-on-screen rendering")


def _get_palette_for_style(style: VisualStyle) -> str:
    """Map visual style to color palette name used by enhanced renderer."""
    palette_map = {
        VisualStyle.TEXT_ON_SCREEN: "calm",
        VisualStyle.MOTION_GRAPHICS: "brand",
        VisualStyle.SLIDESHOW: "warm",
        VisualStyle.SPLIT_SCREEN: "brand",
        VisualStyle.ANIMATED_TYPOGRAPHY: "dark",
        VisualStyle.TALKING_HEAD: "brand",
        VisualStyle.UGC_STYLE: "warm",
        VisualStyle.AI_ACTOR: "brand",
        VisualStyle.B_ROLL_DOCUMENTARY: "brand",
        VisualStyle.AI_AVATAR: "brand",
        VisualStyle.HYBRID: "calm",
    }
    return palette_map.get(style, "calm")


class CreativeDirector:
    """Selects visual style and creative strategy for a content brief.

    This is the FIRST decision layer in the Creative Department pipeline.
    Call this BEFORE generating scripts or storyboards.

    Usage:
        director = CreativeDirector()
        decision = director.decide(
            topic="Physiological Sigh",
            platform="tiktok",
            core_message="Reset your nervous system in 10 seconds",
        )
        print(decision.style)          # VisualStyle.TEXT_ON_SCREEN
        print(decision.production)     # "pillow+moviepy gradient..."
        print(decision.strategy)       # platform creative strategy dict
    """

    def __init__(self, brand_style_path: Optional[Path | str] = None):
        self._brand_style: dict = {}
        if brand_style_path:
            self._load_brand_style(brand_style_path)

    def _load_brand_style(self, path: Path | str) -> None:
        path = Path(path)
        if path.exists():
            self._brand_style = json.loads(path.read_text(encoding="utf-8"))
        else:
            logger.warning("Brand style not found: %s", path)

    def decide(self, topic: str, platform: str,
               core_message: str = "",
               audience: str = "new") -> "CreativeDecision":
        """Make a creative decision for the given content brief.

        Args:
            topic: Content topic (e.g., "Physiological Sigh")
            platform: Target platform (tiktok, instagram_reel, youtube_short, etc.)
            core_message: Optional one-sentence core message
            audience: "new", "struggling", or "advanced"

        Returns:
            CreativeDecision with style, production method, strategy, etc.
        """
        platform_key = self._resolve_platform_key(platform)
        category = _classify_topic(topic, core_message)
        style = self._select_style(category, platform_key)
        strategy = PLATFORM_STRATEGY.get(platform_key, {})
        production = _get_production_method(style)
        palette = _get_palette_for_style(style)

        return CreativeDecision(
            topic=topic,
            platform=platform_key,
            category=category,
            style=style,
            production_method=production,
            palette=palette,
            strategy=strategy,
            hook_seconds=strategy.get("hook_seconds", 3),
            max_duration=strategy.get("max_duration_seconds", 60),
            audience=audience,
        )

    def _resolve_platform_key(self, platform: str) -> str:
        """Normalize platform strings to known keys."""
        mapping = {
            "tiktok": "tiktok",
            "instagram": "instagram_reel",
            "instagram_reel": "instagram_reel",
            "instagram_carousel": "instagram_carousel",
            "youtube_short": "youtube_short",
            "youtube_longform": "youtube_longform",
            "youtube": "youtube_short",
        }
        return mapping.get(platform, platform)

    def _select_style(self, category: str, platform: str) -> VisualStyle:
        """Select visual style from matrix, with fallback."""
        style = STYLE_MATRIX.get((category, platform))
        if style:
            return style
        # Fallback: try category with generic
        style = STYLE_MATRIX.get((category, "tiktok"))
        if style:
            return style
        return VisualStyle.TEXT_ON_SCREEN


class CreativeDecision:
    """The output of the Creative Director's decision.

    This is passed to the Script Writer and downstream layers.
    """

    def __init__(self, topic: str, platform: str, category: str,
                 style: VisualStyle, production_method: str,
                 palette: str, strategy: dict,
                 hook_seconds: int, max_duration: int,
                 audience: str = "new"):
        self.topic = topic
        self.platform = platform
        self.category = category
        self.style = style
        self.production_method = production_method
        self.palette = palette
        self.strategy = strategy
        self.hook_seconds = hook_seconds
        self.max_duration = max_duration
        self.audience = audience

    @property
    def style_name(self) -> str:
        return self.style.value

    @property
    def is_ai_generated(self) -> bool:
        """True if this decision requires an external AI video generation service."""
        return self.style in (VisualStyle.TALKING_HEAD, VisualStyle.AI_ACTOR)

    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "platform": self.platform,
            "category": self.category,
            "style": self.style.value,
            "production_method": self.production_method,
            "palette": self.palette,
            "hook_seconds": self.hook_seconds,
            "max_duration": self.max_duration,
            "audience": self.audience,
            "is_ai_generated": self.is_ai_generated,
        }

    def __repr__(self) -> str:
        return (f"CreativeDecision("
                f"topic={self.topic!r}, platform={self.platform!r}, "
                f"style={self.style.value}, category={self.category!r})")
