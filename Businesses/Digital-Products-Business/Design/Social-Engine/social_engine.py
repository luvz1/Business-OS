#!/usr/bin/env python3
"""Social Engine — Brand-consistent social media image generation.

Generates HTML preview files for all supported social platforms using
brand colors from brand_style.json. Each file can be opened in a browser
and screenshotted for direct posting.

Supported platforms (standard canvas sizes):
    - instagram      1080×1080 px (square post)
    - facebook       1200×630 px (link preview / feed)
    - twitter         1200×675 px (X/Twitter post)
    - linkedin        1200×627 px (feed post)
    - pinterest       1000×1500 px (pin)
    - tiktok          1080×1920 px (vertical video cover)
    - bluesky         1200×630 px (feed post)
    - instagram_story 1080×1920 px (story / reel)

Usage:
    from social_engine import SocialEngine

    engine = SocialEngine()
    result = engine.create_post(topic="5-Minute Anxiety Reset", platform="instagram")
    # Returns dict with html_path, platform_info, generated timestamp
"""

from __future__ import annotations

import json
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
SOCIAL_DIR = DESIGN_DIR / "output" / "social-images"
SOCIAL_DIR.mkdir(parents=True, exist_ok=True)

# ── Brand Colors ────────────────────────────────────────────────────────────────

_loaded_brand: dict[str, Any] | None = None


def _load_brand() -> dict:
    global _loaded_brand
    if _loaded_brand is None:
        style_path = DESIGN_DIR / "brand_style.json"
        if style_path.exists():
            _loaded_brand = json.loads(style_path.read_text(encoding="utf-8"))
        else:
            _loaded_brand = {}
    return _loaded_brand


def _color(key: str, fallback: str) -> str:
    brand = _load_brand()
    try:
        p = brand.get("visual_identity", {}).get("color_palette", {})
        for section in ("primary", "accent", "neutral"):
            if key in p.get(section, {}):
                return p[section][key]
    except Exception:
        pass
    return fallback


# ── Color Constants ─────────────────────────────────────────────────────────────

TEAL = _color("calm_teal", "#4A9E8E")
SAGE = _color("soft_sage", "#8CBEB2")
AMBER = _color("warm_amber", "#E8A87C")
CORAL = _color("gentle_coral", "#D98A7C")
OFF_WHITE = _color("off_white", "#F7F5F0")
GRAY = _color("warm_gray", "#8C8A86")
CHARCOAL = _color("deep_charcoal", "#2D2A26")

# ── Platform Definitions ────────────────────────────────────────────────────────

PLATFORMS: dict[str, dict[str, Any]] = {
    "instagram": {
        "label": "Instagram (Square Post)",
        "width": 1080,
        "height": 1080,
        "aspect_ratio": "1:1",
        "gradient": f"linear-gradient(135deg, {TEAL}, {SAGE})",
        "description": "Square feed post for Instagram",
    },
    "facebook": {
        "label": "Facebook (Link Preview)",
        "width": 1200,
        "height": 630,
        "aspect_ratio": "1.91:1",
        "gradient": f"linear-gradient(135deg, {TEAL}, {CHARCOAL})",
        "description": "Link preview / feed post for Facebook",
    },
    "twitter": {
        "label": "X / Twitter",
        "width": 1200,
        "height": 675,
        "aspect_ratio": "16:9",
        "gradient": f"linear-gradient(135deg, {CHARCOAL}, {TEAL})",
        "description": "Feed post for X (Twitter)",
    },
    "linkedin": {
        "label": "LinkedIn",
        "width": 1200,
        "height": 627,
        "aspect_ratio": "1.91:1",
        "gradient": f"linear-gradient(180deg, {TEAL}, {CHARCOAL})",
        "description": "Feed post / article share for LinkedIn",
    },
    "pinterest": {
        "label": "Pinterest (Pin)",
        "width": 1000,
        "height": 1500,
        "aspect_ratio": "2:3",
        "gradient": f"linear-gradient(180deg, {SAGE}, {TEAL})",
        "description": "Standard vertical pin for Pinterest",
    },
    "tiktok": {
        "label": "TikTok (Cover)",
        "width": 1080,
        "height": 1920,
        "aspect_ratio": "9:16",
        "gradient": f"linear-gradient(180deg, {CHARCOAL}, {TEAL})",
        "description": "Video cover / thumbnail for TikTok",
    },
    "bluesky": {
        "label": "Bluesky",
        "width": 1200,
        "height": 630,
        "aspect_ratio": "1.91:1",
        "gradient": f"linear-gradient(135deg, {TEAL}, {SAGE})",
        "description": "Feed post for Bluesky",
    },
    "instagram_story": {
        "label": "Instagram Story / Reel",
        "width": 1080,
        "height": 1920,
        "aspect_ratio": "9:16",
        "gradient": f"linear-gradient(180deg, {AMBER}, {CHARCOAL})",
        "description": "Full-screen story or reel cover for Instagram",
    },
}


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _slugify(text: str) -> str:
    return text.lower().replace(" ", "-").replace(":", "").replace("--", "-")[:80]


def _wrap(text: str, max_chars: int = 28) -> str:
    """Simple word wrap for title text."""
    if len(text) <= max_chars:
        return text
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        if len(current) + len(word) + 1 > max_chars:
            lines.append(current)
            current = word
        else:
            current = f"{current} {word}".strip()
    if current:
        lines.append(current)
    return "<br>".join(lines[:4])


# ═══════════════════════════════════════════════════════════════════════════════
# SOCIAL ENGINE
# ═══════════════════════════════════════════════════════════════════════════════


class SocialEngine:
    """Generate brand-consistent social media image HTML previews.

    Each generated file is a standalone HTML page sized to the platform's
    exact pixel dimensions. Open in a browser and screenshot, or screenshot
    via headless browser automation.
    """

    def __init__(self) -> None:
        self.generated: list[dict] = []
        self._brand = _load_brand()

    def list_platforms(self) -> list[str]:
        return list(PLATFORMS.keys())

    def get_platform_info(self, platform: str) -> dict | None:
        return PLATFORMS.get(platform)

    # ── Public API ──────────────────────────────────────────────────────────

    def create_post(
        self,
        topic: str = "Science-backed anxiety relief, made practical.",
        platform: str = "instagram",
        headline: str = "",
        subtitle: str = "",
        badge_text: str = "",
    ) -> dict:
        """Generate a social media image HTML preview.

        Args:
            topic: Main headline text for the post.
            platform: Target platform key (see PLATFORMS).
            headline: Optional headline override (defaults to topic).
            subtitle: Optional subtitle line.
            badge_text: Optional badge/label (e.g. "NEW", "FREE").

        Returns:
            Dict with status, path, platform info, and timestamp.
        """
        if platform not in PLATFORMS:
            return {
                "status": "error",
                "error": f"Unknown platform: {platform}. Use one of: {', '.join(PLATFORMS.keys())}",
            }

        info = PLATFORMS[platform]
        slug = _slugify(f"{topic[:40]}-{platform}")
        html = self._render_html(
            platform=platform,
            info=info,
            topic=topic,
            headline=headline or topic,
            subtitle=subtitle,
            badge_text=badge_text,
        )
        path = SOCIAL_DIR / f"{slug}.html"
        path.write_text(html, encoding="utf-8")
        size_kb = path.stat().st_size / 1024

        result = {
            "status": "completed",
            "platform": platform,
            "topic": topic,
            "generated_at": _now_iso(),
            "html_path": str(path),
            "html_size_kb": round(size_kb, 1),
            "canvas": f"{info['width']}×{info['height']}",
            "aspect_ratio": info["aspect_ratio"],
        }
        self.generated.append(result)
        return result

    # ── HTML Renderer ───────────────────────────────────────────────────────

    def _render_html(
        self,
        platform: str,
        info: dict,
        topic: str,
        headline: str,
        subtitle: str,
        badge_text: str,
    ) -> str:
        w = info["width"]
        h = info["height"]
        gradient = info["gradient"]
        label = info["label"]
        brand_name = "The Calm Mind Blueprint"
        tagline = self._brand.get("tagline", "Science-backed anxiety relief, made practical.")

        # Title sizing scales with canvas
        title_font_size = "clamp(24px, 4vw, 52px)"
        if platform in ("tiktok", "instagram_story"):
            title_font_size = "clamp(32px, 5vw, 64px)"
        elif platform == "pinterest":
            title_font_size = "clamp(28px, 3.5vw, 48px)"

        headline_html = _wrap(headline, max_chars=22 if platform in ("pinterest", "tiktok", "instagram_story") else 30)

        badge_html = ""
        if badge_text:
            badge_html = f'<div class="badge">{badge_text}</div>'

        subtitle_html = ""
        if subtitle:
            subtitle_html = f'<p class="subtitle">{subtitle}</p>'

        tagline_html = ""
        if platform not in ("pinterest", "tiktok", "instagram_story"):
            tagline_html = f'<p class="tagline">{tagline}</p>'

        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{headline} — {label}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    background: {GRAY};
    display: flex; align-items: center; justify-content: center;
    min-height: 100vh;
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  }}
  .canvas {{
    width: {w}px; height: {h}px;
    background: {OFF_WHITE};
    background-image: {gradient};
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    padding: 48px;
    position: relative; overflow: hidden;
    box-shadow: 0 8px 40px rgba(0,0,0,0.15);
  }}
  .top-bar {{
    position: absolute; top: 0; left: 0; right: 0;
    height: 6px;
    background: {AMBER};
  }}
  .brand-mark {{
    position: absolute; top: 20px; left: 24px;
    font-size: 11px; color: rgba(255,255,255,0.7);
    text-transform: uppercase; letter-spacing: 2px;
    font-weight: 600;
  }}
  .badge {{
    position: absolute; top: 24px; right: 24px;
    background: {AMBER}; color: #FFFFFF;
    padding: 6px 18px; border-radius: 20px;
    font-size: 13px; font-weight: 700;
    text-transform: uppercase; letter-spacing: 1px;
  }}
  .content {{
    text-align: center; max-width: 85%;
  }}
  h1 {{
    font-family: 'Georgia', 'Times New Roman', serif;
    font-size: {title_font_size};
    font-weight: 700; color: #FFFFFF;
    line-height: 1.25; margin-bottom: 16px;
    text-shadow: 0 2px 8px rgba(0,0,0,0.15);
  }}
  .subtitle {{
    font-size: clamp(14px, 2vw, 22px);
    color: rgba(255,255,255,0.9);
    line-height: 1.5; margin-bottom: 8px;
    font-weight: 400;
  }}
  .tagline {{
    position: absolute; bottom: 32px;
    font-size: 12px; color: rgba(255,255,255,0.6);
    letter-spacing: 1px;
  }}
  .floating-accent {{
    position: absolute;
    border-radius: 50%;
    opacity: 0.08;
  }}
  .accent-1 {{
    width: 40%; height: 40%;
    background: {OFF_WHITE};
    top: -10%; right: -10%;
  }}
  .accent-2 {{
    width: 25%; height: 25%;
    background: {AMBER};
    bottom: -8%; left: -8%;
  }}
  .accent-3 {{
    width: 15%; height: 15%;
    background: {SAGE};
    bottom: 20%; right: 12%;
  }}
</style>
</head>
<body>
  <div class="canvas">
    <div class="top-bar"></div>
    <div class="brand-mark">{brand_name}</div>
    {badge_html}
    <div class="floating-accent accent-1"></div>
    <div class="floating-accent accent-2"></div>
    <div class="floating-accent accent-3"></div>
    <div class="content">
      <h1>{headline_html}</h1>
      {subtitle_html}
    </div>
    {tagline_html}
  </div>
</body>
</html>"""


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Social Engine — brand-consistent social media images")
    parser.add_argument("--topic", default="Science-backed anxiety relief, made practical.",
                        help="Topic / headline text")
    parser.add_argument("--platform", default="instagram",
                        choices=list(PLATFORMS.keys()),
                        help="Target platform")
    parser.add_argument("--headline", default="", help="Override headline text")
    parser.add_argument("--subtitle", default="", help="Subtitle line")
    parser.add_argument("--badge", default="", help="Badge text (e.g. NEW, FREE)")
    parser.add_argument("--list-platforms", action="store_true", help="List supported platforms and exit")
    parser.add_argument("--all", action="store_true", help="Generate for all platforms")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    engine = SocialEngine()

    if args.list_platforms:
        print("\nSupported Platforms:")
        print(f"  {'Key':<20} {'Label':<30} {'Canvas':<15} {'Aspect':<10}")
        print("  " + "-" * 75)
        for key, info in PLATFORMS.items():
            print(f"  {key:<20} {info['label']:<30} {info['width']}×{info['height']:<10} {info['aspect_ratio']:<10}")
        print()
        return

    if args.all:
        results = []
        for platform in PLATFORMS:
            r = engine.create_post(
                topic=args.topic,
                platform=platform,
                headline=args.headline,
                subtitle=args.subtitle,
                badge_text=args.badge,
            )
            results.append(r)
        if args.json:
            print(json.dumps(results, indent=2))
        else:
            print(f"\n[Social Engine] Generated {len(results)} posts")
            for r in results:
                s = r.get("status", "?")
                p = r.get("platform", "?")
                f = r.get("html_path", "?")
                print(f"  {s.upper():9s} {p:<20s} → {f}")
        return

    result = engine.create_post(
        topic=args.topic,
        platform=args.platform,
        headline=args.headline,
        subtitle=args.subtitle,
        badge_text=args.badge,
    )

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = result.get("status", "unknown")
        print(f"\n[{'OK' if status == 'completed' else 'FAIL'}] Social Engine — {status.upper()}")
        if status == "error":
            print(f"  Error: {result.get('error', '')}")
            sys.exit(1)
        print(f"  Platform:      {result['platform']}")
        print(f"  Canvas:        {result['canvas']}")
        print(f"  Aspect Ratio:  {result['aspect_ratio']}")
        print(f"  Topic:         {result['topic']}")
        print(f"  Generated at:  {result['generated_at']}")
        print(f"  HTML preview:  {result['html_path']}")
        print()


if __name__ == "__main__":
    main()
