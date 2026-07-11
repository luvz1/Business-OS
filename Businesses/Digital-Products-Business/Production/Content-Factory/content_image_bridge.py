"""Content Image Bridge — Generates on-brand images for text content types.

Provides a lightweight bridge between the Content Factory pipeline and
the Pollinations AI image generator (via the Design department's
ImageGenerator). Text content types (blog, LinkedIn, Instagram, Twitter)
can call this to get platform-specific header/social images.

Usage:
    from content_image_bridge import generate_content_image, generate_batch_images

    # Single image for a blog post
    result = generate_content_image(
        topic="Nervous System Regulation",
        content_type="blog",
        platform="blog",
    )

    # Batch for all social content variants
    results = generate_batch_images(
        topic="5 Anxiety Hacks",
        content_types=["instagram_carousel", "linkedin_post", "twitter_thread"],
    )
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger("content_image_bridge")

# Lazy-loaded ImageGenerator
_image_gen = None


def _ensure_image_gen():
    """Lazy-import the Design ImageGenerator.

    Only imports when first used, so the Content Factory isn't coupled
    to image generation unless explicitly requested.
    """
    global _image_gen
    if _image_gen is not None:
        return _image_gen

    try:
        design_dir = (
            Path(__file__).resolve().parent.parent.parent / "Design"
        )
        import sys
        if str(design_dir) not in sys.path:
            sys.path.insert(0, str(design_dir))

        from image_generator import ImageGenerator
        _image_gen = ImageGenerator()
        logger.info("Content Image Bridge: ImageGenerator loaded from %s", design_dir)
        return _image_gen
    except ImportError as exc:
        logger.warning(
            "Content Image Bridge: cannot load ImageGenerator: %s. "
            "Images will not be generated.", exc
        )
        return None


# Map content types to platform keys and image types
CONTENT_TYPE_IMAGE_MAP = {
    "blog": {
        "platform_key": "blog",
        "image_type": "social",
        "style": "header",
        "width": 1200,
        "height": 630,
    },
    "linkedin_post": {
        "platform_key": "linkedin_post",
        "image_type": "social",
        "style": "quote",
        "width": 1200,
        "height": 627,
    },
    "twitter_thread": {
        "platform_key": "twitter_post",
        "image_type": "social",
        "style": "quote",
        "width": 1600,
        "height": 900,
    },
    "instagram_carousel": {
        "platform_key": "instagram_post",
        "image_type": "social",
        "style": "quote",
        "width": 1080,
        "height": 1080,
    },
    "facebook_post": {
        "platform_key": "facebook_post",
        "image_type": "social",
        "style": "quote",
        "width": 1200,
        "height": 630,
    },
    "email": {
        "platform_key": "email_header",
        "image_type": "asset",
        "style": "banner",
        "width": 600,
        "height": 200,
    },
    "medium_article": {
        "platform_key": "blog",
        "image_type": "social",
        "style": "header",
        "width": 1200,
        "height": 630,
    },
    "youtube_description": {
        "platform_key": "youtube_thumbnail",
        "image_type": "social",
        "style": "header",
        "width": 1280,
        "height": 720,
    },
    "bluesky_post": {
        "platform_key": "bluesky_post",
        "image_type": "social",
        "style": "quote",
        "width": 1600,
        "height": 900,
    },
    "caption_set": {
        "platform_key": "instagram_post",
        "image_type": "social",
        "style": "quote",
        "width": 1080,
        "height": 1080,
    },
}


def generate_content_image(
    topic: str,
    content_type: str = "blog",
    platform: str = "",
    hook: str = "",
    body: str = "",
) -> Optional[dict]:
    """Generate a single image for a text content type.

    Args:
        topic: Content topic (e.g., "Nervous System Regulation").
        content_type: Content type key (blog, linkedin_post, etc.).
        platform: Platform override (uses mapped value if empty).
        hook: Hook text to incorporate into the image prompt.
        body: Body text for richer prompt context.

    Returns:
        Image generation result dict, or None on failure/skip.
    """
    gen = _ensure_image_gen()
    if gen is None:
        return None

    # Resolve image config
    img_config = CONTENT_TYPE_IMAGE_MAP.get(content_type)
    if not img_config:
        logger.debug("No image config for content type: %s", content_type)
        return None

    platform_key = platform or img_config["platform_key"]
    style = img_config.get("style", "quote")
    width = img_config.get("width", 1200)
    height = img_config.get("height", 630)

    # Build a concise topic-focused prompt
    text_for_image = hook or topic
    description = body[:200] if body else ""

    # Build filename
    safe_topic = (
        "".join(c if c.isalnum() or c in " _-" else "" for c in topic[:30])
        .strip()
        .replace(" ", "_")[:30]
    )
    filename = f"content_{content_type}_{safe_topic}.jpg"

    try:
        img_config_type = img_config.get("image_type", "social")
        if img_config_type == "asset":
            result = gen.generate_asset(
                asset_type=style,
                subject=topic,
                width=width,
                height=height,
                filename=filename,
            )
        else:
            result = gen.generate_social(
                platform_key=platform_key,
                content_text=text_for_image,
                style="quote",
                filename=filename,
            )
        logger.info(
            "Content image generated: %s (%s)",
            result.get("filename", ""), result.get("size_formatted", ""),
        )
        return result
    except Exception as exc:
        logger.warning(
            "Content image generation failed for '%s' (%s): %s",
            topic, content_type, exc,
        )
        return None


def generate_batch_images(
    topic: str,
    content_types: Optional[list[str]] = None,
    hook: str = "",
    body: str = "",
) -> list[dict]:
    """Generate images for multiple content types for the same topic.

    Args:
        topic: Content topic.
        content_types: List of content types. Defaults to all mapped types.
        hook: Hook text for prompt enrichment.
        body: Body text for prompt enrichment.

    Returns:
        List of image generation result dicts (with 'content_type' key added).
    """
    if content_types is None:
        content_types = list(CONTENT_TYPE_IMAGE_MAP.keys())

    results = []
    for ct in content_types:
        result = generate_content_image(
            topic=topic,
            content_type=ct,
            hook=hook,
            body=body,
        )
        if result:
            result["content_type"] = ct
            results.append(result)
    return results
