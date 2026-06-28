"""
fallback_manager.py — Graceful fallback chain for media generation

Implements the fallback chain: AI generation (primary) → AI generation
(fallback) → Templated design → Generic fallback → Skip platform.

Each fallback level produces a usable MediaAsset or a clearly documented
reason for skipping. The chain never throws — it degrades gracefully.

**Fallback levels:**
1. `ai_primary` — First-choice AI model (e.g. Flux 2 for images)
2. `ai_fallback` — Second-choice AI model (e.g. Seedream for images)
3. `template` — Pre-designed template with content overlay
4. `generic` — Platform-branded generic placeholder image
5. `skip` — Cannot generate media; log critical warning
"""

import json
import logging
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class FallbackResult:
    """Result of a fallback chain attempt."""

    level: str  # "ai_primary" | "ai_fallback" | "template" | "generic" | "skip"
    succeeded: bool
    file_path: str = ""
    model_used: str = ""
    error: str = ""
    notes: str = ""


# ── Generic fallback assets ──────────────────────────────────────────────────
# These are simple SVG/HTML placeholders that can be generated inline.
# In production, these would be pre-made assets shipped with the agent.

GENERIC_IMAGE_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
  <rect width="{width}" height="{height}" fill="#f0f0f0"/>
  <rect x="0" y="0" width="{width}" height="{height}" fill="none" stroke="#cccccc" stroke-width="4"/>
  <text x="50%" y="45%" font-family="Arial, sans-serif" font-size="24" fill="#888888" text-anchor="middle" dominant-baseline="middle">{platform}</text>
  <text x="50%" y="55%" font-family="Arial, sans-serif" font-size="14" fill="#aaaaaa" text-anchor="middle" dominant-baseline="middle">Content placeholder</text>
</svg>"""


def run_fallback_chain(
    platform: str,
    topic: str,
    prompt: str,
    width: int,
    height: int,
    fmt: str,
    output_dir: Path,
    request_id: str,
    ai_result: Optional[dict] = None,
) -> FallbackResult:
    """Run the full fallback chain for a media generation request.

    Args:
        platform: Target platform name.
        topic: Content topic.
        prompt: Media generation prompt.
        width: Target width in pixels.
        height: Target height in pixels.
        fmt: Output format (jpeg, png, mp4, etc.).
        output_dir: Directory for fallback assets.
        request_id: Unique request identifier.
        ai_result: Result from AI generation attempt (if any).

    Returns:
        FallbackResult indicating the fallback level and outcome.
    """
    # Level 1: AI primary succeeded (handled by caller, we check here)
    if ai_result and ai_result.get("status") in ("generated",):
        return FallbackResult(
            level="ai_primary",
            succeeded=True,
            file_path=ai_result.get("file_path", ""),
            model_used=ai_result.get("model_used", ""),
        )

    # Level 2: AI fallback attempt (handled by generator.py)
    # This level is managed by the generator module's fallback logic.

    # Level 3: Templated design
    template_result = _try_template(platform, topic, width, height, fmt, output_dir, request_id)
    if template_result.succeeded:
        return template_result

    # Level 4: Generic fallback
    generic_result = _try_generic(platform, topic, width, height, fmt, output_dir, request_id)
    if generic_result.succeeded:
        return generic_result

    # Level 5: Skip
    logger.critical(
        "Cannot generate media for %s / %s — all fallback levels exhausted. "
        "Platform will be skipped.",
        platform, topic,
    )
    return FallbackResult(
        level="skip",
        succeeded=False,
        error="All fallback levels exhausted",
        notes=f"Cannot generate {platform} media for topic '{topic}'. "
              f"No AI models available, no templates, no generic fallback.",
    )


def _try_template(
    platform: str,
    topic: str,
    width: int,
    height: int,
    fmt: str,
    output_dir: Path,
    request_id: str,
) -> FallbackResult:
    """Attempt to create a templated design asset.

    Templates are pre-designed layouts with text overlaid.
    For v1, this falls through to generic since templates are a future feature.
    """
    logger.debug("Templated design not yet implemented for %s — falling through", platform)
    return FallbackResult(
        level="template",
        succeeded=False,
        error="Templated design not implemented in v1",
    )


def _try_generic(
    platform: str,
    topic: str,
    width: int,
    height: int,
    fmt: str,
    output_dir: Path,
    request_id: str,
) -> FallbackResult:
    """Generate a generic platform-branded placeholder."""
    try:
        output_dir.mkdir(parents=True, exist_ok=True)

        # For image formats, render SVG placeholder
        if fmt in ("jpeg", "jpg", "png", "svg"):
            svg_content = GENERIC_IMAGE_SVG.format(
                width=width, height=height, platform=platform.title()
            )
            ext = "svg"  # Always output SVG for generic (browser-safe)
            out_path = output_dir / f"{request_id}-generic.{ext}"
            out_path.write_text(svg_content, encoding="utf-8")

            logger.info("Generic SVG placeholder created: %s", out_path)
            return FallbackResult(
                level="generic",
                succeeded=True,
                file_path=str(out_path),
                model_used="generic-svg",
                notes=f"Generic {platform} placeholder for '{topic}'",
            )

        # For video formats, we can't create a video inline
        logger.warning("Cannot create generic fallback for format=%s", fmt)
        return FallbackResult(
            level="generic",
            succeeded=False,
            error=f"No generic generation for format={fmt}",
        )

    except OSError as exc:
        logger.error("Failed to create generic fallback: %s", exc)
        return FallbackResult(
            level="generic",
            succeeded=False,
            error=str(exc),
        )


def resolve_fallback_path(output_dir: Path, request_id: str) -> Optional[Path]:
    """Look up an existing fallback asset by request_id."""
    patterns = [f"{request_id}-generic.*", f"{request_id}-template.*"]
    for pattern in patterns:
        matches = list(output_dir.glob(pattern))
        if matches:
            return matches[0]
    return None
