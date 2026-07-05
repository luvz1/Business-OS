"""
Storyboard Creator — Third layer of the Creative Department.

Purpose:
    Takes a ScriptSequence (from the Script Writer) and produces a concrete
    shot-by-shot rendering plan. Each shot gets:
        - Exact frame dimensions (platform-dependent)
        - Background type and colors
        - Text content and font specs
        - Overlay elements (emoji, accent bars, logos)
        - Transition instructions
        - Palette/keyframe colors

    The output is a Storyboard — a list of ShotRenderSpec objects that
    the Production Planner turns into MediaAssetPrompt specs, or that
    the enhanced renderer renders directly.

Usage:
    from .storyboard import StoryboardCreator, ShotRenderSpec
    from .script import ScriptWriter

    writer = ScriptWriter()
    script = writer.write_from_brief(
        topic="Physiological Sigh",
        hook="Try this 30-second brain reset.",
        body="Double inhale, slow exhale...",
        cta="Follow for more techniques.",
        platform="tiktok",
    )

    creator = StoryboardCreator()
    storyboard = creator.create(script)
    for shot in storyboard:
        print(f"Shot {shot.shot_number}: {shot.background_type}")
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .script import ScriptSequence, ScriptShot
from .styles import VisualStyle, StyleTemplates


@dataclass
class ShotRenderSpec:
    """Complete rendering specification for a single shot.

    This is the lowest-level spec — it tells the renderer EXACTLY what
    to draw for one frame sequence.
    """

    shot_number: int
    duration_seconds: float
    section_type: str

    # Dimensions
    width: int = 1080
    height: int = 1920

    # Background
    background_type: str = "vertical_gradient"
    top_color: tuple[int, int, int] = (13, 27, 42)
    bottom_color: tuple[int, int, int] = (27, 53, 80)

    # Text
    text: str = ""
    text_placement: str = "center"
    text_animation: str = "fade_in"
    font_size: int = 54

    # Decoration
    show_accent_lines: bool = True
    show_emoji: bool = False
    emoji_char: str = ""
    show_section_label: bool = True

    # Transition
    transition: str = "crossfade"

    # Colors
    text_color: tuple[int, int, int] = (255, 255, 255)
    accent_color: tuple[int, int, int] = (100, 180, 255)
    shadow_color: tuple[int, int, int] = (0, 0, 0)

    # Output
    output_path: Optional[Path] = None

    def to_dict(self) -> dict:
        return {
            "shot_number": self.shot_number,
            "duration_seconds": self.duration_seconds,
            "section_type": self.section_type,
            "width": self.width,
            "height": self.height,
            "background_type": self.background_type,
            "text": self.text[:100],
            "text_placement": self.text_placement,
            "transition": self.transition,
        }


# ── Platform dimensions ───────────────────────────────────────────────

PLATFORM_DIMENSIONS: dict[str, tuple[int, int]] = {
    "tiktok": (1080, 1920),
    "instagram_reel": (1080, 1920),
    "youtube_short": (1080, 1920),
    "youtube_longform": (1920, 1080),
}

# ── Section-based palette assignment ──────────────────────────────────

SECTION_PALETTE_KEYS: dict[str, str] = {
    "hook": "brand",
    "body": "calm",
    "body_part_1": "calm",
    "body_part_2": "calm",
    "body_part_3": "brand",
    "body_part_4": "calm",
    "cta": "warm",
}

# ── Emoji per section type ────────────────────────────────────────────

SECTION_EMOJI: dict[str, str] = {
    "hook": "🧠",
    "body": "💡",
    "body_part_1": "📌",
    "body_part_2": "⚡",
    "body_part_3": "🔬",
    "body_part_4": "🎯",
    "cta": "👇",
}


class StoryboardCreator:
    """Translates ScriptSequence into concrete ShotRenderSpec list.

    This is the THIRD layer. Call AFTER ScriptWriter.
    Output feeds into ProductionPlanner (for MediaAssetPrompts)
    or directly into CreativeRenderer for MP4 generation.
    """

    def create(self, script: ScriptSequence) -> list[ShotRenderSpec]:
        """Create a complete storyboard from a script sequence.

        Args:
            script: ScriptSequence from ScriptWriter.write_script()

        Returns:
            List of ShotRenderSpec, one per shot.
        """
        dims = PLATFORM_DIMENSIONS.get(script.platform, (1080, 1920))
        w, h = dims

        # Get base style config
        style_config = StyleTemplates.get_config(script.style)

        storyboard: list[ShotRenderSpec] = []

        for shot in script.shots:
            # Determine background from style config
            bg_type = style_config["background"]
            text_placement = style_config["text_placement"]
            text_animation = self._resolve_animation(shot, style_config)

            # Determine palette for this section
            palette_name = SECTION_PALETTE_KEYS.get(shot.section_type, "calm")
            palette = self._get_palette_colors(palette_name)

            # Emoji logic
            show_emoji = style_config.get("emoji", True)
            emoji_char = SECTION_EMOJI.get(shot.section_type, "")

            # Font size by section
            font_size = self._font_size_for(shot.section_type, shot.text)

            spec = ShotRenderSpec(
                shot_number=shot.shot_number,
                duration_seconds=shot.duration_seconds,
                section_type=shot.section_type,
                width=w,
                height=h,
                background_type=bg_type,
                top_color=palette["top_bg"],
                bottom_color=palette["bottom_bg"],
                text=shot.text,
                text_placement=text_placement,
                text_animation=text_animation,
                font_size=font_size,
                show_accent_lines=style_config.get("decoration") != "minimal",
                show_emoji=show_emoji and shot.section_type == "hook",
                emoji_char=emoji_char if show_emoji else "",
                show_section_label=True,
                transition=shot.transition,
                text_color=palette["text"],
                accent_color=palette["accent"],
                shadow_color=palette.get("shadow", (0, 0, 0)),
            )
            storyboard.append(spec)

        return storyboard

    def _resolve_animation(self, shot: ScriptShot, style_config: dict) -> str:
        """Determine the text animation for a shot."""
        base = style_config.get("text_animation", "fade_in")
        # Hook shots get scale-in for impact
        if shot.section_type == "hook":
            return "scale_in"
        # CTA shots get fade-in
        if shot.section_type == "cta":
            return "fade_in"
        return base

    def _get_palette_colors(self, palette_name: str) -> dict:
        """Get RGB color tuple dict from palette name."""
        palettes = {
            "calm": {
                "top_bg": (13, 27, 42),
                "bottom_bg": (27, 53, 80),
                "text": (255, 255, 255),
                "accent": (100, 180, 255),
                "shadow": (0, 0, 0),
            },
            "warm": {
                "top_bg": (62, 38, 18),
                "bottom_bg": (92, 62, 38),
                "text": (255, 255, 255),
                "accent": (255, 200, 120),
                "shadow": (40, 20, 10),
            },
            "brand": {
                "top_bg": (10, 22, 42),
                "bottom_bg": (28, 52, 84),
                "text": (255, 255, 255),
                "accent": (72, 149, 239),
                "shadow": (0, 0, 0),
            },
            "dark": {
                "top_bg": (5, 5, 15),
                "bottom_bg": (20, 20, 40),
                "text": (230, 230, 240),
                "accent": (120, 120, 200),
                "shadow": (0, 0, 0),
            },
        }
        return palettes.get(palette_name, palettes["calm"])

    def _font_size_for(self, section_type: str, text: str) -> int:
        """Determine font size based on section type and text length."""
        if section_type in ("cta",):
            return 48
        if section_type == "hook":
            return 60 if len(text) < 60 else 52
        if len(text) > 120:
            return 44
        if len(text) > 80:
            return 48
        return 54

    def create_from_brief(self, topic: str, hook: str, body: str, cta: str,
                          platform: str = "tiktok",
                          core_message: str = "") -> list[ShotRenderSpec]:
        """Convenience: run full CreativeDirector + ScriptWriter + create."""
        from .director import CreativeDirector
        from .script import ScriptWriter

        director = CreativeDirector()
        decision = director.decide(topic, platform, core_message or body[:100])

        writer = ScriptWriter()
        script = writer.write_script(
            topic=topic,
            hooks=[hook],
            body=body,
            cta=cta,
            decision=decision,
        )

        return self.create(script)
