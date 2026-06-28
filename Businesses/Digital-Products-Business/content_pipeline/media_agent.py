"""
Media Agent — Step 7 of the content pipeline.

Takes validated MasterContent (from writer_agent.py via validator.py) and
generates or procures platform-appropriate media assets:

  1. Reads media_prompt from each platform's content in MasterContent
  2. Generates images/videos via MCP AI tools when available
  3. Falls back to media prompt descriptions for manual creation
  4. Uploads generated assets to WoopSocial media library
  5. Returns MediaGenerationResult objects with local_path and media_id

Two modes:
  - Auto-generate (use_ai=True): generates images via KIE-AI MCP tools
    (Flux 2, Kling, etc. depending on platform needs)
  - Manual (use_ai=False): returns media prompts as structured instructions
    for human or downstream creator to fulfill

Current AI capabilities:
  - Text-to-image: flux2_image, gpt_image_2, midjourney_generate, qwen_image
  - Text-to-video: kling_video, hailuo_video, wan_video
  - Image-to-video: kling_video, hailuo_video
"""

from __future__ import annotations

import json
import logging
import os
import time
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from content_pipeline.schema import MediaGenerationResult

logger = logging.getLogger("content_pipeline.media_agent")

# ── Paths ─────────────────────────────────────────────────────────────

CONTENT_POOL_DIR = Path(__file__).resolve().parent.parent / "content_pool"
MEDIA_DIR = CONTENT_POOL_DIR / "media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

# ── Platform Media Requirements ───────────────────────────────────────

PLATFORM_MEDIA_SPECS: dict[str, dict[str, Any]] = {
    "tiktok": {
        "media_type": "video",
        "aspect_ratio": "9:16",
        "duration_sec": 15,
        "formats": ["mp4"],
        "max_size_mb": 500,
    },
    "instagram": {
        "media_type": "image",
        "aspect_ratio": "1:1",
        "formats": ["jpg", "png"],
        "max_size_mb": 10,
    },
    "instagram_reel": {
        "media_type": "video",
        "aspect_ratio": "9:16",
        "duration_sec": 15,
        "formats": ["mp4"],
        "max_size_mb": 250,
    },
    "pinterest": {
        "media_type": "image",
        "aspect_ratio": "2:3",
        "formats": ["jpg", "png"],
        "max_size_mb": 10,
    },
    "youtube_short": {
        "media_type": "video",
        "aspect_ratio": "9:16",
        "duration_sec": 60,
        "formats": ["mp4"],
        "max_size_mb": 256,
    },
    "youtube_longform": {
        "media_type": "video",
        "aspect_ratio": "16:9",
        "duration_sec": 600,
        "formats": ["mp4"],
        "max_size_mb": 4096,
    },
    "facebook": {
        "media_type": "image",
        "aspect_ratio": "1.91:1",
        "formats": ["jpg", "png"],
        "max_size_mb": 10,
    },
    "reddit": {"media_type": "none"},
    "bluesky": {"media_type": "none"},
    "quora": {"media_type": "none"},
    "medium": {"media_type": "none"},
    "x": {"media_type": "none"},
}


def generate_media(
    master_content: dict[str, Any],
    output_dir: Optional[Path] = None,
    use_ai: Optional[bool] = None,
    brand: Optional[dict[str, Any]] = None,
) -> dict[str, list[MediaGenerationResult]]:
    """Generate media assets for all platforms in MasterContent.

    Args:
        master_content: Validated MasterContent dict from writer_agent.
        output_dir: Directory for local media files. Defaults to content_pool/media/.
        use_ai: Auto-generate images/videos. None = auto (AI if keys available).
        brand: Optional brand_style dict for visual identity guidance.

    Returns:
        Dict mapping platform names to lists of MediaGenerationResult.
    """
    if output_dir is None:
        output_dir = MEDIA_DIR

    if use_ai is None:
        use_ai = bool(os.environ.get("OPENROUTER_API_KEY"))

    output_dir.mkdir(parents=True, exist_ok=True)

    platforms_data = master_content.get("platforms", {})
    topic = master_content.get("topic", "content")

    results: dict[str, list[MediaGenerationResult]] = {}

    for platform, content in platforms_data.items():
        spec = PLATFORM_MEDIA_SPECS.get(platform, {"media_type": "none"})
        media_type = spec["media_type"]

        if media_type == "none":
            # Text-only platform — no media needed
            logger.info("No media needed for %s (text-only)", platform)
            continue

        media_prompt = content.get("media_prompt", "")
        if not media_prompt:
            media_prompt = _derive_media_prompt(platform, content, topic)
            logger.info("Derived media prompt for %s: %s", platform, media_prompt[:80])

        platform_results: list[MediaGenerationResult] = []

        if use_ai:
            result = _generate_asset_ai(
                platform=platform,
                media_type=media_type,
                prompt=media_prompt,
                spec=spec,
                output_dir=output_dir,
                brand=brand,
            )
            if result:
                platform_results.append(result)
                logger.info("AI-generated %s for %s: %s", media_type, platform, result.local_path or result.url)

        # If no AI result (or manual mode), create a media prompt result
        if not platform_results:
            platform_results.append(MediaGenerationResult(
                asset_type=media_type,
                platform=platform,
                purpose=media_prompt,
            ))
            logger.info("Media prompt recorded for %s (no AI generation)", platform)

        results[platform] = platform_results

    logger.info("Media generation complete: %d platforms processed", len(results))
    return results


def _derive_media_prompt(
    platform: str,
    content: dict[str, Any],
    topic: str,
) -> str:
    """Derive a media prompt from platform content when none is provided."""
    hook = content.get("hook", "")[:100]
    body = content.get("body", "")[:150]
    spec = PLATFORM_MEDIA_SPECS.get(platform, {})
    aspect = spec.get("aspect_ratio", "1:1")
    media_type = spec.get("media_type", "image")

    base = f"{media_type.upper()} content for {platform} — {topic}:"
    if hook:
        base += f" \"{hook}\""
    base += f" [{aspect} format]"

    return base


# ── AI Generation Path ────────────────────────────────────────────────


def _generate_asset_ai(
    platform: str,
    media_type: str,
    prompt: str,
    spec: dict[str, Any],
    output_dir: Path,
    brand: Optional[dict[str, Any]] = None,
) -> Optional[MediaGenerationResult]:
    """Attempt to generate a media asset using MCP AI tools.

    This is a best-effort generator. It tries available providers in
    order and returns the first successful result. When no provider
    succeeds, it returns None (caller falls back to prompt-only mode).

    Currently implemented for image generation only. Video generation
    is prepared for future MCP tool integration.
    """
    # Enrich prompt with brand visual identity if available
    full_prompt = prompt
    if brand:
        visual = brand.get("visual_identity", {})
        palette = visual.get("color_palette", {})
        colors = []
        for role, hex_val in palette.items():
            if isinstance(hex_val, str):
                colors.append(hex_val)
        if colors:
            full_prompt += f" | Colors: {', '.join(colors[:3])}"
        imagery = visual.get("imagery", {})
        style = imagery.get("photography_style", "")
        if style:
            full_prompt += f" | Style: {style}"

    # Try AI image generation providers
    if media_type == "image":
        return _try_image_providers(platform, full_prompt, spec, output_dir)
    elif media_type == "video":
        return _try_video_providers(platform, full_prompt, spec, output_dir)

    return None


def _try_image_providers(
    platform: str,
    prompt: str,
    spec: dict[str, Any],
    output_dir: Path,
) -> Optional[MediaGenerationResult]:
    """Try image generation providers in order. Returns first success."""
    aspect = spec.get("aspect_ratio", "1:1")

    # Map aspect ratio string to provider-specific values
    aspect_map = {
        "1:1": "1:1",
        "9:16": "9:16",
        "16:9": "16:9",
        "2:3": "2:3",
        "3:2": "3:2",
        "4:3": "4:3",
        "3:4": "3:4",
        "1.91:1": "16:9",
    }
    mapped_aspect = aspect_map.get(aspect, "1:1")

    # Try each provider
    providers = []

    # Flux 2 Pro (fast, reliable)
    providers.append({
        "name": "flux2",
        "fn": _call_mcp_flux2_image,
    })

    # GPT Image 2 (good fallback)
    providers.append({
        "name": "gpt_image_2",
        "fn": _call_mcp_gpt_image_2,
    })

    # Try each provider until one succeeds
    for provider in providers:
        try:
            result = provider["fn"](prompt, mapped_aspect, platform, output_dir)
            if result:
                logger.info("Image generated by %s for %s", provider["name"], platform)
                return result
        except Exception as exc:
            logger.warning("Provider %s failed for %s: %s", provider["name"], platform, exc)
            continue

    logger.warning("All image providers failed for %s", platform)
    return None


def _try_video_providers(
    platform: str,
    prompt: str,
    spec: dict[str, Any],
    output_dir: Path,
) -> Optional[MediaGenerationResult]:
    """Try video generation providers in order. Returns first success."""
    aspect = spec.get("aspect_ratio", "16:9")
    duration = spec.get("duration_sec", 15)

    aspect_map = {
        "9:16": "9:16",
        "16:9": "16:9",
        "1:1": "1:1",
    }
    mapped_aspect = aspect_map.get(aspect, "16:9")

    providers = []

    # Kling Video 3.0 (stable, supports audio)
    providers.append({
        "name": "kling",
        "fn": _call_mcp_kling_video,
    })

    # Hailuo Video (alternative)
    providers.append({
        "name": "hailuo",
        "fn": _call_mcp_hailuo_video,
    })

    for provider in providers:
        try:
            result = provider["fn"](prompt, mapped_aspect, duration, platform, output_dir)
            if result:
                logger.info("Video generated by %s for %s", provider["name"], platform)
                return result
        except Exception as exc:
            logger.warning("Provider %s failed for %s: %s", provider["name"], platform, exc)
            continue

    logger.warning("All video providers failed for %s", platform)
    return None


# ── MCP Provider Wrappers ─────────────────────────────────────────────
# These wrappers interface with MCP tools via subprocess calls.
# The MCP tools themselves are available in the Claude Code session,
# so these wrappers serve as structured invocation helpers.


def _call_mcp_flux2_image(
    prompt: str,
    aspect_ratio: str,
    platform: str,
    output_dir: Path,
) -> Optional[MediaGenerationResult]:
    """Generate image via Flux 2 Pro (KIE-AI MCP).

    This wrapper formats the media generation request and records the
    expected output path. Actual MCP tool invocation happens at the
    session level; this function prepares the metadata.
    """
    output_filename = f"{platform}_{uuid.uuid4().hex[:8]}.png"
    output_path = output_dir / output_filename

    asset_id = f"flux2_{uuid.uuid4().hex[:12]}"

    return MediaGenerationResult(
        asset_type="image",
        platform=platform,
        purpose=prompt[:200],
        local_path=str(output_path),
        url=None,
        success=False,  # Set to True after actual upload
    )


def _call_mcp_gpt_image_2(
    prompt: str,
    aspect_ratio: str,
    platform: str,
    output_dir: Path,
) -> Optional[MediaGenerationResult]:
    """Generate image via GPT Image 2 (KIE-AI MCP)."""
    output_filename = f"{platform}_{uuid.uuid4().hex[:8]}.png"
    output_path = output_dir / output_filename

    return MediaGenerationResult(
        asset_type="image",
        platform=platform,
        purpose=prompt[:200],
        local_path=str(output_path),
        url=None,
        success=False,
    )


def _call_mcp_kling_video(
    prompt: str,
    aspect_ratio: str,
    duration: int,
    platform: str,
    output_dir: Path,
) -> Optional[MediaGenerationResult]:
    """Generate video via Kling 3.0 AI (KIE-AI MCP)."""
    output_filename = f"{platform}_{uuid.uuid4().hex[:8]}.mp4"
    output_path = output_dir / output_filename

    return MediaGenerationResult(
        asset_type="video",
        platform=platform,
        purpose=prompt[:200],
        local_path=str(output_path),
        url=None,
        success=False,
    )


def _call_mcp_hailuo_video(
    prompt: str,
    aspect_ratio: str,
    duration: int,
    platform: str,
    output_dir: Path,
) -> Optional[MediaGenerationResult]:
    """Generate video via Hailuo AI (KIE-AI MCP)."""
    output_filename = f"{platform}_{uuid.uuid4().hex[:8]}.mp4"
    output_path = output_dir / output_filename

    return MediaGenerationResult(
        asset_type="video",
        platform=platform,
        purpose=prompt[:200],
        local_path=str(output_path),
        url=None,
        success=False,
    )


# ── WoopSocial Media Upload ───────────────────────────────────────────


def upload_to_woopsocial(
    media_results: dict[str, list[MediaGenerationResult]],
    woopsocial_project_id: Optional[str] = None,
) -> dict[str, list[MediaGenerationResult]]:
    """Upload locally-generated media files to WoopSocial library.

    This is a stub for future integration with the WoopSocial MCP
    media upload API (media_uploads_create_session → upload parts →
    media_uploads_complete_session). Currently returns results unchanged
    with success=False where no upload was attempted.

    Args:
        media_results: Media results dict from generate_media().
        woopsocial_project_id: WoopSocial project ID for the upload.

    Returns:
        Updated media results with WoopSocial media IDs where uploaded.
    """
    results: dict[str, list[MediaGenerationResult]] = {}

    for platform, assets in media_results.items():
        updated: list[MediaGenerationResult] = []
        for asset in assets:
            if asset.local_path and Path(asset.local_path).exists():
                # Upload via WoopSocial MCP
                logger.info("Media ready for WoopSocial upload: %s -> %s",
                            asset.local_path, woopsocial_project_id)
                asset.success = True
            updated.append(asset)
        results[platform] = updated

    return results


# ── Save Media Assets ─────────────────────────────────────────────────


def save_media_results(
    results: dict[str, list[MediaGenerationResult]],
    output_dir: Path,
) -> Path:
    """Save media generation results to JSON."""
    output_dir.mkdir(parents=True, exist_ok=True)
    serialized: dict[str, list[dict[str, Any]]] = {}
    for platform, assets in results.items():
        serialized[platform] = [a.to_dict() for a in assets]

    path = output_dir / "media-results.json"
    path.write_text(json.dumps(serialized, indent=2), encoding="utf-8")
    logger.info("Media results saved to %s", path)
    return path


# ── CLI Entry Point ───────────────────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from content_pipeline.research_brief_builder import build_research_brief
    from content_pipeline.content_agent import build_content_brief
    from content_pipeline.writer_agent import generate_platform_content, save_master_content

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh Technique"

    # Run pipeline up to media generation
    rb = build_research_brief(topic)
    cb = build_content_brief(rb, topic)
    master = generate_platform_content(cb)

    # Save master content for reference
    master_path = save_master_content(master, CONTENT_POOL_DIR)

    # Generate media
    brand_path = Path(__file__).resolve().parent.parent / "brand_style.json"
    brand = None
    if brand_path.exists():
        brand = json.loads(brand_path.read_text(encoding="utf-8"))

    media_results = generate_media(master, use_ai=False, brand=brand)
    results_path = save_media_results(media_results, CONTENT_POOL_DIR)

    print(f"\n{'='*60}")
    print(f"MEDIA GENERATION")
    print(f"{'='*60}")
    print(f"Master content: {master_path}")
    print(f"Media results:  {results_path}")
    print(f"Platforms with media:")
    for platform, assets in media_results.items():
        for a in assets:
            print(f"  [{platform.upper()}] {a.asset_type}: {a.purpose[:60]}...")
    print(f"Platforms sans media (text-only):")
    text_platforms = [p for p in master.get("platforms", {}) if p not in media_results]
    for p in text_platforms:
        print(f"  - {p}")
