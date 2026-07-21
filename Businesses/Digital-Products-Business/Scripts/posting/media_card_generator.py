"""
Media Card Generator — generates branded text-overlay images for social posts.

Used by TikTok (PHOTO mode), Instagram Feed, and Pinterest to create visually
consistent branded images from text content when no pre-made video/image exists.

Design:
  - 9:16 portrait (1080×1920) for TikTok/Instagram Stories
  - 1:1 square (1080×1080) for Instagram Feed
  - Uses brand colors from Design/brand_style.json as the single source of truth
  - Generates gradient backgrounds with centered text overlay
  - Each card is unique per post (shows the post's hook/caption)
"""

import json
import os
import tempfile
import uuid
from io import BytesIO
from pathlib import Path
from typing import Optional

# --- Optional dependencies ---
try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PILLOW = True
except ImportError:
    HAS_PILLOW = False

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent

# ── Brand Colors (loaded from Design/brand_style.json) ──────────────────────

TEAL = (42, 157, 143)
SAGE = (140, 180, 140)
AMBER = (242, 184, 76)
CORAL = (230, 124, 115)
OFF_WHITE = (248, 245, 240)
GRAY = (200, 190, 180)
CHARCOAL = (45, 40, 35)

# ── Fonts ──────────────────────────────────────────────────────────────────

FONT_PATHS = [
    # Windows
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/calibri.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/consola.ttf",
    # macOS / Linux
    "/System/Library/Fonts/Helvetica.ttc",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/usr/share/fonts/TTF/DejaVuSans.ttf",
]


def _find_font(size: int = 48):
    """Find the first available system font."""
    for path in FONT_PATHS:
        if Path(path).exists():
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def load_brand_colors() -> dict:
    """Load brand colors from Design/brand_style.json if available."""
    brand_file = ROOT / "Design" / "brand_style.json"
    if brand_file.exists():
        try:
            data = json.loads(brand_file.read_text(encoding="utf-8"))
            colors = data.get("visual_identity", {}).get("color_palette", {})
            return {
                "teal": _hex_to_rgb(colors.get("primary", {}).get("calm_teal", "#2A9D8F")),
                "sage": _hex_to_rgb(colors.get("primary", {}).get("soft_sage", "#8CB48C")),
                "amber": _hex_to_rgb(colors.get("accent", {}).get("warm_amber", "#F2B84C")),
                "coral": _hex_to_rgb(colors.get("accent", {}).get("gentle_coral", "#E67C73")),
                "off_white": _hex_to_rgb(colors.get("neutral", {}).get("off_white", "#F8F5F0")),
                "charcoal": _hex_to_rgb(colors.get("neutral", {}).get("deep_charcoal", "#2D2823")),
            }
        except Exception:
            pass
    return {
        "teal": TEAL,
        "sage": SAGE,
        "amber": AMBER,
        "coral": CORAL,
        "off_white": OFF_WHITE,
        "charcoal": CHARCOAL,
    }


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    """Convert #RRGGBB to (R, G, B)."""
    hex_color = hex_color.lstrip("#")
    if len(hex_color) != 6:
        return TEAL
    try:
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return TEAL


def _wrap_text(text: str, max_chars: int = 45) -> list[str]:
    """Wrap text to fit within the image width."""
    words = text.split()
    lines = []
    current_line = ""
    for word in words:
        if len(current_line + word) + 1 <= max_chars:
            current_line += (" " + word if current_line else word)
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)
    return lines or [""]


def generate_card(
    text: str,
    width: int = 1080,
    height: int = 1920,
    output_path: Optional[Path] = None,
) -> Optional[bytes]:
    """Generate a branded text-overlay card.

    Args:
        text: The text to display (hook/caption/headline).
        width: Image width (default 1080 for 9:16 portrait).
        height: Image height (default 1920 for 9:16 portrait).
        output_path: Optional file path to save the image. If omitted,
                     returns raw PNG bytes.

    Returns:
        Path to the generated image file, or raw PNG bytes if output_path
        is None. Returns None on failure.
    """
    if not HAS_PILLOW:
        print("  [X] Pillow not installed. Install with: pip install Pillow")
        return None

    try:
        colors = load_brand_colors()
        img = Image.new("RGB", (width, height), colors["teal"])
        draw = ImageDraw.Draw(img)

        # ── Gradient overlay ───────────────────────────────────────────
        # Create a subtle gradient from teal to dark teal for depth
        for y in range(height):
            ratio = y / height
            r = int(colors["teal"][0] * (1 - ratio) + colors["charcoal"][0] * ratio)
            g = int(colors["teal"][1] * (1 - ratio) + colors["charcoal"][1] * ratio)
            b = int(colors["teal"][2] * (1 - ratio) + colors["charcoal"][2] * ratio)
            draw.line([(0, y), (width, y)], fill=(r, g, b))

        # ── Decorative accent bar ──────────────────────────────────────
        bar_y = int(height * 0.28)
        bar_h = 8
        draw.rectangle([width * 0.15, bar_y, width * 0.85, bar_y + bar_h],
                       fill=colors["amber"])

        # ── Brand watermark ────────────────────────────────────────────
        font_small = _find_font(int(width * 0.028))
        watermark_text = "THE CALM MIND"
        watermark_bbox = draw.textbbox((0, 0), watermark_text, font=font_small)
        watermark_w = watermark_bbox[2] - watermark_bbox[0]
        draw.text(
            ((width - watermark_w) / 2, int(height * 0.22)),
            watermark_text,
            fill=colors["off_white"],
            font=font_small,
        )

        # ── Main text ──────────────────────────────────────────────────
        # Determine font size based on text length
        text_len = len(text)
        if text_len < 60:
            font_size = int(width * 0.065)
        elif text_len < 120:
            font_size = int(width * 0.055)
        elif text_len < 200:
            font_size = int(width * 0.045)
        else:
            font_size = int(width * 0.038)

        font = _find_font(font_size)
        max_chars_per_line = max(12, width // (font_size // 2 + 2))

        lines = _wrap_text(text, max_chars=max_chars_per_line)

        # Limit visible lines to what fits the card
        max_lines = (int(height * 0.50)) // (font_size + 12)
        if len(lines) > max_lines:
            lines = lines[:max_lines - 1] + ["..."]

        # Draw text centered
        line_height = font_size + 12
        text_start_y = int(height * 0.35)
        total_text_height = len(lines) * line_height
        text_y = text_start_y

        for line in lines:
            line_bbox = draw.textbbox((0, 0), line, font=font)
            line_w = line_bbox[2] - line_bbox[0]
            x = (width - line_w) / 2
            # Draw text shadow for readability
            draw.text((x + 2, text_y + 2), line, fill=(0, 0, 0, 100), font=font)
            draw.text((x, text_y), line, fill=colors["off_white"], font=font)
            text_y += line_height

        # ── Footer ─────────────────────────────────────────────────────
        footer_y = height - int(height * 0.12)
        draw.rectangle([width * 0.3, footer_y, width * 0.7, footer_y + 3],
                       fill=colors["amber"])

        font_footer = _find_font(int(width * 0.03))
        footer_text = "thecalmmind.com"
        footer_bbox = draw.textbbox((0, 0), footer_text, font=font_footer)
        footer_w = footer_bbox[2] - footer_bbox[0]
        draw.text(
            ((width - footer_w) / 2, footer_y + 16),
            footer_text,
            fill=colors["off_white"],
            font=font_footer,
        )

        # ── Output ─────────────────────────────────────────────────────
        if output_path:
            output_path.parent.mkdir(parents=True, exist_ok=True)
            img.save(output_path, "PNG")
            return bytes(output_path)
        else:
            buf = BytesIO()
            img.save(buf, "PNG")
            return buf.getvalue()

    except Exception as e:
        print(f"  [X] Card generation error: {e}")
        return None


def generate_media_file(text: str, prefix: str = "card") -> Optional[Path]:
    """Generate a card image and save to a temp directory.

    Args:
        text: The text content for the card.
        prefix: Filename prefix for the generated image.

    Returns:
        Path to the generated PNG file, or None on failure.
    """
    output_dir = ROOT / "Services" / "output" / "media-cards"
    output_dir.mkdir(parents=True, exist_ok=True)
    filename = f"{prefix}-{uuid.uuid4().hex[:12]}.png"
    output_path = output_dir / filename

    result = generate_card(text, output_path=output_path)
    if result:
        print(f"  [OK] Media card generated: {output_path}")
        return output_path
    return None


if __name__ == "__main__":
    import sys
    text = " ".join(sys.argv[1:]) or "Sample text for your calm mind journey."
    result = generate_media_file(text)
    if result:
        print(f"\nGenerated: {result}")
