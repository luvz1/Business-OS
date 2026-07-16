#!/usr/bin/env python3
"""
Article-Writer — Agent Script

Produces long-form written content (Medium, blog posts, Quora answers)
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
logger = logging.getLogger("Article-Writer")

BASE_DIR = Path(__file__).resolve().parent
INTAKE_DIR = BASE_DIR / "intake"
OUTPUT_DIR = BASE_DIR / "output"

# Platform constraints
PLATFORM_CONSTRAINTS = {
    "medium_article": {"char_limit": 99999, "min_chars": 800, "is_long_form": True},
    "blog_post": {"char_limit": 99999, "min_chars": 1500, "is_long_form": True},
    "quora_answer": {"char_limit": 40000, "min_chars": 300, "is_long_form": False},
}

# Platform tone guidance
PLATFORM_TONE = {
    "medium_article": "thoughtful, well-researched, narrative",
    "blog_post": "informative, SEO-aware, structured",
    "quora_answer": "first-person expertise, conversational, thorough",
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
    """Extract a title-ready topic from a potentially instructional core_angle.

    Strips leading instructional verb phrases and transitional markers,
    returning the first 4-8 meaningful words as a coherent topic phrase.
    """
    cleaned = angle.strip()

    # Strip leading instructional verb phrases (e.g. "Teach people...", "Introduce people...")
    for prefix in [r'^(Teach\s+\w+)', r'^(Help\s+\w+)', r'^(Guide\s+\w+)',
                   r'^(Show\s+\w+)', r'^(Tell\s+\w+)', r'^(Introduce\s+\w+)',
                   r'^(Walk\s+\w+\s+through)']:
        m = re.match(prefix, cleaned, re.IGNORECASE)
        if m:
            cleaned = cleaned[m.end():]
            break

    # Cut at common transitional markers that separate instruction from topic
    for marker in ['looking for', 'who want', 'who need', 'a specific', 'an actionable',
                   'you can apply', 'they can', 'to help them', 'immediately',
                   'through a', 'through ', 'that makes them', "that doesn't",
                   # Additional article-specific markers
                   ': how to', ': what you need', ': a practical',
                   ' — and how']:
        idx = cleaned.lower().find(marker)
        if 10 < idx < len(cleaned) * 0.7:
            cleaned = cleaned[:idx].strip()
            break

    # Take 4-8 meaningful words, stripping punctuation
    words = [w.strip('.,;:!?()[]') for w in cleaned.split() if len(w.strip('.,;:!?()[]')) > 1]
    topic = ' '.join(words[:6]).rstrip('.,;:!?')

    # Fallback: keep first 5 raw words if summarization yielded nothing
    if len(topic) < 8:
        topic = ' '.join(angle.split()[:5]).rstrip('.,;:!?')

    return topic.capitalize()


def generate_script(brief: dict) -> dict:
    """Generate an article/blog post from a content brief."""
    platform = brief["platform"]
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"char_limit": 99999, "min_chars": 800})
    content_type = brief.get("content_type", "education")
    core_angle = brief.get("core_angle", "")
    topic_field = brief.get("topic", "")  # clean topic from the brief's topic field
    key_points = brief.get("key_points", [])
    cta_text = brief.get("cta_text", brief.get("cta", ""))
    tone = brief.get("tone", PLATFORM_TONE.get(platform, "conversational"))
    brand_voice = brief.get("brand_voice", "professional, approachable")

    # Build title — prefer explicit topic field over angle summarization
    title = _build_title(core_angle, platform, content_type, topic_field)

    # Build introduction — pass topic hint for clean titles
    intro = _build_introduction(core_angle, brief.get("target_audience", "readers"), content_type, topic_field)

    # Build body sections (one H2 per key point)
    body_sections = []
    for i, point in enumerate(key_points):
        section = {
            "heading": _build_section_heading(point, i),
            "level": 2,
            "text": _expand_section(point, content_type),
        }
        body_sections.append(section)

    # Build conclusion
    conclusion = _build_conclusion(key_points, cta_text)

    # Assemble full article
    full_text = f"# {title}\n\n{intro}\n\n"
    for section in body_sections:
        full_text += f"## {section['heading']}\n\n{section['text']}\n\n"
    full_text += f"## Conclusion\n\n{conclusion}"

    # Estimate read time
    word_count = len(full_text.split())
    read_time = max(1, round(word_count / 200))  # 200 WPM average

    script = {
        "script_id": f"art-{brief.get('brief_id', 'unknown')[:8]}",
        "brief_id": brief.get("brief_id", ""),
        "platform": platform,
        "content_type": content_type,
        "title": title,
        "script_body": full_text,
        "sections": [
            {"heading": "Introduction", "level": 1, "text": intro},
            *body_sections,
            {"heading": "Conclusion", "level": 2, "text": conclusion},
        ],
        "character_count": len(full_text),
        "word_count": word_count,
        "estimated_read_time_minutes": read_time,
        "status": "completed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return script


def _build_title(angle: str, platform: str, content_type: str, topic_hint: str = "") -> str:
    """Build an article title appropriate for the platform.

    Prefers topic_hint (clean topic from brief) over angle summarization.
    """
    topic = topic_hint if topic_hint else _summarize_angle(angle)
    title_templates = {
        "discovery": f"The Truth About {topic}: What Nobody Tells You",
        "education": f"The Complete Guide to {topic}",
        "product": f"How {topic} Can Transform Your Results",
        "trust": f"Why {topic} Matters More Than Ever",
    }
    title = title_templates.get(content_type, f"The Essential Guide to {topic}")
    if len(title) > 120:
        title = title[:117] + "..."
    return title


def _build_introduction(angle: str, audience: str, content_type: str, topic_hint: str = "") -> str:
    """Build an engaging introduction paragraph. Prefers topic_hint for topic insertion."""
    topic = topic_hint if topic_hint else _summarize_angle(angle)
    templates = {
        "discovery": f"If you're like most people, you've probably heard about {topic}. "
                     f"But what if everything you thought you knew was wrong? "
                     f"In this article, we'll uncover the reality that most people miss.",
        "education": f"Whether you're a beginner or looking to level up, understanding {topic} "
                     f"is crucial for success in today's landscape. "
                     f"This guide will walk you through everything you need to know.",
        "product": f"If you're looking for a better way to approach {topic}, you're not alone. "
                   f"In this post, we'll explore how the right approach can make all the difference.",
        "trust": f"Over the years, I've come to realize that {topic} is one of the most important "
                 f"factors in achieving lasting results. Here's why it matters for you.",
    }
    intro = templates.get(content_type, f"Welcome. Today we're diving deep into {topic}.")
    return f"{intro}\n\nIf that sounds valuable, keep reading."


def _build_section_heading(point: str, index: int) -> str:
    """Build an H2 heading from a key point."""
    return point[:80]


def _expand_section(point: str, content_type: str) -> str:
    """Expand a key point into a full section with evidence and examples."""
    expansions = {
        "education": f"Understanding {point[:60]} is fundamental to mastering this topic. "
                     f"Research and industry data consistently show that those who grasp this concept "
                     f"achieve significantly better results.\n\n"
                     f"To put this into practice, start by examining how {point[:60]} applies "
                     f"to your specific situation. Consider the key factors that influence outcomes "
                     f"and how you can optimize your approach.",
        "discovery": f"Here's something surprising about {point[:60]}: most people get it wrong. "
                     f"The conventional wisdom suggests one thing, but when you look at the evidence, "
                     f"a different picture emerges.\n\n"
                     f"Let's break down what's actually happening and why it matters for your strategy.",
        "product": f"When it comes to {point[:60]}, the solution is more straightforward than you think. "
                   f"Here's exactly how this approach addresses the core challenge.\n\n"
                   f"The key insight is that {point[:60]} is not just a nice-to-have — "
                   f"it's essential for achieving the results you're looking for.",
        "trust": f"Let me share something about {point[:60]} that I've learned from experience. "
                 f"This isn't just theory — it's what actually works in practice.\n\n"
                 f"The lesson here is simple: {point[:60]} matters more than most people realize.",
    }
    text = expansions.get(content_type, expansions["education"])
    return text


def _build_conclusion(key_points: list, cta_text: str) -> str:
    """Build a conclusion with key takeaways and CTA."""
    takeaways = "\n".join(f"- {p[:100]}" for p in key_points[:5])
    conclusion = f"Let's recap what we covered:\n\n{takeaways}\n\n"
    if cta_text:
        conclusion += f"{cta_text}\n\n"
    conclusion += "Thanks for reading. If you found this valuable, consider sharing it with someone who might benefit."
    return conclusion


def validate_script(script: dict) -> list[str]:
    """Validate a completed article. Returns list of issues."""
    issues = []
    platform = script.get("platform", "")
    constraints = PLATFORM_CONSTRAINTS.get(platform, {"char_limit": 99999, "min_chars": 800})

    char_count = len(script.get("script_body", ""))
    if char_count < constraints.get("min_chars", 800):
        issues.append(f"Article too short ({char_count} chars, minimum {constraints.get('min_chars', 800)})")
    if char_count > constraints.get("char_limit", 99999):
        issues.append(f"Article exceeds char limit ({char_count} > {constraints.get('char_limit', 99999)})")

    sections = script.get("sections", [])
    if not sections:
        issues.append("No content sections found")

    # Check header hierarchy
    has_h2 = any(s.get("level") == 2 for s in sections)
    if not has_h2 and constraints.get("is_long_form", True):
        issues.append("Long-form article should have H2 section headers")

    return issues


def save_script(script: dict) -> Path:
    """Save the article to the output directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    script_path = OUTPUT_DIR / f"{script.get('brief_id', 'output')}.json"
    with open(script_path, "w") as f:
        json.dump(script, f, indent=2)
    logger.info("Article saved: %s", script_path)
    return script_path


def main():
    parser = argparse.ArgumentParser(description="Article-Writer Agent")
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

    logger.info("Generating article for platform=%s content_type=%s",
                brief["platform"], brief.get("content_type"))
    script = generate_script(brief)

    issues = validate_script(script)
    if issues:
        logger.warning("Article generated with %d issue(s):", len(issues))
        for issue in issues:
            logger.warning("  - %s", issue)
        script["validation_issues"] = issues
    else:
        logger.info("Self-validation passed")

    output_path = save_script(script)
    print(json.dumps({"status": "completed", "output": str(output_path), "issues": len(issues)}, indent=2))


if __name__ == "__main__":
    main()
