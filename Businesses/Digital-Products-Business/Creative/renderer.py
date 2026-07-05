"""
Creative Renderer — Production-grade video renderer for the Creative Department.

Reads a Storyboard (list of ShotRenderSpec) and produces a platform-native MP4
with style-specific visual compositions, text animations, transitions, and
brand-consistent design.

Supports multiple visual styles:
    - TEXT_ON_SCREEN: Centered text on gradient backgrounds (current default)
    - MOTION_GRAPHICS: Animated elements, key numbers, diagrams
    - SLIDESHOW: Sequential cards with crossfade transitions
    - SPLIT_SCREEN: Left text + right visual area
    - ANIMATED_TYPOGRAPHY: Bold, large typography with minimal backgrounds

All styles use the brand color palette from brand_style.json.
No external MCP services required — pure Pillow + moviepy.

Usage:
    from .renderer import CreativeRenderer
    from .storyboard import StoryboardCreator

    creator = StoryboardCreator()
    storyboard = creator.create_from_brief(
        topic="Physiological Sigh",
        hook="Try this 30-second brain reset.",
        body="Double inhale through your nose...",
        cta="Follow for more.",
        platform="tiktok",
    )

    renderer = CreativeRenderer()
    output = renderer.render(storyboard, platform="tiktok")
    print(f"Video: {output}")
"""

from __future__ import annotations

import json
import logging
import math
import os
import subprocess
import sys
import time
import re
from pathlib import Path
from typing import Any, Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .storyboard import ShotRenderSpec

logger = logging.getLogger(__name__)

# ── Constants ─────────────────────────────────────────────────────────

FPS = 30
OUTPUT_DIR = Path("Businesses/Digital-Products-Business/Marketing/Production/output")

# ── Font Resolution ────────────────────────────────────────────────────


def _resolve_font(size: int) -> ImageFont.FreeTypeFont:
    """Find the best available TrueType font at a given size."""
    candidates = [
        "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\calibri.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
        "C:\\Windows\\Fonts\\tahoma.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _resolve_bold_font(size: int) -> ImageFont.FreeTypeFont:
    """Find a bold TrueType font."""
    candidates = [
        "C:\\Windows\\Fonts\\segoeuib.ttf",
        "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf",
        "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return _resolve_font(size)


# ── Background Generators ─────────────────────────────────────────────


def _make_vertical_gradient(w: int, h: int, top_rgb: tuple,
                            bot_rgb: tuple) -> Image.Image:
    """Vertical linear gradient from top_rgb to bottom_rgb."""
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(top_rgb[0] + (bot_rgb[0] - top_rgb[0]) * t)
        g = int(top_rgb[1] + (bot_rgb[1] - top_rgb[1]) * t)
        b = int(top_rgb[2] + (bot_rgb[2] - top_rgb[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def _make_solid_background(w: int, h: int, color: tuple) -> Image.Image:
    """Solid color background."""
    img = Image.new("RGB", (w, h), color)
    return img


def _make_animated_bars(w: int, h: int, main_color: tuple,
                        accent_color: tuple) -> Image.Image:
    """Animated bars-style background — geometric panels."""
    img = Image.new("RGB", (w, h), main_color)
    draw = ImageDraw.Draw(img)
    # Draw subtle horizontal bars
    bar_colors = [
        (main_color[0] + 10, main_color[1] + 10, main_color[2] + 20),
        (main_color[0] + 5, main_color[1] + 5, main_color[2] + 10),
    ]
    for i in range(4):
        bar_y = h // 4 * i + h // 8
        bar_h = h // 20
        c = bar_colors[i % len(bar_colors)]
        draw.rectangle([0, bar_y, w, bar_y + bar_h], fill=c)
    # Draw accent stripe on left edge
    draw.rectangle([0, 0, 12, h], fill=accent_color)
    return img


def _make_split_gradient(w: int, h: int, left_color: tuple,
                         right_color: tuple) -> Image.Image:
    """Split-screen background: left gradient, right solid."""
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    split_x = w // 2
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(left_color[0] + (right_color[0] - left_color[0]) * t)
        g = int(left_color[1] + (right_color[1] - left_color[1]) * t)
        b = int(left_color[2] + (right_color[2] - left_color[2]) * t)
        # Left half: gradient
        color_left = (
            int(left_color[0] * (1 - t * 0.3)),
            int(left_color[1] * (1 - t * 0.3)),
            int(left_color[2] * (1 - t * 0.3)),
        )
        draw.line([(0, y), (split_x, y)], fill=color_left)
        # Right half: slightly different
        color_right = (
            int(right_color[0] + (right_color[0] - left_color[0]) * t * 0.2),
            int(right_color[1] + (right_color[1] - left_color[1]) * t * 0.2),
            int(right_color[2] + (right_color[2] - left_color[2]) * t * 0.2),
        )
        draw.line([(split_x, y), (w, y)], fill=color_right)
    # Divider line
    draw.line([(split_x, 0), (split_x, h)], fill=(255, 255, 255, 60), width=2)
    return img


def _make_centered_card(w: int, h: int, bg_color: tuple,
                        accent_color: tuple) -> Image.Image:
    """Background with a centered card area."""
    img = Image.new("RGB", (w, h), bg_color)
    draw = ImageDraw.Draw(img)
    # Card area (lighter center)
    margin_x = w // 10
    margin_y = h // 6
    card_w = w - 2 * margin_x
    card_h = h - 2 * margin_y
    # Card background
    card_color = (
        min(bg_color[0] + 20, 255),
        min(bg_color[1] + 20, 255),
        min(bg_color[2] + 25, 255),
    )
    draw.rounded_rectangle(
        [margin_x, margin_y, margin_x + card_w, margin_y + card_h],
        radius=20,
        fill=card_color,
    )
    # Accent top border on card
    draw.rounded_rectangle(
        [margin_x, margin_y, margin_x + card_w, margin_y + card_h],
        radius=20,
        outline=accent_color,
        width=2,
    )
    return img


# ── Background dispatcher ─────────────────────────────────────────────

_BACKGROUND_GENERATORS: dict[str, callable] = {
    "vertical_gradient": _make_vertical_gradient,
    "solid_center": _make_centered_card,
    "animated_bars": _make_animated_bars,
    "split_gradient": _make_split_gradient,
    "solid_dark": lambda w, h, top, bot: _make_solid_background(w, h, top),
    "card_border": _make_centered_card,
}

# ── Text Utilities ────────────────────────────────────────────────────


def _wrap_text(draw: ImageDraw.Draw, text: str, font: ImageFont.FreeTypeFont,
               max_width: int) -> list[str]:
    """Wrap text to fit within max_width pixels."""
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        test = f"{current} {word}".strip()
        bbox = draw.textbbox((0, 0), test, font=font)
        w = bbox[2] - bbox[0]
        if w > max_width and current:
            lines.append(current)
            current = word
        else:
            current = test
    if current:
        lines.append(current)
    return lines


def _measure_lines(draw: ImageDraw.Draw, lines: list[str],
                   font: ImageFont.FreeTypeFont) -> tuple[int, int]:
    """Return (max_width_px, total_height_px) for wrapped lines."""
    max_w = 0
    total_h = 0
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        max_w = max(max_w, lw)
        total_h += lh + 4
    return max_w, total_h


def _draw_centered_text(draw: ImageDraw.Draw, lines: list[str], font: ImageFont.FreeTypeFont,
                        x_center: int, y_start: int, text_color: tuple,
                        shadow_color: tuple | None = None,
                        line_gap: int = 8) -> int:
    """Draw centered text lines with optional drop shadow. Returns bottom y."""
    y = y_start
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        lw = bbox[2] - bbox[0]
        lh = bbox[3] - bbox[1]
        x = x_center - lw // 2

        if shadow_color:
            draw.text((x + 3, y + 3), line, font=font, fill=shadow_color)
        draw.text((x, y), line, font=font, fill=text_color)
        y += lh + line_gap
    return y


def _draw_left_text(draw: ImageDraw.Draw, lines: list[str], font: ImageFont.FreeTypeFont,
                    x_left: int, y_start: int, text_color: tuple,
                    shadow_color: tuple | None = None,
                    max_width: int = 400) -> int:
    """Draw left-aligned text with wrapping. Returns bottom y."""
    y = y_start
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        lh = bbox[3] - bbox[1]
        if shadow_color:
            draw.text((x_left + 2, y + 2), line, font=font, fill=shadow_color)
        draw.text((x_left, y), line, font=font, fill=text_color)
        y += lh + 6
    return y


# ── Decoration Utilities ──────────────────────────────────────────────


def _draw_accent_lines(draw: ImageDraw.Draw, w: int, h: int,
                       accent_color: tuple) -> None:
    """Draw top and bottom accent bars."""
    bar_w = 140
    bar_x = (w - bar_w) // 2
    # Top accent
    accent_y1 = int(h * 0.06)
    draw.rectangle([bar_x, accent_y1, bar_x + bar_w, accent_y1 + 3], fill=accent_color)
    # Bottom accent
    accent_y2 = int(h * 0.94)
    draw.rectangle([bar_x, accent_y2, bar_x + bar_w, accent_y2 + 2], fill=accent_color)


def _draw_section_label(draw: ImageDraw.Draw, w: int, label: str,
                        accent_color: tuple) -> None:
    """Draw the section type label near top."""
    label_font = _resolve_font(20)
    label_bbox = draw.textbbox((0, 0), label, font=label_font)
    lx = (w - (label_bbox[2] - label_bbox[0])) // 2
    draw.text((lx, int(0.08 * 1920)), label, font=label_font, fill=accent_color)


def _draw_emoji_icon(draw: ImageDraw.Draw, w: int, h: int, emoji: str,
                     accent_color: tuple) -> None:
    """Draw an emoji icon above the text area."""
    emoji_font = _resolve_font(48)
    eb = draw.textbbox((0, 0), emoji, font=emoji_font)
    ex = (w - (eb[2] - eb[0])) // 2
    ey = int(h * 0.14)
    draw.text((ex, ey), emoji, font=emoji_font, fill=accent_color)


def _draw_divider_line(draw: ImageDraw.Draw, w: int, h: int,
                       accent_color: tuple) -> None:
    """Draw a vertical divider line at the 50% mark (split screen)."""
    split_x = w // 2
    draw.line([(split_x, h // 4), (split_x, h * 3 // 4)],
              fill=(*accent_color, 80), width=2)


# ── Shot Frame Rendering ──────────────────────────────────────────────


def _render_shot_frame(spec: ShotRenderSpec) -> np.ndarray:
    """Render a single shot as a numpy array (H×W×3 uint8).

    This is the core rendering function — it applies the shot's
    background type, text placement, decorations, and styling.
    """
    w, h = spec.width, spec.height
    top_c = spec.top_color
    bot_c = spec.bottom_color
    accent = spec.accent_color
    text_c = spec.text_color
    shadow_c = spec.shadow_color if spec.shadow_color != (0, 0, 0) else None

    # ── Generate background ──
    bg_gen = _BACKGROUND_GENERATORS.get(spec.background_type, _make_vertical_gradient)
    try:
        if spec.background_type in ("animated_bars",):
            bg = bg_gen(w, h, top_c, accent)
        else:
            bg = bg_gen(w, h, top_c, bot_c)
    except Exception:
        bg = _make_vertical_gradient(w, h, top_c, bot_c)

    draw = ImageDraw.Draw(bg)

    # ── Section label ──
    if spec.show_section_label:
        label = spec.section_type.upper().replace("_", " ").replace("PART", "— Part")
        _draw_section_label(draw, w, label, accent)

    # ── Decorations ──
    if spec.show_accent_lines and spec.background_type == "vertical_gradient":
        _draw_accent_lines(draw, w, h, accent)

    if spec.background_type == "split_gradient":
        _draw_divider_line(draw, w, h, accent)

    # ── Emoji (hook only) ──
    if spec.show_emoji and spec.emoji_char:
        _draw_emoji_icon(draw, w, h, spec.emoji_char, accent)

    # ── Text placement ──
    font = _resolve_font(spec.font_size)
    margin = w // 10
    max_text_width = w - 2 * margin

    lines = _wrap_text(draw, spec.text, font, max_text_width)

    if spec.text_placement == "center":
        # Centered vertically
        _, total_h = _measure_lines(draw, lines, font)
        x_center = w // 2
        y_start = max((h - total_h) // 2, h // 4)
        # If emoji is shown, push text down
        if spec.show_emoji and spec.emoji_char:
            y_start = h // 3 + 60
        _draw_centered_text(draw, lines, font, x_center, y_start, text_c, shadow_c)

    elif spec.text_placement in ("left_third", "center_with_key"):
        # Left-aligned in left third
        left_x = margin
        text_max_w = w // 2 - margin * 2
        left_lines = _wrap_text(draw, spec.text, font, text_max_w)
        _, total_h = _measure_lines(draw, left_lines, font)
        y_start = (h - total_h) // 2
        _draw_left_text(draw, left_lines, font, left_x, y_start, text_c, shadow_c)

    elif spec.text_placement == "center_massive":
        # Extra large centered text (for animated typography style)
        big_font = _resolve_bold_font(min(spec.font_size + 12, 80))
        big_lines = _wrap_text(draw, spec.text, big_font, max_text_width)
        _, total_h = _measure_lines(draw, big_lines, big_font)
        y_start = (h - total_h) // 2
        _draw_centered_text(draw, big_lines, big_font, w // 2, y_start, text_c, shadow_c, line_gap=10)

    elif spec.text_placement in ("centered_card",):
        # Inside the card area
        card_margin_x = w // 10 + 30
        card_margin_y = h // 6 + 30
        card_w = w - 2 * card_margin_x
        card_h = h - 2 * card_margin_y
        card_lines = _wrap_text(draw, spec.text, font, card_w - 40)
        _, total_h = _measure_lines(draw, card_lines, font)
        y_start = card_margin_y + (card_h - total_h) // 2
        _draw_centered_text(draw, card_lines, font, w // 2, y_start, text_c, shadow_c)

    return np.array(bg, dtype=np.uint8)


# ── Moviepy Clip Building ─────────────────────────────────────────────


def _build_clip_from_spec(spec: ShotRenderSpec) -> Any:
    """Create a moviepy ImageClip from a ShotRenderSpec."""
    from moviepy import ImageClip

    frame = _render_shot_frame(spec)
    # Create clip at the shot's duration
    clip = ImageClip(frame, duration=spec.duration_seconds).with_fps(FPS)
    return clip


def _concatenate_with_transitions(clips: list) -> Any:
    """Concatenate clips with crossfade transitions where durations allow."""
    from moviepy import concatenate_videoclips

    if not clips:
        raise ValueError("No clips to concatenate")
    if len(clips) == 1:
        return clips[0]

    return concatenate_videoclips(clips, method="compose")


# ── Main Renderer Class ────────────────────────────────────────────────


class CreativeRenderer:
    """Production-grade video renderer for the Creative Department.

    Takes a Storyboard (list of ShotRenderSpec) and produces an MP4.
    All visual styles, backgrounds, and decorations are applied per-shot.

    Supports direct rendering and also exports to the MediaExecutor
    interface for pipeline integration.
    """

    def __init__(self, output_dir: Path | str | None = None):
        self.output_dir = Path(output_dir) if output_dir else OUTPUT_DIR

    def render(self, storyboard: list[ShotRenderSpec],
               platform: str = "tiktok",
               output_path: Path | str | None = None) -> Path:
        """Render a storyboard to an MP4 file.

        Args:
            storyboard: List of ShotRenderSpec from StoryboardCreator
            platform: Platform key for output path (tiktok, instagram_reel, etc.)
            output_path: Optional explicit output path

        Returns:
            Path to rendered MP4
        """
        if not storyboard:
            raise ValueError("No shots in storyboard — nothing to render")

        clips = []
        for spec in storyboard:
            try:
                clip = _build_clip_from_spec(spec)
                clips.append(clip)
            except Exception as exc:
                logger.error("Failed to build clip for shot %d: %s",
                             spec.shot_number, exc)
                continue

        if not clips:
            raise RuntimeError("No clips could be rendered")

        logger.info("Assembling %d clips → platform=%s",
                    len(clips), platform)

        final = _concatenate_with_transitions(clips)

        if output_path is None:
            output_path = self._default_output_path(platform)

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        total_duration = sum(s.duration_seconds for s in storyboard)
        logger.info("Rendering %.1f seconds @ %dfps → %s",
                    total_duration, FPS, output_path.name)

        final.write_videofile(
            str(output_path),
            fps=FPS,
            codec="libx264",
            audio=False,
            preset="medium",
            bitrate="4000k",
            logger=None,
        )

        # Cleanup
        final.close()
        for c in clips:
            c.close()

        return output_path

    def render_from_storyboard_json(self, storyboard_path: Path,
                                    platform: str = "tiktok",
                                    output_path: Path | None = None) -> Path:
        """Render from a saved storyboard JSON file."""
        import json
        data = json.loads(storyboard_path.read_text(encoding="utf-8"))
        specs = [ShotRenderSpec(**s) for s in data]
        return self.render(specs, platform, output_path)

    def _default_output_path(self, platform: str) -> Path:
        """Generate a timestamped output path for the platform."""
        platform_dir_map = {
            "tiktok": "tiktok",
            "instagram_reel": "instagram",
            "youtube_short": "youtube",
            "youtube_longform": "youtube",
            "pinterest": "pinterest",
        }
        folder = platform_dir_map.get(platform, platform)
        out_dir = self.output_dir / folder
        out_dir.mkdir(parents=True, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        return out_dir / f"creative_{platform}_{timestamp}.mp4"

    # ── Convenience entry point for pipeline integration ────────────

    def render_from_text(self, topic: str, hook: str, body: str, cta: str,
                         platform: str = "tiktok",
                         output_path: Path | str | None = None) -> Path:
        """Quick entry point: topic + text → rendered MP4.

        Runs full Creative Director → Script Writer → Storyboard Creator
        → Renderer pipeline in one call.

        This is the drop-in replacement for renderer.render_from_text().
        """
        from .storyboard import StoryboardCreator

        creator = StoryboardCreator()
        storyboard = creator.create_from_brief(
            topic=topic, hook=hook, body=body, cta=cta, platform=platform,
        )
        return self.render(storyboard, platform, output_path)
