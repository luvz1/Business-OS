"""
AI Production Department — Production-grade media generation for platform-native content.

Architecture:
    Provider Layer (call_llm) → VideoDirectorAgent → AssetGeneratorAgent
        → PinterestRenderer → KieIntegration

Each layer makes a specific creative decision that the next layer executes.
The system chooses the optimal production format per topic+platform+audience,
generates assets, and produces platform-native media.

Legacy Remotion pipeline was removed in favor of MoneyPrinterTurbo-based
Content Factory pipeline (Businesses/Digital-Products-Business/Production/Content-Factory/).

Version: 2.0.0 — AI Production Department Upgrade
"""
from __future__ import annotations

from .director import CreativeDirector, CreativeDecision
from .script import ScriptWriter, ScriptSequence, ScriptShot
from .storyboard import StoryboardCreator, ShotRenderSpec
from .styles import StyleTemplates, VisualStyle
from .renderer import CreativeRenderer
from .video_director import VideoDirectorAgent, ProductionStrategy, PRODUCTION_FORMATS
from .asset_generator import AssetGeneratorAgent, AssetManifest, AssetRequirement
from .kie_integration import KieIntegration, KieDecision
from .pinterest_renderer import PinterestRenderer
from .provider import call_llm, call_llm_for_task, get_available_providers

__all__ = [
    # Original Creative Department
    "CreativeDirector",
    "CreativeDecision",
    "ScriptWriter",
    "ScriptSequence",
    "ScriptShot",
    "StoryboardCreator",
    "ShotRenderSpec",
    "StyleTemplates",
    "VisualStyle",
    "CreativeRenderer",
    # AI Production Department
    "VideoDirectorAgent",
    "ProductionStrategy",
    "PRODUCTION_FORMATS",
    "AssetGeneratorAgent",
    "AssetManifest",
    "AssetRequirement",
    "KieIntegration",
    "KieDecision",
    "PinterestRenderer",
    "Provider",
    "call_llm",
    "call_llm_for_task",
    "get_available_providers",
]
