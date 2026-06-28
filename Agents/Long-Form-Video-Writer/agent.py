#!/usr/bin/env python3
"""
Long-Form-Video-Writer — Agent Script

Produces long-form video scripts (YouTube, Webinars, Podcasts)
from Content-Agent content_brief.json files.

Usage:
    python agent.py --brief path/to/brief.json [--verbose]
    python agent.py --auto
    python agent.py --validate path/to/script.json
    python agent.py --help
"""

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("Long-Form-Video-Writer")

BASE_DIR = Path(__file__).resolve().parent
INTAKE_DIR = BASE_DIR / "intake"
OUTPUT_DIR = BASE_DIR / "output"

# Platform constraints
PLATFORM_CONSTRAINTS = {
    "youtube_video": {"min_duration": 60, "default_duration": 600},
    "webinar": {"min_duration": 300, "default_duration": 1800},
    "podcast_script": {"min_duration": 900, "default_duration": 2400},
}

# Section cadence (percentage of total duration)
SECTION_CADENCE = {
    "hook": 0.08,
    "body": 0.80,
    "conclusion": 0.12,
}

# Pattern interrupt interval (seconds)
PATTERN_INTERRUPT_INTERVAL = 240  # every 4 minutes


def load_brief(brief_path: Path) -> dict:
    """Load and validate a content brief JSON file."""
    if not brief_path.exists():
        logger.error("Brief not found: %s", brief_path)
        sys.exit(1)
    with open(brief_path) as f:
        brief = json.load(f)
    required = ["platform", "content_type", "core_angle", "key_points"]
    missing = [k for k in required if k not in brief or not brief.get(k)]
    if missing:
        logger.error("Brief missing required fields: %s", missing)
        sys.exit(1)
    logger.info("Loaded brief: %s (platform=%s, type=%s)",
                brief.get("brief_id", "unknown"), brief.get("platform"), brief.get("content_type"))
    return brief


def find_latest_brief() -> Optional[Path]:
    """Find the most recent brief in the intake directory."""
    briefs = sorted(INTAKE_DIR.glob("*.json"))
    if not briefs:
        logger.error("No briefs found in %s", INTAKE_DIR)
        return None
    return briefs[-1]


def generate_script(brief: dict) -> dict:
    """Generate a long-form video script from a content brief."""
    platform = brief["platform"]
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"min_duration": 60, "default_duration": 600})
    content_type = brief.get("content_type", "education")
    core_angle = brief.get("core_angle", "")
    key_points = brief.get("key_points", [])
    hook_direction = brief.get("hook_direction", "curiosity")
    cta_text = brief.get("cta_text", brief.get("cta", ""))
    tone = brief.get("tone", "conversational")

    total_duration = constraints.get("default_duration", 600)

    # Build introduction with hook
    hook_duration = max(30, int(total_duration * SECTION_CADENCE["hook"]))

    # Build body sections
    body_duration = int(total_duration * SECTION_CADENCE["body"])
    section_duration = body_duration // max(len(key_points), 1) if key_points else body_duration

    body_sections = []
    for i, point in enumerate(key_points):
        section = {
            "type": "body",
            "heading": f"Part {i + 1}: {point[:80]}",
            "text": _expand_key_point(point, content_type, i),
            "duration_seconds": section_duration,
            "visual_cues": _generate_visual_cues(point),
            "audio_cues": ["Background music", "Voiceover"],
        }
        body_sections.append(section)

    # Build conclusion with CTA
    conclusion_duration = max(30, int(total_duration * SECTION_CADENCE["conclusion"]))

    # Assemble full text
    intro = f"Today we're talking about {core_angle}. "
    intro += f"If you're interested in {brief.get('target_audience', 'growing your skills')}, this is for you.\n\n"
    full_text = intro + "\n\n".join(
        f"## {s['heading']}\n{s['text']}" for s in body_sections
    ) + f"\n\n## Summary\n{_build_summary(key_points)}\n\n{cta_text}"

    script = {
        "script_id": f"lfv-{brief.get('brief_id', 'unknown')[:8]}",
        "brief_id": brief.get("brief_id", ""),
        "platform": platform,
        "content_type": content_type,
        "script_body": full_text,
        "sections": [
            {
                "type": "hook",
                "heading": "Introduction",
                "text": intro,
                "duration_seconds": hook_duration,
                "visual_cues": ["Opening B-roll establishing shot", "Title card overlay"],
                "audio_cues": ["Intro music", "Voiceover"],
            },
            *body_sections,
            {
                "type": "conclusion",
                "heading": "Conclusion",
                "text": _build_summary(key_points) + "\n\n" + cta_text,
                "duration_seconds": conclusion_duration,
                "visual_cues": ["Summary graphics", "CTA screen", "Subscribe animation"],
                "audio_cues": ["Outro music", "CTA voiceover"],
            },
        ],
        "estimated_duration_seconds": total_duration,
        "status": "completed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return script


def _expand_key_point(point: str, content_type: str, index: int) -> str:
    """Expand a key point into a full section paragraph."""
    expansions = {
        "education": f"Let's dive deep into {point}. Research shows that understanding this concept "
                     f"is critical for achieving results. Here's the framework you need to know...",
        "discovery": f"Here's something most people miss about {point}. When you look at the data, "
                     f"a different picture emerges than what's commonly believed...",
        "product": f"One of the most powerful features is how it addresses {point}. "
                   f"Here's exactly how this solves the problem...",
        "trust": f"I want to share something personal about {point}. This is based on real experience "
                 f"and I believe it will help you too...",
    }
    body = expansions.get(content_type, expansions["education"])
    return f"{body}\n\nTakeaway: {point}"


def _generate_visual_cues(point: str) -> list[str]:
    """Generate visual production cues for a section."""
    return [
        f"B-roll related to: {point[:60]}",
        "Key point text overlay",
        "Diagram/illustration or screen recording as applicable",
        "Speaker directly addressing camera",
    ]


def _build_summary(key_points: list) -> str:
    """Build a summary from key points."""
    bullets = "\n".join(f"- {p}" for p in key_points)
    return f"Let's recap what we covered:\n{bullets}"


def validate_script(script: dict) -> list[str]:
    """Validate a completed script. Returns list of issues (empty = valid)."""
    issues = []
    platform = script.get("platform", "")
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"min_duration": 60})

    estimated = script.get("estimated_duration_seconds", 0)
    if estimated < constraints["min_duration"]:
        issues.append(f"Duration {estimated}s below minimum {constraints['min_duration']}s")

    # Check all sections present
    sections = script.get("sections", [])
    types_found = {s.get("type") for s in sections}
    for required_type in ("hook", "body", "conclusion"):
        if required_type not in types_found:
            issues.append(f"Missing section type: {required_type}")

    # Check section durations
    for section in sections:
        if not section.get("visual_cues"):
            issues.append(f"Section '{section.get('type', 'unknown')}' missing visual_cues")
        if not section.get("audio_cues"):
            issues.append(f"Section '{section.get('type', 'unknown')}' missing audio_cues")

    return issues


def save_script(script: dict) -> Path:
    """Save the script to the output directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    script_path = OUTPUT_DIR / f"{script.get('brief_id', 'output')}.json"
    with open(script_path, "w") as f:
        json.dump(script, f, indent=2)
    logger.info("Script saved: %s", script_path)
    return script_path


def main():
    parser = argparse.ArgumentParser(description="Long-Form-Video-Writer Agent")
    parser.add_argument("--brief", type=str, help="Path to content brief JSON")
    parser.add_argument("--auto", action="store_true", help="Process latest brief in intake/")
    parser.add_argument("--validate", type=str, help="Path to script JSON for validation")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    if args.validate:
        script_path = Path(args.validate)
        if not script_path.exists():
            logger.error("Script not found: %s", script_path)
            sys.exit(1)
        with open(script_path) as f:
            script = json.load(f)
        issues = validate_script(script)
        if issues:
            logger.warning("Validation failed with %d issue(s):", len(issues))
            for issue in issues:
                logger.warning("  - %s", issue)
            sys.exit(1)
        logger.info("Validation passed")
        return

    brief_path = None
    if args.brief:
        brief_path = Path(args.brief)
    elif args.auto:
        brief_path = find_latest_brief()
        if not brief_path:
            sys.exit(1)
    else:
        parser.print_help()
        sys.exit(1)

    brief = load_brief(brief_path)

    logger.info("Generating script for platform=%s content_type=%s",
                brief["platform"], brief.get("content_type"))
    script = generate_script(brief)

    issues = validate_script(script)
    if issues:
        logger.warning("Script generated with %d issue(s):", len(issues))
        for issue in issues:
            logger.warning("  - %s", issue)
        script["validation_issues"] = issues
    else:
        logger.info("Self-validation passed")

    output_path = save_script(script)
    print(json.dumps({"status": "completed", "output": str(output_path), "issues": len(issues)}, indent=2))


if __name__ == "__main__":
    main()
