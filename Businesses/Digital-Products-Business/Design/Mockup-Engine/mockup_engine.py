#!/usr/bin/env python3
"""Mockup Engine — marketing visuals for finished products.

Generates device frames, social preview graphics, 3D-style book
displays, and Gumroad thumbnail variations from product covers.

Usage:
    from mockup_engine import MockupEngine

    engine = MockupEngine()
    result = engine.generate(
        title="My Workbook",
        product_type="workbook",
        cover_path="path/to/cover.png",
        mockup_types=["device_frame", "social_preview", "display"],
    )
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from math import pi, sin, cos

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# ── Paths ──────────────────────────────────────────────────────────────────────

DESIGN_DIR = Path(__file__).resolve().parent.parent
MOCKUPS_DIR = DESIGN_DIR / "output" / "mockups"
MOCKUPS_DIR.mkdir(parents=True, exist_ok=True)

ASSETS_DIR = DESIGN_DIR.parent / "Products" / "Assets"
PRODUCTS_DIR = DESIGN_DIR.parent / "Products"

# ── Brand Colors ────────────────────────────────────────────────────────────────

import sys
sys.path.insert(0, str(DESIGN_DIR))
from brand import brand_colors as _brand_colors, brand_colors_rgb as _brand_colors_rgb

_bc = _brand_colors()
TEAL = _bc["TEAL"]
SAGE = _bc["SAGE"]
AMBER = _bc["AMBER"]
CORAL = _bc["CORAL"]
OFF_WHITE = _bc["OFF_WHITE"]
GRAY = _bc["GRAY"]
CHARCOAL = _bc["CHARCOAL"]
WHITE = "#FFFFFF"

_bc_rgb = _brand_colors_rgb()
TEAL_RGB = _bc_rgb["TEAL"]
CHARCOAL_RGB = _bc_rgb["CHARCOAL"]
GRAY_RGB = _bc_rgb["GRAY"]
OFF_WHITE_RGB = _bc_rgb["OFF_WHITE"]


# ── Helpers ─────────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slugify(text: str) -> str:
    return text.lower().replace(" ", "-").replace(":", "").replace("--", "-")[:80]


def _lerp_color(c1: tuple, c2: tuple, t: float) -> tuple:
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


# ═══════════════════════════════════════════════════════════════════════════════
# MOCKUP ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class MockupEngine:
    """Generate marketing visuals from product covers and content."""

    def __init__(self):
        self.generated = []
        self.mockup_types = ["device_frame", "social_preview", "display", "thumbnail_variants"]

    def list_types(self) -> list[str]:
        return self.mockup_types

    def generate(
        self,
        title: str,
        product_type: str = "ebook",
        cover_path: str | Path | None = None,
        mockup_types: list[str] | None = None,
        output_dir: str | Path | None = None,
    ) -> dict:
        """Generate mockup visuals for a product.

        Args:
            title: Product title.
            product_type: Type of product.
            cover_path: Path to the cover image.
            mockup_types: List of mockup types to generate.
            output_dir: Override output directory.

        Returns:
            Dict with paths to generated files.
        """
        output_dir = Path(output_dir or MOCKUPS_DIR)
        output_dir.mkdir(parents=True, exist_ok=True)
        slug = _slugify(title)
        mockup_types = mockup_types or ["device_frame", "social_preview", "display"]

        result = {
            "status": "completed",
            "title": title,
            "product_type": product_type,
            "generated_at": _now_iso(),
            "formats": {},
        }

        cover_png_path = self._resolve_cover(cover_path)
        cover_valid = cover_png_path is not None and Path(cover_png_path).exists()

        for mt in mockup_types:
            try:
                if mt == "device_frame":
                    paths = self._render_device_frame(title, slug, cover_png_path, output_dir)
                elif mt == "social_preview":
                    paths = self._render_social_preview(title, product_type, slug, cover_png_path, output_dir)
                elif mt == "display":
                    paths = self._render_display(title, product_type, slug, cover_png_path, output_dir)
                elif mt == "thumbnail_variants":
                    paths = self._render_thumbnail_variants(title, slug, cover_png_path, output_dir)
                else:
                    continue
                result["formats"][mt] = paths
            except Exception as e:
                result["formats"][mt] = {"status": "failed", "error": str(e)}
                result["status"] = "partial_failure"

        self.generated.append(result)
        return result

    # ── Cover resolution ───────────────────────────────────────────────────

    def _resolve_cover(self, cover_path: str | Path | None) -> str | None:
        """Find the cover image by path or convention."""
        if cover_path:
            p = Path(cover_path)
            if p.exists():
                return str(p)
            # Check Products/Assets/
            alt = ASSETS_DIR / p.name
            if alt.exists():
                return str(alt)
        return None

    # ═══════════════════════════════════════════════════════════════════════
    # 1. DEVICE FRAME (HTML/CSS — realistic device bezels)
    # ═══════════════════════════════════════════════════════════════════════

    def _render_device_frame(
        self, title: str, slug: str, cover_path: str | None, out_dir: Path
    ) -> dict:
        """Generate an HTML device-frame mockup page.

        Uses CSS device frames (iPad, iPhone, MacBook) with the
        cover image inset. Looks professional without native rendering.
        """
        cover_url = f"file:///{Path(cover_path).resolve().as_posix()}" if cover_path else ""

        devices_html = ""
        devices = [
            {
                "name": "iPad Pro",
                "class": "ipad",
                "mw": 820, "mh": 1100,
                "bezel": 28, "radius": 36,
                "cam": "top-center",
                "desc": "Tablet Display",
            },
            {
                "name": "iPhone 15 Pro",
                "class": "iphone",
                "mw": 390, "mh": 844,
                "bezel": 12, "radius": 54,
                "cam": "dynamic-island",
                "desc": "Mobile Display",
            },
            {
                "name": "MacBook Pro 16",
                "class": "macbook",
                "mw": 960, "mh": 600,
                "bezel": 20, "radius": 12,
                "desc": "Desktop Display",
            },
        ]

        for dv in devices:
            dclass = dv["class"]
            mw = dv["mw"]
            mh = dv["mh"]
            bezel = dv["bezel"]
            radius = dv["radius"]
            sc_w = int(mw) + bezel * 2
            sc_h = int(mh) + bezel * 2 + (40 if dclass == "macbook" else 0)
            cam_html = ""

            if dv.get("cam") == "dynamic-island":
                cam_html = f'<div class="dynamic-island"></div>'
            elif dv.get("cam") == "top-center":
                cam_html = f'<div class="cam-dot"></div>'

            lid_html = ""
            if dclass == "macbook":
                lid_html = f"""
                <div class="macbook-lid" style="width:{sc_w}px;height:{sc_h-40}px;">
                  <div class="screen-frame" style="width:{mw}px;height:{mh}px;border-radius:{radius}px;">
                    {f'<img src="{cover_url}" style="width:100%;height:100%;object-fit:cover;border-radius:{radius-2}px;"/>' if cover_path else '<div class="mock-placeholder"><span>Cover Preview</span></div>'}
                  </div>
                  <div class="notch"></div>
                </div>
                <div class="macbook-base">
                  <div class="base-cutout"></div>
                </div>"""
            else:
                cam_html = f'<div class="dynamic-island"></div>' if dclass == "iphone" else cam_html
                lid_html = f"""
                <div class="device-screen" style="width:{sc_w}px;height:{sc_h}px;border-radius:{radius+4}px;">
                  <div class="screen-bezel" style="width:{mw}px;height:{mh}px;border-radius:{radius-4}px;">
                    {f'<img src="{cover_url}" style="width:100%;height:100%;object-fit:cover;border-radius:{radius-6}px;"/>' if cover_path else '<div class="mock-placeholder"><span>Cover Preview</span></div>'}
                  </div>
                  {cam_html}
                </div>"""

            devices_html += f"""
            <div class="device-wrapper {dclass}">
              <p class="device-label">{dv['name']} — {dv['desc']}</p>
              {lid_html}
            </div>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Device Mockups</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: linear-gradient(135deg, #f0ede8 0%, #e5e2dc 100%);
    font-family: 'Inter', -apple-system, sans-serif;
    padding: 2em; min-height: 100vh;
  }}
  h1 {{ font-size: 1.6em; color: {CHARCOAL}; margin-bottom: 0.3em; }}
  .product-type {{ color: {GRAY}; font-size: 0.9em; text-transform: uppercase; letter-spacing: 1px; margin-bottom: 2em; }}
  .gallery {{ display: flex; flex-wrap: wrap; gap: 3em; justify-content: center; align-items: flex-start; }}

  .device-wrapper {{ text-align: center; max-width: 100%; }}
  .device-label {{ color: {GRAY}; font-size: 0.8em; margin-bottom: 0.8em; text-transform: uppercase; letter-spacing: 0.5px; }}

  .device-screen {{
    background: {CHARCOAL}; padding: 0; display: inline-flex; align-items: center; justify-content: center;
    box-shadow: 0 8px 40px rgba(0,0,0,0.15), inset 0 0 0 2px rgba(255,255,255,0.1);
    position: relative;
  }}
  .screen-bezel {{ background: #000; overflow: hidden; position: relative; }}
  .screen-bezel img {{ display: block; }}

  .mock-placeholder {{
    width: 100%; height: 100%; min-height: 200px;
    background: linear-gradient(135deg, {GRAY}22, {GRAY}44);
    display: flex; align-items: center; justify-content: center;
    color: {GRAY}; font-size: 1.1em;
  }}

  .dynamic-island {{
    position: absolute; top: 10px; left: 50%; transform: translateX(-50%);
    width: 100px; height: 28px; background: #000;
    border-radius: 18px; z-index: 10;
  }}
  .cam-dot {{
    position: absolute; top: 8px; left: 50%; transform: translateX(-50%);
    width: 8px; height: 8px; background: #222; border: 1px solid #444;
    border-radius: 50%; z-index: 10;
  }}

  .macbook-lid {{ background: #1a1a1a; border-radius: 16px 16px 0 0; display: flex; align-items: center; justify-content: center; position: relative; box-shadow: 0 -4px 20px rgba(0,0,0,0.12); }}
  .macbook-lid .screen-frame {{ overflow: hidden; }}
  .notch {{ width: 120px; height: 6px; background: #1a1a1a; border-radius: 0 0 3px 3px; position: absolute; bottom: -6px; left: 50%; transform: translateX(-50%); }}
  .macbook-base {{ width: 100%; height: 20px; background: #2a2a2a; border-radius: 0 0 8px 8px; position: relative; margin: 0 auto; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }}
  .base-cutout {{ width: 60%; height: 4px; background: #3a3a3a; border-radius: 2px; position: absolute; top: 6px; left: 20%; }}

  @media (max-width: 600px) {{
    .device-wrapper {{ transform: scale(0.5); transform-origin: top center; }}
  }}
</style>
</head>
<body>
  <h1>{title}</h1>
  <p class="product-type">Mockup Gallery</p>
  <div class="gallery">{devices_html}</div>
</body>
</html>"""

        path = out_dir / f"{slug}-device-mockups.html"
        path.write_text(html, encoding="utf-8")
        return {
            "status": "completed",
            "device_mockups_html": str(path),
            "devices": [d["name"] for d in devices],
        }

    # ═══════════════════════════════════════════════════════════════════════
    # 2. SOCIAL PREVIEW GRAPHIC (PNG)
    # ═══════════════════════════════════════════════════════════════════════

    def _render_social_preview(
        self, title: str, product_type: str, slug: str,
        cover_path: str | None, out_dir: Path
    ) -> dict:
        """Generate a social preview PNG (1080x1080) with cover inset."""
        from PIL import Image, ImageDraw, ImageFont

        w, h = 1080, 1080
        img = Image.new("RGB", (w, h), OFF_WHITE_RGB)
        draw = ImageDraw.Draw(img)

        # Background gradient
        for y in range(h):
            t = y / h
            color = _lerp_color(TEAL_RGB, CHARCOAL_RGB, t * 0.7)
            draw.line([(0, y), (w, y)], fill=color)

        # Decorative bar
        draw.rectangle([(0, 0), (w, 6)], fill=TEAL_RGB)

        # Cover image (centered, scaled)
        if cover_path and Path(cover_path).exists():
            try:
                cover = Image.open(cover_path)
                cover.thumbnail((400, 520), Image.LANCZOS)
                cw, ch = cover.size
                cx, cy = (w - cw) // 2, (h - ch) // 2 - 60
                img.paste(cover, (cx, cy))
            except Exception:
                pass

        # Title text
        font_size = 42
        try:
            font = ImageFont.truetype("C:/Windows/Fonts/georgiab.ttf", font_size)
        except (OSError, IOError):
            font = ImageFont.load_default()

        # Product type badge
        try:
            badge_font = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18)
        except (OSError, IOError):
            badge_font = ImageFont.load_default()

        badge = product_type.replace("_", " ").title()
        bbox = draw.textbbox((0, 0), badge, font=badge_font)
        bw = bbox[2] - bbox[0] + 20
        bh = bbox[3] - bbox[1] + 10
        bx, by = (w - bw) // 2, h - 100
        draw.rounded_rectangle(
            [bx, by, bx + bw, by + bh],
            radius=bh // 2, fill=None, outline=(255, 255, 255, 100), width=1,
        )
        draw.text(((w - (bbox[2] - bbox[0])) // 2, by + 5), badge, fill=(255, 255, 255, 200), font=badge_font)

        # Short title below cover or at bottom
        # If cover existed, title is small below cover
        title_y = h - 170 if cover_path else h // 2 - 60
        draw.text((w // 2, title_y), title, fill=WHITE, font=font, anchor="mt")

        path = out_dir / f"{slug}-social-preview.png"
        img.save(str(path), "PNG")
        return {
            "status": "completed",
            "social_preview_png": str(path),
            "dimensions": "1080x1080",
        }

    # ═══════════════════════════════════════════════════════════════════════
    # 3. DISPLAY MOCKUP (HTML — hero section with cover)
    # ═══════════════════════════════════════════════════════════════════════

    def _render_display(
        self, title: str, product_type: str, slug: str,
        cover_path: str | None, out_dir: Path
    ) -> dict:
        """Generate a product display/hero mockup page.

        Shows the cover in a beautiful hero section with product details,
        styled like a Gumroad product page or landing page.
        """
        cover_url = f"file:///{Path(cover_path).resolve().as_posix()}" if cover_path else ""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Product Display</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Inter', -apple-system, sans-serif;
    background: {OFF_WHITE};
    color: {CHARCOAL};
  }}
  .hero {{
    background: linear-gradient(135deg, {TEAL} 0%, {CHARCOAL} 100%);
    padding: 4em 2em; text-align: center; color: white;
  }}
  .hero h1 {{
    font-family: 'Georgia', serif;
    font-size: clamp(1.8em, 5vw, 3.2em);
    max-width: 800px; margin: 0 auto 0.5em;
    line-height: 1.2;
  }}
  .hero .type {{
    display: inline-block;
    background: rgba(255,255,255,0.15);
    padding: 0.4em 1.2em; border-radius: 999px;
    font-size: 0.85em; text-transform: uppercase;
    letter-spacing: 1px; margin-bottom: 1.5em;
  }}
  .cover-display {{
    margin: -3em auto 3em;
    max-width: 300px;
    border-radius: 12px;
    box-shadow: 0 12px 48px rgba(0,0,0,0.2);
    overflow: hidden;
  }}
  .cover-display img {{
    width: 100%; display: block;
  }}
  .details {{ max-width: 800px; margin: 3em auto; padding: 0 2em; }}
  .details h2 {{ font-size: 1.3em; color: {TEAL}; margin: 2em 0 0.5em; }}
  .details ul {{ padding-left: 1.2em; line-height: 1.8; color: {GRAY}; }}
  .details li {{ margin: 0.3em 0; }}
  .cta-box {{
    background: white; border-radius: 16px; padding: 2em;
    text-align: center; margin: 3em auto; max-width: 500px;
    box-shadow: 0 4px 16px rgba(0,0,0,0.06);
  }}
  .cta-box .price {{
    font-size: 2em; font-weight: 700; color: {CHARCOAL};
    margin-bottom: 0.5em;
  }}
  .cta-box .button {{
    display: inline-block;
    background: {TEAL}; color: white;
    padding: 0.8em 2.5em; border-radius: 999px;
    text-decoration: none; font-weight: 600;
    transition: transform 0.2s;
  }}
  .cta-box .button:hover {{ transform: scale(1.05); }}
  footer {{
    text-align: center; padding: 3em;
    color: {GRAY}; font-size: 0.85em;
  }}
</style>
</head>
<body>
  <section class="hero">
    <div class="type">{product_type.replace('_', ' ').title()}</div>
    <h1>{title}</h1>
    <p style="opacity:0.8;font-size:1.05em;">Blueprint Studios</p>
  </section>
  {"<div class='cover-display'><img src='" + cover_url + "' alt='Cover'/></div>" if cover_url else ""}
  <section class="details">
    <h2>About This Product</h2>
    <p style="line-height:1.7;color:{GRAY};">Professionally designed and brand-consistent digital product created with Blueprint Studios' design system.</p>
    <h2>What's Inside</h2>
    <ul>
      <li>Professionally designed interior layout</li>
      <li>Brand-consistent typography and color</li>
      <li>Multiple export formats</li>
      <li>Print-ready option</li>
    </ul>
  </section>
  <div class="cta-box">
    <div class="price">$9.99</div>
    <a href="#" class="button">Add to Cart</a>
  </div>
  <footer>
    <p>Blueprint Studios &middot; Mockup Preview</p>
  </footer>
</body>
</html>"""

        path = out_dir / f"{slug}-product-display.html"
        path.write_text(html, encoding="utf-8")
        return {
            "status": "completed",
            "product_display_html": str(path),
        }

    # ═══════════════════════════════════════════════════════════════════════
    # 4. THUMBNAIL VARIANTS (PNG from cover)
    # ═══════════════════════════════════════════════════════════════════════

    def _render_thumbnail_variants(
        self, title: str, slug: str, cover_path: str | None, out_dir: Path
    ) -> dict:
        """Generate Gumroad thumbnail variations from the cover.

        Creates:
        - 16:9 wide thumbnail (Gumroad)
        - 1:1 square thumbnail (social)
        - 4:3 thumbnail (email)
        """
        if not cover_path or not Path(cover_path).exists():
            return {"status": "skipped", "error": "No cover image available"}

        from PIL import Image

        cover = Image.open(cover_path)
        variants = {}
        sizes = {
            "gumroad_thumbnail": (1280, 720),
            "square_thumbnail": (1080, 1080),
            "email_thumbnail": (600, 450),
        }

        for name, (tw, th) in sizes.items():
            try:
                # Create a canvas, paste cover centered
                thumb = Image.new("RGB", (tw, th), OFF_WHITE_RGB)
                cv = cover.copy()
                scale = min(tw / cv.width * 0.8, th / cv.height * 0.8)
                cv.thumbnail((int(cv.width * scale), int(cv.height * scale)), Image.LANCZOS)
                cx, cy = (tw - cv.width) // 2, (th - cv.height) // 2
                thumb.paste(cv, (cx, cy))
                vpath = out_dir / f"{slug}-{name}.png"
                thumb.save(str(vpath), "PNG")
                variants[name] = str(vpath)
            except Exception as e:
                variants[name] = {"error": str(e)}

        return {
            "status": "completed",
            **variants,
        }


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Mockup Engine")
    parser.add_argument("--title", required=True, help="Product title")
    parser.add_argument("--product-type", default="ebook", help="Product type")
    parser.add_argument("--cover", default="", help="Path to cover image")
    parser.add_argument(
        "--types", nargs="+",
        dest="mockup_types",
        default=["device_frame", "social_preview", "display", "thumbnail_variants"],
        choices=MockupEngine().list_types(),
        help="Mockup types to generate",
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    engine = MockupEngine()
    cover = args.cover if args.cover else None
    result = engine.generate(
        title=args.title,
        product_type=args.product_type,
        cover_path=cover,
        mockup_types=args.mockup_types,
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        status = result["status"]
        print(f"\n[{'OK' if status == 'completed' else 'PE'}] Mockup Engine — {status.upper()}")
        print(f"  Title:    {result['title']}")
        print(f"  Type:     {result['product_type']}")
        for mtype, info in result["formats"].items():
            if isinstance(info, dict) and "status" in info:
                icon = "OK" if info["status"] == "completed" else "SK" if info["status"] == "skipped" else "ER"
                path = next((v for v in info.values() if isinstance(v, str)), "")
                print(f"    {mtype:20s} [{icon}] {path[:80]}")
            elif isinstance(info, dict):
                print(f"    {mtype:20s}")
                for k, v in info.items():
                    if isinstance(v, str):
                        print(f"      {k:25s} {v}")
        print()


if __name__ == "__main__":
    main()
