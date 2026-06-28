"""
Video-Agent — Video Production Pipeline Agent

Purpose:
    Converts script_draft.json (from Long-Form-Video-Writer, Carousel-Copy-Writer)
    into platform-ready video_package.json with production metadata:
    aspect ratio, duration, visual direction, caption styling, platform constraints.

    Outputs a validated platform_package.json for Publishing-Agent consumption.

    Does NOT render/edit video files.
    Does NOT upload to platforms.
    Only produces structured video production packages.

Owner:
    Marketing Architecture (Video Production)

Pipeline position:
    Writer (script_draft.json) → Video-Agent (video_package.json) → Publishing-Agent

Dependencies:
    - Marketing.pde (build_production_requirements, load_research)
    - Scripts.platform_rules (check_constraints, get_formatting_guidelines)
    - Python 3.11+

Usage:
    python agent.py --script path/to/script_draft.json [--output-dir output/]
"""

import json
import os
import sys
from datetime import datetime, timezone
from typing import Any
from pathlib import Path

# ── Add project root to path ──
_PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(_PROJECT_ROOT))

# ── Imports ──
try:
    from Marketing.pde import build_production_requirements
except ImportError:
    build_production_requirements = None

try:
    from Scripts.platform_rules import (
        check_constraints,
        get_formatting_guidelines,
        get_key_principles,
        get_tone_guidance,
    )
except ImportError:
    check_constraints = None
    get_formatting_guidelines = None
    get_key_principles = None
    get_tone_guidance = None


# ──────────────────────────────────────────────
# Video Production Metadata Tables
# ──────────────────────────────────────────────

# Platform → default video specs
_PLATFORM_SPECS: dict[str, dict] = {
    "youtube": {
        "aspect_ratio": "16:9",
        "resolution": "1920x1080",
        "max_duration_seconds": 600,       # 10 min default
        "min_duration_seconds": 60,
        "format": "mp4",
        "codec": "h264",
        "framerate": 30,
        "bitrate": "8 Mbps",
        "has_shorts": True,
        "shorts_max_duration": 60,
    },
    "instagram": {
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "max_duration_seconds": 90,        # Reels limit
        "min_duration_seconds": 15,
        "format": "mp4",
        "codec": "h264",
        "framerate": 30,
        "bitrate": "5 Mbps",
        "supports_reels": True,
        "supports_carousel": True,
    },
    "tiktok": {
        "aspect_ratio": "9:16",
        "resolution": "1080x1920",
        "max_duration_seconds": 180,       # Extended limit
        "min_duration_seconds": 5,
        "format": "mp4",
        "codec": "h264",
        "framerate": 30,
        "bitrate": "6 Mbps",
        "max_file_size_mb": 287,
    },
    "facebook": {
        "aspect_ratio": "16:9",
        "resolution": "1920x1080",
        "max_duration_seconds": 240,       # Feed video
        "min_duration_seconds": 10,
        "format": "mp4",
        "codec": "h264",
        "framerate": 30,
        "bitrate": "8 Mbps",
    },
    "pinterest": {
        "aspect_ratio": "2:3",
        "resolution": "1080x1620",
        "max_duration_seconds": 60,
        "min_duration_seconds": 4,
        "format": "mp4",
        "codec": "h264",
        "framerate": 30,
        "bitrate": "4 Mbps",
    },
    "x": {
        "aspect_ratio": "16:9",
        "resolution": "1920x1080",
        "max_duration_seconds": 140,
        "min_duration_seconds": 5,
        "format": "mp4",
        "codec": "h264",
        "framerate": 30,
        "bitrate": "5 Mbps",
    },
    "linkedin": {
        "aspect_ratio": "16:9",
        "resolution": "1920x1080",
        "max_duration_seconds": 600,       # 10 min
        "min_duration_seconds": 10,
        "format": "mp4",
        "codec": "h264",
        "framerate": 30,
        "bitrate": "8 Mbps",
    },
}

# Visual style mapping per content type
_CONTENT_VISUAL_STYLES: dict[str, dict] = {
    "discovery": {
        "visual_style": "Explainer with B-roll",
        "editing_pace": "Moderate — allow moments of reflection",
        "text_overlay": "Key stats and surprising facts",
        "music_vibe": "Curious, exploratory",
        "color_palette": "Bright blues and whites — clean look",
    },
    "education": {
        "visual_style": "Tutorial/screencast with clear visuals",
        "editing_pace": "Steady — let information land",
        "text_overlay": "Step numbers, key terms, definitions",
        "music_vibe": "Focus, ambient background",
        "color_palette": "Neutrals with accent colors for emphasis",
    },
    "product": {
        "visual_style": "Demo/testimonial with product footage",
        "editing_pace": "Dynamic — cut between problem and solution",
        "text_overlay": "Benefits, stats, social proof",
        "music_vibe": "Energetic, confident",
        "color_palette": "Brand colors with high contrast",
    },
    "trust": {
        "visual_style": "Talking head with personal B-roll",
        "editing_pace": "Natural — conversational rhythm",
        "text_overlay": "Minimal — key quotes only",
        "music_vibe": "Warm, acoustic",
        "color_palette": "Warm tones, soft lighting",
    },
    "entertainment": {
        "visual_style": "Fast cuts, memes, trending formats",
        "editing_pace": "Fast — rapid scene changes",
        "text_overlay": "Bold, playful, full-frame text",
        "music_vibe": "Upbeat, trending audio",
        "color_palette": "Bright, saturated, high contrast",
    },
    "community": {
        "visual_style": "Conversational, community-focused",
        "editing_pace": "Relaxed — feels live/authentic",
        "text_overlay": "User quotes, poll results, community highlights",
        "music_vibe": "Casual, indie",
        "color_palette": "Warm, inviting tones",
    },
}

# Caption/subtitle defaults per platform
_CAPTION_STYLES: dict[str, dict] = {
    "youtube": {
        "format": "SRT",
        "position": "bottom_center",
        "font_size": "medium",
        "max_lines": 2,
        "style": "white_text_on_black_bg",
    },
    "instagram": {
        "format": "SRT",
        "position": "bottom_center",
        "font_size": "small",
        "max_lines": 2,
        "style": "white_text_on_transparent_bg",
    },
    "tiktok": {
        "format": "embedded",  # Burned into video
        "position": "center_bottom",
        "font_size": "large",
        "max_lines": 1,
        "style": "white_text_with_yellow_keywords",
    },
    "facebook": {
        "format": "SRT",
        "position": "bottom_center",
        "font_size": "medium",
        "max_lines": 2,
        "style": "white_text_on_black_bg",
    },
}


# ──────────────────────────────────────────────
# Script Loading
# ──────────────────────────────────────────────


def load_script(path: str) -> dict | None:
    """Load and validate a script_draft.json from a writer."""
    if not path or not os.path.isfile(path):
        print(f"[Video-Agent] ERROR: Script not found at: {path}")
        return None

    try:
        with open(path, "r", encoding="utf-8") as f:
            script = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        print(f"[Video-Agent] ERROR: Failed to load script: {e}")
        return None

    # Validate required fields
    required = ["platform", "format", "script_body"]
    missing = [k for k in required if k not in script]
    if missing:
        print(f"[Video-Agent] ERROR: Script missing required fields: {missing}")
        return None

    return script


# ──────────────────────────────────────────────
# Video Package Builder
# ──────────────────────────────────────────────


def get_platform_specs(platform: str, format_name: str = "") -> dict:
    """
    Return video production specs for a platform.

    Handles short-form vs long-form differentiation:
    - youtube shorts → use shorts specs
    - youtube long → use standard specs

    Returns:
        Dict with aspect_ratio, resolution, duration constraints.
    """
    platform = platform.lower().strip()
    specs = dict(_PLATFORM_SPECS.get(platform, _PLATFORM_SPECS["youtube"]))

    # Short-form overrides
    if platform == "youtube":
        is_short = "short" in format_name.lower()
        if is_short:
            specs["aspect_ratio"] = "9:16"
            specs["resolution"] = "1080x1920"
            specs["max_duration_seconds"] = specs.get("shorts_max_duration", 60)

    return specs


def get_visual_style(content_type: str) -> dict:
    """Return visual direction for a content type."""
    return _CONTENT_VISUAL_STYLES.get(content_type, _CONTENT_VISUAL_STYLES["education"])


def get_caption_style(platform: str) -> dict:
    """Return caption/subtitle style for a platform."""
    return _CAPTION_STYLES.get(platform.lower(), _CAPTION_STYLES["youtube"])


def estimate_duration(script_body: str, content_type: str, platform: str, format_name: str) -> int:
    """
    Estimate video duration in seconds based on script length and format.

    Rough heuristic:
    - Short-form: ~150 words per 30 seconds, capped at 60 seconds
    - Long-form: ~150 words per minute
    - Visual/carousel content: 3-5 seconds per slide

    Returns:
        Estimated duration in seconds.
    """
    word_count = len(script_body.split())
    is_short = "short" in format_name.lower() or platform in ("tiktok", "instagram")
    is_carousel = "carousel" in format_name.lower()

    if is_carousel:
        # ~4 seconds per slide, assume ~10 slides per 100 words
        slide_count = max(3, word_count // 10)
        return min(slide_count * 4, 60)

    if is_short:
        wps = 150 / 30  # words per second
        est = int(word_count / wps)
        return min(est, 90)  # cap at 90s for short-form

    # Long-form: ~150 wpm
    est = int(word_count / 150 * 60)
    return min(est, 600)  # cap at 10 min


def build_video_package(
    script: dict,
    script_path: str = "",
    output_dir: str = "",
) -> dict | None:
    """
    Build a video_package.json from a script draft.

    Args:
        script: Loaded script_draft.json dict.
        script_path: Optional path the script was loaded from.
        output_dir: If provided, write the package to this directory.

    Returns:
        video_package dict, or None on failure.
    """
    if not script:
        print("[Video-Agent] ERROR: No script provided.")
        return None

    platform = script.get("platform", "youtube").lower()
    format_name = script.get("format", "long_form_video")
    content_type = script.get("content_type", "education")
    script_body = script.get("script_body", "")
    title = script.get("title", "Untitled Video")

    # --- Build production specs ---
    specs = get_platform_specs(platform, format_name)
    visual_style = get_visual_style(content_type)
    caption_style = get_caption_style(platform)
    estimated_duration = estimate_duration(script_body, content_type, platform, format_name)

    # --- Resolve tone guidance ---
    tone_guide = ""
    tone_voice = ("", "")
    if get_tone_guidance is not None:
        tone_voice = get_tone_guidance(platform)

    # --- Resolve formatting guidelines ---
    formatting = ""
    if get_formatting_guidelines is not None:
        formatting = get_formatting_guidelines(platform)

    # --- Resolve key principles ---
    principles: list[str] = []
    if get_key_principles is not None:
        principles = get_key_principles(platform)

    # --- Assemble package ---
    package = {
        "package_id": f"video-{script.get('script_id', 'unknown')}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source": {
            "script_id": script.get("script_id", ""),
            "script_path": script_path,
            "decision_id": script.get("decision_id", ""),
            "produced_by": "Agents/Video-Agent/agent.py",
        },
        "platform": platform,
        "format": format_name,
        "content_type": content_type,
        "title": title,

        # --- Script content (passthrough) ---
        "script_body": script_body,
        "hook": script.get("hook", ""),
        "cta": script.get("cta", ""),
        "cta_intent": script.get("cta_intent", "engage"),
        "key_points": script.get("key_points", []),

        # --- Production specs ---
        "production_specs": {
            "aspect_ratio": specs["aspect_ratio"],
            "resolution": specs["resolution"],
            "estimated_duration_seconds": estimated_duration,
            "max_duration_seconds": specs["max_duration_seconds"],
            "min_duration_seconds": specs["min_duration_seconds"],
            "format": specs["format"],
            "codec": specs["codec"],
            "framerate": specs["framerate"],
            "bitrate": specs["bitrate"],
            "max_file_size_mb": specs.get("max_file_size_mb", 0),
        },

        # --- Visual direction ---
        "visual_direction": {
            "visual_style": visual_style["visual_style"],
            "editing_pace": visual_style["editing_pace"],
            "text_overlay_style": visual_style["text_overlay"],
            "music_vibe": visual_style["music_vibe"],
            "color_palette": visual_style["color_palette"],
            "tone_guidance": tone_voice[0] if tone_voice else "",
            "voice_guidance": tone_voice[1] if tone_voice else "",
            "formatting_guidelines": formatting,
            "key_principles": principles,
        },

        # --- Caption / Subtitle style ---
        "caption_style": {
            "format": caption_style["format"],
            "position": caption_style["position"],
            "font_size": caption_style["font_size"],
            "max_lines": caption_style["max_lines"],
            "style": caption_style["style"],
        },

        # --- Script sections (if provided) ---
        "sections": script.get("sections", []),

        # --- Brand constraints (passthrough) ---
        "brand_constraints": script.get("brand_constraints", {}),

        # --- Pipeline routing ---
        "routing": {
            "target_agent": "Publishing-Agent",
            "target_format": "video_package",
            "pipeline_stage": "video_production",
        },
    }

    # --- Run constraint validation ---
    if check_constraints is not None:
        constraints = check_constraints(
            script_body,
            platform,
            format_name,
            title=title,
        )
        package["validation"] = {
            "constraint_checks": constraints,
            "all_pass": all(c["valid"] for c in constraints),
        }

    # --- Write to disk ---
    if output_dir:
        os.makedirs(output_dir, exist_ok=True)
        pkg_path = os.path.join(output_dir, f"video_package_{script.get('script_id', 'unknown')}.json")
        with open(pkg_path, "w", encoding="utf-8") as f:
            json.dump(package, f, indent=2, ensure_ascii=False)
        print(f"[Video-Agent] Wrote: {pkg_path}")

        # Also write production_requirements.json (if PDE available)
        if build_production_requirements is not None:
            reqs = build_production_requirements(script)
            if reqs:
                reqs_path = os.path.join(output_dir, f"production_requirements_video_{script.get('script_id', 'unknown')}.json")
                with open(reqs_path, "w", encoding="utf-8") as f:
                    json.dump(reqs, f, indent=2, ensure_ascii=False)
                print(f"[Video-Agent] Wrote production_requirements: {reqs_path}")

    return package


# ──────────────────────────────────────────────
# Pipeline Entry Point
# ──────────────────────────────────────────────


def run_pipeline(
    script_path: str = "",
    script: dict | None = None,
    output_dir: str = "",
) -> int:
    """
    Full Video-Agent pipeline.

    1. Load script_draft.json
    2. Build video_package.json with production specs
    3. Validate against platform constraints
    4. Write output

    Args:
        script_path: Path to script_draft.json.
        script: Pre-loaded script dict (alternative to path).
        output_dir: Output directory for packages.

    Returns:
        0 on success, 1 on failure.
    """
    # 1. Load script
    resolved_script = script
    if resolved_script is None:
        resolved_script = load_script(script_path)
        if resolved_script is None:
            return 1

    platform = resolved_script.get("platform", "unknown")
    format_name = resolved_script.get("format", "unknown")
    print(f"[Video-Agent] Loaded script for {platform} / {format_name}")

    # 2. Build video package
    package = build_video_package(
        resolved_script,
        script_path=script_path,
        output_dir=output_dir,
    )

    if package is None:
        print("[Video-Agent] ERROR: Failed to build video package.")
        return 1

    # 3. Report validation results
    validation = package.get("validation", {})
    if validation.get("constraint_checks"):
        passed = sum(1 for c in validation["constraint_checks"] if c["valid"])
        total = len(validation["constraint_checks"])
        print(f"[Video-Agent] Constraint checks: {passed}/{total} passed")
        if passed < total:
            for c in validation["constraint_checks"]:
                if not c["valid"]:
                    print(f"  ✗ {c['check']}: {c['detail']}")

    print(f"[Video-Agent] Pipeline complete. Package ID: {package['package_id']}")
    return 0


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────


def main():
    """CLI entry point for Video-Agent."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Video-Agent — Convert script drafts to platform-ready video production packages"
    )
    parser.add_argument(
        "--script",
        required=True,
        dest="script_path",
        help="Path to script_draft.json from a writer agent",
    )
    parser.add_argument(
        "--output-dir",
        dest="output_dir",
        default="Agents/Video-Agent/output",
        help="Output directory for video packages",
    )

    args = parser.parse_args()

    return run_pipeline(
        script_path=args.script_path,
        output_dir=args.output_dir,
    )


if __name__ == "__main__":
    sys.exit(main())
