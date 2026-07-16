#!/usr/bin/env python3
"""Banner design generator — produces platform-specific banner specs and code.

Generates banner design specifications for all major platforms with brand
colors, dimensions, typography, and optional Pollinations image URLs.

Usage:
    python banner_generator.py                         # List all platform specs
    python banner_generator.py --platform instagram     # Get Instagram banner spec
    python banner_generator.py --platform linkedin --style minimal --json
    python banner_generator.py --help
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from typing import Any

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger("banner-gen")

# ── Platform Banner Specs ──────────────────────────────────────────────────────

PLATFORM_SPECS: dict[str, dict[str, Any]] = {
    "facebook": {
        "name": "Facebook",
        "description": "Facebook cover photo and post images",
        "dimensions": {"cover": "851x315", "post": "1200x630", "story": "1080x1920"},
        "aspect_ratios": {"cover": "2.7:1", "post": "1.91:1", "story": "9:16"},
        "safe_zone": {"cover": "781x245", "post": "1080x566", "story": "972x1728"},
        "brand_colors": ["#4A9E8E", "#2D2A26", "#F7F5F0"],
    },
    "instagram": {
        "name": "Instagram",
        "description": "Instagram feed, story, and reel images",
        "dimensions": {"feed_square": "1080x1080", "portrait": "1080x1350", "story": "1080x1920", "reel": "1080x1920"},
        "aspect_ratios": {"feed_square": "1:1", "portrait": "4:5", "story": "9:16", "reel": "9:16"},
        "safe_zone": {"feed_square": "972x972", "portrait": "972x1215", "story": "972x1728"},
        "brand_colors": ["#4A9E8E", "#8CBEB2", "#F7F5F0"],
    },
    "linkedin": {
        "name": "LinkedIn",
        "description": "LinkedIn cover, post, and banner images",
        "dimensions": {"cover": "1584x396", "post": "1200x627", "life_tab": "1128x376", "career": "820x312"},
        "aspect_ratios": {"cover": "4:1", "post": "1.91:1", "life_tab": "3:1", "career": "2.63:1"},
        "safe_zone": {"cover": "1425x356", "post": "1080x564", "life_tab": "1015x338"},
        "brand_colors": ["#2D2A26", "#4A9E8E", "#F7F5F0"],
    },
    "twitter": {
        "name": "X (Twitter)",
        "description": "X header and in-stream images",
        "dimensions": {"header": "1500x500", "post": "1600x900", "card": "1200x628"},
        "aspect_ratios": {"header": "3:1", "post": "16:9", "card": "1.91:1"},
        "safe_zone": {"header": "1350x450", "post": "1440x810", "card": "1080x565"},
        "brand_colors": ["#4A9E8E", "#2D2A26", "#E8A87C"],
    },
    "youtube": {
        "name": "YouTube",
        "description": "YouTube channel art, thumbnail, and video banner",
        "dimensions": {"channel_art": "2560x1440", "thumbnail": "1280x720", "banner": "2048x1152"},
        "aspect_ratios": {"channel_art": "16:9", "thumbnail": "16:9", "banner": "16:9"},
        "safe_zone": {"channel_art_min": "1546x423", "thumbnail": "1280x720", "banner": "1842x1037"},
        "brand_colors": ["#2D2A26", "#E8A87C", "#F7F5F0"],
    },
    "pinterest": {
        "name": "Pinterest",
        "description": "Pinterest pin and board cover images",
        "dimensions": {"pin_standard": "1000x1500", "pin_square": "1000x1000", "board_cover": "600x600"},
        "aspect_ratios": {"pin_standard": "2:3", "pin_square": "1:1", "board_cover": "1:1"},
        "safe_zone": {"pin_standard": "900x1350", "pin_square": "900x900", "board_cover": "540x540"},
        "brand_colors": ["#4A9E8E", "#D98A7A", "#F7F5F0"],
    },
    "tiktok": {
        "name": "TikTok",
        "description": "TikTok profile and video cover images",
        "dimensions": {"profile": "200x200", "video": "1080x1920", "story": "1080x1920"},
        "aspect_ratios": {"profile": "1:1", "video": "9:16", "story": "9:16"},
        "safe_zone": {"profile": "180x180", "video": "972x1728", "story": "972x1728"},
        "brand_colors": ["#2D2A26", "#4A9E8E", "#E8A87C"],
    },
    "google_display": {
        "name": "Google Display Ads",
        "description": "Google Display Network banner ad sizes",
        "dimensions": {
            "leaderboard": "728x90", "rectangle": "300x250", "skyscraper": "160x600",
            "large_leaderboard": "970x90", "billboard": "970x250", "large_rectangle": "336x280",
        },
        "aspect_ratios": {"leaderboard": "8:1", "rectangle": "6:5", "skyscraper": "1:3.75"},
        "brand_colors": ["#4A9E8E", "#2D2A26", "#F7F5F0"],
    },
    "website_hero": {
        "name": "Website Hero",
        "description": "Website hero banner and section images",
        "dimensions": {"hero_full": "1920x800", "hero_half": "1920x500", "hero_slim": "1920x300"},
        "aspect_ratios": {"hero_full": "12:5", "hero_half": "3.84:1", "hero_slim": "6.4:1"},
        "safe_zone": {"hero_full": "1440x600", "hero_half": "1440x375", "hero_slim": "1440x225"},
        "brand_colors": ["#4A9E8E", "#8CBEB2", "#E8A87C", "#F7F5F0"],
    },
}

PLATFORM_LIST = sorted(PLATFORM_SPECS.keys())

# ── Banner Styles ──────────────────────────────────────────────────────────────

BANNER_STYLES: dict[str, dict[str, str]] = {
    "minimal": {"name": "Minimal", "description": "Clean, minimal design with lots of whitespace"},
    "gradient": {"name": "Gradient", "description": "Smooth color transitions between brand colors"},
    "bold_typography": {"name": "Bold Typography", "description": "Large, striking typography as the primary visual"},
    "photo_based": {"name": "Photo-Based", "description": "Full-bleed photography with text overlay"},
    "illustrated": {"name": "Illustrated", "description": "Custom illustration style banners"},
    "geometric": {"name": "Geometric", "description": "Geometric shapes and patterns"},
    "glassmorphism": {"name": "Glassmorphism", "description": "Frosted glass effect with blur backgrounds"},
    "3d": {"name": "3D", "description": "Three-dimensional rendered elements"},
    "editorial": {"name": "Editorial", "description": "Magazine-style layout with strong hierarchy"},
}


def generate_html_spec(platform: str, style: str | None) -> str:
    """Generate a CSS/HTML banner spec for a given platform."""
    spec = PLATFORM_SPECS.get(platform)
    if not spec:
        return f"Unknown platform: {platform}"

    style_name = style if (style and style in BANNER_STYLES) else "minimal"
    style_info = BANNER_STYLES[style_name]

    primary_dim = list(spec["dimensions"].values())[0]
    width, height = primary_dim.split("x")

    return f"""<!-- {spec['name']} Banner — {style_info['name']} Style -->
<!-- Dimensions: {primary_dim} | Safe Zone: {list(spec.get('safe_zone', {}).values())[0] if spec.get('safe_zone') else primary_dim} -->

<style>
  .banner-{platform} {{
    width: {width}px;
    max-width: 100%;
    height: auto;
    aspect-ratio: {width} / {height};
    background: linear-gradient(135deg, {spec['brand_colors'][0]} 0%, {spec['brand_colors'][1]} 100%);
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    text-align: center;
    font-family: 'Playfair Display', serif;
    color: {spec['brand_colors'][-1]};
    padding: 24px;
    box-sizing: border-box;
  }}
  .banner-{platform} h1 {{
    font-size: {max(int(height) // 8, 24)}px;
    margin: 0;
    line-height: 1.2;
  }}
  .banner-{platform} p {{
    font-size: {max(int(height) // 16, 14)}px;
    font-family: 'Inter', sans-serif;
    opacity: 0.9;
    margin-top: 8px;
  }}
</style>

<div class="banner-{platform}">
  <div class="banner-{platform}-content">
    <h1>Blueprint Studios</h1>
    <p>Calm. Clear. Confident.</p>
  </div>
</div>"""


def format_spec(platform: str, style: str | None, as_json: bool = False) -> str:
    """Format a single platform banner spec."""
    spec = PLATFORM_SPECS[platform]
    if as_json:
        return json.dumps({"platform": platform, **spec, "style": style or "minimal"}, indent=2)

    lines = [
        f"# {spec['name']} Banner Spec",
        f"  {spec['description']}",
        "",
        "## Dimensions",
    ]
    for name, dim in spec["dimensions"].items():
        ratio = spec["aspect_ratios"].get(name, "")
        lines.append(f"  {name}: {dim} (ratio: {ratio})")
    lines.append("")
    lines.append("## Brand Colors")
    for c in spec["brand_colors"]:
        lines.append(f"  {c}")
    lines.append("")
    lines.append("## Generated HTML Preview")
    lines.append("")
    lines.append(generate_html_spec(platform, style))
    return "\n".join(lines)


def list_platforms() -> str:
    """List all available platform specs."""
    lines = ["Available Banner Platforms:", ""]
    for name in PLATFORM_LIST:
        s = PLATFORM_SPECS[name]
        dims = ", ".join(s["dimensions"].values())
        lines.append(f"  {name:20s}  {s['name']:15s}  {dims}")
    lines.append("")
    lines.append(f"Total: {len(PLATFORM_LIST)} platforms")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Banner design generator — platform specs and HTML previews."
    )
    parser.add_argument(
        "--platform", "-p",
        choices=PLATFORM_LIST + ["list"],
        default="list",
        help="Platform to generate banner for (default: list available)",
    )
    parser.add_argument(
        "--style", "-s",
        choices=list(BANNER_STYLES.keys()),
        help="Visual style for the banner",
    )
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    if args.platform == "list":
        print(list_platforms())
        print("")
        print("Available Banner Styles:")
        for name, info in BANNER_STYLES.items():
            print(f"  {name:20s}  {info['name']:20s}  {info['description']}")
        return

    result = format_spec(args.platform, args.style, as_json=args.json)
    print(result)


if __name__ == "__main__":
    main()
