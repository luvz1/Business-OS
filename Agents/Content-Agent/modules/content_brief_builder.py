"""
Content Brief Builder — Assemble ContentBrief dataclass from PDE + research enrichment.

Transforms PDE production_requirements.json into a validated content_brief.json
with strategic angle, audience targeting, and platform-specific constraints.
"""

import json
import uuid
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from typing import Optional


@dataclass
class ContentBrief:
    """Strategic content brief — the handoff document from Content-Agent to writers."""
    brief_id: str
    source_pde: str
    topic: str
    platform: str
    format: str
    content_type: str
    cta: str
    target_audience: str
    tone: str
    brand_voice: str
    core_angle: str
    key_points: list[str]
    hook_direction: str
    visual_notes: str
    references: list[str]
    constraints: dict
    video_personality: Optional[dict] = None
    cta_text: Optional[str] = None
    status: str = "draft"
    validated_at: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


def build_brief(pde: dict, research: Optional[dict] = None) -> ContentBrief:
    """Assemble a ContentBrief from PDE production_requirements.json + research enrichment."""
    topic = pde.get("topic", "")
    brief = ContentBrief(
        brief_id=str(uuid.uuid4()),
        source_pde=pde.get("_source", "unknown"),
        topic=topic,
        platform=pde["platform"],
        format=pde["format"],
        content_type=pde["content_type"],
        cta=pde["cta"],
        target_audience=pde.get("target_audience", ""),
        tone=_derive_tone(pde),
        brand_voice=_derive_brand_voice(pde),
        core_angle="",  # filled by strategy_builder enrichment
        key_points=[],   # filled by strategy_builder enrichment
        hook_direction="curiosity",
        visual_notes="",
        references=research.get("references", []) if research else [],
        constraints=_extract_constraints(pde),
        video_personality=pde.get("video_personality"),
        cta_text=pde.get("cta"),
    )
    return brief


def _derive_tone(pde: dict) -> str:
    """Derive tone from PDE video_personality or content_type."""
    vp = pde.get("video_personality", {})
    if isinstance(vp, dict) and vp.get("tone"):
        return vp["tone"]
    tone_map = {
        "discovery": "educational, inspirational",
        "education": "authoritative, detailed",
        "product": "persuasive, benefit-focused",
        "trust": "conversational, relatable",
    }
    return tone_map.get(pde.get("content_type", ""), "conversational")


def _derive_brand_voice(pde: dict) -> str:
    """Derive brand voice from PDE brand_constraints."""
    bc = pde.get("brand_constraints", {})
    if isinstance(bc, dict) and bc.get("brand_voice"):
        return bc["brand_voice"]
    return "professional, approachable"


def _extract_constraints(pde: dict) -> dict:
    """Extract platform constraints from PDE or return defaults."""
    bc = pde.get("brand_constraints", {})
    if isinstance(bc, dict) and bc.get("constraints"):
        return bc["constraints"]
    return {
        "character_limit": _default_char_limit(pde.get("platform", "")),
        "media_type": _default_media_type(pde.get("format", "")),
    }


def _default_char_limit(platform: str) -> int:
    limits = {
        "x": 280,
        "bluesky": 300,
        "threads": 500,
        "linkedin": 3000,
        "reddit": 40000,
        "medium": 99999,
    }
    return limits.get(platform, 2200)


def _default_media_type(fmt: str) -> str:
    if fmt in ("tiktok_reel", "instagram_reel", "youtube_short", "bluesky_video",
                "youtube_video", "podcast_script", "webinar"):
        return "video"
    if "carousel" in fmt:
        return "image_carousel"
    if fmt in ("blog_post", "medium_article", "quora_answer"):
        return "text"
    return "image"


def brief_to_dict(brief: ContentBrief) -> dict:
    """Serialize ContentBrief to a JSON-compatible dict."""
    return {k: v for k, v in asdict(brief).items() if v is not None}
