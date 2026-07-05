"""
Visual Style Definitions — Templates that the enhanced renderer uses to
produce platform-native video with brand-consistent design.

Each style maps to a rendering template in renderer.py that controls:
    - Background composition (gradient, solid, image, animated)
    - Text placement and animation (center, lower-third, split)
    - Decorative elements (accent lines, emoji, brand marks)
    - Transition behavior (crossfade, slide, scale)
    - Color palette (from brand_style.json or built-in)

Usage:
    from .styles import VisualStyle, StyleTemplates

    # Get a template configuration dict
    config = StyleTemplates.get_config(VisualStyle.TEXT_ON_SCREEN)
    print(config["background"])  # "vertical_gradient"
"""

from __future__ import annotations

from enum import Enum


class VisualStyle(Enum):
    """All visual styles the Creative Department can produce.

    Each style represents a distinct visual approach for video content.
    The Creative Director selects one per topic+platform+audience combo.
    """

    TEXT_ON_SCREEN = "text_on_screen"
    """Centered text on gradient background. Current default renderer style.
    Best for: hooks, technique demos, quick tips."""

    MOTION_GRAPHICS = "motion_graphics"
    """Animated elements with key numbers, diagrams, and transitions.
    Best for: science explanations, data, authority content."""

    SLIDESHOW = "slideshow"
    """Sequential slides with crossfade. One idea per slide.
    Best for: step-by-step tutorials, listicles, carousels."""

    SPLIT_SCREEN = "split_screen"
    """Left half text, right half visual/animation or B-roll area.
    Best for: educational content, comparisons, demonstrations."""

    ANIMATED_TYPOGRAPHY = "animated_typography"
    """Bold, large typography with scale/fade animations. Minimal backgrounds.
    Best for: viral hooks, quotable content, high-impact messages."""

    TALKING_HEAD = "talking_head"
    """Real person on camera with text overlays and B-roll.
    Requires: real video capture or AI actor MCP."""

    UGC_STYLE = "ugc_style"
    """User-generated content aesthetic — hand-held camera feel with casual text.
    Requires: real video capture or stock footage."""

    AI_ACTOR = "ai_actor"
    """AI-generated human presenter reading script.
    Requires: Higgsfield or similar AI video generation MCP."""

    B_ROLL_DOCUMENTARY = "b_roll_documentary"
    """Narrative documentary style with footage + voiceover text.
    Uses: stock footage, archival clips, text overlays, cinematic transitions.
    Best for: storytelling, case studies, narrative content."""

    AI_AVATAR = "ai_avatar"
    """AI-generated digital avatar presenting content.
    Uses: Kie.ai or similar avatar generation service.
    Best for: scalable talking-head content, faceless channels."""

    HYBRID = "hybrid"
    """Mixed production: talking head + B-roll + text overlays + graphics.
    Uses: combination of all available formats and assets.
    Best for: comprehensive deep dives, high-production-value content."""


# ── Style Template Configurations ─────────────────────────────────────


class StyleTemplates:
    """Template configurations for each visual style.

    Each config dict controls how the enhanced renderer constructs frames
    and transitions for that style.
    """

    @staticmethod
    def get_config(style: VisualStyle) -> dict:
        """Get the rendering template config for a visual style."""
        configs = {
            VisualStyle.TEXT_ON_SCREEN: {
                "background": "vertical_gradient",
                "text_placement": "center",
                "text_animation": "fade_in",
                "decoration": "accent_lines",
                "emoji": True,
                "transition": "crossfade",
                "colors": {
                    "top_bg": (13, 27, 42),
                    "bottom_bg": (27, 53, 80),
                    "text": (255, 255, 255),
                    "accent": (100, 180, 255),
                    "shadow": (0, 0, 0),
                },
            },
            VisualStyle.MOTION_GRAPHICS: {
                "background": "animated_bars",
                "text_placement": "center_with_key",
                "text_animation": "scale_in",
                "decoration": "key_numbers",
                "emoji": False,
                "transition": "slide_left",
                "colors": {
                    "top_bg": (10, 22, 42),
                    "bottom_bg": (28, 52, 84),
                    "text": (255, 255, 255),
                    "accent": (72, 149, 239),
                    "shadow": (0, 0, 0),
                    "key_number": (72, 149, 239),
                },
            },
            VisualStyle.SLIDESHOW: {
                "background": "solid_center",
                "text_placement": "centered_card",
                "text_animation": "slide_up",
                "decoration": "card_border",
                "emoji": True,
                "transition": "crossfade",
                "colors": {
                    "top_bg": (62, 38, 18),
                    "bottom_bg": (92, 62, 38),
                    "text": (255, 255, 255),
                    "accent": (255, 200, 120),
                    "shadow": (40, 20, 10),
                },
            },
            VisualStyle.SPLIT_SCREEN: {
                "background": "split_gradient",
                "text_placement": "left_third",
                "text_animation": "fade_in_right",
                "decoration": "divider_line",
                "emoji": False,
                "transition": "crossfade",
                "colors": {
                    "top_bg": (10, 22, 42),
                    "bottom_bg": (28, 52, 84),
                    "text": (255, 255, 255),
                    "accent": (72, 149, 239),
                    "shadow": (0, 0, 0),
                },
            },
            VisualStyle.ANIMATED_TYPOGRAPHY: {
                "background": "solid_dark",
                "text_placement": "center_massive",
                "text_animation": "scale_in_bounce",
                "decoration": "minimal",
                "emoji": False,
                "transition": "scale_fade",
                "colors": {
                    "top_bg": (5, 5, 15),
                    "bottom_bg": (20, 20, 40),
                    "text": (230, 230, 240),
                    "accent": (120, 120, 200),
                    "shadow": (0, 0, 0),
                },
            },
            VisualStyle.B_ROLL_DOCUMENTARY: {
                "background": "vertical_gradient",
                "text_placement": "center",
                "text_animation": "fade_in",
                "decoration": "accent_lines",
                "emoji": False,
                "transition": "crossfade",
                "colors": {
                    "top_bg": (20, 15, 10),
                    "bottom_bg": (40, 30, 25),
                    "text": (240, 235, 225),
                    "accent": (200, 180, 150),
                    "shadow": (10, 8, 5),
                },
            },
            VisualStyle.AI_AVATAR: {
                "background": "vertical_gradient",
                "text_placement": "center",
                "text_animation": "fade_in",
                "decoration": "minimal",
                "emoji": True,
                "transition": "crossfade",
                "colors": {
                    "top_bg": (10, 22, 42),
                    "bottom_bg": (28, 52, 84),
                    "text": (255, 255, 255),
                    "accent": (72, 149, 239),
                    "shadow": (0, 0, 0),
                },
            },
            VisualStyle.HYBRID: {
                "background": "vertical_gradient",
                "text_placement": "center",
                "text_animation": "fade_in",
                "decoration": "accent_lines",
                "emoji": True,
                "transition": "crossfade",
                "colors": {
                    "top_bg": (13, 27, 42),
                    "bottom_bg": (27, 53, 80),
                    "text": (255, 255, 255),
                    "accent": (100, 180, 255),
                    "shadow": (0, 0, 0),
                },
            },
        }
        return configs.get(style, configs[VisualStyle.TEXT_ON_SCREEN])

    @staticmethod
    def get_palette(style: VisualStyle) -> str:
        """Get the palette name for a style (maps to SECTION_PALETTES)."""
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
