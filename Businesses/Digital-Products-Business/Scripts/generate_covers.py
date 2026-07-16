#!/usr/bin/env python3
"""Cover Image Generator — Renders product covers from design briefs.

Reads cover briefs from Design/output/briefs/ and generates PNG images
into Products/Assets/ using Pillow, respecting brand colors, typography,
layout specifications, and safe zones from each brief.

Usage:
    python Scripts/generate_covers.py                     # Render all pending briefs
    python Scripts/generate_covers.py --brief BRIEF_ID     # Render a single brief
    python Scripts/generate_covers.py --list               # List briefs without rendering
    python Scripts/generate_covers.py --force              # Re-render even if output exists
"""

import json
import logging
import os
import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# -- Paths ------------------------------------------------------------------
BUSINESS_ROOT = Path(__file__).resolve().parent.parent
BRIEFS_DIR = BUSINESS_ROOT / "Design" / "output" / "briefs"
ASSETS_DIR = BUSINESS_ROOT / "Products" / "Assets"
FONTS_DIR = BUSINESS_ROOT / "Operations" / "Deploy" / "fonts"
SYSTEM_FONTS_DIR = Path(os.environ.get("LOCALAPPDATA", "C:/Windows/Fonts")) / "Microsoft" / "Windows" / "Fonts"
# Also check standard Windows fonts directory
WINDOWS_FONTS = Path("C:/Windows/Fonts")

# -- Font handling ----------------------------------------------------------

def _resolve_font(family: str, weight: int = 400, size: int = 32) -> ImageFont.FreeTypeFont:
    """Resolve a font family+weight to an actual TTF path on disk.

    Checks project fonts/, system fonts dir, and Windows fonts dir.
    Falls back to a standard system font then default if all else fails.
    """
    family_lower = family.lower()

    # Map brand font -> possible filenames to try
    filename_map = {
        "playfair display": {
            400: ["PlayfairDisplay-Regular.ttf", "PlayfairDisplay-Regular.otf"],
            700: ["PlayfairDisplay-Bold.ttf", "PlayfairDisplay-Bold.otf"],
        },
        "inter": {
            300: ["Inter_18pt-Light.ttf", "Inter-Light.ttf"],
            400: ["Inter_18pt-Regular.ttf", "Inter-Regular.ttf", "Inter.ttf"],
            500: ["Inter_18pt-Medium.ttf", "Inter-Medium.ttf"],
            600: ["Inter_18pt-SemiBold.ttf", "Inter-SemiBold.ttf"],
            700: ["Inter_18pt-Bold.ttf", "Inter-Bold.ttf"],
        },
    }

    # Directories to search, in order
    search_dirs = [
        FONTS_DIR,
        WINDOWS_FONTS,
    ]

    candidates = filename_map.get(family_lower, {})
    filenames = candidates.get(weight, candidates.get(400, []))
    if not filenames:
        filenames = []

    for search_dir in search_dirs:
        for filename in filenames:
            font_path = search_dir / filename
            if font_path.exists():
                try:
                    return ImageFont.truetype(str(font_path), size)
                except Exception:
                    continue

    # Fallback: try system fonts by family name on Windows via registry
    fallbacks = {
        "playfair display": ("georgia.ttc", "Georgia", "serif"),
        "inter": ("segoeui.ttf", "Segoe UI", "sans-serif"),
    }
    if family_lower in fallbacks:
        ttf, sys_name, _ = fallbacks[family_lower]
        for search_dir in search_dirs:
            fp = search_dir / ttf
            if fp.exists():
                try:
                    return ImageFont.truetype(str(fp), size)
                except Exception:
                    continue

    # Last resort
    return ImageFont.load_default()


# -- Color helpers ----------------------------------------------------------

def _hex_to_rgb(hex_str: str) -> tuple:
    """Convert #RRGGBB to (R, G, B)."""
    h = hex_str.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _lerp_color(c1: tuple, c2: tuple, t: float) -> tuple:
    """Linearly interpolate between two RGB colors."""
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


def _draw_gradient(draw: ImageDraw, x1: int, y1: int, x2: int, y2: int,
                   color_start: tuple, color_end: tuple, angle: int = 135):
    """Draw a linear gradient rectangle.

    angle: 0 = horizontal left-to-right, 90 = top-to-bottom.
    """
    import math
    rad = math.radians(angle)
    dx = math.cos(rad)
    dy = math.sin(rad)

    # Normalize
    length = math.sqrt(dx * dx + dy * dy)
    dx /= length
    dy /= length

    w = x2 - x1
    h = y2 - y1

    for x in range(x1, x2):
        for y in range(y1, y2):
            # Project (x-x1, y-y1) onto the gradient direction vector
            proj = ((x - x1) * dx + (y - y1) * dy)
            max_proj = abs(w * dx) + abs(h * dy)
            t = min(1.0, max(0.0, proj / max_proj)) if max_proj > 0 else 0.0
            color = _lerp_color(color_start, color_end, t)
            draw.point((x, y), fill=color)


# -- Text layout helpers ----------------------------------------------------

def _wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int,
               draw: ImageDraw) -> list[str]:
    """Wrap text to fit within max_width pixels. Returns list of lines."""
    words = text.split()
    if not words:
        return []
    lines = []
    current = words[0]
    for word in words[1:]:
        test = current + " " + word
        bb = draw.textbbox((0, 0), test, font=font)
        if bb[2] - bb[0] <= max_width:
            current = test
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def _slugify(text: str) -> str:
    """Convert text to a filesystem-safe slug."""
    slug = re.sub(r"[^\w\s-]", "", text.lower())
    slug = re.sub(r"[-\s]+", "-", slug).strip("-")
    return slug or "untitled"


# -- Cover rendering --------------------------------------------------------

def render_cover(brief: dict, output_path: Path, force: bool = False) -> bool:
    """Render a single cover from a design brief dict.

    Returns True if rendered, False if skipped or failed.
    """
    # -- Extract brief fields -----------------------------------------------
    title = brief.get("title", "Untitled")
    subtitle = brief.get("subtitle", "")
    dimensions = brief.get("dimensions", {})
    colors = brief.get("colors", {})
    typography = brief.get("typography", {})
    layout = brief.get("layout", {})
    brief_id = brief.get("brief_id", "unknown")

    # -- Output file --------------------------------------------------------
    if output_path.exists() and not force:
        logger.info("  SKIP: %s already exists", output_path.name)
        return False

    # -- Canvas dimensions --------------------------------------------------
    width = dimensions.get("width", 850)
    height = dimensions.get("height", 1100)
    safe_zone = dimensions.get("safe_zone", 40)
    dpi = dimensions.get("dpi", 300)

    img = Image.new("RGBA", (width, height), (255, 255, 255, 255))
    draw = ImageDraw.Draw(img)

    # -- Background ---------------------------------------------------------
    bg_hex = colors.get("background", "#F7F5F0")
    bg_grad = colors.get("background_gradient", "")

    if bg_grad and bg_grad.startswith("linear-gradient"):
        # Parse: "linear-gradient(135deg, #4A9E8E 0%, #2D2A26 100%)"
        grad_match = re.search(r"linear-gradient\s*\(\s*(\d+)deg\s*,\s*([^,]+)\s*[0-9]+%\s*,\s*([^)]+)\s*[0-9]+%\s*\)", bg_grad)
        if grad_match:
            angle = int(grad_match.group(1))
            c1_hex = grad_match.group(2).strip()
            c2_hex = grad_match.group(3).strip()
            c1_rgb = _hex_to_rgb(c1_hex)
            c2_rgb = _hex_to_rgb(c2_hex)
            _draw_gradient(draw, 0, 0, width, height, c1_rgb, c2_rgb, angle=angle)
        else:
            # Fallback to solid fill
            bg_rgb = _hex_to_rgb(bg_hex)
            draw.rectangle([(0, 0), (width, height)], fill=bg_rgb)
    else:
        bg_rgb = _hex_to_rgb(bg_hex)
        draw.rectangle([(0, 0), (width, height)], fill=bg_rgb)

    # -- Safe zone bounds ---------------------------------------------------
    sz = safe_zone
    max_text_width = int(width * layout.get("max_text_width_pct", 80) / 100)
    content_left = sz
    content_width = min(max_text_width, width - 2 * sz)

    # -- Decorative elements ------------------------------------------------
    accent_hex = colors.get("accent", "#8CBEB2")
    accent_rgb = _hex_to_rgb(accent_hex)
    cta_hex = colors.get("cta", "#4A9E8E")
    cta_rgb = _hex_to_rgb(cta_hex)

    accent_elem = layout.get("accent_element", "bottom-decorative-bar")

    if "bar" in accent_elem:
        # Decorative bar at bottom
        bar_y = height - sz - 6
        bar_w = int(width * 0.4)
        bar_x = (width - bar_w) // 2
        draw.rounded_rectangle(
            [(bar_x, bar_y), (bar_x + bar_w, bar_y + 6)],
            radius=3, fill=accent_rgb
        )
    elif "circle" in accent_elem or "ornament" in accent_elem:
        # Ornamental circle
        circ_size = 80
        circ_x = width // 2
        circ_y = height - sz - circ_size // 2
        draw.ellipse(
            [(circ_x - circ_size // 2, circ_y - circ_size // 2),
             (circ_x + circ_size // 2, circ_y + circ_size // 2)],
            outline=accent_rgb, width=3
        )

    # -- Typography ---------------------------------------------------------
    heading_spec = typography.get("headings", {})
    body_spec = typography.get("body", {})
    scale = typography.get("scale", {})

    heading_family = heading_spec.get("family", "Playfair Display")
    heading_weight = heading_spec.get("weight", 700)
    body_family = body_spec.get("family", "Inter")
    body_weight = body_spec.get("weight", 400)

    # Parse heading size from clamp()
    h1_clamp = scale.get("h1", "clamp(32px, 5vw, 52px)")
    h1_match = re.search(r"clamp\s*\(\s*(\d+)", h1_clamp)
    h1_size = int(h1_match.group(1)) if h1_match else 36

    h2_clamp = scale.get("h2", "clamp(26px, 3.5vw, 36px)")
    h2_match = re.search(r"clamp\s*\(\s*(\d+)", h2_clamp)
    h2_size = int(h2_match.group(1)) if h2_match else 24

    body_size_str = scale.get("body", "15-17px")
    body_match = re.search(r"(\d+)", body_size_str)
    body_size = int(body_match.group(1)) if body_match else 16

    # Scale font sizes relative to canvas width (briefs use ~850px base)
    scale_factor = width / 850.0

    try:
        font_title = _resolve_font(heading_family, heading_weight, max(16, int(h1_size * scale_factor)))
        font_subtitle = _resolve_font(body_family, body_weight, max(12, int(h2_size * scale_factor)))
        font_small = _resolve_font(body_family, 400, max(10, int(body_size * scale_factor)))
    except Exception:
        logger.warning("  Font load failed, using default")
        font_title = ImageFont.load_default()
        font_subtitle = ImageFont.load_default()
        font_small = ImageFont.load_default()

    primary_text_hex = colors.get("primary_text", "#2D2A26")
    secondary_text_hex = colors.get("secondary_text", "#8C8A86")
    primary_rgb = _hex_to_rgb(primary_text_hex)
    secondary_rgb = _hex_to_rgb(secondary_text_hex)

    # -- Render title (center-upper-third) ----------------------------------
    title_pos = layout.get("heading_position", "center-upper-third")
    if "upper" in title_pos:
        title_y = int(height * 0.25)
    elif "middle" in title_pos:
        title_y = height // 2 - 60
    else:
        title_y = int(height * 0.25)

    # Wrap and center title
    wrapped_title = _wrap_text(title, font_title, content_width, draw)
    total_title_h = len(wrapped_title) * (h1_size + 8)
    current_y = title_y - total_title_h // 2

    for line in wrapped_title:
        bb = draw.textbbox((0, 0), line, font=font_title)
        line_w = bb[2] - bb[0]
        line_x = (width - line_w) // 2
        draw.text((line_x, current_y), line, fill=primary_rgb, font=font_title)
        current_y += h1_size + 8

    # -- Render subtitle (center-middle) ------------------------------------
    if subtitle:
        sub_pos = layout.get("subtitle_position", "center-middle")
        if "upper" in sub_pos:
            sub_y = title_y + len(wrapped_title) * (h1_size + 8) + 20
        elif "middle" in sub_pos:
            sub_y = title_y + len(wrapped_title) * (h1_size + 8) + 30
        else:
            sub_y = title_y + len(wrapped_title) * (h1_size + 8) + 20

        wrapped_sub = _wrap_text(subtitle, font_subtitle, content_width, draw)
        for line in wrapped_sub:
            bb = draw.textbbox((0, 0), line, font=font_subtitle)
            line_w = bb[2] - bb[0]
            line_x = (width - line_w) // 2
            draw.text((line_x, sub_y), line, fill=secondary_rgb, font=font_subtitle)
            sub_y += h2_size + 4

    # -- Render CTA label (center-lower-third) ------------------------------
    cta_pos = layout.get("cta_position", "center-lower-third")
    if "lower" in cta_pos:
        cta_y = int(height * 0.72)
    else:
        cta_y = int(height * 0.68)

    cta_label = "Discover More"
    cta_bb = draw.textbbox((0, 0), cta_label, font=font_small)
    cta_w = cta_bb[2] - cta_bb[0]
    cta_h = cta_bb[3] - cta_bb[1]

    # CTA pill background
    cta_padding = 16
    pill_x = (width - cta_w - cta_padding * 2) // 2
    pill_y = cta_y - cta_h // 2 - cta_padding // 2
    draw.rounded_rectangle(
        [(pill_x, pill_y), (pill_x + cta_w + cta_padding * 2, pill_y + cta_h + cta_padding)],
        radius=int(cta_h), fill=cta_rgb
    )
    draw.text(
        (pill_x + cta_padding, pill_y + cta_padding // 2),
        cta_label, fill=(255, 255, 255), font=font_small
    )

    # -- Brand mark (small Calm Mind label at bottom) -----------------------
    brand_label = "THE CALM MIND BLUEPRINT"
    brand_font_size = max(10, int(11 * scale_factor))
    try:
        font_brand = _resolve_font(body_family, 600, brand_font_size)
    except Exception:
        font_brand = ImageFont.load_default()
    bb_brand = draw.textbbox((0, 0), brand_label, font=font_brand)
    brand_x = (width - (bb_brand[2] - bb_brand[0])) // 2
    brand_y = height - sz - 20
    draw.text((brand_x, brand_y), brand_label, fill=secondary_rgb, font=font_brand)

    # -- Save ---------------------------------------------------------------
    img = img.convert("RGB")
    img.save(str(output_path), "PNG", dpi=(dpi, dpi))
    size_kb = output_path.stat().st_size / 1024
    logger.info("  RENDERED: %s (%.1f KB)", output_path.name, size_kb)
    return True


# -- Main -------------------------------------------------------------------

def load_briefs() -> list[dict]:
    """Load all cover briefs from the briefs directory."""
    briefs = []
    brief_files = sorted(BRIEFS_DIR.glob("COVER-*.json"))
    for bf in brief_files:
        try:
            with open(bf, encoding="utf-8") as f:
                brief = json.load(f)
            if brief.get("brief_type") == "product_cover":
                briefs.append(brief)
            else:
                logger.debug("  SKIP: %s (type=%s)", bf.name, brief.get("brief_type"))
        except (json.JSONDecodeError, KeyError) as e:
            logger.warning("  ERROR reading %s: %s", bf.name, e)
    return briefs


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate product cover images from design briefs")
    parser.add_argument("--brief", help="Render only this brief ID")
    parser.add_argument("--list", action="store_true", help="List briefs without rendering")
    parser.add_argument("--force", action="store_true", help="Re-render even if output exists")
    args = parser.parse_args()

    # Ensure output directory exists
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # Load briefs
    briefs = load_briefs()
    if not briefs:
        logger.info("No cover briefs found in %s", BRIEFS_DIR)
        return 0

    # Filter by brief ID if requested
    if args.brief:
        briefs = [b for b in briefs if b.get("brief_id") == args.brief]
        if not briefs:
            logger.error("No brief found with ID: %s", args.brief)
            return 1

    # List mode
    if args.list:
        print(f"\n{'Brief ID':35s} {'Title':30s} {'Date':15s}")
        print("-" * 80)
        for b in briefs:
            bid = b.get("brief_id", "?")
            title = b.get("title", "?")[:28]
            created = b.get("created_at", "?")[:10]
            print(f"{bid:35s} {title:30s} {created:15s}")
        print(f"\nTotal: {len(briefs)} briefs")
        return 0

    # Render
    print(f"\nRendering {len(briefs)} cover(s) to {ASSETS_DIR}...\n")
    rendered = 0
    skipped = 0
    failed = 0

    for brief in briefs:
        title = brief.get("title", "Untitled")
        bid = brief.get("brief_id", "unknown")
        dimensions = brief.get("dimensions", {})
        width = dimensions.get("width", 850)
        height = dimensions.get("height", 1100)

        filename = f"{_slugify(title)}-{bid[:12]}.png"
        output_path = ASSETS_DIR / filename

        print(f"  [{bid}] {title}")
        try:
            if render_cover(brief, output_path, force=args.force):
                rendered += 1
            else:
                skipped += 1
        except Exception as e:
            logger.error("  FAILED: %s - %s", filename, e)
            failed += 1

    print(f"\nDone: {rendered} rendered, {skipped} skipped, {failed} failed")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
