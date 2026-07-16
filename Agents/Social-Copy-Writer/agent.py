#!/usr/bin/env python3
"""
Social-Copy-Writer — Agent Script

Produces platform-native social media copy for X, Bluesky, Threads,
LinkedIn, Reddit, and Pinterest from Content-Agent content_brief.json files.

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
logger = logging.getLogger("Social-Copy-Writer")

BASE_DIR = Path(__file__).resolve().parent
INTAKE_DIR = BASE_DIR / "intake"
OUTPUT_DIR = BASE_DIR / "output"

# Platform constraints
PLATFORM_CONSTRAINTS = {
    "x_post": {"char_limit": 280, "supports_threads": True},
    "bluesky_text": {"char_limit": 300, "supports_threads": False},
    "threads_post": {"char_limit": 500, "supports_threads": False},
    "linkedin_post": {"char_limit": 3000, "supports_threads": False},
    "reddit_post": {"char_limit": 40000, "supports_threads": False},
    "pinterest_pin": {"char_limit": 500, "title_limit": 500},
}

# Platform tone guidance
PLATFORM_TONE = {
    "x_post": "concise, witty, conversational",
    "bluesky_text": "direct, clean, link-friendly",
    "threads_post": "casual, personal, engagement-driven",
    "linkedin_post": "professional, value-driven, formatted",
    "reddit_post": "conversational, story-driven, subreddit-aware",
    "pinterest_pin": "descriptive, keyword-rich, aspirational",
}

# Formatting guidance per platform
PLATFORM_FORMATTING = {
    "x_post": "Single paragraph. Avoid excessive hashtags (max 2).",
    "bluesky_text": "Clean formatting. Link at end. No hashtag spam.",
    "threads_post": "Conversational tone. Emojis welcome. Line breaks for readability.",
    "linkedin_post": "Use line breaks between sections. No emoji overuse. Professional tone.",
    "reddit_post": "Story format with paragraphs. Subreddit-specific tone. Value-first.",
    "pinterest_pin": "Keyword-rich. Action verbs. Aspirational tone.",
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
    """Generate a social media post from a content brief."""
    platform = brief["platform"]
    # Use format name (e.g. "reddit_post") for constraint lookups;
    # platform (e.g. "reddit") is for routing and metadata
    format_key = brief.get("format", platform)
    constraints = PLATFORM_CONSTRAINTS.get(format_key, {"char_limit": 280})
    content_type = brief.get("content_type", "education")
    core_angle = brief.get("core_angle", "")
    topic = brief.get("topic", "")  # clean topic from brief
    key_points = brief.get("key_points", [])
    hook_direction = brief.get("hook_direction", "curiosity")
    cta_text = brief.get("cta_text", brief.get("cta", ""))
    tone = brief.get("tone", PLATFORM_TONE.get(format_key, "conversational"))

    # Build hook
    hook = _build_platform_hook(hook_direction, core_angle, format_key, topic)

    # Build body
    body = _build_body(key_points, content_type, format_key)

    # Build CTA
    cta = _build_platform_cta(cta_text, format_key)

    # Assemble full text
    full_text = hook
    if body:
        full_text += "\n\n" + body
    if cta:
        full_text += "\n\n" + cta

    # Apply platform-specific formatting
    full_text = _apply_platform_formatting(full_text, format_key)

    # Truncate to platform limit
    char_limit = constraints.get("char_limit", 280)
    if len(full_text) > char_limit:
        full_text = full_text[: char_limit - 3] + "..."
        logger.info("Post truncated to %d characters", char_limit)

    sections = [{"type": "hook", "text": hook}]
    if body:
        sections.append({"type": "body", "text": body})
    if cta:
        sections.append({"type": "cta", "text": cta})

    script = {
        "script_id": f"soc-{brief.get('brief_id', 'unknown')[:8]}",
        "brief_id": brief.get("brief_id", ""),
        # Fields required by Content-Agent output_validator's REQUIRED_SCRIPT_FIELDS
        "source_brief": brief.get("brief_id", ""),
        "platform": platform,
        "format": format_key,
        "script_body": full_text,
        "hook": hook,
        "cta": cta_text,
        # Pass through research references for claim validation
        "references": brief.get("references", []),
        # Writer-native fields
        "content_type": content_type,
        "sections": sections,
        "character_count": len(full_text),
        "formatting_notes": PLATFORM_FORMATTING.get(format_key, ""),
        "status": "completed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return script


def _summarize_angle(angle: str) -> str:
    """Extract a hook-ready topic from a potentially instructional core_angle."""
    cleaned = angle.strip()

    # Strip leading instructional verb phrases
    for prefix in [r'^(Teach\s+\w+)', r'^(Help\s+\w+)', r'^(Guide\s+\w+)',
                   r'^(Show\s+\w+)', r'^(Tell\s+\w+)', r'^(Introduce\s+\w+)',
                   r'^(Walk\s+\w+\s+through)']:
        m = re.match(prefix, cleaned, re.IGNORECASE)
        if m:
            cleaned = cleaned[m.end():]
            break

    # Cut at common transitional / instructional markers
    for marker in ['looking for', 'who want', 'who need', 'a specific', 'an actionable',
                   'you can apply', 'they can', 'to help them', 'immediately',
                   'through a', 'through ', 'that makes them', "that doesn't"]:
        idx = cleaned.lower().find(marker)
        if 10 < idx < len(cleaned) * 0.7:
            cleaned = cleaned[:idx].strip()

    # Take the first 4-8 meaningful words
    words = [w.strip('.,;:!?()[]') for w in cleaned.split() if len(w.strip('.,;:!?()[]')) > 1]
    topic = ' '.join(words[:6]).rstrip('.,;:!?')

    # Fallback
    if len(topic) < 8:
        topic = ' '.join(angle.split()[:5]).rstrip('.,;:!?')

    return topic


def _build_platform_hook(direction: str, angle: str, platform: str, topic_hint: str = "") -> str:
    """Build a platform-appropriate hook. Prefers topic_hint for hook content."""
    topic = topic_hint if topic_hint else _summarize_angle(angle)
    max_hook = {
        "x_post": 100,
        "bluesky_text": 100,
        "threads_post": 120,
        "linkedin_post": 200,
        "reddit_post": 200,
        "pinterest_pin": 150,
    }.get(platform, 200)

    hooks = {
        "curiosity": f"The truth about {topic[:max_hook-20]} that nobody talks about.",
        "problem": f"Stop doing this with {topic[:max_hook-30]} if you want better results.",
        "bold_statement": f"Everything you know about {topic[:max_hook-30]} is wrong. Here's why.",
        "question": f"Want to master {topic[:max_hook-30]}? Start here.",
        "story": f"I learned this about {topic[:max_hook-30]} the hard way.",
        "data": f"Here's what the data says about {topic[:max_hook-30]}.",
    }
    hook = hooks.get(direction, hooks["curiosity"])
    return hook[:max_hook]


def _build_body(key_points: list, content_type: str, platform: str) -> str:
    """Build the post body from key points."""
    if not key_points:
        return ""
    if platform in ("x_post", "bluesky_text", "threads_post"):
        return key_points[0][:200] if key_points else ""
    body = "\n".join(f"• {p[:150]}" for p in key_points[:5])
    return body


def _build_platform_cta(cta_text: str, platform: str) -> str:
    """Build a platform-appropriate CTA."""
    if not cta_text:
        return ""
    ctas = {
        "x_post": cta_text,
        "bluesky_text": cta_text,
        "threads_post": cta_text,
        "linkedin_post": f"\n\n{cta_text}\n\n#ProfessionalDevelopment",
        "reddit_post": f"\n\n{cta_text}",
        "pinterest_pin": cta_text,
    }
    return ctas.get(platform, cta_text)


def _apply_platform_formatting(text: str, platform: str) -> str:
    """Apply platform-specific formatting rules."""
    if platform == "x_post":
        # Remove excessive newlines for X
        return text.replace("\n\n\n", "\n\n").strip()
    if platform == "linkedin_post":
        # Ensure proper spacing for LinkedIn
        return text.strip()
    return text.strip()


def validate_script(script: dict) -> list[str]:
    """Validate a completed social post. Returns list of issues."""
    issues = []
    format_key = script.get("format", script.get("platform", ""))
    constraints = PLATFORM_CONSTRAINTS.get(format_key, {"char_limit": 280})

    char_count = len(script.get("script_body", ""))
    if char_count > constraints.get("char_limit", 280):
        issues.append(f"Character count {char_count} exceeds limit {constraints.get('char_limit', 280)}")

    sections = script.get("sections", [])
    hook_section = next((s for s in sections if s.get("type") == "hook"), None)
    if not hook_section:
        issues.append("No hook section found")
    elif len(hook_section.get("text", "")) < 10:
        issues.append(f"Hook too short ({len(hook_section.get('text', ''))} chars)")

    return issues


def save_script(script: dict) -> Path:
    """Save the social post to the output directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    script_path = OUTPUT_DIR / f"{script.get('brief_id', 'output')}.json"
    with open(script_path, "w") as f:
        json.dump(script, f, indent=2)
    logger.info("Post saved: %s", script_path)
    return script_path


def main():
    parser = argparse.ArgumentParser(description="Social-Copy-Writer Agent")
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

    logger.info("Generating post for platform=%s content_type=%s",
                brief["platform"], brief.get("content_type"))
    script = generate_script(brief)

    issues = validate_script(script)
    if issues:
        logger.warning("Post generated with %d issue(s):", len(issues))
        for issue in issues:
            logger.warning("  - %s", issue)
        script["validation_issues"] = issues
    else:
        logger.info("Self-validation passed")

    output_path = save_script(script)
    print(json.dumps({"status": "completed", "output": str(output_path), "issues": len(issues)}, indent=2))


if __name__ == "__main__":
    main()
