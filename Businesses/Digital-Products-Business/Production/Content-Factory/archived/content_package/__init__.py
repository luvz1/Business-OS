"""
Content Package Engine — Master Content → Platform Packages

Architecture:
  Two parallel paths:

  1. LEGACY (ContentGenerator): Single MasterContent → ContentEngine.derive()
     Kept for backward compatibility. Deprecated.

  2. NEW (GeneratorRegistry): 11 platform-specific generators, each producing
     PlatformPackage independently. No single MasterContent object.

  MasterContent (single AI generation call)    GeneratorRegistry.generate_all()
       │                                              │
       ▼                                              ├── PinterestGenerator
  ContentEngine.derive_packages(master, brand_style)  ├── InstagramCarouselGenerator
       │                                              ├── InstagramReelGenerator
       ├── PlatformPackage(tiktok)                   ├── TikTokGenerator
       ├── PlatformPackage(instagram)                ├── YouTubeShortGenerator
       ├── ... (legacy, deprecated)                  ├── YouTubeLongformGenerator
                                                     ├── RedditGenerator
                                                     ├── QuoraGenerator
                                                     ├── BlueskyGenerator
                                                     ├── MediumGenerator
                                                     └── EmailGenerator

Key design decisions:
  - One master content object → one AI call. No per-platform regeneration.
  - Media prompts are structured asset requests only — no generated media.
  - Publish config is agnostic — same schema works for MCP or REST API.
  - Brand values are read from brand_style.json, never duplicated.
"""

from .schema import (
    PlatformType,
    MediaAssetPrompt,
    PublishConfig,
    MasterContent,
    PlatformPackage,
    SerializedPlatformPackage,
)
from .engine import ContentEngine
from .media_executor import MediaExecutor, MediaResult
from .publisher import Publisher, PublishResult, ConsoleAdapter
from .generator import ContentGenerator, HooksLibrary
from . import generators

__all__ = [
    "PlatformType",
    "MediaAssetPrompt",
    "PublishConfig",
    "MasterContent",
    "PlatformPackage",
    "SerializedPlatformPackage",
    "ContentEngine",
    "ContentGenerator",
    "HooksLibrary",
    "MediaExecutor",
    "MediaResult",
    "Publisher",
    "PublishResult",
    "ConsoleAdapter",
    "generators",
]
