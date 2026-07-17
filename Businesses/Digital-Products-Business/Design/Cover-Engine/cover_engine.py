#!/usr/bin/env python3
"""Cover Engine v2 — print-ready cover generation with brand identity.

Generates actual cover images and print-ready PDFs using Pillow,
with full brand styling, bleed, and crop marks. Integrates with
the existing design_pipeline.py brief system and the Export Engine.

Usage:
    from cover_engine import CoverEngine

    engine = CoverEngine()
    result = engine.generate(
        title="The CBT Anxiety Relief Workbook",
        subtitle="Evidence-based techniques for daily calm",
        product_type="workbook",
    )

Output: cover PNG, print-ready PDF with bleed/crop marks, thumbnail PNG.
"""

from __future__ import annotations

import json
import math
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# ── Paths ──────────────────────────────────────────────────────────────────────

DESIGN_DIR = Path(__file__).resolve().parent.parent
COVERS_DIR = DESIGN_DIR / "output" / "images" / "covers"
COVERS_DIR.mkdir(parents=True, exist_ok=True)

PRODUCTS_DIR = DESIGN_DIR.parent / "Products"
PRODUCT_ASSETS_DIR = PRODUCTS_DIR / "Assets"
PRODUCT_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

# ── Brand Colors (RGB) ─────────────────────────────────────────────────────────

import sys
sys.path.insert(0, str(DESIGN_DIR))
from brand import brand_colors_rgb as _brand_colors_rgb

_bc = _brand_colors_rgb()
TEAL = _bc["TEAL"]
SAGE = _bc["SAGE"]
AMBER = _bc["AMBER"]
CORAL = _bc["CORAL"]
OFF_WHITE = _bc["OFF_WHITE"]
WARM_GRAY = _bc["GRAY"]
CHARCOAL = _bc["CHARCOAL"]
WHITE = (255, 255, 255)
GRADIENT_TOP = TEAL
GRADIENT_BOTTOM = CHARCOAL


# ── Helpers ─────────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slugify(text: str) -> str:
    return text.lower().replace(" ", "-").replace(":", "").replace("--", "-")[:80]


def _lerp_color(c1: tuple, c2: tuple, t: float) -> tuple:
    """Linearly interpolate between two RGB colors."""
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


# ── Product Type Config ────────────────────────────────────────────────────────

PRODUCT_TYPE_CONFIG = {
    "ebook": {
        "dimensions": (1200, 1800),
        "ratio": "2:3",
        "dpi": 300,
        "safe": 60,
        "print_size_mm": (129, 198),  # approx 5×8 in mm
        "description": "Ebook Cover",
    },
    "workbook": {
        "dimensions": (850, 1100),
        "ratio": "8.5:11",
        "dpi": 300,
        "safe": 40,
        "print_size_mm": (216, 279),  # US Letter
        "description": "Workbook Cover",
    },
    "planner": {
        "dimensions": (850, 1100),
        "ratio": "8.5:11",
        "dpi": 300,
        "safe": 40,
        "print_size_mm": (216, 279),
        "description": "Planner Cover",
    },
    "journal": {
        "dimensions": (1200, 1800),
        "ratio": "2:3",
        "dpi": 300,
        "safe": 60,
        "print_size_mm": (129, 198),
        "description": "Journal Cover",
    },
    "guide": {
        "dimensions": (1200, 1800),
        "ratio": "2:3",
        "dpi": 300,
        "safe": 60,
        "print_size_mm": (129, 198),
        "description": "Guide Cover",
    },
    "checklist": {
        "dimensions": (1080, 1080),
        "ratio": "1:1",
        "dpi": 72,
        "safe": 50,
        "print_size_mm": None,
        "description": "Square Social Cover",
    },
    "tracker": {
        "dimensions": (850, 1100),
        "ratio": "8.5:11",
        "dpi": 300,
        "safe": 40,
        "print_size_mm": (216, 279),
        "description": "Tracker Cover",
    },
    "cheatsheet": {
        "dimensions": (1080, 1080),
        "ratio": "1:1",
        "dpi": 72,
        "safe": 50,
        "print_size_mm": None,
        "description": "Cheat Sheet Cover",
    },
    "sop": {
        "dimensions": (850, 1100),
        "ratio": "8.5:11",
        "dpi": 300,
        "safe": 40,
        "print_size_mm": (216, 279),
        "description": "SOP Cover",
    },
}

DEFAULT_CONFIG = PRODUCT_TYPE_CONFIG["ebook"]


# ═══════════════════════════════════════════════════════════════════════════════
# COVER ENGINE v2
# ═══════════════════════════════════════════════════════════════════════════════

class CoverEngine:
    """Generate brand-consistent covers with print-ready output."""

    def __init__(self):
        self.generated = []

    # ── Public API ──────────────────────────────────────────────────────────

    def generate(
        self,
        title: str,
        subtitle: str = "",
        product_type: str = "ebook",
        author: str = "Blueprint Studios",
        output_dir: str | Path | None = None,
        image_path: str | Path | None = None,
    ) -> dict:
        """Generate a complete cover (PNG + print-ready PDF + thumbnail).

        Args:
            title: Product title.
            subtitle: Optional tagline or subtitle.
            product_type: Type of product (ebook, workbook, journal, etc.).
            author: Author or brand attribution.
            output_dir: Override output directory.

        Returns:
            Dict with paths to generated files and metadata.
        """
        slug = _slugify(title)
        cfg = PRODUCT_TYPE_CONFIG.get(product_type, DEFAULT_CONFIG)
        canvas_w, canvas_h = cfg["dimensions"]
        safe = cfg["safe"]
        output_dir = Path(output_dir or PRODUCT_ASSETS_DIR)

        # Try Pollinations background first, fall back to programmatic
        if image_path is None:
            try:
                from pollinations_integration import generate_background
                bg_path = generate_background(
                    title=title,
                    product_type=product_type,
                    dimensions=(canvas_w, canvas_h),
                )
                if bg_path:
                    image_path = bg_path
            except Exception:
                pass

        # Build the cover image using Pillow
        from PIL import Image, ImageDraw, ImageFont

        img = Image.new("RGB", (canvas_w, canvas_h), OFF_WHITE)
        draw = ImageDraw.Draw(img)

        # If we have a Pollinations-generated background, paste it
        if image_path:
            try:
                bg = Image.open(str(image_path)).resize((canvas_w, canvas_h), Image.LANCZOS)
                img.paste(bg, (0, 0))
                img = img.copy()
                draw = ImageDraw.Draw(img)
            except Exception:
                image_path = None  # Fall through to programmatic background

        if not image_path:
            self._draw_background(draw, canvas_w, canvas_h, product_type)

        # Decorative bars
        self._draw_decorative_bars(draw, canvas_w, canvas_h)

        # Title text
        self._draw_title(draw, title, canvas_w, canvas_h, safe)

        # Subtitle
        if subtitle:
            self._draw_subtitle(draw, subtitle, canvas_w, canvas_h, safe)

        # Badge
        self._draw_badge(draw, product_type, canvas_w, canvas_h, safe)

        # Author line
        self._draw_author(draw, author, canvas_w, canvas_h, safe)

        # Save digital PNG
        digital_path = output_dir / f"{slug}-cover.png"
        img.save(str(digital_path), "PNG", dpi=(cfg["dpi"], cfg["dpi"]))

        # Save thumbnail (smaller version)
        thumb = img.copy()
        thumb.thumbnail((400, 600), Image.LANCZOS)
        thumb_path = output_dir / f"{slug}-thumbnail.png"
        thumb.save(str(thumb_path), "PNG")

        # Generate print-ready PDF (if print dimensions available)
        print_pdf_path = None
        if cfg["print_size_mm"]:
            print_pdf_path = self._generate_print_pdf(
                title, subtitle, product_type, author, cfg, slug, output_dir
            )

        # Generate a brief JSON for downstream use
        brief_path = self._generate_brief_json(
            title, subtitle, product_type, author, cfg, slug, output_dir
        )

        result = {
            "status": "completed",
            "title": title,
            "subtitle": subtitle,
            "product_type": product_type,
            "generated_at": _now_iso(),
            "dimensions": f"{canvas_w}x{canvas_h}px ({cfg['ratio']})",
            "formats": {
                "digital_png": str(digital_path),
                "thumbnail": str(thumb_path),
            },
        }
        if print_pdf_path:
            result["formats"]["print_pdf"] = str(print_pdf_path)

        self.generated.append(result)
        return result

    # ── Background ──────────────────────────────────────────────────────────

    def _draw_background(
        self, draw, w: int, h: int, product_type: str
    ):
        """Draw background gradient with optional pattern overlay."""
        from PIL import Image

        # Vertical gradient: teal → charcoal for deep products,
        # off-white → light sage for lighter products
        if product_type in ("workbook", "journal", "guide", "sop"):
            bg_top = TEAL
            bg_bot = CHARCOAL
        elif product_type in ("planner", "tracker"):
            bg_top = SAGE
            bg_bot = TEAL
        elif product_type in ("checklist", "cheatsheet"):
            bg_top = OFF_WHITE
            bg_bot = (230, 225, 218)  # slightly darker off-white
        else:
            bg_top = TEAL
            bg_bot = CHARCOAL

        for y in range(h):
            t = y / h
            color = _lerp_color(bg_top, bg_bot, t)
            draw.line([(0, y), (w, y)], fill=color)

    def _draw_decorative_bars(self, draw, w: int, h: int):
        """Top and bottom decorative bars."""
        # Top bar
        bar_h = max(6, h // 90)
        draw.rectangle([(0, 0), (w, bar_h)], fill=TEAL)
        # Bottom bar
        draw.rectangle([(0, h - bar_h), (w, h)], fill=TEAL)

        # Thin accent line below top bar
        line_y = bar_h + max(4, h // 180)
        draw.line([(w * 0.1, line_y), (w * 0.9, line_y)], fill=SAGE, width=1)

    # ── Title ───────────────────────────────────────────────────────────────

    def _draw_title(
        self, draw, title: str, w: int, h: int, safe: int
    ):
        """Draw the main title centered in the safe zone."""
        from PIL import ImageFont

        # Find font size that fits
        font_size = min(w // 12, h // 16)
        font_size = max(font_size, 20)

        try:
            font = ImageFont.truetype(
                "C:/Windows/Fonts/georgiab.ttf", font_size
            )
        except (OSError, IOError):
            font = ImageFont.load_default()

        # Word wrap to fit within safe zone
        max_width = w - safe * 4
        lines = self._wrap_text(title, font, max_width)
        line_h = font_size + 6

        total_h = len(lines) * line_h
        start_y = (h // 2) - (total_h // 2) - (h // 10)

        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_w = bbox[2] - bbox[0]
            x = (w - line_w) // 2
            # Draw subtle shadow
            draw.text((x + 3, start_y + 3), line, fill=(0, 0, 0, 30), font=font)
            draw.text((x, start_y), line, fill=WHITE, font=font)
            start_y += line_h

    def _draw_subtitle(
        self, draw, subtitle: str, w: int, h: int, safe: int
    ):
        """Draw the subtitle below the title."""
        from PIL import ImageFont
        font_size = max(14, w // 28)
        try:
            font = ImageFont.truetype(
                "C:/Windows/Fonts/georgia.ttf", font_size
            )
        except (OSError, IOError):
            font = ImageFont.load_default()

        lines = self._wrap_text(subtitle, font, w - safe * 4)
        line_h = font_size + 4
        total_h = len(lines) * line_h
        title_center = h // 2 - h // 10
        start_y = title_center + max(20, h // 20)

        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            line_w = bbox[2] - bbox[0]
            x = (w - line_w) // 2
            draw.text((x, start_y), line, fill=(255, 255, 255, 200), font=font)
            start_y += line_h

    def _draw_badge(
        self, draw, product_type: str, w: int, h: int, safe: int
    ):
        """Draw a product type badge at top of safe zone."""
        from PIL import ImageFont
        label = product_type.replace("_", " ").title()
        font_size = max(10, w // 55)
        try:
            font = ImageFont.truetype(
                "C:/Windows/Fonts/arial.ttf", font_size
            )
        except (OSError, IOError):
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), label, font=font)
        tw = bbox[2] - bbox[0] + 20
        th = bbox[3] - bbox[1] + 10
        bx = (w - tw) // 2
        by = safe + 10

        draw.rounded_rectangle(
            [bx, by, bx + tw, by + th],
            radius=th // 2,
            fill=None,
            outline=(255, 255, 255, 120),
            width=1,
        )
        tx = (w - (bbox[2] - bbox[0])) // 2
        draw.text((tx, by + 5), label, fill=(255, 255, 255, 200), font=font)

    def _draw_author(
        self, draw, author: str, w: int, h: int, safe: int
    ):
        """Draw the author line at bottom of safe zone."""
        from PIL import ImageFont
        font_size = max(10, w // 50)
        try:
            font = ImageFont.truetype(
                "C:/Windows/Fonts/arial.ttf", font_size
            )
        except (OSError, IOError):
            font = ImageFont.load_default()

        bbox = draw.textbbox((0, 0), author, font=font)
        tw = bbox[2] - bbox[0]
        x = (w - tw) // 2
        y = h - safe - font_size - 10

        draw.text((x, y), author, fill=(255, 255, 255, 180), font=font)

        # Decorative line above author
        line_w = w * 0.3
        draw.line(
            [(w - line_w) // 2, y - 6, (w + line_w) // 2, y - 6],
            fill=(255, 255, 255, 80),
            width=1,
        )

    # ── Print-Ready PDF ─────────────────────────────────────────────────────

    def _generate_print_pdf(
        self,
        title: str,
        subtitle: str,
        product_type: str,
        author: str,
        cfg: dict,
        slug: str,
        output_dir: Path,
    ) -> Path:
        """Generate a print-ready PDF cover with bleed and crop marks.

        Builds the cover at the correct print size + 3mm bleed, then
        renders as an fpdf2 document with trim marks.
        """
        from fpdf import FPDF

        w_mm, h_mm = cfg["print_size_mm"]
        bleed = 3
        pw = w_mm + bleed * 2  # page width including bleed
        ph = h_mm + bleed * 2  # page height including bleed

        class CoverPDF(FPDF):
            def _draw_crop_marks(self):
                """Draw A4 trim box and corner crop marks."""
                self.set_draw_color(0, 0, 0)
                self.set_line_width(0.25)
                # Trim box (bleed offset from edges)
                trim_x = bleed
                trim_y = bleed
                self.rect(trim_x, trim_y, w_mm, h_mm)
                # Corner crop marks
                cb = 4
                corners = [
                    (trim_x, trim_y),
                    (trim_x + w_mm, trim_y),
                    (trim_x, trim_y + h_mm),
                    (trim_x + w_mm, trim_y + h_mm),
                ]
                for ox, oy in corners:
                    self.line(ox - cb, oy, ox + cb, oy)
                    self.line(ox, oy - cb, ox, oy + cb)

        pdf = CoverPDF(unit="mm", format=(pw, ph))
        pdf.set_auto_page_break(auto=False)
        pdf.add_page()

        # Use the Pillow-rendered cover image inset into the PDF
        # Since we can't embed the PNG with print-quality CMYK via fpdf2,
        # we render SVG-like elements directly in the PDF

        # Background fill extending to bleed edge
        pdf.set_fill_color(*TEAL)
        pdf.rect(0, 0, pw, ph, "F")

        # Gradient effect (horizontal bands approximating gradient)
        steps = 20
        band_h = ph / steps
        for i in range(steps):
            t = i / steps
            color = _lerp_color(
                (74, 158, 142) if product_type in ("workbook", "journal", "guide", "sop") else TEAL,
                (45, 42, 38) if product_type in ("workbook", "journal", "guide", "sop") else CHARCOAL,
                t,
            )
            pdf.set_fill_color(*color)
            y = i * band_h
            pdf.rect(0, y, pw, band_h + 1, "F")

        # Decorative bars
        bar_h_pdf = 3
        pdf.set_fill_color(*TEAL)
        pdf.rect(0, 0, pw, bar_h_pdf, "F")
        pdf.rect(0, ph - bar_h_pdf, pw, bar_h_pdf, "F")

        # Title centered in trim area
        pdf.set_y(ph * 0.4)
        pdf.set_font("Helvetica", "B", w_mm * 0.22)
        pdf.set_text_color(255, 255, 255)
        pdf.multi_cell(w_mm, w_mm * 0.12, title, align="C")

        # Subtitle
        if subtitle:
            pdf.set_font("Helvetica", "", w_mm * 0.1)
            pdf.set_text_color(255, 255, 255)
            pdf.set_y(ph * 0.4 + w_mm * 0.12 * 3)
            pdf.cell(w_mm, w_mm * 0.08, subtitle, align="C")

        # Author
        pdf.set_font("Helvetica", "", w_mm * 0.08)
        pdf.set_text_color(255, 255, 255)
        pdf.set_y(ph - bleed - 10)
        pdf.cell(w_mm, 6, author, align="C")

        # Crop marks
        pdf._draw_crop_marks()

        path = output_dir / f"{slug}-COVER-PRINT.pdf"
        pdf.output(str(path))
        return path

    # ── Brief JSON ──────────────────────────────────────────────────────────

    def _generate_brief_json(
        self,
        title: str,
        subtitle: str,
        product_type: str,
        author: str,
        cfg: dict,
        slug: str,
        output_dir: Path,
    ) -> Path:
        """Generate a cover brief JSON for downstream tools."""
        brief = {
            "brief_id": f"COVER-{datetime.now(timezone.utc).strftime('%Y-%m-%d')}-{slug[:8].upper()}",
            "brief_type": "cover_engine_v2",
            "generated_at": _now_iso(),
            "title": title,
            "subtitle": subtitle,
            "product_type": product_type,
            "author": author,
            "dimensions": {
                "digital": {
                    "width": cfg["dimensions"][0],
                    "height": cfg["dimensions"][1],
                    "ratio": cfg["ratio"],
                    "dpi": cfg["dpi"],
                },
            },
            "brand_colors": {
                "teal": "#4A9E8E",
                "charcoal": "#2D2A26",
                "sage": "#8CBEB2",
                "off_white": "#F7F5F0",
            },
            "typography": {
                "title": "Georgia Bold",
                "body": "Arial",
                "scale": "Responsive to canvas size",
            },
            "print_specs": {
                "has_print": cfg["print_size_mm"] is not None,
                "bleed_mm": 3,
                "crop_marks": True,
                "color_space": "RGB (fpdf2) — pre-press CMYK conversion required",
            },
        }
        path = output_dir / f"{slug}-cover-brief.json"
        path.write_text(
            json.dumps(brief, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        return path

    # ── Utilities ──────────────────────────────────────────────────────────

    @staticmethod
    def _wrap_text(text: str, font, max_width: int) -> list[str]:
        """Simple word-wrap for Pillow text."""
        words = text.split()
        lines = []
        current = ""
        for word in words:
            test = f"{current} {word}".strip()
            # Approximate width using font size
            test_width = len(test) * (font.size * 0.55)
            if test_width > max_width:
                if current:
                    lines.append(current)
                current = word
            else:
                current = test
        if current:
            lines.append(current)
        return lines or [text]


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Cover Engine v2")
    parser.add_argument("--title", required=True, help="Product title")
    parser.add_argument("--subtitle", default="", help="Product subtitle")
    parser.add_argument(
        "--product-type",
        default="ebook",
        choices=list(PRODUCT_TYPE_CONFIG.keys()),
        help="Product type",
    )
    parser.add_argument("--author", default="Blueprint Studios", help="Author line")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    engine = CoverEngine()
    result = engine.generate(
        title=args.title,
        subtitle=args.subtitle,
        product_type=args.product_type,
        author=args.author,
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        status = result["status"]
        print(f"\n[{'OK' if status == 'completed' else 'FAIL'}] Cover Engine v2 — {status.upper()}")
        print(f"  Title:      {result['title']}")
        print(f"  Type:       {result['product_type']}")
        print(f"  Dimensions: {result['dimensions']}")
        print(f"  Formats:")
        for fmt, path in result["formats"].items():
            kb = Path(path).stat().st_size / 1024 if Path(path).exists() else 0
            print(f"    {fmt:12s} → {path}  ({kb:.0f} KB)")
        print()


if __name__ == "__main__":
    main()
