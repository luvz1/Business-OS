"""
Platform-Specific Generators Package.

Each generator produces a PlatformPackage independently — no single
MasterContent object. The GeneratorRegistry iterates all generators
to produce the full set of platform packages for a given topic.

Architecture:
    GeneratorRegistry.generate_all("Box Breathing", "...")
        ├── PinterestGenerator        → PlatformPackage(platform="pinterest")
        ├── InstagramCarouselGenerator → PlatformPackage(platform="instagram_carousel")
        ├── InstagramReelGenerator    → PlatformPackage(platform="instagram_reel")
        ├── TikTokGenerator           → PlatformPackage(platform="tiktok")
        ├── YouTubeShortGenerator     → PlatformPackage(platform="youtube_short")
        ├── YouTubeLongformGenerator  → PlatformPackage(platform="youtube_longform")
        ├── RedditGenerator           → PlatformPackage(platform="reddit")
        ├── QuoraGenerator            → PlatformPackage(platform="quora")
        ├── BlueskyGenerator          → PlatformPackage(platform="bluesky")
        ├── MediumGenerator           → PlatformPackage(platform="medium")
        └── EmailGenerator            → PlatformPackage(platform="email")
"""

from __future__ import annotations

from typing import Optional

from .base import PlatformGenerator
from .pinterest_generator import PinterestGenerator
from .instagram_carousel_generator import InstagramCarouselGenerator
from .instagram_reel_generator import InstagramReelGenerator
from .tiktok_generator import TikTokGenerator
from .youtube_short_generator import YouTubeShortGenerator
from .youtube_longform_generator import YouTubeLongformGenerator
from .reddit_generator import RedditGenerator
from .quora_generator import QuoraGenerator
from .bluesky_generator import BlueskyGenerator
from .medium_generator import MediumGenerator
from .email_generator import EmailGenerator

from ..schema import PlatformType, PlatformPackage


class GeneratorRegistry:
    """Registry that maps PlatformType → GeneratorClass and provides batch generation.

    Usage:
        pkgs = GeneratorRegistry.generate_all("Box Breathing", "In for 4...")
        pinterest_only = GeneratorRegistry.generate_selected(
            "Box Breathing", "...", [PlatformType.PINTEREST]
        )
    """

    _registry: dict[PlatformType, type[PlatformGenerator]] = {}

    @classmethod
    def _init_once(cls) -> None:
        if cls._registry:
            return
        cls._registry = {
            PlatformType.PINTEREST: PinterestGenerator,
            PlatformType.INSTAGRAM_CAROUSEL: InstagramCarouselGenerator,
            PlatformType.INSTAGRAM_REEL: InstagramReelGenerator,
            PlatformType.TIKTOK: TikTokGenerator,
            PlatformType.YOUTUBE_SHORT: YouTubeShortGenerator,
            PlatformType.YOUTUBE_LONGFORM: YouTubeLongformGenerator,
            PlatformType.REDDIT: RedditGenerator,
            PlatformType.QUORA: QuoraGenerator,
            PlatformType.BLUESKY: BlueskyGenerator,
            PlatformType.MEDIUM: MediumGenerator,
            PlatformType.EMAIL: EmailGenerator,
        }

    @classmethod
    def register(cls, platform: PlatformType, generator_class: type[PlatformGenerator]) -> None:
        """Register a generator for a platform type (for testing or custom overrides)."""
        cls._registry[platform] = generator_class

    @classmethod
    def generate_all(
        cls,
        topic: str,
        core_message: str = "",
    ) -> list[PlatformPackage]:
        """Generate PlatformPackage for every registered platform."""
        cls._init_once()
        results: list[PlatformPackage] = []
        for pt, gen_cls in cls._registry.items():
            gen = gen_cls()
            pkg = gen.generate(topic, core_message)
            results.append(pkg)
        return results

    @classmethod
    def generate_selected(
        cls,
        topic: str,
        core_message: str = "",
        platforms: Optional[list[PlatformType]] = None,
    ) -> list[PlatformPackage]:
        """Generate PlatformPackage for specific platforms only."""
        cls._init_once()
        if platforms is None:
            platforms = list(cls._registry.keys())
        results: list[PlatformPackage] = []
        for pt in platforms:
            gen_cls = cls._registry.get(pt)
            if gen_cls is None:
                continue
            gen = gen_cls()
            pkg = gen.generate(topic, core_message)
            results.append(pkg)
        return results

    @classmethod
    def get_generator(cls, platform: PlatformType) -> Optional[PlatformGenerator]:
        """Get a single generator instance for one platform."""
        cls._init_once()
        gen_cls = cls._registry.get(platform)
        if gen_cls is None:
            return None
        return gen_cls()


__all__ = [
    "PlatformGenerator",
    "GeneratorRegistry",
    "PinterestGenerator",
    "InstagramCarouselGenerator",
    "InstagramReelGenerator",
    "TikTokGenerator",
    "YouTubeShortGenerator",
    "YouTubeLongformGenerator",
    "RedditGenerator",
    "QuoraGenerator",
    "BlueskyGenerator",
    "MediumGenerator",
    "EmailGenerator",
]
