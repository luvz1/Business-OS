"""
Pinterest Infographic Renderer — Platform-specific visual content for Pinterest.

Pinterest uses a 2:3 aspect ratio (1000×1500px) and favors:
    - Vertical infographics with text-over-image composition
    - Brand-consistent design with clear visual hierarchy
    - Multiple color panels or sections
    - Readable typography with bullet points
    - Strong call-to-action at the bottom

Usage:
    from .pinterest_renderer import PinterestRenderer

    renderer = PinterestRenderer()
    output = renderer.render_infographic(
        title="5 Science-Backed Ways to Calm Your Anxiety",
        subtitle="Backed by neuroscience research",
        points=[
            "Physiological Sigh: 30-second reset",
            "Box Breathing: 4-4-4-4 pattern",
            "Grounding: 5-4-3-2-1 technique",
        ],
        cta="Save this pin for later!",
        brand_color="#4A9E8E",
        output_path="output/pinterest/infographic.png",
    )
    print(f"Infographic: {output}")
"""

from __future__ import annotations

import logging
import math
import os
import time
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw, ImageFont

logger = logging.getLogger(__name__)

# ── Constants ─────────────────────────────────────────────────────────

PIN_WIDTH = 1000
PIN_HEIGHT = 1500
ASPECT_RATIO = "2:3"
OUTPUT_DIR = Path("Businesses/Digital-Products-Business/Marketing/Production/output/pinterest")

# ── Font Resolution ────────────────────────────────────────────────────


def _resolve_font(size: int) -> ImageFont.FreeTypeFont:
    """Find the best available TrueType font."""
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


def _resolve_heading_font(size: int) -> ImageFont.FreeTypeFont:
    """Find a serif/heading font for titles."""
    candidates = [
        "C:\\Windows\\Fonts\\georgia.ttf",
        "C:\\Windows\\Fonts\\times.ttf",
        "C:\\Windows\\Fonts\\segoeui.ttf",
        "C:\\Windows\\Fonts\\calibri.ttf",
    ]
    for path in candidates:
        if os.path.exists(path):
            return ImageFont.truetype(path, size)
    return _resolve_bold_font(size)


# ── Color Helpers ─────────────────────────────────────────────────────


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert hex color string to RGB tuple."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i : i + 2], 16) for i in (0, 2, 4))


def _lighten_color(rgb: tuple, amount: float = 0.15) -> tuple:
    """Lighten an RGB color by mixing with white."""
    return tuple(
        min(int(c + (255 - c) * amount), 255) for c in rgb
    )


def _darken_color(rgb: tuple, amount: float = 0.15) -> tuple:
    """Darken an RGB color by mixing with black."""
    return tuple(
        max(int(c * (1 - amount)), 0) for c in rgb
    )


# ── Text Wrapping ─────────────────────────────────────────────────────


def _wrap_text(
    draw: ImageDraw.Draw,
    text: str,
    font: ImageFont.FreeTypeFont,
    max_width: int,
) -> list[str]:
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


# ── Background Generators ─────────────────────────────────────────────


def _make_gradient_background(
    w: int, h: int, top_color: tuple, bottom_color: tuple,
) -> Image.Image:
    """Vertical gradient background."""
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def _make_sectioned_background(
    w: int, h: int, sections: list[tuple[int, int, tuple]],
) -> Image.Image:
    """Background with horizontal colored sections.

    Args:
        w: Width
        h: Height
        sections: List of (start_y_fraction, end_y_fraction, color_rgb)
    """
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    for start_frac, end_frac, color in sections:
        y_start = int(h * start_frac)
        y_end = int(h * end_frac)
        for y in range(y_start, y_end):
            draw.line([(0, y), (w, y)], fill=color)
    return img


# ── Pinterest Infographic Renderer ─────────────────────────────────────


class PinterestRenderer:
    """Renders Pinterest-optimized infographics as PNG images.

    Pinterest favors vertical 2:3 aspect ratio infographics with
    clear visual hierarchy, brand colors, and text-over-image composition.
    """

    def __init__(self, output_dir: Path | str | None = None):
        self.output_dir = Path(output_dir) if output_dir else OUTPUT_DIR

    def render_infographic(
        self,
        title: str,
        subtitle: str = "",
        points: list[str] | None = None,
        cta: str = "",
        brand_color: str = "#4A9E8E",
        accent_color: str = "#E8A87C",
        background_color: str = "#F7F5F0",
        output_path: Path | str | None = None,
        show_brand_header: bool = True,
        show_step_numbers: bool = True,
    ) -> Path:
        """Render a Pinterest infographic as a PNG.

        Args:
            title: Main headline (large, bold)
            subtitle: Subtitle below title
            points: Bullet points or steps
            cta: Call-to-action text at bottom
            brand_color: Primary brand color (hex)
            accent_color: Accent color (hex)
            background_color: Background color (hex)
            output_path: Optional explicit output path
            show_brand_header: Show brand header bar
            show_step_numbers: Number bullet points

        Returns:
            Path to the rendered PNG file
        """
        w, h = PIN_WIDTH, PIN_HEIGHT
        brand_rgb = _hex_to_rgb(brand_color)
        accent_rgb = _hex_to_rgb(accent_color)
        bg_rgb = _hex_to_rgb(background_color)
        light_bg = _lighten_color(bg_rgb)
        dark_text = (45, 42, 38)  # deep_charcoal
        white_text = (255, 255, 255)

        points = points or []

        # ── Create background ──
        if brand_rgb:
            bg = _make_gradient_background(
                w, h,
                top_color=brand_rgb,
                bottom_color=_darken_color(brand_rgb, 0.1),
            )
        else:
            bg = _make_gradient_background(w, h, (74, 158, 142), (60, 130, 115))

        draw = ImageDraw.Draw(bg)
        margin = 60
        content_width = w - 2 * margin

        # ── Brand header bar ──
        y_cursor = 0
        if show_brand_header:
            header_h = int(h * 0.06)
            header_color = _darken_color(brand_rgb, 0.2)
            draw.rectangle([0, 0, w, header_h], fill=header_color)
            # Brand text
            brand_font = _resolve_font(18)
            brand_text = "THE CALM MIND"
            bt_bbox = draw.textbbox((0, 0), brand_text, font=brand_font)
            bt_x = (w - (bt_bbox[2] - bt_bbox[0])) // 2
            bt_y = (header_h - (bt_bbox[3] - bt_bbox[1])) // 2
            draw.text((bt_x, bt_y), brand_text, font=brand_font, fill=white_text)
            y_cursor = header_h + int(h * 0.04)

        # ── Title ──
        title_font = _resolve_heading_font(42)
        title_lines = _wrap_text(draw, title, title_font, content_width)
        for line in title_lines:
            tb = draw.textbbox((0, 0), line, font=title_font)
            lw = tb[2] - tb[0]
            lh = tb[3] - tb[1]
            x = (w - lw) // 2
            # Drop shadow
            draw.text((x + 2, y_cursor + 2), line, font=title_font, fill=(0, 0, 0, 60))
            draw.text((x, y_cursor), line, font=title_font, fill=white_text)
            y_cursor += lh + 8

        y_cursor += int(h * 0.02)

        # ── Subtitle ──
        if subtitle:
            sub_font = _resolve_font(24)
            sub_lines = _wrap_text(draw, subtitle, sub_font, content_width)
            for line in sub_lines:
                sb = draw.textbbox((0, 0), line, font=sub_font)
                lw = sb[2] - sb[0]
                lh = sb[3] - sb[1]
                x = (w - lw) // 2
                draw.text((x, y_cursor), line, font=sub_font, fill=(230, 230, 230))
                y_cursor += lh + 4

        y_cursor += int(h * 0.04)

        # ── Accent divider line ──
        divider_y = y_cursor
        divider_w = 80
        draw.rectangle(
            [(w - divider_w) // 2, divider_y, (w + divider_w) // 2, divider_y + 3],
            fill=accent_rgb,
        )
        y_cursor += int(h * 0.03)

        # ── Content area (light card) ──
        card_margin = 50
        card_x = card_margin
        card_w = w - 2 * card_margin
        card_y = y_cursor
        card_h = h - y_cursor - int(h * 0.15)  # Leave room for CTA

        # Draw content card background
        draw.rounded_rectangle(
            [card_x, card_y, card_x + card_w, card_y + card_h],
            radius=16,
            fill=light_bg,
        )

        inner_margin = 40
        inner_x = card_x + inner_margin
        inner_w = card_w - 2 * inner_margin
        inner_y = card_y + inner_margin

        # ── Bullet points / steps ──
        if points:
            point_font = _resolve_font(28)
            point_spacing = int((card_h - 2 * inner_margin) / max(len(points), 1))

            for i, point in enumerate(points):
                # Step number badge
                if show_step_numbers:
                    badge_size = 36
                    badge_x = inner_x
                    badge_y = inner_y + 5
                    draw.ellipse(
                        [badge_x, badge_y, badge_x + badge_size, badge_y + badge_size],
                        fill=brand_rgb,
                    )
                    num_font = _resolve_bold_font(18)
                    nb = draw.textbbox((0, 0), str(i + 1), font=num_font)
                    nx = badge_x + (badge_size - (nb[2] - nb[0])) // 2
                    ny = badge_y + (badge_size - (nb[3] - nb[1])) // 2
                    draw.text((nx, ny), str(i + 1), font=num_font, fill=white_text)

                    # Point text next to badge
                    text_x = badge_x + badge_size + 15
                    point_lines = _wrap_text(draw, point, point_font, inner_w - badge_size - 15)
                else:
                    # Bullet character
                    text_x = inner_x + 10
                    point_lines = _wrap_text(draw, point, point_font, inner_w - 20)
                    # Draw bullet
                    draw.ellipse(
                        [text_x - 12, inner_y + 8, text_x - 4, inner_y + 16],
                        fill=accent_rgb,
                    )
                    text_x += 5
                    point_lines = _wrap_text(draw, point, point_font, inner_w - 30)

                for j, line in enumerate(point_lines):
                    pb = draw.textbbox((0, 0), line, font=point_font)
                    lh = pb[3] - pb[1]
                    draw.text((text_x, inner_y), line, font=point_font, fill=dark_text)
                    inner_y += lh + 4

                inner_y += point_spacing // 3

                # Draw subtle separator between points (except last)
                if i < len(points) - 1:
                    sep_y = inner_y + 5
                    draw.line(
                        [(inner_x + 20, sep_y), (inner_x + inner_w - 20, sep_y)],
                        fill=(200, 195, 190),
                        width=1,
                    )
                    inner_y += 10

        # ── CTA section ──
        if cta:
            cta_y = h - int(h * 0.12)
            cta_font = _resolve_bold_font(32)
            cta_lines = _wrap_text(draw, cta, cta_font, content_width)

            # CTA background pill
            cta_total_h = len(cta_lines) * 44
            pill_pad = 20
            pill_w = min(int(content_width * 0.8), 500)
            pill_h = cta_total_h + pill_pad * 2
            pill_x = (w - pill_w) // 2
            pill_y = cta_y - pill_h // 2

            draw.rounded_rectangle(
                [pill_x, pill_y, pill_x + pill_w, pill_y + pill_h],
                radius=pill_h // 2,
                fill=accent_rgb,
            )

            for line in cta_lines:
                cb = draw.textbbox((0, 0), line, font=cta_font)
                lw = cb[2] - cb[0]
                lh = cb[3] - cb[1]
                x = (w - lw) // 2
                y = pill_y + pill_pad + (cta_total_h // len(cta_lines) - lh) // 2
                draw.text((x, y), line, font=cta_font, fill=white_text)
                cta_y += lh + 4

        # ── Save ──
        if output_path is None:
            output_path = self._default_output_path()

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        bg.save(output_path, "PNG")
        size_kb = output_path.stat().st_size / 1024
        logger.info(
            "Pinterest infographic → %s (%.1f KB, %dx%d)",
            output_path, size_kb, w, h,
        )

        return output_path

    def render_pinterest_video(
        self,
        title: str,
        points: list[str],
        cta: str = "",
        brand_color: str = "#4A9E8E",
        output_path: Path | str | None = None,
        duration_per_frame: float = 2.0,
    ) -> Path:
        """Render a Pinterest video (sequential frames as MP4).

        Pinterest also supports video pins. This creates a slideshow-style
        video from infographic frames.

        Args:
            title: Main headline
            points: Content points (one per frame)
            cta: Call to action (last frame)
            brand_color: Brand color
            output_path: Output path
            duration_per_frame: Seconds per frame

        Returns:
            Path to MP4 file
        """
        try:
            from moviepy import ImageClip, concatenate_videoclips
        except ImportError:
            logger.error("moviepy not installed — cannot render Pinterest video")
            # Fall back to single infographic
            return self.render_infographic(
                title=title,
                points=points,
                cta=cta,
                brand_color=brand_color,
                output_path=output_path,
            )

        if output_path is None:
            output_path = self._default_output_path(is_video=True)
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        clips = []

        # Title frame
        title_path = output_path.parent / "_tmp_title.png"
        self.render_infographic(
            title=title,
            subtitle="",
            points=[],
            cta="",
            brand_color=brand_color,
            output_path=title_path,
        )
        clips.append(ImageClip(str(title_path), duration=duration_per_frame))

        # Content frames (one per point)
        for i, point in enumerate(points):
            frame_path = output_path.parent / f"_tmp_point_{i}.png"
            self.render_infographic(
                title=title,
                subtitle="",
                points=[point],
                cta="",
                brand_color=brand_color,
                output_path=frame_path,
            )
            clips.append(ImageClip(str(frame_path), duration=duration_per_frame))

        # CTA frame
        if cta:
            cta_path = output_path.parent / "_tmp_cta.png"
            self.render_infographic(
                title=title,
                subtitle="",
                points=[],
                cta=cta,
                brand_color=brand_color,
                output_path=cta_path,
            )
            clips.append(ImageClip(str(cta_path), duration=duration_per_frame * 1.5))

        final = concatenate_videoclips(clips, method="compose")
        final = final.with_fps(10)

        final.write_videofile(
            str(output_path),
            fps=10,
            codec="libx264",
            audio=False,
            preset="medium",
            bitrate="2000k",
            logger=None,
        )

        final.close()
        for c in clips:
            c.close()

        # Cleanup temp files
        for f in output_path.parent.glob("_tmp_*.png"):
            f.unlink(missing_ok=True)

        size_mb = output_path.stat().st_size / (1024 * 1024)
        logger.info(
            "Pinterest video → %s (%.1f MB, %d frames)",
            output_path, size_mb, len(clips),
        )

        return output_path

    def _default_output_path(self, is_video: bool = False) -> Path:
        """Generate a timestamped output path."""
        self.output_dir.mkdir(parents=True, exist_ok=True)
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        ext = ".mp4" if is_video else ".png"
        return self.output_dir / f"pinterest_{timestamp}{ext}"
