#!/usr/bin/env python3
"""Render design brief JSONs as HTML preview files.

Reads cover briefs from Design/output/briefs/ and social briefs from
Design/output/social/, generates self-contained HTML previews.

Usage:
    python render_brief_previews.py                              # All briefs
    python render_brief_previews.py --brief-type cover           # Covers only
    python render_brief_previews.py --brief-type social          # Social only
    python render_brief_previews.py --brief-id COVER-...         # Single brief
    python render_brief_previews.py --list                       # List briefs
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

DESIGN_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = DESIGN_DIR / "output"
BRIEFS_DIR = OUTPUT_DIR / "briefs"
SOCIAL_DIR = OUTPUT_DIR / "social"
COVERS_DIR = OUTPUT_DIR / "images" / "covers"
SOCIAL_IMAGES_DIR = OUTPUT_DIR / "images"

# Also output to Products/Assets/ for cover previews
PRODUCTS_DIR = DESIGN_DIR.parent / "Products"
PRODUCT_ASSETS_DIR = PRODUCTS_DIR / "Assets"

for d in [COVERS_DIR, SOCIAL_IMAGES_DIR, PRODUCT_ASSETS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Brand constants ────────────────────────────────────────────────────────

TEAL = "#4A9E8E"
SAGE = "#8CBEB2"
AMBER = "#E8A87C"
CORAL = "#D98A7A"
OFF_WHITE = "#F7F5F0"
WARM_GRAY = "#8C8A86"
CHARCOAL = "#2D2A26"
GRADIENT_HERO = "linear-gradient(135deg, #4A9E8E 0%, #2D2A26 100%)"


def slugify(text: str) -> str:
    """Slugify a title for filename use."""
    return text.lower().replace(" ", "-").replace(":", "")[:60]


def render_cover_preview(brief: dict) -> str:
    """Generate self-contained HTML preview for a product cover brief."""
    dims = brief.get("dimensions", {})
    w = dims.get("width", 1200)
    h = dims.get("height", 1800)
    colors = brief.get("colors", {})
    bg = colors.get("background", OFF_WHITE)
    gradient = colors.get("background_gradient", GRADIENT_HERO)
    title = brief.get("title", "Untitled")
    subtitle = brief.get("subtitle", "")
    pt = brief.get("product_type", "ebook")

    scale = 0.3  # scale for preview
    pw = int(w * scale)
    ph = int(h * scale)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} — Cover Preview</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: {WARM_GRAY};
    display: flex; align-items: center; justify-content: center;
    min-height: 100vh; font-family: 'Georgia', serif;
  }}
  .mockup {{
    width: {pw}px; height: {ph}px;
    background: {bg};
    background-image: {gradient};
    border-radius: 8px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 20px; position: relative;
    overflow: hidden;
  }}
  .ornament {{ position: absolute; bottom: 0; left: 0; right: 0; height: 8px; background: {TEAL}; }}
  .label {{ position: absolute; top: 12px; left: 12px; font-size: 9px; color: {WARM_GRAY}; text-transform: uppercase; letter-spacing: 1px; font-family: 'Inter', sans-serif; }}
  h1 {{
    font-family: 'Georgia', serif; font-weight: 700;
    color: {CHARCOAL}; text-align: center;
    font-size: clamp(18px, 3.5vw, {int(pw * 0.055)}px);
    line-height: 1.25; max-width: 85%;
    margin-bottom: 8px;
  }}
  .subtitle {{
    font-family: 'Inter', sans-serif; font-weight: 400;
    color: {WARM_GRAY}; text-align: center;
    font-size: clamp(10px, 1.8vw, {int(pw * 0.03)}px);
    max-width: 80%;
  }}
  .badge {{
    margin-top: 16px;
    background: {TEAL}; color: #fff;
    padding: 4px 14px; border-radius: 999px;
    font-family: 'Inter', sans-serif;
    font-size: 9px; font-weight: 600;
    text-transform: uppercase; letter-spacing: 0.5px;
  }}
  .specs {{ margin-top: 20px; font-family: 'Inter', sans-serif; font-size: 11px; color: {WARM_GRAY}; text-align: center; }}
</style>
</head>
<body>
<div class="mockup">
  <div class="label">{pt.upper()} &middot; {w}&times;{h}px</div>
  <div class="ornament"></div>
  <h1>{title}</h1>
  {f'<div class="subtitle">{subtitle}</div>' if subtitle else ''}
  <div class="badge">{pt.replace("_", " ").title()}</div>
  <div class="specs">{w}&times;{h}px &middot; {dims.get("ratio", "auto")} &middot; Safe zone: {dims.get("safe_zone", "N/A")}px</div>
</div>
</body>
</html>"""


def render_social_preview(brief: dict) -> str:
    """Generate self-contained HTML preview for a social graphic brief."""
    dims = brief.get("dimensions", {})
    w = dims.get("width", 1080)
    h = dims.get("height", 1080)
    colors = brief.get("colors", {})
    bg = colors.get("background", OFF_WHITE)
    gradient = colors.get("gradient", GRADIENT_HERO)
    primary_text = colors.get("primary_text", CHARCOAL)
    accent = colors.get("accent", TEAL)

    topic = brief.get("topic", "Wellness Post")
    platform = brief.get("platform", "instagram")
    post_type = brief.get("post_type", "feed")

    scale = 0.35
    pw = int(w * scale)
    ph = int(h * scale)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{topic} — Social Preview</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: {WARM_GRAY};
    display: flex; align-items: center; justify-content: center;
    min-height: 100vh; font-family: 'Inter', sans-serif;
  }}
  .mockup {{
    width: {pw}px; height: {ph}px;
    background: {bg};
    background-image: {gradient};
    border-radius: 8px;
    box-shadow: 0 8px 32px rgba(0,0,0,0.2);
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 24px; position: relative;
    overflow: hidden;
  }}
  .ornament {{
    position: absolute; top: 0; left: 0; right: 0;
    height: 4px; background: {accent};
  }}
  .label {{
    position: absolute; top: 10px; left: 12px;
    font-size: 8px; color: {WARM_GRAY};
    text-transform: uppercase; letter-spacing: 1px;
    font-family: 'Inter', sans-serif;
  }}
  h2 {{
    font-family: 'Georgia', serif; font-weight: 700;
    color: {primary_text}; text-align: center;
    font-size: clamp(14px, 2.5vw, {int(pw * 0.06)}px);
    line-height: 1.3; max-width: 85%;
    margin-bottom: 8px;
  }}
  .body-text {{
    font-family: 'Inter', sans-serif; font-weight: 400;
    color: {colors.get("cta_highlight", AMBER)}; text-align: center;
    font-size: clamp(9px, 1.4vw, {int(pw * 0.035)}px);
    max-width: 80%; opacity: 0.85;
  }}
  .cta {{
    margin-top: 14px;
    background: {accent}; color: #fff;
    padding: 5px 16px; border-radius: 999px;
    font-family: 'Inter', sans-serif;
    font-size: 9px; font-weight: 600;
  }}
  .specs {{
    position: absolute; bottom: 8px; right: 10px;
    font-family: 'Inter', sans-serif; font-size: 8px;
    color: {WARM_GRAY}; opacity: 0.6;
  }}
</style>
</head>
<body>
<div class="mockup">
  <div class="ornament"></div>
  <div class="label">{platform} &middot; {post_type}</div>
  <h2>{topic}</h2>
  {f'<div class="body-text">{brief.get("body_text", "")}</div>' if brief.get("body_text") else ""}
  {f'<div class="cta">{brief.get("cta", "")}</div>' if brief.get("cta") else ""}
  <div class="specs">{w}&times;{h}px</div>
</div>
</body>
</html>"""


def load_briefs(brief_dir: Path) -> list[dict]:
    """Load all JSON briefs from a directory."""
    briefs = []
    for f in sorted(brief_dir.glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            briefs.append(data)
        except (json.JSONDecodeError, OSError) as e:
            print(f"  [SKIP] {f.name}: {e}")
    return briefs


def render_all_covers() -> int:
    """Render all cover briefs to HTML previews. Returns count."""
    briefs = load_briefs(BRIEFS_DIR)
    if not briefs:
        print("  No cover briefs found.")
        return 0

    count = 0
    for brief in briefs:
        title = brief.get("title", "Untitled")
        html = render_cover_preview(brief)

        # Save to Design/output/images/covers/
        outfile = COVERS_DIR / f"{slugify(title)}-cover-preview.html"
        outfile.write_text(html, encoding="utf-8")

        # Save to Products/Assets/ with the same naming pattern as PNG covers
        asset_file = PRODUCT_ASSETS_DIR / f"{slugify(title)}-COVER-PREVIEW.html"
        asset_file.write_text(html, encoding="utf-8")

        print(f"  [OK] {title[:45]:<45} → {outfile.name}")
        count += 1
    return count


def render_all_social() -> int:
    """Render all social briefs to HTML previews. Returns count."""
    briefs = load_briefs(SOCIAL_DIR)
    if not briefs:
        print("  No social briefs found.")
        return 0

    count = 0
    for brief in briefs:
        topic = brief.get("topic", "Social Post")
        html = render_social_preview(brief)

        outfile = SOCIAL_IMAGES_DIR / f"social-{slugify(topic[:30])}-preview.html"
        outfile.write_text(html, encoding="utf-8")
        print(f"  [OK] {topic[:45]:<45} → {outfile.name}")
        count += 1
    return count


def list_briefs() -> None:
    """List all briefs with status."""
    print("\nCover Briefs:")
    for f in sorted(BRIEFS_DIR.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            print(f"  [{d.get('status','?')}] {d.get('brief_id',''):<40} {d.get('title','')[:40]}")
        except Exception:
            print(f"  [?] {f.name}")

    print("\nSocial Briefs:")
    for f in sorted(SOCIAL_DIR.glob("*.json")):
        try:
            d = json.loads(f.read_text(encoding="utf-8"))
            print(f"  [{d.get('status','?')}] {d.get('brief_id',''):<40} {d.get('topic','')[:40]}")
        except Exception:
            print(f"  [?] {f.name}")


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description="Render design briefs as HTML previews")
    parser.add_argument("--brief-type", choices=["cover", "social", "all"], default="all")
    parser.add_argument("--brief-id", type=str, default="")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()

    if args.list:
        list_briefs()
        sys.exit(0)

    total = 0
    if args.brief_type in ("cover", "all"):
        print("\nRendering cover previews...")
        c = render_all_covers()
        total += c

    if args.brief_type in ("social", "all"):
        print("\nRendering social previews...")
        s = render_all_social()
        total += s

    print(f"\n[DONE] Rendered {total} preview(s)")


if __name__ == "__main__":
    main()
