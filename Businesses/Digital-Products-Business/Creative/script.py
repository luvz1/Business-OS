"""
Script Writer — Second layer of the Creative Department.

Purpose:
    Takes the Creative Director's style decision and the raw topic/hook/body
    and produces a structured script with:
        - Shot-by-shot breakdown with timestamps
        - Visual direction (what's on screen)
        - Audio direction (voiceover, music)
        - Text overlays (word-for-word)
        - Transitions between shots

    The output is a ScriptSequence — a list of ordered ScriptShot objects
    that the Storyboard Creator uses to produce shot-by-shot plans.

Usage:
    from .script import ScriptWriter
    from .director import CreativeDirector

    director = CreativeDirector()
    decision = director.decide("Physiological Sigh", "tiktok")

    writer = ScriptWriter()
    script = writer.write_script(
        topic="Physiological Sigh",
        hooks=["Try this 30-second brain reset."],
        body="A double inhale through your nose...",
        cta="Follow for more techniques.",
        decision=decision,
    )

    for shot in script.shots:
        print(f"{shot.timestamp}: {shot.visual}")
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

from .director import CreativeDecision
from .styles import VisualStyle


@dataclass
class ScriptShot:
    """A single shot in the video script.

    Each shot represents one continuous visual segment with:
        - A specific visual composition
        - Text to display on screen
        - Audio/voiceover content
        - Duration and transition to next shot
    """

    shot_number: int
    timestamp: str         # e.g., "0:00", "0:05", "0:15"
    duration_seconds: float
    section_type: str      # "hook", "body", "cta", "body_part_N"
    visual: str            # What's on screen (camera angle, composition)
    text: str              # Word-for-word text overlay
    voiceover: str         # What's spoken (empty if no voiceover)
    transition: str = "crossfade"  # How to transition to next shot
    notes: str = ""        # Production notes for this shot

    def to_dict(self) -> dict:
        return {
            "shot_number": self.shot_number,
            "timestamp": self.timestamp,
            "duration_seconds": self.duration_seconds,
            "section_type": self.section_type,
            "visual": self.visual,
            "text": self.text,
            "voiceover": self.voiceover,
            "transition": self.transition,
            "notes": self.notes,
        }


@dataclass
class ScriptSequence:
    """A complete script as a sequence of shots.

    This is the output of the Script Writer and the input to the
    Storyboard Creator.
    """

    topic: str
    platform: str
    style: VisualStyle
    total_duration_seconds: float
    shots: list[ScriptShot] = field(default_factory=list)
    hashtags: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "topic": self.topic,
            "platform": self.platform,
            "style": self.style.value,
            "total_duration_seconds": self.total_duration_seconds,
            "shots": [s.to_dict() for s in self.shots],
            "hashtags": self.hashtags,
        }


# ── Platform-specific shot templates ──────────────────────────────────

# TikTok: fast-paced, 2-4 second shots, text-on-screen dominant
_TIKTOK_SHOT_TEMPLATES: dict[str, list[dict]] = {
    "hook": [
        {
            "visual": "Full-screen bold text on gradient background. Centered, no distractions.",
            "transition": "scale_fade",
            "notes": "First 2 seconds critical. Big bold text, no intro.",
        },
    ],
    "body": [
        {
            "visual": "Text overlay on gradient background. Key point highlighted in accent color.",
            "transition": "crossfade",
            "notes": "Keep text short — one idea per shot.",
        },
        {
            "visual": "Alternate angle: text with subtle animated element (pulsing circle or underline).",
            "transition": "slide_left",
            "notes": "Change visual every 2-4 seconds to maintain engagement.",
        },
        {
            "visual": "Text with emoji accent. Single word or short phrase emphasized with larger font.",
            "transition": "crossfade",
            "notes": "Visual variety prevents scroll-away.",
        },
    ],
    "cta": [
        {
            "visual": "Brand end card: dark gradient background. Logo bottom-right. CTA text centered.",
            "transition": "crossfade",
            "notes": "CTA must be readable in 5 seconds. Include follow/save prompt.",
        },
    ],
}

# Instagram Reel: moderate pace, 3-5 second shots, more polished
_INSTA_REEL_SHOT_TEMPLATES: dict[str, list[dict]] = {
    "hook": [
        {
            "visual": "Bold text centered on warm gradient. Clean, minimal. Bottom 15% left clear for UI.",
            "transition": "crossfade",
            "notes": "Hook in 3 seconds. Leave bottom 15% empty for Instagram UI.",
        },
    ],
    "body": [
        {
            "visual": "Text overlay with warm accent bar on left edge. Off-white background area.",
            "transition": "slide_up",
            "notes": "Text safe zone: top 85% of frame.",
        },
        {
            "visual": "Numbered step with large numeral in accent color. Description below.",
            "transition": "crossfade",
            "notes": "Numbered steps work well for Instagram audiences.",
        },
    ],
    "cta": [
        {
            "visual": "Brand end card. Warm teal background. Logo centered. CTA text below.",
            "transition": "crossfade",
            "notes": "Save/share CTA. No link in post — use caption.",
        },
    ],
}

# YouTube Short: search-optimized, 3-6 second shots
_YOUTUBE_SHORT_TEMPLATES: dict[str, list[dict]] = {
    "hook": [
        {
            "visual": "High-energy bold text on bright gradient. Large font for mobile readability.",
            "transition": "scale_fade",
            "notes": "Hook in first 3 seconds. Keyword in first 40 chars.",
        },
    ],
    "body": [
        {
            "visual": "Text with accent background panel. Key terms highlighted.",
            "transition": "crossfade",
            "notes": "Educational tone. Text readable on small screens.",
        },
        {
            "visual": "Split display: text on left, blank space on right for future B-roll or animation.",
            "transition": "slide_left",
            "notes": "YouTube Shorts can loop — design end card to loop smoothly.",
        },
    ],
    "cta": [
        {
            "visual": "Subscribe end card. Teal background. Bell icon. Channel logo.",
            "transition": "crossfade",
            "notes": "Subscribe CTA. Loop-friendly: end card should transition smoothly to start.",
        },
    ],
}

_SHOT_TEMPLATES: dict[str, dict[str, list[dict]]] = {
    "tiktok": _TIKTOK_SHOT_TEMPLATES,
    "instagram_reel": _INSTA_REEL_SHOT_TEMPLATES,
    "youtube_short": _YOUTUBE_SHORT_TEMPLATES,
}

# ── Body text splitting ───────────────────────────────────────────────


def _split_body_for_shots(body: str, max_shot_chars: int = 120) -> list[str]:
    """Split body text into shot-sized chunks (one idea per shot)."""
    # Split on sentence boundaries or length
    sentences = re.split(r'(?<=[.!?])\s+', body)
    chunks: list[str] = []
    current = ""
    for sentence in sentences:
        if len(current) + len(sentence) <= max_shot_chars or not current:
            current = f"{current} {sentence}".strip()
        else:
            if current:
                chunks.append(current)
            current = sentence
    if current:
        chunks.append(current)
    # Ensure at least 2 body chunks (minimum visual variety)
    if len(chunks) < 2:
        parts = chunks[0].split(", ") if chunks else [body]
        chunks = []
        current = ""
        for part in parts:
            if len(current) + len(part) <= max_shot_chars:
                current = f"{current}, {part}".strip().lstrip(",").strip()
            else:
                if current:
                    chunks.append(current)
                current = part
        if current:
            chunks.append(current)
    if not chunks:
        chunks = [body]
    return chunks


def _format_timestamp(seconds: float) -> str:
    """Format seconds to MM:SS timestamp string."""
    m = int(seconds // 60)
    s = int(seconds % 60)
    return f"{m}:{s:02d}"


class ScriptWriter:
    """Produces a structured ScriptSequence from content + creative direction.

    This is the SECOND layer in the Creative Department pipeline.
    Call this AFTER CreativeDirector.decide() and BEFORE StoryboardCreator.
    """

    def write_script(self, topic: str, hooks: list[str],
                     body: str, cta: str,
                     decision: CreativeDecision,
                     hashtags: list[str] | None = None) -> ScriptSequence:
        """Write a complete, shot-by-shot script.

        Args:
            topic: Content topic
            hooks: List of hooks (first one used as primary hook)
            body: Body text (may contain hashtags at end)
            cta: Call to action text
            decision: CreativeDecision from the Creative Director
            hashtags: Optional list of hashtags

        Returns:
            ScriptSequence with ordered ScriptShot objects
        """
        platform = decision.platform
        style = decision.style
        hook_seconds = decision.hook_seconds
        shot_templates = _SHOT_TEMPLATES.get(platform, _TIKTOK_SHOT_TEMPLATES)

        # Clean body (remove trailing hashtags that appear in some content)
        clean_body = body
        hashtag_pattern = r'#\w+\s*'
        if hashtags is None:
            hashtags = re.findall(hashtag_pattern, clean_body)
            clean_body = re.sub(hashtag_pattern, '', clean_body).strip()

        hook = hooks[0] if hooks else topic
        body_parts = _split_body_for_shots(clean_body)
        shots: list[ScriptShot] = []
        current_time = 0.0

        # ── Hook shot ──
        hook_templates = shot_templates.get("hook", _TIKTOK_SHOT_TEMPLATES["hook"])
        hook_shot_duration = float(hook_seconds)
        for tmpl in hook_templates:
            shots.append(ScriptShot(
                shot_number=len(shots) + 1,
                timestamp=_format_timestamp(current_time),
                duration_seconds=hook_shot_duration,
                section_type="hook",
                visual=tmpl["visual"],
                text=hook,
                voiceover="",
                transition=tmpl.get("transition", "crossfade"),
                notes=tmpl.get("notes", ""),
            ))
            current_time += hook_shot_duration

        # ── Body shots ──
        body_templates = shot_templates.get("body", _TIKTOK_SHOT_TEMPLATES["body"])
        for i, part in enumerate(body_parts):
            # Cycle through body templates for visual variety
            tmpl = body_templates[i % len(body_templates)]
            body_duration = max(3.0, min(len(part) / 15, 10.0))  # ~15 chars/sec
            section_type = "body" if len(body_parts) == 1 else f"body_part_{i + 1}"

            shots.append(ScriptShot(
                shot_number=len(shots) + 1,
                timestamp=_format_timestamp(current_time),
                duration_seconds=body_duration,
                section_type=section_type,
                visual=tmpl["visual"],
                text=part,
                voiceover="",
                transition=tmpl.get("transition", "crossfade"),
                notes=tmpl.get("notes", f"Idea {i + 1} of {len(body_parts)}"),
            ))
            current_time += body_duration

        # ── CTA shot ──
        cta_templates = shot_templates.get("cta", _TIKTOK_SHOT_TEMPLATES["cta"])
        cta_duration = 5.0
        cta_text = cta
        if hashtags:
            cta_text = f"{cta}"

        for tmpl in cta_templates:
            shots.append(ScriptShot(
                shot_number=len(shots) + 1,
                timestamp=_format_timestamp(current_time),
                duration_seconds=cta_duration,
                section_type="cta",
                visual=tmpl["visual"],
                text=cta_text,
                voiceover="",
                transition=tmpl.get("transition", "crossfade"),
                notes=tmpl.get("notes", ""),
            ))
            current_time += cta_duration

        return ScriptSequence(
            topic=topic,
            platform=platform,
            style=style,
            total_duration_seconds=current_time,
            shots=shots,
            hashtags=hashtags,
        )

    def write_from_brief(self, topic: str, hook: str, body: str, cta: str,
                         platform: str = "tiktok",
                         core_message: str = "") -> ScriptSequence:
        """Convenience: run CreativeDirector + ScriptWriter in one call.

        Quick way to get a full script from just topic + text content.
        """
        from .director import CreativeDirector

        director = CreativeDirector()
        decision = director.decide(topic, platform, core_message or body[:100])
        return self.write_script(
            topic=topic,
            hooks=[hook],
            body=body,
            cta=cta,
            decision=decision,
        )
