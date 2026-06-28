"""
size_specs.py — Platform-specific media dimension specifications

Central lookup table for all platform size requirements.
Adding a new platform means adding a row here — no business logic changes.

**Design:** Dimensions are data, not logic. All platform-specific sizing
is contained in this single file.
"""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class MediaSpec:
    """Size and format specification for one platform asset type."""

    platform: str
    asset_type: str  # "image" | "video" | "thumb"
    aspect_ratio: str
    width: int
    height: int
    format: str = "jpeg"
    max_duration_s: Optional[int] = None
    notes: str = ""


# ── Master spec table ─────────────────────────────────────────────────────────
# (platform, asset_type) → MediaSpec

PLATFORM_SPECS: dict[tuple[str, str], MediaSpec] = {
    # ── TikTok ───────────────────────────────────────────────────────────────
    ("tiktok", "video"): MediaSpec(
        platform="tiktok", asset_type="video",
        aspect_ratio="9:16", width=1080, height=1920,
        format="mp4", max_duration_s=60,
        notes="Vertical full-screen video. 9:16 ratio required.",
    ),
    # ── Instagram ────────────────────────────────────────────────────────────
    ("instagram", "image"): MediaSpec(
        platform="instagram", asset_type="image",
        aspect_ratio="1:1", width=1080, height=1080,
        format="jpeg",
        notes="Square post image. 1:1 is the standard ratio.",
    ),
    ("instagram", "carousel"): MediaSpec(
        platform="instagram", asset_type="carousel",
        aspect_ratio="1:1", width=1080, height=1080,
        format="jpeg",
        notes="Carousel images — same ratio as single posts.",
    ),
    ("instagram", "reel"): MediaSpec(
        platform="instagram", asset_type="reel",
        aspect_ratio="9:16", width=1080, height=1920,
        format="mp4", max_duration_s=90,
        notes="Instagram Reel — vertical video, up to 90 seconds.",
    ),
    ("instagram_story", "image"): MediaSpec(
        platform="instagram_story", asset_type="image",
        aspect_ratio="9:16", width=1080, height=1920,
        format="jpeg",
        notes="Story image — full vertical.",
    ),
    ("instagram_story", "video"): MediaSpec(
        platform="instagram_story", asset_type="video",
        aspect_ratio="9:16", width=1080, height=1920,
        format="mp4", max_duration_s=15,
        notes="Story video — max 15 seconds.",
    ),
    # ── Pinterest ────────────────────────────────────────────────────────────
    ("pinterest", "image"): MediaSpec(
        platform="pinterest", asset_type="image",
        aspect_ratio="2:3", width=1000, height=1500,
        format="jpeg",
        notes="Standard pin. 2:3 ratio preferred. Min 100px width.",
    ),
    # ── Medium ───────────────────────────────────────────────────────────────
    ("medium", "image"): MediaSpec(
        platform="medium", asset_type="image",
        aspect_ratio="16:9", width=1400, height=788,
        format="jpeg",
        notes="Article header image. 16:9 landscape.",
    ),
    # ── YouTube ──────────────────────────────────────────────────────────────
    ("youtube", "video"): MediaSpec(
        platform="youtube", asset_type="video",
        aspect_ratio="16:9", width=1920, height=1080,
        format="mp4",
        notes="Full HD video. 16:9 widescreen.",
    ),
    ("youtube", "thumb"): MediaSpec(
        platform="youtube", asset_type="thumb",
        aspect_ratio="16:9", width=1280, height=720,
        format="jpeg",
        notes="YouTube thumbnail. 1280x720 minimum.",
    ),
    ("youtube_short", "video"): MediaSpec(
        platform="youtube_short", asset_type="video",
        aspect_ratio="9:16", width=1080, height=1920,
        format="mp4", max_duration_s=60,
        notes="YouTube Short — vertical video.",
    ),
}


def get_spec(platform: str, asset_type: str = "") -> Optional[MediaSpec]:
    """Look up the media spec for a platform+asset_type combination.

    Args:
        platform: Platform name (e.g. "tiktok", "instagram").
        asset_type: Asset type ("image", "video", "thumb", "reel", etc.).
                    If empty, returns the first spec found for the platform.

    Returns:
        MediaSpec or None if no match found.
    """
    if asset_type:
        return PLATFORM_SPECS.get((platform, asset_type))

    # Fallback: return first spec for this platform
    for (p, at), spec in PLATFORM_SPECS.items():
        if p == platform:
            return spec
    return None


def list_specs_for_platform(platform: str) -> list[MediaSpec]:
    """Return all specs for a given platform."""
    return [
        spec for (p, _), spec in PLATFORM_SPECS.items()
        if p == platform
    ]


def infer_asset_type_from_bundle(bundle: dict) -> str:
    """Infer the asset type from a bundle dict's media_requirements.

    Args:
        bundle: A PlatformPackage dict with media_requirements.

    Returns:
        Asset type string ("image", "video", "thumb", "none").
    """
    media_req = bundle.get("media_requirements", {})
    asset_type = media_req.get("asset_type", "none")

    if asset_type == "none":
        return "none"

    platform = bundle.get("platform", "")
    spec = get_spec(platform, asset_type)
    if spec:
        return spec.asset_type

    return asset_type
