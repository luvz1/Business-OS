"""
Asset Generator Agent — Determines required assets per production format.

Takes a ProductionStrategy from the Video Director Agent and produces
a complete AssetManifest detailing every asset needed for production.

Asset Types:
    - ai_image: AI-generated static images
    - ai_video: AI-generated video clips
    - stock_footage: Licensed stock video clips
    - avatar_footage: AI avatar / talking head video
    - generated_scenes: Programmatically rendered scenes
    - mixed_assets: Combination of multiple types
    - none: No external assets needed (text-only)

Usage:
    from .asset_generator import AssetGeneratorAgent

    agent = AssetGeneratorAgent()
    manifest = agent.generate_manifest(
        format_name="ugc_style",
        platform="tiktok",
        topic="Nervous System Regulation",
    )

    for asset in manifest.assets:
        print(f"{asset.asset_type}: {asset.description}")
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from typing import Optional

from .video_director import PRODUCTION_FORMATS

logger = logging.getLogger(__name__)

# ── Asset Type Definitions ─────────────────────────────────────────────

ASSET_TYPES = {
    "ai_image": {
        "label": "AI Generated Image",
        "sources": ["nvidia_dali", "dall-e", "midjourney"],
        "description": "AI-generated static images for backgrounds or slides",
    },
    "ai_video": {
        "label": "AI Generated Video",
        "sources": ["kie.ai", "runway", "pika"],
        "description": "AI-generated video clips or scenes",
    },
    "stock_footage": {
        "label": "Stock Footage",
        "sources": ["pexels", "pixabay", "envato"],
        "description": "Licensed stock video clips for B-roll",
    },
    "avatar_footage": {
        "label": "Avatar Footage",
        "sources": ["kie.ai"],
        "description": "AI avatar or talking head video footage",
    },
    "generated_scene": {
        "label": "Generated Scene",
        "sources": ["pillow_moviepy", "ffmpeg"],
        "description": "Programmatically rendered scenes (text, graphics, etc.)",
    },
    "voiceover": {
        "label": "Voiceover Audio",
        "sources": ["tts", "elevenlabs", "recording"],
        "description": "Spoken audio track for narrative content",
    },
    "music": {
        "label": "Background Music",
        "sources": ["epidemic", "artlist", "generated"],
        "description": "Background music track",
    },
}


@dataclass
class AssetRequirement:
    """A single asset requirement for a production."""

    asset_type: str
    """Type key from ASSET_TYPES"""

    description: str
    """What this asset is for"""

    count: int = 1
    """How many of this asset type are needed"""

    source: str = "pillow_moviepy"
    """Preferred source for this asset"""

    platform_spec: str = ""
    """Platform-specific requirements (resolution, format, etc.)"""

    optional: bool = False
    """Whether this asset is optional (can be skipped)"""

    fallback_source: str = ""
    """Fallback source if primary is unavailable"""

    def to_dict(self) -> dict:
        return {
            "asset_type": self.asset_type,
            "description": self.description,
            "count": self.count,
            "source": self.source,
            "platform_spec": self.platform_spec,
            "optional": self.optional,
            "fallback_source": self.fallback_source,
        }


@dataclass
class AssetManifest:
    """Complete manifest of all assets needed for a production."""

    format_name: str
    """Production format this manifest is for"""

    platform: str
    """Target platform"""

    topic: str
    """Content topic"""

    assets: list[AssetRequirement] = field(default_factory=list)
    """All asset requirements"""

    total_assets: int = 0
    """Total number of assets needed"""

    has_external_dependencies: bool = False
    """Whether external services are needed"""

    def to_dict(self) -> dict:
        return {
            "format_name": self.format_name,
            "platform": self.platform,
            "topic": self.topic,
            "assets": [a.to_dict() for a in self.assets],
            "total_assets": self.total_assets,
            "has_external_dependencies": self.has_external_dependencies,
        }

    def __post_init__(self):
        self.total_assets = len(self.assets)
        self.has_external_dependencies = any(
            a.source not in ("pillow_moviepy", "ffmpeg") for a in self.assets
        )


# ── Platform-specific specs ────────────────────────────────────────────

PLATFORM_SPECS = {
    "tiktok": {
        "resolution": "1080x1920",
        "aspect_ratio": "9:16",
        "duration_range": "15-60s",
        "notes": "Fast-paced, vertical, text-friendly",
    },
    "instagram_reel": {
        "resolution": "1080x1920",
        "aspect_ratio": "9:16",
        "duration_range": "15-30s",
        "notes": "Polished, safe-zone for UI, vertical",
    },
    "youtube_short": {
        "resolution": "1080x1920",
        "aspect_ratio": "9:16",
        "duration_range": "15-60s",
        "notes": "Educational, loop-friendly, vertical",
    },
    "youtube_longform": {
        "resolution": "1920x1080",
        "aspect_ratio": "16:9",
        "duration_range": "5-15min",
        "notes": "Cinematic, chapters, horizontal",
    },
    "pinterest": {
        "resolution": "1000x1500",
        "aspect_ratio": "2:3",
        "duration_range": "N/A (static)",
        "notes": "Infographic, vertical, text-over-image",
    },
}


# ── Format-to-Asset Manifest Builders ──────────────────────────────────


def _build_text_on_screen_manifest(
    topic: str, platform: str, spec: dict
) -> list[AssetRequirement]:
    """Text-on-screen needs zero external assets."""
    return [
        AssetRequirement(
            asset_type="generated_scene",
            description="Title/hook intro frame",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, bold center text",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Body content shots with key points",
            count=3,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, section-divided",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="CTA end card with brand colors",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, brand end card",
        ),
    ]


def _build_motion_graphics_manifest(
    topic: str, platform: str, spec: dict
) -> list[AssetRequirement]:
    """Motion graphics: charts, bars, key numbers."""
    return [
        AssetRequirement(
            asset_type="generated_scene",
            description="Animated intro with topic title and animated bars",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, animated bars style",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Key number displays with animations",
            count=2,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, key number emphasis",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Diagram background with data callouts",
            count=2,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, data visualization style",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="CTA end card with motion branding",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, motion brand end card",
        ),
    ]


def _build_slideshow_manifest(
    topic: str, platform: str, spec: dict
) -> list[AssetRequirement]:
    """Slideshow: sequential cards with images."""
    return [
        AssetRequirement(
            asset_type="ai_image",
            description="Title slide with topic image",
            count=1,
            source="nvidia_dali",
            platform_spec=f"{spec['resolution']}, branded title card",
            optional=True,
            fallback_source="pillow_moviepy",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Content slides with card-style backgrounds",
            count=5,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, centered card style",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="End card with summary and CTA",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, slides end card",
        ),
    ]


def _build_ugc_manifest(
    topic: str, platform: str, spec: dict
) -> list[AssetRequirement]:
    """UGC style: stock footage + text overlays."""
    return [
        AssetRequirement(
            asset_type="stock_footage",
            description="Hook opener — relatable scenario footage",
            count=1,
            source="pexels",
            platform_spec=f"{spec['resolution']}, casual, authentic",
            optional=True,
            fallback_source="pillow_moviepy",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Text overlays with casual/UGC styling",
            count=3,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, casual font, accent colors",
        ),
        AssetRequirement(
            asset_type="stock_footage",
            description="Demonstration / B-roll footage",
            count=2,
            source="pexels",
            platform_spec=f"{spec['resolution']}, action-oriented",
            optional=True,
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="CTA end card with follow prompt",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, UGC-style end card",
        ),
    ]


def _build_broll_manifest(
    topic: str, platform: str, spec: dict
) -> list[AssetRequirement]:
    """B-Roll documentary: narrative with stock footage."""
    return [
        AssetRequirement(
            asset_type="stock_footage",
            description="Establishing shot / intro footage",
            count=1,
            source="pexels",
            platform_spec=f"{spec['resolution']}, cinematic establishing shot",
            optional=True,
            fallback_source="pillow_moviepy",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Narrative text overlays (title cards)",
            count=2,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, cinematic font, documentary style",
        ),
        AssetRequirement(
            asset_type="stock_footage",
            description="B-roll footage illustrating key points",
            count=3,
            source="pexels",
            platform_spec=f"{spec['resolution']}, thematic B-roll",
            optional=True,
        ),
        AssetRequirement(
            asset_type="voiceover",
            description="Narrative voiceover for documentary",
            count=1,
            source="tts",
            platform_spec="Warm, authoritative tone",
            optional=True,
            fallback_source="pillow_moviepy",
        ),
        AssetRequirement(
            asset_type="music",
            description="Background music track",
            count=1,
            source="epidemic",
            platform_spec="Cinematic ambient, low intensity",
            optional=True,
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="CTA end card with subscribe prompt",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, documentary-style end card",
        ),
    ]


def _build_avatar_manifest(
    topic: str, platform: str, spec: dict
) -> list[AssetRequirement]:
    """AI avatar: talking head with generated asset."""
    return [
        AssetRequirement(
            asset_type="avatar_footage",
            description="AI avatar presenting hook introduction",
            count=1,
            source="kie.ai",
            platform_spec=f"{spec['resolution']}, avatar facing camera, professional",
            fallback_source="pillow_moviepy",
        ),
        AssetRequirement(
            asset_type="avatar_footage",
            description="AI avatar presenting body content",
            count=2,
            source="kie.ai",
            platform_spec=f"{spec['resolution']}, avatar with gestures",
            optional=True,
            fallback_source="pillow_moviepy",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Text overlay scenes with key points",
            count=2,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, avatar-compatible overlay style",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="CTA end card with avatar and CTA text",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, brand end card with avatar space",
        ),
    ]


def _build_hybrid_manifest(
    topic: str, platform: str, spec: dict
) -> list[AssetRequirement]:
    """Hybrid: full production with all asset types."""
    return [
        AssetRequirement(
            asset_type="avatar_footage",
            description="Presenter / talking head segments",
            count=2,
            source="kie.ai",
            platform_spec=f"{spec['resolution']}, presenter style",
            optional=True,
            fallback_source="pillow_moviepy",
        ),
        AssetRequirement(
            asset_type="stock_footage",
            description="B-roll and establishing shots",
            count=3,
            source="pexels",
            platform_spec=f"{spec['resolution']}, varied scenes",
            optional=True,
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Motion graphics data displays",
            count=2,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, data viz style",
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="Text-on-screen title cards and transitions",
            count=3,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, mixed media style",
        ),
        AssetRequirement(
            asset_type="voiceover",
            description="Full voiceover track",
            count=1,
            source="tts",
            platform_spec="Warm, educational tone",
            optional=True,
        ),
        AssetRequirement(
            asset_type="music",
            description="Full background music track",
            count=1,
            source="epidemic",
            platform_spec="Cinematic background, dynamic",
            optional=True,
        ),
        AssetRequirement(
            asset_type="generated_scene",
            description="End card with all branding elements",
            count=1,
            source="pillow_moviepy",
            platform_spec=f"{spec['resolution']}, full brand end card",
        ),
    ]


# ── Manifest Builder Dispatch ──────────────────────────────────────────

_MANIFEST_BUILDERS = {
    "text_on_screen": _build_text_on_screen_manifest,
    "motion_graphics": _build_motion_graphics_manifest,
    "slideshow": _build_slideshow_manifest,
    "ugc_style": _build_ugc_manifest,
    "b_roll_documentary": _build_broll_manifest,
    "ai_avatar": _build_avatar_manifest,
    "talking_head": _build_avatar_manifest,  # Similar asset profile
    "hybrid": _build_hybrid_manifest,
}


class AssetGeneratorAgent:
    """Determines required assets and generates asset manifests.

    Takes a production format and platform, then produces a complete
    AssetManifest with all asset requirements, sources, and fallbacks.
    """

    def __init__(self):
        pass

    def generate_manifest(
        self,
        format_name: str,
        platform: str,
        topic: str = "",
    ) -> AssetManifest:
        """Generate an asset manifest for the given production.

        Args:
            format_name: Production format key (from PRODUCTION_FORMATS)
            platform: Target platform key
            topic: Content topic for description context

        Returns:
            AssetManifest with all required assets
        """
        spec = PLATFORM_SPECS.get(platform, PLATFORM_SPECS["tiktok"])
        builder = _MANIFEST_BUILDERS.get(format_name, _build_text_on_screen_manifest)
        assets = builder(topic, platform, spec)

        manifest = AssetManifest(
            format_name=format_name,
            platform=platform,
            topic=topic,
            assets=assets,
        )

        logger.info(
            "Asset manifest: %d assets for %s on %s (external=%s)",
            manifest.total_assets,
            format_name,
            platform,
            manifest.has_external_dependencies,
        )

        return manifest

    def estimate_feasibility(self, manifest: AssetManifest) -> dict:
        """Estimate whether we can produce this manifest with current resources.

        Returns:
            Dict with feasibility assessment
        """
        external_assets = [
            a for a in manifest.assets if a.source not in ("pillow_moviepy", "ffmpeg")
        ]

        if not external_assets:
            return {
                "feasible": True,
                "score": 1.0,
                "reason": "All assets can be generated in-house",
                "missing_services": [],
            }

        missing = []
        for asset in external_assets:
            if asset.source == "kie.ai":
                import os
                if not os.environ.get("KIE_API_KEY"):
                    missing.append("kie.ai (no API key)")
            if asset.source in ("pexels", "pixabay"):
                missing.append(f"{asset.source} (check availability)")

        if missing:
            return {
                "feasible": len(external_assets) <= sum(
                    1 for a in external_assets if a.optional
                ),
                "score": 0.5 if missing else 1.0,
                "reason": f"Missing services: {', '.join(missing)}. "
                f"Optional assets can be dropped.",
                "missing_services": missing,
            }

        return {
            "feasible": True,
            "score": 0.9,
            "reason": "External assets available",
            "missing_services": [],
        }
