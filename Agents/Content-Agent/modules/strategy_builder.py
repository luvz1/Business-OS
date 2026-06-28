"""
Strategy Builder — Convert PDE production_requirements.json into strategic brief context.

Consumes PDE output and Research-Agent intelligence to produce the strategic
foundation for content briefs: angle selection, audience analysis, tonality,
and competitive positioning.
"""

import json
import logging
from dataclasses import dataclass, field
from typing import Optional

logger = logging.getLogger(__name__)


@dataclass
class StrategicContext:
    """Strategic enrichment for a content brief, derived from PDE + research."""
    platform: str
    format: str
    content_type: str
    core_angle: str
    key_points: list[str]
    hook_direction: str
    visual_notes: str
    audience_context: str
    competitive_context: str
    references: list[str]


def build_strategic_context(pde: dict, research: Optional[dict] = None) -> StrategicContext:
    """Transform PDE production_requirements into a strategic brief foundation.

    Args:
        pde: Parsed production_requirements.json from PDE
        research: Optional research intelligence (trends, audience data, competitive intel)

    Returns:
        StrategicContext with angle, key points, hook direction, visual notes
    """
    platform = pde.get("platform", "unknown")
    content_type = pde.get("content_type", "education")
    audience = pde.get("target_audience", "")
    cta = pde.get("cta", "")
    topic = pde.get("topic", "")

    # Derive core angle from content_type + audience + topic
    core_angle = _derive_angle(content_type, platform, audience, cta, research, topic=topic)

    # Generate 3-5 key points
    key_points = _derive_key_points(content_type, core_angle, research)

    # Select hook direction based on platform + content_type
    # Respect PDE hook_direction if explicitly set, otherwise infer from platform
    hook_direction = pde.get("hook_direction") or _select_hook_direction(platform, content_type)

    # Build visual notes from format + video_personality
    visual_notes = _derive_visual_notes(pde)

    # Audience and competitive context
    audience_context = research.get("audience_signals", "") if research else ""
    competitive_context = research.get("competitive_landscape", "") if research else ""
    references = research.get("references", []) if research else []

    return StrategicContext(
        platform=platform,
        format=pde.get("format", ""),
        content_type=content_type,
        core_angle=core_angle,
        key_points=key_points,
        hook_direction=hook_direction,
        visual_notes=visual_notes,
        audience_context=audience_context,
        competitive_context=competitive_context,
        references=references,
    )


def _derive_angle(content_type: str, platform: str, audience: str,
                  cta: str, research: Optional[dict] = None,
                  topic: str = "") -> str:
    """Build a strategic core angle from PDE content_type, topic, and audience signals."""
    angle_templates = {
        "discovery": "Introduce {audience} to {topic} through a fresh, curiosity-driven lens "
                     "that makes them want to learn more.",
        "education": "Teach {audience} a specific, actionable {topic} skill or framework "
                     "they can apply immediately.",
        "product": "Show {audience} how {topic} solves their specific pain point "
                   "with clear, benefit-focused messaging.",
        "trust": "Build {audience}'s confidence in {topic} through transparent, "
                 "relatable storytelling that aligns with their values.",
    }
    template = angle_templates.get(content_type, angle_templates["education"])
    resolved_topic = topic or "this topic"
    angle = template.format(audience=audience or "the target audience", topic=resolved_topic)

    if research and research.get("trending_angle"):
        angle = f"{angle} Leverage trending angle: {research['trending_angle']}"

    return angle


def _derive_key_points(content_type: str, core_angle: str,
                       research: Optional[dict] = None) -> list[str]:
    """Generate 3-5 key talking points for the brief."""
    base_points = {
        "discovery": [
            "The surprising stat or hook that grabs attention",
            "Why this matters now (timeliness)",
            "The core insight or revelation",
            "A practical takeaway or next step",
            "How this connects to bigger trends",
        ],
        "education": [
            "The problem this solves",
            "Step-by-step framework or process",
            "Real-world example or case study",
            "Common mistakes to avoid",
            "Key takeaway and action items",
        ],
        "product": [
            "The pain point this addresses",
            "How it works (simply)",
            "Proof: results, testimonials, data",
            "Why it's different from alternatives",
            "Clear call to action",
        ],
        "trust": [
            "Relatable opening scenario",
            "Shared values or mission alignment",
            "Behind-the-scenes or authentic moment",
            "Social proof or community signal",
            "Invitation to join or participate",
        ],
    }

    points = base_points.get(content_type, base_points["education"])
    if research and research.get("key_points"):
        # Prepend research key_points so topic-specific content appears first,
        # then fill with generic framework points up to 7 total
        points = research["key_points"] + points
    return points[:7]


def _select_hook_direction(platform: str, content_type: str) -> str:
    """Select the most effective hook type for this platform and content type."""
    platform_hooks = {
        "tiktok": ["curiosity", "contradiction", "story"],
        "instagram": ["curiosity", "aesthetic", "story"],
        "youtube": ["data", "story", "curiosity"],
        "linkedin": ["contradiction", "data", "story"],
        "x": ["curiosity", "contradiction", "data"],
        "bluesky": ["curiosity", "data"],
        "threads": ["curiosity", "contradiction"],
        "medium": ["data", "story", "contradiction"],
    }
    hooks = platform_hooks.get(platform, ["curiosity", "story"])
    return hooks[0]


def _derive_visual_notes(pde: dict) -> str:
    """Build visual production notes from PDE format and video_personality."""
    vp = pde.get("video_personality", {})
    fmt = pde.get("format", "")

    notes = []
    if "video" in fmt or "reel" in fmt or "short" in fmt:
        notes.append("Fast-paced cuts with dynamic transitions")
        if vp:
            tone = vp.get("tone", "energetic")
            notes.append(f"Tone: {tone}")
            if vp.get("energy"):
                notes.append(f"Energy level: {vp['energy']}/10")
            if vp.get("authority"):
                notes.append(f"Authority level: {vp['authority']}/10")
    elif "carousel" in fmt:
        notes.append("Slide-by-slide visual progression with consistent branding")
    elif "article" in fmt or "blog" in fmt:
        notes.append("Clean text layout with header images every 300-500 words")

    return "\n".join(notes) if notes else "Standard format production"
