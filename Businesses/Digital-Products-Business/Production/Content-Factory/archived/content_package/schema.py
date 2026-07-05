"""
Content Package Schema — Data models for master content and platform packages.

No AI calls, no media generation, no API calls. Pure data structures.

Usage:
    from content_package.schema import MasterContent, PlatformType, PlatformPackage
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Optional


# ── Platform Registry ──────────────────────────────────────────────


class PlatformType(Enum):
    """All supported content platforms — extend here, not in the engine."""

    TIKTOK = "tiktok"
    INSTAGRAM = "instagram"
    INSTAGRAM_CAROUSEL = "instagram_carousel"
    INSTAGRAM_REEL = "instagram_reel"
    FACEBOOK = "facebook"
    REDDIT = "reddit"
    QUORA = "quora"
    MEDIUM = "medium"
    BLUESKY = "bluesky"
    PINTEREST = "pinterest"
    YOUTUBE_SHORT = "youtube_short"
    YOUTUBE_LONGFORM = "youtube_longform"
    EMAIL = "email"

    def display_name(self) -> str:
        return self.value.replace("_", " ").title()

    @property
    def is_video_first(self) -> bool:
        """Platforms that require/massively prefer video over static images."""
        return self in (
            PlatformType.TIKTOK,
            PlatformType.INSTAGRAM_REEL,
            PlatformType.YOUTUBE_SHORT,
            PlatformType.YOUTUBE_LONGFORM,
        )

    @property
    def is_text_first(self) -> bool:
        """Platforms that are primarily text-based content."""
        return self in (
            PlatformType.REDDIT,
            PlatformType.QUORA,
            PlatformType.MEDIUM,
            PlatformType.BLUESKY,
        )

    @property
    def is_email(self) -> bool:
        """Platform is an email channel."""
        return self == PlatformType.EMAIL

    @property
    def aspect_ratio(self) -> str:
        return {
            PlatformType.TIKTOK: "9:16",
            PlatformType.INSTAGRAM: "4:5",
            PlatformType.INSTAGRAM_CAROUSEL: "4:5",
            PlatformType.INSTAGRAM_REEL: "9:16",
            PlatformType.FACEBOOK: "1.91:1",
            PlatformType.REDDIT: "1:1",
            PlatformType.QUORA: "1:1",
            PlatformType.MEDIUM: "16:9",
            PlatformType.BLUESKY: "1:1",
            PlatformType.PINTEREST: "2:3",
            PlatformType.YOUTUBE_SHORT: "9:16",
            PlatformType.YOUTUBE_LONGFORM: "16:9",
            PlatformType.EMAIL: "1:1",
        }.get(self, "1:1")

    @property
    def max_body_length(self) -> Optional[int]:
        """Maximum character count for body text, if platform enforces one."""
        return {
            PlatformType.TIKTOK: 150,
            PlatformType.INSTAGRAM: 2200,
            PlatformType.INSTAGRAM_CAROUSEL: 2200,
            PlatformType.INSTAGRAM_REEL: 2200,
            PlatformType.FACEBOOK: 5000,
            PlatformType.BLUESKY: 300,
            PlatformType.PINTEREST: 500,
            PlatformType.YOUTUBE_SHORT: 100,
        }.get(self, None)

    @classmethod
    def all_platforms(cls) -> list[PlatformType]:
        return list(cls)

    @classmethod
    def video_platforms(cls) -> list[PlatformType]:
        return [p for p in cls if p.is_video_first]

    @classmethod
    def text_platforms(cls) -> list[PlatformType]:
        return [p for p in cls if p.is_text_first]

    @classmethod
    def legacy_platforms(cls) -> list[PlatformType]:
        """Original 10 platforms — before INSTAGRAM_CAROUSEL, INSTAGRAM_REEL, EMAIL
        were added. Used by the deprecated ContentGenerator for backward compatibility.
        """
        return [
            cls.TIKTOK, cls.INSTAGRAM, cls.FACEBOOK, cls.REDDIT,
            cls.QUORA, cls.MEDIUM, cls.BLUESKY, cls.PINTEREST,
            cls.YOUTUBE_SHORT, cls.YOUTUBE_LONGFORM,
        ]

    @classmethod
    def non_legacy_platforms(cls) -> list[PlatformType]:
        """All platforms except legacy INSTAGRAM (non-carousel/non-reel)."""
        return [p for p in cls if p != PlatformType.INSTAGRAM]


# ── Media Asset Prompts (Not Generated Media) ─────────────────────


@dataclass
class MediaAssetPrompt:
    """Structured specification for a media asset.

    This is a PROMPT, not the generated asset. The execution layer
    (e.g., Higgsfield MCP, Canva API) reads these prompts
    and produces the actual media. This keeps content generation
    independent from media generation.

    Fields:
        asset_type: Type of asset — "image", "video", "carousel_slide",
                    "thumbnail", "animation", "talking_head"
        platform: Target platform
        purpose: Content purpose — "hook_slide", "technique_demo",
                 "product_showcase", "testimonial_card", "end_card"
        dimensions: Pixel dimensions matching aspect ratio
        style_reference: Short style directive
        text_overlay: Optional text to overlay on the asset
        duration_seconds: Video length in seconds (video assets only)
        prompt_text: Full generative AI prompt for the asset
        reference_brand_style: Always True — assets use brand_style.json
    """

    asset_type: str
    platform: str
    purpose: str
    dimensions: str
    style_reference: str = ""
    text_overlay: Optional[str] = None
    duration_seconds: Optional[float] = None
    prompt_text: str = ""
    reference_brand_style: bool = True

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> MediaAssetPrompt:
        return cls(**data)


# ── Publisher-Agnostic Publish Config ──────────────────────────────


@dataclass
class PublishConfig:
    """Publishing configuration — same schema for MCP or REST API.

    The publishing layer (woopsocial_post.py or a future REST client)
    reads this config and translates it into the specific API calls.
    No MCP-specific fields leak into this schema.

    To switch from MCP publishing to direct REST API publishing:
    1. Write a new publisher adapter that reads PlatformPackage
    2. The package schema never changes
    3. No content re-generation needed

    Fields:
        platform: Target platform
        publish_now: If True, publish immediately
        schedule_at: ISO datetime string for scheduled publish
        privacy_level: "PUBLIC_TO_EVERYONE", "UNLISTED", "PRIVATE"
        allow_comments: Enable/disable comments
        allow_duet: TikTok-specific — allow duets (video-first only)
        allow_stitch: TikTok-specific — allow stitches
        is_brand_content: Mark as branded content
        auto_add_music: Auto-select trending audio (video platforms)
        post_mode: "DIRECT_POST" or "SCHEDULED"
        social_account_id: Platform account ID (set by publisher, not engine)
        extra: Platform-specific key/value overrides (for REST API fields)
    """

    platform: str
    publish_now: bool = True
    schedule_at: Optional[str] = None
    privacy_level: str = "PUBLIC_TO_EVERYONE"
    allow_comments: bool = True
    allow_duet: bool = True
    allow_stitch: bool = False
    is_brand_content: bool = True
    auto_add_music: bool = False
    post_mode: str = "DIRECT_POST"
    social_account_id: Optional[str] = None
    extra: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> PublishConfig:
        return cls(**data)


# ── Master Content Object ──────────────────────────────────────────


@dataclass
class MasterContent:
    """Single master content object — one AI generation call produces one.

    This is the ONLY data structure that should be produced by an LLM call.
    Platform packages are derived from this object, NOT generated independently.

    Derivations:
        - TikTok: hook[tiktok] + body_copy[tiktok] + cta[tiktok]
        - Instagram: hook[instagram] + body_copy[instagram] + carousel slides
        - YouTube Short: hook[youtube_short] + condensed body + cta
        - YouTube Longform: hook[youtube_longform] + full body + cta
        - etc.

    Fields:
        topic: Content topic (e.g., "Physiological Sigh Technique")
        core_message: Single sentence — the one thing to communicate
        target_emotion: Primary emotion the content should evoke
        hooks: Pre-optimized hook text per PlatformType
        body_copy: Platform-adapted body/description text
        cta: Platform-optimized call-to-action
        seo_title: Platform-optimized SEO title
        seo_keywords: List of target keywords
        hashtags: Relevant hashtags
        references: Science citations or source URLs
        media_concept: High-level creative direction for visuals
        media_asset_prompts: Structured prompts only — never generated media
        publish_config: Per-platform publishing preferences
    """

    # Core
    topic: str
    core_message: str
    target_emotion: str = "calm"

    # Per-platform content (keyed by PlatformType.value)
    hooks: dict[str, str] = field(default_factory=dict)
    body_copy: dict[str, str] = field(default_factory=dict)
    cta: dict[str, str] = field(default_factory=dict)
    seo_title: str = ""

    # Discovery
    seo_keywords: list[str] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)

    # Media (structured prompts — not generated)
    media_concept: str = ""
    media_asset_prompts: list[MediaAssetPrompt] = field(default_factory=list)

    # Publishing
    publish_configs: dict[str, PublishConfig] = field(default_factory=dict)

    # Metadata
    created_at: str = ""
    generated_by: str = "ContentEngine"

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    def to_dict(self) -> dict:
        """Serialize to JSON-compatible dict."""
        result = asdict(self)
        result["media_asset_prompts"] = [p.to_dict() for p in self.media_asset_prompts]
        result["publish_configs"] = {
            k: v.to_dict() for k, v in self.publish_configs.items()
        }
        result["_schema_version"] = "1.0.0"
        return result

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def save(self, path: Path | str) -> Path:
        """Save to disk as JSON."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    @classmethod
    def from_json(cls, path_or_str: Path | str) -> MasterContent:
        """Load from JSON file or string."""
        if isinstance(path_or_str, Path):
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        elif isinstance(path_or_str, str) and (
                path_or_str.startswith("{") or path_or_str.startswith("[")
        ):
            data = json.loads(path_or_str)
        else:
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        prompts = [MediaAssetPrompt.from_dict(p) for p in data.pop("media_asset_prompts", [])]
        configs = {
            k: PublishConfig.from_dict(v) for k, v in data.pop("publish_configs", {}).items()
        }
        data.pop("_schema_version", None)
        return cls(media_asset_prompts=prompts, publish_configs=configs, **data)


# ── Platform Package (Derived from MasterContent) ─────────────────


@dataclass
class PlatformPackage:
    """A complete, publisher-agnostic content package for one platform.

    Derived from MasterContent by ContentEngine. Fully self-contained —
    can be passed to any publisher (MCP-based, REST API, CLI script)
    without referencing the original MasterContent.

    Key invariants:
        - Contains ALL text, media prompts, and publishing config
        - No reference to brand_style.json values (resolved at derivation)
        - No LLM/model-specific fields
        - No MCP-specific fields
        - Can be serialized to JSON and deserialized identically
    """

    # Identity
    platform: str
    source_topic: str
    content_type: str  # "post", "carousel", "video", "article", "answer", "pin"

    # Content layer
    hook: str
    body: str
    cta: str

    # Discovery layer
    seo_title: str
    seo_description: str
    hashtags: list[str] = field(default_factory=list)
    references: list[str] = field(default_factory=list)

    # Media layer (prompts only — not generated)
    media_requirements: list[MediaAssetPrompt] = field(default_factory=list)

    # Publishing layer (agnostic)
    publish_config: Optional[PublishConfig] = None
    target_subreddit: str = ""

    # Metadata
    created_at: str = ""
    package_version: str = "1.0.0"

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    @property
    def is_video_content(self) -> bool:
        return len([m for m in self.media_requirements if m.asset_type == "video"]) > 0

    @property
    def total_media_assets(self) -> int:
        return len(self.media_requirements)

    def to_dict(self) -> dict:
        result = asdict(self)
        result["media_requirements"] = [m.to_dict() for m in self.media_requirements]
        if self.publish_config:
            result["publish_config"] = self.publish_config.to_dict()
        return result

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def save(self, path: Path | str) -> Path:
        """Save to disk as JSON."""
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path

    @classmethod
    def from_json(cls, path_or_str: Path | str) -> PlatformPackage:
        if isinstance(path_or_str, Path):
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        elif isinstance(path_or_str, str) and (
                path_or_str.startswith("{") or path_or_str.startswith("[")
        ):
            data = json.loads(path_or_str)
        else:
            data = json.loads(Path(path_or_str).read_text(encoding="utf-8"))
        prompts = [MediaAssetPrompt.from_dict(p) for p in data.pop("media_requirements", [])]
        config = None
        if data.get("publish_config"):
            config = PublishConfig.from_dict(data.pop("publish_config"))
        return cls(media_requirements=prompts, publish_config=config, **data)


# ── Serialized Wrapper (for batch transport) ─────────────────────


@dataclass
class SerializedPlatformPackage:
    """Wrapper for batch-saving/loading multiple platform packages."""

    packages: list[PlatformPackage]
    master_topic: str
    generated_at: str = ""
    total_platforms: int = 0

    def __post_init__(self):
        if not self.generated_at:
            self.generated_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
        self.total_platforms = len(self.packages)

    def to_dict(self) -> dict:
        return {
            "master_topic": self.master_topic,
            "generated_at": self.generated_at,
            "total_platforms": self.total_platforms,
            "packages": {p.platform: p.to_dict() for p in self.packages},
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent)

    def save_batch(self, directory: Path | str) -> Path:
        """Save each package as individual platform JSON files."""
        directory = Path(directory)
        directory.mkdir(parents=True, exist_ok=True)
        for pkg in self.packages:
            pkg_path = directory / f"{pkg.platform}.json"
            pkg.save(pkg_path)
        # Save bundle
        bundle_path = directory / "_bundle.json"
        bundle_path.write_text(self.to_json(), encoding="utf-8")
        return directory

    @classmethod
    def load_batch(cls, directory: Path | str) -> SerializedPlatformPackage:
        directory = Path(directory)
        bundle_path = directory / "_bundle.json"
        if bundle_path.exists():
            data = json.loads(bundle_path.read_text(encoding="utf-8"))
            packages = []
            for platform, pkg_data in data.get("packages", {}).items():
                prompts = [
                    MediaAssetPrompt.from_dict(p)
                    for p in pkg_data.pop("media_requirements", [])
                ]
                config = None
                if pkg_data.get("publish_config"):
                    config = PublishConfig.from_dict(pkg_data.pop("publish_config"))
                packages.append(
                    PlatformPackage(
                        media_requirements=prompts,
                        publish_config=config,
                        **pkg_data,
                    )
                )
            return cls(
                packages=packages,
                master_topic=data.get("master_topic", ""),
                generated_at=data.get("generated_at", ""),
            )
        # Fallback: load individual files
        packages = []
        for pkg_file in sorted(directory.glob("*.json")):
            if pkg_file.name == "_bundle.json":
                continue
            packages.append(PlatformPackage.from_json(pkg_file))
        return cls(packages=packages, master_topic="")
