"""Pollinations Integration — shared image generation for Design engines.

Provides a standard interface for Cover, Template, Export, and Mockup
engines to request AI-generated images from pollinations.ai.

Usage:
    from pollinations_integration import generate_cover_background

    bg = generate_cover_background(
        title="Morning Anxiety Routine",
        product_type="checklist",
        dimensions=(1080, 1080),
    )
"""

from __future__ import annotations

import logging
import os
import sys
from pathlib import Path
from typing import Any, Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

logger = logging.getLogger("pollinations-integration")

# ── Paths ─────────────────────────────────────────────────────────────────────

THIS_DIR = Path(__file__).resolve().parent
BUSINESS_DIR = THIS_DIR.parent  # Digital-Products-Business

# Pollinations client lives in Production/Image-Generation/
POLLINATIONS_CLIENT = (
    BUSINESS_DIR / "Production" / "Image-Generation" / "pollinations_client.py"
)

# ── Brand style cache ─────────────────────────────────────────────────────────

_brand_cache: dict | None = None


def _load_brand() -> dict:
    global _brand_cache
    if _brand_cache is None:
        style_path = THIS_DIR / "brand_style.json"
        if style_path.exists():
            import json
            _brand_cache = json.loads(style_path.read_text(encoding="utf-8"))
        else:
            _brand_cache = {}
    return _brand_cache


def _build_prompt(
    title: str,
    product_type: str,
    style: str = "calm",
) -> str:
    """Build an image-generation prompt from product + brand context.

    Uses brand style prefixes and negative prompts from the existing
    Pollinations client conventions.
    """
    brand = _load_brand()
    brand_name = brand.get("brand_name", "Calm Mind Blueprint")

    # Style-based prompt templates
    STYLE_TEMPLATES = {
        "calm": (
            "Soft watercolor wash in calming sage green and teal tones, "
            "gentle abstract organic shapes, soft diffused light, "
            "peaceful atmospheric background for a mental wellness brand, "
            "minimalist, clean, professional, {tone_qualifier}"
        ),
        "nature": (
            "Serene nature scene with soft morning light through leaves, "
            "gentle bokeh, natural green and amber tones, "
            "peaceful atmosphere for wellness content, {tone_qualifier}"
        ),
        "warm": (
            "Warm ambient background with soft amber and coral gradients, "
            "gentle light flares, cozy atmosphere, "
            "comforting and safe feeling for anxiety relief content, {tone_qualifier}"
        ),
        "minimal": (
            "Clean minimalist background, soft gradient from sage to off-white, "
            "subtle geometric shapes, plenty of negative space, "
            "professional and calm, {tone_qualifier}"
        ),
    }

    product_tone = {
        "workbook": "structured and educational, suitable for text overlay",
        "journal": "introspective and personal, suitable for text overlay",
        "ebook": "professional and authoritative, suitable for text overlay",
        "guide": "informative and clear, suitable for text overlay",
        "checklist": "clean and actionable, suitable for text overlay",
        "planner": "organized and inviting, suitable for text overlay",
        "tracker": "motivational and encouraging, suitable for text overlay",
        "cheatsheet": "concise and scannable, suitable for text overlay",
    }

    tone = product_tone.get(product_type, "versatile, suitable for text overlay")
    template = STYLE_TEMPLATES.get(style, STYLE_TEMPLATES["calm"])
    prompt = template.format(tone_qualifier=tone)

    # Append negative prompt to avoid unwanted elements
    prompt += (
        " --no text, no letters, no words, no typography, no people, "
        "no faces, no hands, no busy patterns, no dark colors dominating"
    )

    return prompt


# ── Public API ────────────────────────────────────────────────────────────────


def generate_background(
    title: str,
    product_type: str,
    dimensions: tuple[int, int] = (1080, 1080),
    style: str = "calm",
    output_path: str | Path | None = None,
) -> str | None:
    """Generate a background image via Pollinations.

    Downloads the image and returns the local file path.

    Args:
        title: Product title (used in prompt context).
        product_type: Type of product (workbook, ebook, etc.).
        dimensions: (width, height) in pixels.
        style: Visual style: calm, nature, warm, or minimal.
        output_path: Local path to save the image. Auto-generated if None.

    Returns:
        Local file path to the downloaded image, or None on failure.
    """
    if not _pollinations_available():
        logger.warning("Pollinations client not available — returning None")
        return None

    prompt = _build_prompt(title, product_type, style)
    width, height = dimensions

    if output_path is None:
        from datetime import datetime, timezone
        slug = title.lower().replace(" ", "-").replace(":", "").replace("--", "-")[:60]
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        covers_dir = THIS_DIR / "output" / "images" / "covers"
        covers_dir.mkdir(parents=True, exist_ok=True)
        output_path = covers_dir / f"{slug}-bg-{ts}.png"
    else:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        _download_image(prompt, width, height, output_path)
        logger.info(f"Pollinations background saved: {output_path}")
        return str(output_path)
    except Exception as e:
        logger.error(f"Pollinations background generation failed: {e}")
        return None


def generate_text_overlay_image(
    prompt: str,
    dimensions: tuple[int, int] = (1080, 1080),
    output_path: str | Path | None = None,
) -> str | None:
    """Generate any image from a custom prompt (for templates, mockups, etc.).

    Args:
        prompt: Full Pollinations prompt (brand context already added).
        dimensions: (width, height) in pixels.
        output_path: Local path to save the image. Auto-generated if None.

    Returns:
        Local file path, or None on failure.
    """
    if not _pollinations_available():
        return None

    width, height = dimensions

    if output_path is None:
        from datetime import datetime, timezone
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        exports_dir = THIS_DIR / "output" / "exports"
        exports_dir.mkdir(parents=True, exist_ok=True)
        output_path = exports_dir / f"pollinations-{ts}.png"
    else:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        _download_image(prompt, width, height, output_path)
        return str(output_path)
    except Exception as e:
        logger.error(f"Pollinations image generation failed: {e}")
        return None


def prompt_for_product(
    title: str,
    product_type: str,
    style: str = "calm",
) -> str:
    """Return the prompt string without generating, for preview/debug."""
    return _build_prompt(title, product_type, style)


# ── Social Media Banners ──────────────────────────────────────────────────────

SOCIAL_PLATFORMS: dict[str, dict] = {
    "facebook": {
        "name": "Facebook",
        "formats": {
            "post": (1200, 630),
            "cover": (851, 315),
            "story": (1080, 1920),
        },
    },
    "instagram": {
        "name": "Instagram",
        "formats": {
            "feed_square": (1080, 1080),
            "portrait": (1080, 1350),
            "story": (1080, 1920),
        },
    },
    "linkedin": {
        "name": "LinkedIn",
        "formats": {
            "post": (1200, 627),
            "cover": (1584, 396),
        },
    },
    "twitter": {
        "name": "X (Twitter)",
        "formats": {
            "post": (1600, 900),
            "header": (1500, 500),
        },
    },
    "pinterest": {
        "name": "Pinterest",
        "formats": {
            "pin": (1000, 1500),
            "square": (1000, 1000),
        },
    },
    "youtube": {
        "name": "YouTube",
        "formats": {
            "thumbnail": (1280, 720),
        },
    },
    "email": {
        "name": "Email",
        "formats": {
            "header": (600, 200),
            "banner": (600, 300),
        },
    },
}


def generate_social_banner(
    platform: str,
    format_name: str = "post",
    topic: str = "Wellness & Anxiety Relief",
    output_dir: str | Path | None = None,
) -> str | None:
    """Generate a social media banner image for a specific platform.

    Args:
        platform: Platform key (facebook, instagram, linkedin, twitter, etc.).
        format_name: Format variant (post, cover, story, thumbnail, etc.).
        topic: Content topic for the prompt context.
        output_dir: Override output directory.

    Returns:
        Local file path to the generated image, or None on failure.
    """
    if not _pollinations_available():
        return None

    platform_key = platform.lower().strip()
    spec = SOCIAL_PLATFORMS.get(platform_key)
    if not spec:
        logger.warning(f"Unknown platform: {platform}")
        return None

    formats = spec.get("formats", {})
    dims = formats.get(format_name)
    if not dims:
        logger.warning(f"Unknown format '{format_name}' for {platform}")
        return None

    width, height = dims
    brand = _load_brand()
    brand_name = brand.get("brand_name", "Calm Mind Blueprint")

    prompt = (
        f"Professional social media banner for {brand_name}, "
        f"topic: {topic}. "
        f"Calm color palette with teal (#4A9E8E), sage (#8CBEB2), "
        f"warm amber (#E8A87C) accents. "
        f"Minimal design with soft gradients, gentle lighting, "
        f"plenty of negative space for text overlay. "
        f"Clean, modern, trustworthy feel. "
        f"No text, no people, no faces. "
        f" --no text, no letters, no words, no typography"
    )

    if output_dir is None:
        social_dir = THIS_DIR / "output" / "images" / "social"
        social_dir.mkdir(parents=True, exist_ok=True)
        slug = topic.lower().replace(" ", "-")[:40]
        output_path = social_dir / f"{platform_key}-{format_name}-{slug}.png"
    else:
        output_path = Path(output_dir) / f"{platform_key}-{format_name}.png"
        output_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        _download_image(prompt, width, height, output_path)
        logger.info(f"Social banner saved: {output_path}")
        return str(output_path)
    except Exception as e:
        logger.error(f"Social banner generation failed: {e}")
        return None


def generate_email_header(
    topic: str = "Wellness",
    output_dir: str | Path | None = None,
) -> str | None:
    """Generate an email header image for newsletter/template use.

    Args:
        topic: Email content topic for prompt context.
        output_dir: Override output directory.

    Returns:
        Local file path, or None on failure.
    """
    return generate_social_banner(
        platform="email",
        format_name="header",
        topic=topic,
        output_dir=output_dir,
    )


def list_platforms() -> list[dict]:
    """List all supported social platforms and their formats."""
    result = []
    for key, spec in SOCIAL_PLATFORMS.items():
        result.append({
            "key": key,
            "name": spec["name"],
            "formats": [
                {"key": fk, "dimensions": f"{fw}x{fh}"}
                for fk, (fw, fh) in spec["formats"].items()
            ],
        })
    return result


# ── Internal ──────────────────────────────────────────────────────────────────


def _pollinations_available() -> bool:
    """Check if the Pollinations client module is accessible."""
    return POLLINATIONS_CLIENT.exists()


def _download_image(prompt: str, width: int, height: int, output_path: Path) -> None:
    """Download an image from Pollinations GET endpoint.

    The public API is available at image.pollinations.ai/prompt/{prompt}
    with query params for size.
    """
    import urllib.request
    import urllib.parse

    url = f"https://image.pollinations.ai/prompt/{urllib.parse.quote(prompt)}"
    url += f"?width={width}&height={height}&seed={abs(hash(prompt)) % 100000}"

    logger.info(f"Fetching Pollinations image: {url[:120]}...")

    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "BlueprintStudios/1.0 (Design-Engine)",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as response:
        data = response.read()

    output_path.write_bytes(data)
    logger.info(f"Downloaded {len(data)} bytes to {output_path}")


# ── CLI ───────────────────────────────────────────────────────────────────────


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Pollinations Integration for Design Engines")
    parser.add_argument("--mode", default="background", choices=["background", "social", "email"],
                        help="Generation mode")
    parser.add_argument("--title", default="Test Product", help="Product title for prompt")
    parser.add_argument("--product-type", default="ebook", help="Product type (background mode)")
    parser.add_argument("--style", default="calm", choices=["calm", "nature", "warm", "minimal"])
    parser.add_argument("--platform", default="facebook", help="Social platform (social mode)")
    parser.add_argument("--format", default="post", dest="format_name",
                        help="Social format variant (social mode)")
    parser.add_argument("--topic", default="Wellness & Anxiety Relief",
                        help="Content topic (social/email mode)")
    parser.add_argument("--width", type=int, default=1080, help="Image width")
    parser.add_argument("--height", type=int, default=1080, help="Image height")
    parser.add_argument("--output", default="", help="Output file path")
    parser.add_argument("--prompt-only", action="store_true", help="Print prompt and exit")
    parser.add_argument("--list-platforms", action="store_true", help="List social platforms and exit")
    args = parser.parse_args()

    if args.list_platforms:
        platforms = list_platforms()
        print("Supported social platforms:\n")
        for p in platforms:
            print(f"  {p['key']} ({p['name']}):")
            for f in p["formats"]:
                print(f"    - {f['key']} ({f['dimensions']})")
        return

    if args.prompt_only:
        if args.mode == "background":
            p = prompt_for_product(args.title, args.product_type, args.style)
        else:
            p = prompt_for_product(args.title, args.product_type, args.style)
        print(p)
        return

    if args.mode == "social":
        path = generate_social_banner(
            platform=args.platform,
            format_name=args.format_name,
            topic=args.topic,
            output_dir=args.output or None,
        )
        if path:
            size_kb = Path(path).stat().st_size / 1024
            print(f"✅ Social banner: {path} ({size_kb:.0f} KB)")
        else:
            print("❌ Failed to generate social banner")
        return

    if args.mode == "email":
        path = generate_email_header(
            topic=args.topic,
            output_dir=args.output or None,
        )
        if path:
            size_kb = Path(path).stat().st_size / 1024
            print(f"✅ Email header: {path} ({size_kb:.0f} KB)")
        else:
            print("❌ Failed to generate email header")
        return

    path = generate_background(
        title=args.title,
        product_type=args.product_type,
        dimensions=(args.width, args.height),
        style=args.style,
        output_path=args.output or None,
    )
    if path:
        size_kb = Path(path).stat().st_size / 1024
        print(f"✅ Background image: {path} ({size_kb:.0f} KB)")
    else:
        print("❌ Failed to generate background image")
        print(f"   Pollinations client path: {POLLINATIONS_CLIENT}")
        print(f"   Exists: {POLLINATIONS_CLIENT.exists()}")


if __name__ == "__main__":
    main()
