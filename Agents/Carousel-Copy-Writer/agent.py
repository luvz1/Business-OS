#!/usr/bin/env python3
"""
Carousel-Copy-Writer — Agent Script

Produces slide-by-slide carousel copy for Instagram and LinkedIn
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
import re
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
logger = logging.getLogger("Carousel-Copy-Writer")

BASE_DIR = Path(__file__).resolve().parent
INTAKE_DIR = BASE_DIR / "intake"
OUTPUT_DIR = BASE_DIR / "output"

# Per-platform slide constraints
PLATFORM_CONSTRAINTS = {
    "instagram_carousel": {"char_limit_per_slide": 2200, "ideal_slides": (5, 10)},
    "linkedin_carousel": {"char_limit_per_slide": 3000, "ideal_slides": (5, 10)},
}

# Slide type templates
SLIDE_TEMPLATES = {
    "cover": {
        "instagram_carousel": "Visual headline with bold typography",
        "linkedin_carousel": "Professional title slide with value proposition",
    },
    "cta": {
        "instagram_carousel": "Bold CTA with brand colors and engagement prompt",
        "linkedin_carousel": "Professional CTA with key takeaway and next step",
    },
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


def _summarize_angle(angle: str) -> str:
    """Extract a title-ready topic from a potentially instructional core_angle."""
    cleaned = angle.strip()
    for prefix in [r'^(Teach\s+\w+)', r'^(Help\s+\w+)', r'^(Guide\s+\w+)',
                   r'^(Show\s+\w+)', r'^(Tell\s+\w+)', r'^(Introduce\s+\w+)',
                   r'^(Walk\s+\w+\s+through)']:
        m = re.match(prefix, cleaned, re.IGNORECASE)
        if m:
            cleaned = cleaned[m.end():]
            break
    for marker in ['looking for', 'who want', 'who need', 'a specific', 'an actionable',
                   'you can apply', 'they can', 'to help them', 'immediately',
                   'through a', 'through ', 'that makes them', "that doesn't",
                   ': how to', ': what you need', ': a practical', ' — and how']:
        idx = cleaned.lower().find(marker)
        if 10 < idx < len(cleaned) * 0.7:
            cleaned = cleaned[:idx].strip()
            break
    words = [w.strip('.,;:!?()[]') for w in cleaned.split() if len(w.strip('.,;:!?()[]')) > 1]
    topic = ' '.join(words[:6]).rstrip('.,;:!?')
    if len(topic) < 8:
        topic = ' '.join(angle.split()[:5]).rstrip('.,;:!?')
    return topic.capitalize()


def generate_script(brief: dict) -> dict:
    """Generate a carousel script from a content brief."""
    platform = brief["platform"]
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"char_limit_per_slide": 2200, "ideal_slides": (5, 10)})
    content_type = brief.get("content_type", "education")
    core_angle = brief.get("core_angle", "")
    topic = brief.get("topic", "")  # clean topic from brief
    key_points = brief.get("key_points", [])
    cta_text = brief.get("cta_text", brief.get("cta", ""))
    hook_direction = brief.get("hook_direction", "curiosity")
    brand_voice = brief.get("brand_voice", "professional, approachable")
    visual_notes = brief.get("visual_notes", "")
    tone = brief.get("tone", "educational, inspirational")

    # Determine slide count: cover + body + CTA
    slide_count = 2 + len(key_points)  # cover + key_points + cta
    ideal_min, ideal_max = constraints["ideal_slides"]
    if slide_count < ideal_min:
        # Add expansion slides to reach ideal minimum
        extra_needed = ideal_min - slide_count
        slide_count = ideal_min
        logger.info("Expanded to %d slides (minimum recommended for engagement)", slide_count)
    elif slide_count > 12:
        logger.info("Slide count may be high (%d), ensure narrative pace", slide_count)

    # Build slides
    slides = []

    # Cover slide — use clean topic instead of raw core_angle
    cover_headline = topic if topic else core_angle[:80]
    cover_text = f"{cover_headline}\n\n{brief.get('target_audience', '')}"
    slides.append({
        "slide_number": 1,
        "type": "cover",
        "text": cover_text,
        "visual_notes": [
            SLIDE_TEMPLATES["cover"].get(platform, "Bold headline slide"),
            "Brand colors and logo",
            "Background image or gradient consistent with brand",
        ],
        "character_count": len(cover_text),
    })

    # Body slides (one per key point)
    for i, point in enumerate(key_points):
        body_text = _expand_point_for_slide(point, content_type, i, platform)
        slides.append({
            "slide_number": i + 2,
            "type": "body",
            "text": body_text,
            "visual_notes": [
                f"Visual representing: {point[:60]}",
                "Supporting icon or illustration",
                "Brand-consistent color scheme",
                "Text hierarchy: heading + supporting text",
            ],
            "character_count": len(body_text),
        })

    # CTA slide
    cta_slide_text = f"{_build_summary(key_points)}\n\n{cta_text}"
    slides.append({
        "slide_number": len(slides) + 1,
        "type": "cta",
        "text": cta_slide_text,
        "visual_notes": [
            SLIDE_TEMPLATES["cta"].get(platform, "Clear CTA slide"),
            "Strong visual emphasis on action step",
            "Brand contact info or link direction",
        ],
        "character_count": len(cta_slide_text),
    })

    # Build script_body from slides (for engine.py _script_to_markdown compatibility)
    slide_texts = []
    for s in slides:
        slide_texts.append(f"**Slide {s['slide_number']} ({s['type']}):**\n{s['text']}")
    script_body = "\n\n".join(slide_texts)
    hook = topic if topic else _summarize_angle(core_angle)

    script = {
        "script_id": f"car-{brief.get('brief_id', 'unknown')[:8]}",
        "brief_id": brief.get("brief_id", ""),
        "platform": platform,
        "content_type": content_type,
        "title": hook,
        "hook": hook,
        "script_body": script_body,
        "slides": slides,
        "total_slides": len(slides),
        "status": "completed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return script


def _expand_point_for_slide(point: str, content_type: str, index: int, platform: str) -> str:
    """Expand a key point into carousel slide text."""
    char_limit = PLATFORM_CONSTRAINTS.get(platform, {}).get("char_limit_per_slide", 2200)
    text = point
    if len(text) > char_limit:
        text = text[: char_limit - 50] + "..."
    return text


def _build_summary(key_points: list) -> str:
    """Build a summary takeaway from key points."""
    if not key_points:
        return ""
    bullets = "\n".join(f"• {p[:100]}" for p in key_points)
    return f"Key Takeaways:\n{bullets}"


def validate_script(script: dict) -> list[str]:
    """Validate a completed carousel script. Returns list of issues."""
    issues = []
    platform = script.get("platform", "")
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"char_limit_per_slide": 2200})

    slides = script.get("slides", [])
    if not slides:
        issues.append("No slides in script")
        return issues

    # Check slide types present
    types = {s.get("type") for s in slides}
    for required in ("cover", "body", "cta"):
        if required not in types:
            issues.append(f"Missing slide type: {required}")

    # Check character limits
    for slide in slides:
        cc = slide.get("character_count", 0)
        if cc > constraints["char_limit_per_slide"]:
            issues.append(f"Slide {slide['slide_number']} ({slide['type']}) exceeds char limit "
                          f"({cc} > {constraints['char_limit_per_slide']})")

    # Check visual notes
    for slide in slides:
        if not slide.get("visual_notes"):
            issues.append(f"Slide {slide['slide_number']} missing visual_notes")

    return issues


def save_script(script: dict) -> Path:
    """Save the carousel script to the output directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    script_path = OUTPUT_DIR / f"{script.get('brief_id', 'output')}.json"
    with open(script_path, "w") as f:
        json.dump(script, f, indent=2)
    logger.info("Carousel script saved: %s", script_path)
    return script_path


def main():
    parser = argparse.ArgumentParser(description="Carousel-Copy-Writer Agent")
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

    logger.info("Generating carousel for platform=%s content_type=%s",
                brief["platform"], brief.get("content_type"))
    script = generate_script(brief)

    issues = validate_script(script)
    if issues:
        logger.warning("Carousel generated with %d issue(s):", len(issues))
        for issue in issues:
            logger.warning("  - %s", issue)
        script["validation_issues"] = issues
    else:
        logger.info("Self-validation passed")

    output_path = save_script(script)
    print(json.dumps({"status": "completed", "output": str(output_path), "issues": len(issues)}, indent=2))


if __name__ == "__main__":
    main()
