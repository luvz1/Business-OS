#!/usr/bin/env python3
"""
Visual Storyteller Agent

Generates structured visual narrative sequences (storyboards) for content
marketing. Supports three output formats — social carousel (Instagram),
video storyboard (TikTok / Reels), and blog hero sequence — and applies
the brand identity from the project's brand_style.json.

Usage:
    python agent.py                                                    # default: 5-frame storyboard, anxiety relief, carousel
    python agent.py --topic "breathing technique" --frames 7           # 7-frame storyboard on breathing techniques
    python agent.py --topic "product demo" --format video --frames 8   # video storyboard for a product demo
    python agent.py --topic "morning routine" --format blog --frames 4 # blog hero sequence
    python agent.py --topic "morning routine" --json                   # JSON output
    python agent.py --help                                              # show full help
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logger = logging.getLogger("visual-storyteller")


def _configure_logging(verbose: bool = False) -> None:
    """Set up logging with a console handler."""
    level = logging.DEBUG if verbose else logging.INFO
    handler = logging.StreamHandler(sys.stderr)
    handler.setFormatter(logging.Formatter(
        "[%(levelname)s] %(message)s",
    ))
    logger.setLevel(level)
    logger.addHandler(handler)
    logger.propagate = False


# ---------------------------------------------------------------------------
# Brand identity — loaded from brand_style.json
# ---------------------------------------------------------------------------

_DEFAULT_BRAND_STYLE_PATH = Path(__file__).resolve().parent.parent.parent / "Design" / "brand_style.json"


def _load_brand_colours(path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load brand colour palette and visual identity from the brand_style.json.

    Args:
        path: Path to brand_style.json. Defaults to
              ``<project>/Design/brand_style.json``.

    Returns:
        A dictionary with colour keys, typography hints, and aspect ratios.
        Falls back to a reasonable default palette if the file is missing.
    """
    target = path or _DEFAULT_BRAND_STYLE_PATH

    if not target.is_file():
        logger.warning("brand_style.json not found at %s — using fallback palette", target)
        return {
            "colors": {
                "primary_teal":   "#4A9E8E",
                "secondary_sage": "#8CBEB2",
                "accent_amber":   "#E8A87C",
                "accent_coral":   "#D98A7A",
                "off_white":      "#F7F5F0",
                "warm_gray":      "#8C8A86",
                "deep_charcoal":  "#2D2A26",
                "success":        "#5CB87A",
                "info_blue":      "#6B9FD2",
            },
            "typography": {
                "headings": "Playfair Display, serif",
                "body":     "Inter, sans-serif",
                "accent":   "Inter, sans-serif (weight 600)",
            },
            "aspect_ratios": {
                "instagram_square":  "1:1 (1080x1080)",
                "instagram_portrait": "4:5 (1080x1350)",
                "tiktok_reels":      "9:16 (1080x1920)",
                "blog_hero":         "16:9 (1280x720)",
            },
        }

    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
        vi = raw.get("visual_identity", {})
        palette = vi.get("color_palette", {})

        colors: Dict[str, str] = {}
        for group in ("primary", "accent", "neutral", "functional"):
            group_data = palette.get(group, {})
            if isinstance(group_data, dict):
                for name, hex_val in group_data.items():
                    if name != "description":
                        colors[f"{group}_{name}"] = hex_val

        typography = vi.get("typography", {})
        aspect_ratios = vi.get("aspect_ratios", {})

        logger.info("Brand identity loaded from %s", target)
        return {
            "colors": colors,
            "typography": typography,
            "aspect_ratios": aspect_ratios,
        }

    except (json.JSONDecodeError, OSError) as exc:
        logger.warning("Failed to load brand style (%s) — using fallback palette", exc)
        return {
            "colors": {
                "primary_calm_teal":  "#4A9E8E",
                "primary_soft_sage":  "#8CBEB2",
                "accent_warm_amber":  "#E8A87C",
                "accent_gentle_coral": "#D98A7A",
                "neutral_off_white":  "#F7F5F0",
                "neutral_warm_gray":  "#8C8A86",
                "neutral_deep_charcoal": "#2D2A26",
            },
            "typography": {
                "headings": "Playfair Display, serif / 700",
                "body":     "Inter, sans-serif / 400",
                "accent":   "Inter, sans-serif / 600",
            },
            "aspect_ratios": {
                "instagram_square":   "1:1 (1080x1080)",
                "instagram_portrait": "4:5 (1080x1350)",
                "tiktok_reels":       "9:16 (1080x1920)",
                "blog_hero":          "16:9 (1280x720)",
            },
        }


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------

@dataclass
class StoryFrame:
    """
    A single frame / slide / scene within a visual narrative.

    Attributes:
        frame_number: 1-based position in the sequence.
        label: Short title for the frame (e.g. "Hook", "The Science").
        visual_description: What the viewer sees — setting, composition,
            people, objects, lighting, colours.
        text_overlay: On-screen or overlaid copy.
        brand_colours: List of brand colour names to use in this frame.
        composition_notes: Layout guidance — placement, focal point,
            rule-of-thirds, framing.
        transition_notes: How the frame transitions in (and out, if not
            the last frame).
    """

    frame_number: int
    label: str
    visual_description: str
    text_overlay: str
    brand_colours: List[str] = field(default_factory=list)
    composition_notes: str = ""
    transition_notes: str = ""


@dataclass
class Storyboard:
    """
    Complete narrative sequence.

    Attributes:
        topic: The subject of the storyboard.
        format: One of "carousel", "video", "blog".
        frames: Ordered list of frames.
        brand: The brand identity dict used during generation.
        aspect_ratio: Human-readable aspect-ratio string.
    """

    topic: str
    format: str
    frames: List[StoryFrame] = field(default_factory=list)
    brand: Dict[str, Any] = field(default_factory=dict)
    aspect_ratio: str = ""


# ---------------------------------------------------------------------------
# Narrative templates — one per format
# ---------------------------------------------------------------------------

def _generate_carousel(topic: str, frame_count: int, brand: Dict[str, Any]) -> List[StoryFrame]:
    """
    Generate an Instagram-style carousel storyboard.

    Typical structure:
        1. Hook / title card
        2. Problem introduction
        3-6. Solution / technique slides (spread across remaining)
        N-1. Key takeaway
        N.   Call to action
    """
    colors = brand.get("colors", {})
    teal = colors.get("primary_calm_teal", colors.get("primary_teal", "#4A9E8E"))
    sage = colors.get("primary_soft_sage", colors.get("secondary_sage", "#8CBEB2"))
    amber = colors.get("accent_warm_amber", colors.get("accent_amber", "#E8A87C"))
    coral = colors.get("accent_gentle_coral", colors.get("accent_coral", "#D98A7A"))
    white = colors.get("neutral_off_white", "#F7F5F0")
    charcoal = colors.get("neutral_deep_charcoal", "#2D2A26")

    frames: List[StoryFrame] = []
    midpoint = max(1, (frame_count - 1) // 2)

    for i in range(1, frame_count + 1):
        is_last = i == frame_count
        is_first = i == 1

        if is_first:
            label = "Hook"
            visual = (
                f"Full-bleed gradient background from {teal} to {charcoal}. "
                f"Large bold headline centred. Subtle abstract line-art element "
                f"(leaf / calm shape) in the lower third in {sage}."
            )
            text = f"The {topic} your nervous system is begging for."
            comp = (
                "Centred composition. Headline in upper-third. "
                "Brand logo bottom-right. Ample negative space."
            )
            trans = "Fade in from off-white. Hold 2 s."
            used = [teal, charcoal, sage, white]

        elif is_last:
            label = "CTA"
            visual = (
                f"Solid {charcoal} background. Centred CTA button in {amber} "
                f"with white text. Small {sage} leaf icon above CTA. "
                f"Footer with brand handle."
            )
            text = "Ready to break the cycle?\nTap the link in bio for the full blueprint."
            comp = (
                "Button centred vertically. Handle set in smaller type at the "
                "bottom. Minimal — nothing else competes."
            )
            trans = "Slide-up for CTA button. Fade in handle."
            used = [charcoal, amber, white, sage]

        elif i <= midpoint:
            label = f"Step {i - 1}: Understand"
            visual = (
                f"Split layout: left half {white} with an illustration of a "
                f"brain / nervous-system diagram in {teal}; right half "
                f"charcoal with white body text."
            )
            text = _get_step_copy(topic, i - 1, "problem")
            comp = (
                f"Left third: illustration. Right two-thirds: text block. "
                f"Rule-of-thirds focal point on the brain diagram."
            )
            trans = f"Slide from right for frame {i}. Previous frame slides left."
            used = [white, teal, charcoal]

        else:
            step = i - midpoint - 1
            label = f"Step {step}: Apply"
            visual = (
                f"Warm {white} background. Top of frame has a pull-quote "
                f"number (e.g. \"{step}\") in large {amber} type. "
                f"Below it: 2–3 bullet points in charcoal with {teal} bullet markers. "
                f"Small nature-element watermark at 20 % opacity."
            )
            text = _get_step_copy(topic, step, "solution")
            comp = (
                "Pull-quote number top-left. Bullet stack below, left-aligned. "
                "Consistent vertical rhythm — 1.5× line height."
            )
            trans = f"Cross-dissolve from previous frame. {amber} number fades in first."
            used = [white, amber, charcoal, teal]

        frames.append(StoryFrame(
            frame_number=i,
            label=label,
            visual_description=visual,
            text_overlay=text,
            brand_colours=used,
            composition_notes=comp,
            transition_notes=trans,
        ))

    return frames


def _generate_video(topic: str, frame_count: int, brand: Dict[str, Any]) -> List[StoryFrame]:
    """
    Generate a TikTok / Reels vertical video storyboard.

    Typical structure:
        1. Hook (0–2 s)
        2. Problem (2–5 s)
        3–6. Technique walk-through (5–20 s)
        N-1. Key insight
        N.   CTA + follow reminder
    """
    colors = brand.get("colors", {})
    teal = colors.get("primary_calm_teal", colors.get("primary_teal", "#4A9E8E"))
    sage = colors.get("primary_soft_sage", colors.get("secondary_sage", "#8CBEB2"))
    amber = colors.get("accent_warm_amber", colors.get("accent_amber", "#E8A87C"))
    coral = colors.get("accent_gentle_coral", colors.get("accent_coral", "#D98A7A"))
    white = colors.get("neutral_off_white", "#F7F5F0")
    charcoal = colors.get("neutral_deep_charcoal", "#2D2A26")

    frames: List[StoryFrame] = []
    midpoint = max(1, (frame_count - 1) // 2)

    for i in range(1, frame_count + 1):
        is_last = i == frame_count
        is_first = i == 1

        if is_first:
            label = "Hook (0–2 s)"
            visual = (
                f"Talking head (or text-on-screen) against {charcoal} background. "
                f"Large white text appears with typewriter animation. "
                f"Speaker (if used) in golden-ratio left third."
            )
            text = f"Your {topic} is NOT the problem.\n(double-tap for the real fix ↓)"
            comp = (
                "Speaker (if present) framed left-of-centre. Text right side. "
                "Eye-level camera. Warm key light from camera right."
            )
            trans = "Instant cut to black. Text types on in 0.5 s."
            used = [charcoal, white, amber]

        elif is_last:
            label = "CTA + Follow"
            visual = (
                f"Solid {sage} background. Animated CTA badge (pill shape) "
                f"in {amber} pulses gently. Below: brand handle in {charcoal}. "
                f"Small arrow animation pointing to Follow button."
            )
            text = "Follow @dcalmmind\nfor more science-backed techniques."
            comp = (
                "CTA badge centred vertically. Handle 20 % below. "
                "Full-screen, no other UI — attention on the action."
            )
            trans = "Swipe-up reveal. Badge scales in 0.3 s (ease-out bounce)."
            used = [sage, amber, charcoal, white]

        elif i <= 2:
            label = "Problem (2–5 s)"
            visual = (
                f"Full-screen text on {white} background. Animated brain icon "
                f"in {teal} top centre. Text fades in word-by-word."
            )
            text = _get_step_copy(topic, i - 1, "problem").split(".")[0] + "."
            comp = (
                "Icon top-centre (15 % of frame). Text centred below. "
                "Keep copy to 5 words max for fast scrollers."
            )
            trans = f"Cut from hook. Frame {i}: word-fade in. Frame {i+1}: slide up to replace."
            used = [white, teal, charcoal]

        elif i <= midpoint + 1:
            step = i - 2
            label = f"Technique {step} ({((i-1)*3)}–{i*3} s)"
            visual = (
                f"Split screen: left 60 % is a screencast / animation of the "
                f"technique being done; right 40 % is a text overlay on "
                f"{charcoal} with key instructions in {white}."
            )
            text = _get_step_copy(topic, step, "solution").split("\n")[0]
            comp = (
                "Action / demo on the left. Sticky instruction card "
                "on the right. Bottom 10 % reserved for caption bar."
            )
            trans = f"Quick slide-left for new technique. Right card cross-fades text."
            used = [charcoal, white, teal]

        else:
            step = i - midpoint - 2
            label = f"Insight {step}"
            visual = (
                f"Close-up or tight frame on a calming visual element "
                f"(hands breathing, calm scene, or animated {sage} wave). "
                f"{amber} pull-quote overlays centrally."
            )
            text = _get_step_copy(topic, step, "takeaway")
            comp = (
                "Pull-quote centred. Background motion is slow (0.5× speed). "
                "Keep text in safe centre zone (avoid camera notch / action button)."
            )
            trans = "Cross-dissolve at 1 s. Quote scales up from 90 → 100 %."
            used = [sage, amber, charcoal]

        frames.append(StoryFrame(
            frame_number=i,
            label=label,
            visual_description=visual,
            text_overlay=text,
            brand_colours=used,
            composition_notes=comp,
            transition_notes=trans,
        ))

    return frames


def _generate_blog(topic: str, frame_count: int, brand: Dict[str, Any]) -> List[StoryFrame]:
    """
    Generate a blog hero-image sequence (section dividers).

    Each frame anchors a section of the blog post:

        1. Hero title image
        2. Section divider — problem
        3–(N-1) Technique / demonstration sections
        N.    Closing CTA image
    """
    colors = brand.get("colors", {})
    teal = colors.get("primary_calm_teal", colors.get("primary_teal", "#4A9E8E"))
    sage = colors.get("primary_soft_sage", colors.get("secondary_sage", "#8CBEB2"))
    amber = colors.get("accent_warm_amber", colors.get("accent_amber", "#E8A87C"))
    white = colors.get("neutral_off_white", "#F7F5F0")
    charcoal = colors.get("neutral_deep_charcoal", "#2D2A26")

    frames: List[StoryFrame] = []

    for i in range(1, frame_count + 1):
        is_last = i == frame_count
        is_first = i == 1

        if is_first:
            label = "Hero"
            visual = (
                f"Wide 16:9 banner. Gradient from {charcoal} (left) to {teal} "
                f"(right). Large serif headline left-aligned. Subtle organic "
                f"shape (leaf / arc) in {sage} overlapping the gradient."
            )
            text = f"The Science-Backed Guide to {topic.title()}"
            comp = (
                "Headline left third. Organic shape bleeds off right edge. "
                "Logo bottom-left. Ample negative space above headline."
            )
            trans = "Static hero image — no animation."
            used = [charcoal, teal, sage, white]

        elif is_last:
            label = "Closing CTA"
            visual = (
                f"Solid {charcoal} background. Centred {amber} pill-button "
                f"with white CTA text. Below: brand tagline in {sage} "
                f"at 60 % opacity."
            )
            text = "Ready to start?\nGet the full Calm Mind Blueprint."
            comp = (
                "Button centred. Tagline 1.5 × line-height below. "
                "Keep button width ≤ 60 % of frame for mobile."
            )
            trans = "Static image for end of article."
            used = [charcoal, amber, white, sage]

        else:
            label = f"Section {i - 1}"
            visual = (
                f"Split: upper 60 % is a full-bleed {white} section with "
                f"a {teal} accent line (left border, 4 px). "
                f"Lower 40 % is an icon or diagram in {sage} representing "
                f"the technique. Section number in large transparent "
                f"type behind the heading."
            )
            text = _get_step_copy(topic, i - 1, "solution")
            comp = (
                "Accent left border defines the section. "
                "Icon / diagram centred in lower band. "
                "Section number as a background watermark at 8 % opacity."
            )
            trans = "Consistent layout across all section dividers for uniformity."
            used = [white, teal, sage, charcoal]

        frames.append(StoryFrame(
            frame_number=i,
            label=label,
            visual_description=visual,
            text_overlay=text,
            brand_colours=used,
            composition_notes=comp,
            transition_notes=trans,
        ))

    return frames


# ---------------------------------------------------------------------------
# Copy helpers
# ---------------------------------------------------------------------------

_TOPIC_COPY: Dict[str, Dict[str, List[str]]] = {
    "anxiety relief": {
        "problem": [
            "Your brain's alarm system is stuck ON.",
            "Anxiety isn't a flaw — it's a misfiring survival instinct.",
            "Fight-or-flight was meant for sabre-toothed tigers, not email.",
        ],
        "solution": [
            "Diaphragmatic breathing: inhale 4 s, hold 4 s, exhale 6 s.",
            "The 5-4-3-2-1 grounding technique pulls you into the present.",
            "Cognitive defusion: watch the thought, don't become it.",
            "Progressive muscle relaxation — scan, tense, release.",
            "The physiological sigh: double inhale, long exhale.",
        ],
        "takeaway": [
            "Consistency beats intensity. 2 min daily > 30 min once a week.",
            "Your nervous system can be retrained — neuroplasticity is real.",
        ],
    },
    "morning routine": {
        "problem": [
            "Your morning sets your nervous system's baseline for the day.",
            "Phone-first mornings prime your brain for anxiety, not calm.",
            "Scrolling in bed = cortisol spike before your feet hit the floor.",
        ],
        "solution": [
            "Wake without phone — 5 min of stillness first.",
            "Box breathing before caffeine: in 4, hold 4, out 4, hold 4.",
            "Exposure to natural light within 30 min of waking.",
            "Write one intention for the day — not a to-do list, a feeling.",
            "Cold exposure (30 s) activates the vagus nerve.",
        ],
        "takeaway": [
            "First 30 min are a neural anchor — protect them fiercely.",
            "Small rituals compound. A 3-min breath reset changes the whole day.",
        ],
    },
    "breathing technique": {
        "problem": [
            "Shallow chest breathing keeps your sympathetic nervous system dominant.",
            "Most adults breathe 12–16 shallow breaths per minute — too many.",
            "CO2 tolerance drops when you over-breathe, increasing anxiety.",
        ],
        "solution": [
            "Box breathing: 4-4-4-4. Used by Navy SEALs for a reason.",
            "Physiological sigh: double inhale through nose, long exhale through mouth.",
            "Alternate-nostril breathing balances the autonomic nervous system.",
            "Resonant breathing (4.5–6 breaths/min) maximises heart-rate variability.",
            "The 4-7-8 breath: inhale 4, hold 7, exhale 8 — a natural sedative.",
        ],
        "takeaway": [
            "The exhale is the brake pedal. Lengthen it to calm down.",
            "Practise when calm, apply when stressed — muscle memory is key.",
        ],
    },
    "product demo": {
        "problem": [
            "Anxiety tools only work if they're simple enough to use in the moment.",
            "Most resources are overwhelming when you need them most.",
            "You need a system, not scattered techniques.",
        ],
        "solution": [
            "A single dashboard with your 3 go-to techniques.",
            "Step-by-step guided exercises with haptic pacing.",
            "Progress tracking that shows your HRV improving over time.",
            "Audio-guided sessions for moments you can't read.",
            "Community accountability with daily check-in streaks.",
        ],
        "takeaway": [
            "When anxiety hits, complexity is the enemy. Simple = usable.",
            "Your calmest self is one technique away.",
        ],
    },
}

_FALLBACK_PROBLEMS = [
    "It starts quietly — then takes over.",
    "The pattern feels impossible to break.",
    "Your body responds before your mind can catch up.",
    "What worked yesterday doesn't work today.",
]
_FALLBACK_SOLUTIONS = [
    "Start where you are. Use what you have. Do what you can.",
    "One small shift changes the trajectory of your whole day.",
    "Anchor yourself in the present — your breath is always available.",
    "Repeatability matters more than intensity.",
    "Track what works. Adjust what doesn't.",
    "Share the practice with someone you trust.",
]
_FALLBACK_TAKEAWAYS = [
    "Small steps compound into lasting change.",
    "You are not your thoughts. You are the one noticing them.",
]


def _get_step_copy(topic: str, step_index: int, phase: str) -> str:
    """
    Return a short copy snippet for a given topic, step, and narrative phase.

    Args:
        topic: The user-provided topic string (case-insensitive matched).
        step_index: Zero-based step number.
        phase: One of ``"problem"``, ``"solution"``, ``"takeaway"``.

    Returns:
        A single sentence or short paragraph of on-screen copy.
    """
    topic_lower = topic.lower()

    # Exact match first
    if topic_lower in _TOPIC_COPY:
        bucket = _TOPIC_COPY[topic_lower].get(phase, [])
        if bucket:
            return bucket[step_index % len(bucket)]

    # Fuzzy match
    for known_topic, phases in _TOPIC_COPY.items():
        if known_topic in topic_lower or topic_lower in known_topic:
            bucket = phases.get(phase, [])
            if bucket:
                return bucket[step_index % len(bucket)]

    # Fallback
    fallback_map = {
        "problem": _FALLBACK_PROBLEMS,
        "solution": _FALLBACK_SOLUTIONS,
        "takeaway": _FALLBACK_TAKEAWAYS,
    }
    fallback = fallback_map.get(phase, _FALLBACK_SOLUTIONS)
    return fallback[step_index % len(fallback)]


# ---------------------------------------------------------------------------
# Format router
# ---------------------------------------------------------------------------

def _format_aspect_ratio(fmt: str, brand: Dict[str, Any]) -> str:
    """Return the human-readable aspect ratio for the given format."""
    ratios = brand.get("aspect_ratios", {})
    mapping = {
        "carousel": ratios.get("instagram_portrait",
                      ratios.get("instagram_square", "4:5 (1080x1350)")),
        "video":    ratios.get("tiktok_reels",
                      "9:16 (1080x1920)"),
        "blog":     ratios.get("blog_hero",
                      ratios.get("youtube_thumbnail", "16:9 (1280x720)")),
    }
    return mapping.get(fmt, "4:5 (1080x1350)")


_GENERATORS = {
    "carousel": _generate_carousel,
    "video":    _generate_video,
    "blog":     _generate_blog,
}


def generate_storyboard(
    topic: str,
    fmt: str,
    frame_count: int,
    brand: Optional[Dict[str, Any]] = None,
) -> Storyboard:
    """
    Generate a full visual-narrative storyboard.

    Args:
        topic: Subject of the storyboard (e.g. ``"anxiety relief"``).
        fmt: Output format — ``"carousel"``, ``"video"``, or ``"blog"``.
        frame_count: Number of frames / slides / scenes to generate.
        brand: Optional brand identity dict. Loaded from brand_style.json
            when omitted.

    Returns:
        A populated ``Storyboard`` instance.

    Raises:
        ValueError: If *fmt* is not a supported format.
    """
    if brand is None:
        brand = _load_brand_colours()

    fmt = fmt.lower()
    if fmt not in _GENERATORS:
        valid = ", ".join(sorted(_GENERATORS))
        raise ValueError(
            f"Unsupported format: '{fmt}'. Valid options: {valid}"
        )

    if frame_count < 2:
        logger.warning("frame_count < 2 is unusual — generating 2 frames anyway")
        frame_count = 2
    if frame_count > 20:
        logger.warning(
            "frame_count (%d) exceeds typical maximum (20) — capping at 20",
            frame_count,
        )
        frame_count = 20

    logger.info(
        "Generating %s storyboard: topic='%s', frames=%d",
        fmt, topic, frame_count,
    )

    generator = _GENERATORS[fmt]
    frames = generator(topic, frame_count, brand)
    aspect_ratio = _format_aspect_ratio(fmt, brand)

    return Storyboard(
        topic=topic,
        format=fmt,
        frames=frames,
        brand=brand,
        aspect_ratio=aspect_ratio,
    )


# ---------------------------------------------------------------------------
# Output rendering
# ---------------------------------------------------------------------------

def _safe_print(text: str) -> None:
    """
    Print *text* to stdout, encoding-problem characters replaced.

    Windows terminals (``cp1252``) choke on certain Unicode characters
    (em-dashes, curly quotes, etc.) that may appear in brand-style data.
    This helper writes via ``sys.stdout`` with ``errors='replace'``.
    """
    try:
        # Use sys.stdout.buffer for raw bytes with utf-8 encoding
        sys.stdout.buffer.write(text.encode("utf-8", errors="replace"))
        sys.stdout.buffer.write(b"\n")
        sys.stdout.buffer.flush()
    except (AttributeError, OSError):
        # Fallback: plain print with replace
        print(text.encode("utf-8", errors="replace").decode("utf-8", errors="replace"))


def _render_human(storyboard: Storyboard) -> str:
    """Render a storyboard as a human-readable text report."""
    lines: List[str] = []
    b = storyboard.brand
    colors = b.get("colors", {})

    # Header
    lines.append("=" * 68)
    lines.append(f"  VISUAL STORYBOARD")
    lines.append(f"  Topic:          {storyboard.topic}")
    lines.append(f"  Format:         {storyboard.format}")
    lines.append(f"  Frames:         {len(storyboard.frames)}")
    lines.append(f"  Aspect ratio:   {storyboard.aspect_ratio}")
    lines.append("=" * 68)

    # Brand palette summary
    lines.append("")
    lines.append("  Brand Palette")
    lines.append("  " + "-" * 40)
    for name, hex_val in sorted(colors.items()):
        lines.append(f"    {name:30s} {hex_val}")
    lines.append("")

    # Frames
    for frame in storyboard.frames:
        lines.append(f"  ── Frame {frame.frame_number}: {frame.label} ──")
        lines.append(f"    Text overlay:   {frame.text_overlay}")
        lines.append(f"    Visual:")
        for line in frame.visual_description.strip().split("\n"):
            lines.append(f"      {line.strip()}")
        lines.append(f"    Brand colours:  {', '.join(frame.brand_colours)}")
        lines.append(f"    Composition:    {frame.composition_notes}")
        lines.append(f"    Transition:     {frame.transition_notes}")
        lines.append("")

    return "\n".join(lines)


def _frame_to_dict(frame: StoryFrame) -> Dict[str, Any]:
    """Convert a StoryFrame to a JSON-serialisable dict."""
    return {
        "frame": frame.frame_number,
        "label": frame.label,
        "visual_description": frame.visual_description.strip(),
        "text_overlay": frame.text_overlay,
        "brand_colours": frame.brand_colours,
        "composition_notes": frame.composition_notes,
        "transition_notes": frame.transition_notes,
    }


def _render_json(storyboard: Storyboard) -> str:
    """Render the storyboard as a JSON string."""
    payload: Dict[str, Any] = {
        "storyboard": {
            "topic": storyboard.topic,
            "format": storyboard.format,
            "frame_count": len(storyboard.frames),
            "aspect_ratio": storyboard.aspect_ratio,
            "brand": {
                "colors": storyboard.brand.get("colors", {}),
                "typography": storyboard.brand.get("typography", {}),
            },
            "frames": [_frame_to_dict(f) for f in storyboard.frames],
        },
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

_SUPPORTED_TOPICS = sorted(_TOPIC_COPY.keys())
_SUPPORTED_FORMATS = ("social", "carousel", "video", "blog")


def _parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    """Build and parse command-line arguments.

    Args:
        argv: Argument list (defaults to ``sys.argv[1:]``).

    Returns:
        Parsed namespace.
    """
    parser = argparse.ArgumentParser(
        prog="visual-storyteller",
        description="Generate structured visual narrative sequences for content marketing.",
        epilog=(
            "Examples:\n"
            "  python agent.py\n"
            "  python agent.py --topic \"breathing technique\" --frames 7\n"
            "  python agent.py --topic \"product demo\" --format video --frames 8\n"
            "  python agent.py --topic \"morning routine\" --format blog --frames 4 --json\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--storyboard",
        action="store_true",
        default=True,
        help="Generate a storyboard (default action).",
    )
    parser.add_argument(
        "--topic",
        type=str,
        default="anxiety relief",
        metavar="TOPIC",
        help=(
            f"Narrative topic. Built-in copy for: {', '.join(_SUPPORTED_TOPICS)}. "
            "Any other topic uses fallback copy. (default: %(default)s)"
        ),
    )
    parser.add_argument(
        "--format",
        type=str,
        default="carousel",
        metavar="FMT",
        choices=_SUPPORTED_FORMATS,
        help=(
            "Output format. 'social' is an alias for 'carousel'. "
            f"(default: %(default)s)"
        ),
    )
    parser.add_argument(
        "--frames",
        type=int,
        default=5,
        metavar="N",
        help="Number of story frames to generate (2–20, default: %(default)s).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output results as JSON.",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        default=False,
        help="Enable debug logging.",
    )

    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    """Entry point for the Visual Storyteller agent.

    Args:
        argv: Optional argument list (for testing). Defaults to ``sys.argv[1:]``.

    Returns:
        Exit code (0 = success, 1 = error).
    """
    args = _parse_args(argv)
    _configure_logging(verbose=args.verbose)

    # Normalise format aliases
    fmt = args.format
    if fmt == "social":
        fmt = "carousel"

    # Load brand identity
    try:
        brand = _load_brand_colours()
    except Exception as exc:
        logger.error("Failed to load brand identity: %s", exc)
        print(f"Error: Could not load brand identity — {exc}", file=sys.stderr)
        return 1

    # Validate frame count
    frame_count = args.frames
    if frame_count < 2:
        logger.warning("--frames must be >= 2; using 2")
        frame_count = 2
    elif frame_count > 20:
        logger.warning("--frames capped at 20 (requested %d)", frame_count)
        frame_count = 20

    # Generate
    try:
        storyboard = generate_storyboard(
            topic=args.topic,
            fmt=fmt,
            frame_count=frame_count,
            brand=brand,
        )
    except ValueError as exc:
        logger.error(str(exc))
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    except Exception as exc:
        logger.exception("Unexpected error during storyboard generation")
        print(f"Unexpected error: {exc}", file=sys.stderr)
        return 1

    # Output
    output = _render_json(storyboard) if args.json else _render_human(storyboard)
    _safe_print(output)

    logger.info(
        "Storyboard complete — %d frames generated for '%s' (%s)",
        len(storyboard.frames),
        storyboard.topic,
        fmt,
    )
    return 0


# ---------------------------------------------------------------------------
# Main guard
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    sys.exit(main())
