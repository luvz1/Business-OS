#!/usr/bin/env python3
"""
Short-Form-Video-Writer — Agent Script

Produces short-form video scripts (TikTok, Instagram Reels, YouTube Shorts, Bluesky Video)
from Content-Agent content_brief.json files.

Usage:
    python agent.py --brief path/to/brief.json [--verbose]
    python agent.py --auto                        # process latest brief in intake/
    python agent.py --validate path/to/script.json # validate an existing script
    python agent.py --help
"""

import argparse
import json
import logging
import sys
from datetime import datetime, timezone
from pathlib import Path
import re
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
logger = logging.getLogger("Short-Form-Video-Writer")

BASE_DIR = Path(__file__).resolve().parent
INTAKE_DIR = BASE_DIR / "intake"
OUTPUT_DIR = BASE_DIR / "output"

# Platform constraints
PLATFORM_CONSTRAINTS = {
    "tiktok_reel": {"char_limit": 2200, "min_duration": 15, "max_duration": 60},
    "instagram_reel": {"char_limit": 2200, "min_duration": 15, "max_duration": 60},
    "youtube_short": {"char_limit": 2200, "min_duration": 15, "max_duration": 60},
    "bluesky_video": {"char_limit": 300, "min_duration": 15, "max_duration": 60},
}

# Hook direction templates
HOOK_TEMPLATES = {
    "curiosity": "Most people think [topic], but here's what actually happens...",
    "problem": "Stop doing [mistake]. Here's why it's killing your results.",
    "bold_statement": "[Common belief] is wrong. Here's the truth about [topic].",
    "question": "Why do [X]% of [audience] fail at [task]? The answer changes everything.",
    "story": "I tried [approach] for [timeframe]. The result? [outcome].",
    "data": "[X]% of people don't know this about [topic].",
}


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
    """Generate a short-form video script from a content brief."""
    platform = brief["platform"]
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"char_limit": 2200, "min_duration": 15, "max_duration": 60})
    content_type = brief.get("content_type", "education")
    core_angle = brief.get("core_angle", "")
    topic = brief.get("topic", "")  # clean topic from brief
    key_points = brief.get("key_points", [])
    hook_direction = brief.get("hook_direction", "curiosity")
    cta_text = brief.get("cta_text", brief.get("cta", ""))
    tone = brief.get("tone", "conversational")

    # Build hook
    hook = build_hook(hook_direction, core_angle, platform, topic)

    # Build body sections (one per key point)
    body_sections = []
    for i, point in enumerate(key_points[:4]):  # max 4 points for short-form
        section = {
            "type": "body",
            "text": point,
            "duration_seconds": max(10, min(45 // len(key_points[:4]), 15)),
            "visual_cues": [f"Visual: {point}", "Text overlay highlighting key phrase"],
            "audio_cues": ["Background music continues", "Voiceover: " + point],
        }
        body_sections.append(section)

    # Estimate total duration
    hook_duration = min(5, max(3, constraints["max_duration"] // 8))
    cta_duration = min(5, max(3, constraints["max_duration"] // 10))
    body_duration = sum(s["duration_seconds"] for s in body_sections)
    total_duration = min(hook_duration + body_duration + cta_duration, constraints["max_duration"])
    total_duration = max(total_duration, constraints["min_duration"])

    # Full script text
    full_text = hook + "\n\n"
    for s in body_sections:
        full_text += s["text"] + "\n\n"
    full_text += cta_text

    # Truncate to platform limit
    if len(full_text) > constraints["char_limit"]:
        full_text = full_text[: constraints["char_limit"]]
        logger.info("Script truncated to %d characters", constraints["char_limit"])

    script = {
        "script_id": f"sfv-{brief.get('brief_id', 'unknown')[:8]}",
        "brief_id": brief.get("brief_id", ""),
        "platform": platform,
        "content_type": content_type,
        "script_body": full_text,
        "sections": [
            {
                "type": "hook",
                "text": hook,
                "duration_seconds": hook_duration,
                "visual_cues": ["Opening visual hook", "Text overlay: " + hook[:60]],
                "audio_cues": ["Hook music/beat drop", "Voiceover: " + hook],
            },
            *body_sections,
            {
                "type": "cta",
                "text": cta_text,
                "duration_seconds": cta_duration,
                "visual_cues": ["CTA overlay", "Follow/comment animation"],
                "audio_cues": ["CTA voiceover", "End screen music"],
            },
        ],
        "visual_cues": [s["visual_cues"][0] for s in body_sections if s["visual_cues"]],
        "estimated_duration_seconds": total_duration,
        "character_count": len(full_text),
        "status": "completed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return script


def _summarize_angle(angle: str) -> str:
    """Extract a hook-ready topic from a potentially instructional core_angle.

    PDE briefs often contain instructional text like
    'Teach People managing anxiety looking for practical, science-backed...'
    as core_angle. This strips the instructional framing and returns
    a short topic suitable for hook templates.
    """
    cleaned = angle.strip()

    # Strip leading instructional verb phrases
    for prefix in [r'^(Teach\s+\w+)', r'^(Help\s+\w+)', r'^(Guide\s+\w+)',
                   r'^(Show\s+\w+)', r'^(Tell\s+\w+)', r'^(Introduce\s+\w+)',
                   r'^(Walk\s+\w+\s+through)']:
        m = re.match(prefix, cleaned, re.IGNORECASE)
        if m:
            cleaned = cleaned[m.end():]
            break

    # Cut at common transitional / instructional markers that aren't hooks
    for marker in ['looking for', 'who want', 'who need', 'a specific', 'an actionable',
                   'you can apply', 'they can', 'to help them', 'immediately',
                   'through a', 'through ', 'that makes them', "that doesn't"]:
        idx = cleaned.lower().find(marker)
        if 10 < idx < len(cleaned) * 0.7:  # only cut mid-sentence, not at start
            cleaned = cleaned[:idx].strip()

    # Take the first 4-8 meaningful words as the topic
    words = [w.strip('.,;:!?()[]') for w in cleaned.split() if len(w.strip('.,;:!?()[]')) > 1]
    topic = ' '.join(words[:6]).rstrip('.,;:!?')

    # Fallback: if we over-stripped, use the first few words of the raw angle
    if len(topic) < 8:
        topic = ' '.join(angle.split()[:5]).rstrip('.,;:!?')

    return topic


def build_hook(direction: str, angle: str, platform: str, topic_hint: str = "") -> str:
    """Build a hook following the specified direction. Prefers topic_hint for hook content."""
    topic = topic_hint if topic_hint else _summarize_angle(angle)
    template = HOOK_TEMPLATES.get(direction, HOOK_TEMPLATES["curiosity"])
    hook = template.replace("[topic]", topic)
    hook = hook.replace("[common belief]", topic[:40])
    # Ensure minimum hook length
    if len(hook) < 15:
        hook = f"Here's what you need to know about {topic[:60]}"[:200]
    return hook[:200]


def validate_script(script: dict) -> list[str]:
    """Validate a completed script. Returns list of issues (empty = valid)."""
    issues = []
    platform = script.get("platform", "")
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"char_limit": 2200})

    # Check character count
    char_count = len(script.get("script_body", ""))
    if char_count > constraints["char_limit"]:
        issues.append(f"Character count {char_count} exceeds limit {constraints['char_limit']}")

    # Check hook exists
    sections = script.get("sections", [])
    hook_section = next((s for s in sections if s.get("type") == "hook"), None)
    if not hook_section:
        issues.append("No hook section found")
    elif len(hook_section.get("text", "")) < 15:
        issues.append(f"Hook too short ({len(hook_section.get('text', ''))} chars, minimum 15)")

    # Check visual cues
    for section in sections:
        if not section.get("visual_cues"):
            issues.append(f"Section '{section.get('type')}' missing visual_cues")

    # Check duration
    estimated = script.get("estimated_duration_seconds", 0)
    min_dur = constraints.get("min_duration", 15)
    max_dur = constraints.get("max_duration", 60)
    if estimated < min_dur or estimated > max_dur:
        issues.append(f"Duration {estimated}s outside allowed range ({min_dur}-{max_dur}s)")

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
    parser = argparse.ArgumentParser(description="Short-Form-Video-Writer Agent")
    parser.add_argument("--brief", type=str, help="Path to content brief JSON")
    parser.add_argument("--auto", action="store_true", help="Process latest brief in intake/")
    parser.add_argument("--validate", type=str, help="Path to script JSON for validation")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    args = parser.parse_args()

    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)

    # Validation-only mode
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

    # Load brief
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

    # Generate script
    logger.info("Generating script for platform=%s content_type=%s",
                brief["platform"], brief.get("content_type"))
    script = generate_script(brief)

    # Self-validate
    issues = validate_script(script)
    if issues:
        logger.warning("Script generated with %d issue(s):", len(issues))
        for issue in issues:
            logger.warning("  - %s", issue)
        script["validation_issues"] = issues
    else:
        logger.info("Self-validation passed")

    # Save
    output_path = save_script(script)
    print(json.dumps({"status": "completed", "output": str(output_path), "issues": len(issues)}, indent=2))


if __name__ == "__main__":
    main()
