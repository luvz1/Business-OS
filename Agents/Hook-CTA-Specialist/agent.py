#!/usr/bin/env python3
"""
Hook-CTA-Specialist — Agent Script

Produces optimized hooks and CTAs for any content format.
Receives content_brief.json from Content-Agent and produces
hook/CTA-only script_draft.json with multiple variants.

Usage:
    python agent.py --brief path/to/brief.json [--verbose]
    python agent.py --auto
    python agent.py --optimize path/to/script.json  # Optimize existing script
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
logger = logging.getLogger("Hook-CTA-Specialist")

BASE_DIR = Path(__file__).resolve().parent
INTAKE_DIR = BASE_DIR / "intake"
OUTPUT_DIR = BASE_DIR / "output"

# Hook formula templates
HOOK_FORMULAS = {
    "curiosity_gap": {
        "template": "Most people think [{opposite}], but the truth about [{topic}] is...",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "youtube_video",
                       "bluesky_text", "x_post", "threads_post", "linkedin_post", "medium_article"],
    },
    "problem_agitation": {
        "template": "Stop [{mistake}] — it's costing you [{stakes}]. Here's the fix.",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "youtube_video",
                       "linkedin_post", "blog_post", "reddit_post"],
    },
    "bold_statement": {
        "template": "[Common_belief] is dead. [{new_reality}] is what works now.",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "x_post",
                       "bluesky_text", "threads_post", "linkedin_post", "blog_post"],
    },
    "question": {
        "template": "Why do [{percentage}]% of [{audience}] fail at [{task}]? The answer might surprise you.",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "youtube_video",
                       "x_post", "bluesky_text", "threads_post", "linkedin_post", "reddit_post"],
    },
    "story_start": {
        "template": "I [{action}] for [{timeframe}]. Here's what happened.",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "youtube_video",
                       "linkedin_post", "reddit_post", "blog_post", "medium_article"],
    },
    "data_hook": {
        "template": "[Percentage]% of people don't know this about [{topic}].",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "x_post",
                       "bluesky_text", "linkedin_post", "blog_post"],
    },
    "direct_address": {
        "template": "If you want [{desired_outcome}], stop [{current_behavior}] and start doing this.",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "x_post",
                       "bluesky_text", "threads_post", "linkedin_post"],
    },
    "contrast": {
        "template": "Everyone says [{common_advice}]. The truth? [{real_advice}].",
        "platforms": ["tiktok_reel", "instagram_reel", "youtube_short", "youtube_video",
                       "x_post", "bluesky_text", "threads_post", "linkedin_post", "blog_post"],
    },
}

# CTA patterns by intent
CTA_PATTERNS = {
    "engagement": [
        "Which one resonates with you? Drop it in the comments.",
        "Tag someone who needs to hear this.",
        "What do you think? Let me know below.",
    ],
    "save": [
        "Save this for later — you'll thank yourself.",
        "Bookmark this for your next content session.",
    ],
    "share": [
        "Share this with someone who needs to see it.",
        "Know someone struggling with this? Send it to them.",
    ],
    "click": [
        "Link in bio for the full breakdown.",
        "Check the comments for the complete guide.",
    ],
    "convert": [
        "DM me 'START' and I'll show you how.",
        "Ready to take the next step? Let's talk.",
    ],
    "subscribe": [
        "Follow for more insights every week.",
        "Subscribe so you don't miss the next one.",
    ],
}

# Platform max hook lengths
PLATFORM_HOOK_LIMITS = {
    "tiktok_reel": 75,
    "instagram_reel": 75,
    "youtube_short": 75,
    "bluesky_video": 75,
    "x_post": 100,
    "bluesky_text": 100,
    "threads_post": 120,
    "linkedin_post": 200,
    "youtube_video": 150,
    "medium_article": 200,
    "blog_post": 200,
    "reddit_post": 200,
    "pinterest_pin": 150,
    "hook_cta_any": 200,
}


def load_brief(brief_path: Path) -> dict:
    """Load and validate a content brief JSON file."""
    if not brief_path.exists():
        logger.error("Brief not found: %s", brief_path)
        sys.exit(1)
    with open(brief_path) as f:
        brief = json.load(f)
    required = ["content_type", "core_angle"]
    missing = [k for k in required if k not in brief or not brief.get(k)]
    if missing:
        logger.error("Brief missing required fields: %s", missing)
        sys.exit(1)
    logger.info("Loaded brief: %s (platform=%s, type=%s)",
                brief.get("brief_id", "unknown"), brief.get("platform", "hook_cta_any"),
                brief.get("content_type"))
    return brief


def find_latest_brief() -> Optional[Path]:
    """Find the most recent brief in the intake directory."""
    briefs = sorted(INTAKE_DIR.glob("*.json"))
    if not briefs:
        logger.error("No briefs found in %s", INTAKE_DIR)
        return None
    return briefs[-1]


def generate_script(brief: dict) -> dict:
    """Generate optimized hooks and CTA from a content brief."""
    platform = brief.get("platform", "hook_cta_any")
    content_type = brief.get("content_type", "education")
    core_angle = brief.get("core_angle", "")
    hook_direction = brief.get("hook_direction", "curiosity")
    cta_text = brief.get("cta_text", brief.get("cta", ""))
    target_audience = brief.get("target_audience", "you")

    # Generate hook variants
    hook_variants = _generate_hook_variants(core_angle, platform, content_type, hook_direction)
    primary_hook = hook_variants[0] if hook_variants else ""

    # Generate CTA
    cta_intent = _detect_cta_intent(cta_text)
    cta_variants = CTA_PATTERNS.get(cta_intent, CTA_PATTERNS["engagement"]) if not cta_text else [cta_text]
    selected_cta = cta_text if cta_text else cta_variants[0]
    cta_matches = cta_text is not None and len(cta_text) > 0

    script = {
        "script_id": f"hcta-{brief.get('brief_id', 'unknown')[:8]}",
        "brief_id": brief.get("brief_id", ""),
        "platform": "hook_cta_any",
        "content_type": content_type,
        "hook": {
            "primary": primary_hook,
            "variants": hook_variants,
            "length": len(primary_hook),
        },
        "cta": {
            "text": selected_cta,
            "variants": cta_variants,
            "matches_brief": cta_matches,
        },
        "status": "completed",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    return script


def _generate_hook_variants(angle: str, platform: str, content_type: str, preferred_direction: str) -> list[str]:
    """Generate multiple hook variants using different formulas."""
    max_len = PLATFORM_HOOK_LIMITS.get(platform, 200)
    variants = []
    formulas_used = set()

    # Map preferred direction to formula key
    direction_map = {
        "curiosity": "curiosity_gap",
        "question": "question",
        "bold_statement": "bold_statement",
        "problem": "problem_agitation",
        "story": "story_start",
        "data": "data_hook",
        "direct": "direct_address",
        "contrast": "contrast",
    }

    # Try preferred formula first
    preferred = direction_map.get(preferred_direction)
    if preferred and _is_formula_platform_compatible(preferred, platform):
        variant = _apply_formula(preferred, angle, platform)
        if variant and len(variant) <= max_len:
            variants.append(variant)
            formulas_used.add(preferred)

    # Add 3+ more variants from compatible formulas
    for formula_name in ["curiosity_gap", "question", "bold_statement", "problem_agitation",
                          "story_start", "data_hook", "direct_address", "contrast"]:
        if formula_name in formulas_used:
            continue
        if not _is_formula_platform_compatible(formula_name, platform):
            continue
        if len(variants) >= 4:
            break
        variant = _apply_formula(formula_name, angle, platform)
        if variant and len(variant) <= max_len:
            variants.append(variant)

    # Ensure at least one variant
    if not variants:
        variants.append(angle[:max_len])

    return variants


def _is_formula_platform_compatible(formula_name: str, platform: str) -> bool:
    """Check if a hook formula is compatible with the target platform."""
    formula = HOOK_FORMULAS.get(formula_name)
    if not formula:
        return False
    if platform == "hook_cta_any":
        return True
    return platform in formula["platforms"]


def _apply_formula(formula_name: str, angle: str, platform: str) -> str:
    """Apply a hook formula with the given angle/keywords."""
    formula = HOOK_FORMULAS.get(formula_name)
    if not formula:
        return angle[:100]

    template = formula["template"]
    words = angle.split()
    topic = " ".join(words[:5]) if angle else "this"

    # Simple template substitutions
    substitutions = {
        "[{opposite}]": f"the opposite of {topic[:40]}",
        "[{topic}]": topic[:40],
        "[{mistake}]": f"doing {topic[:40]} wrong",
        "[{stakes}]": "time and money",
        "[{Common_belief}]": topic[:40].title(),
        "[{new_reality}]": f"a new approach to {topic[:40]}",
        "[{percentage}]": "97",
        "[{audience}]": "people",
        "[{task}]": topic[:30],
        "[{action}]": f"tried {topic[:30]}",
        "[{timeframe}]": "30 days",
        "[{desired_outcome}]": "better results",
        "[{current_behavior}]": "doing it the hard way",
        "[{common_advice}]": "what everyone recommends",
        "[{real_advice}]": "what actually works",
    }

    result = template
    for placeholder, replacement in substitutions.items():
        if placeholder in result:
            result = result.replace(placeholder, replacement, 1)

    # Clean up any remaining brackets
    result = result.replace("[", "").replace("]", "")
    return result


def _detect_cta_intent(cta_text: str) -> str:
    """Detect CTA intent from brief CTA text."""
    if not cta_text:
        return "engagement"
    cta_lower = cta_text.lower()
    if any(w in cta_lower for w in ["comment", "reply", "share your", "think"]):
        return "engagement"
    if any(w in cta_lower for w in ["save", "bookmark"]):
        return "save"
    if any(w in cta_lower for w in ["share", "tag", "send"]):
        return "share"
    if any(w in cta_lower for w in ["link", "click", "check", "visit"]):
        return "click"
    if any(w in cta_lower for w in ["dm", "message", "sign up", "register", "buy"]):
        return "convert"
    if any(w in cta_lower for w in ["follow", "subscribe"]):
        return "subscribe"
    return "engagement"


def validate_script(script: dict) -> list[str]:
    """Validate a completed hook/CTA script. Returns list of issues."""
    issues = []

    hook = script.get("hook", {})
    primary = hook.get("primary", "")
    if len(primary) < 15:
        issues.append(f"Primary hook too short ({len(primary)} chars, minimum 15)")

    variants = hook.get("variants", [])
    if len(variants) < 3:
        issues.append(f"Only {len(variants)} hook variants (minimum 3)")

    cta = script.get("cta", {})
    if not cta.get("text"):
        issues.append("No CTA text provided")

    return issues


def optimize_existing_script(script_path: Path) -> dict:
    """Optimize hooks and CTAs in an existing script."""
    with open(script_path) as f:
        existing = json.load(f)

    # Extract the brief if embedded, or create a minimal one
    brief = {
        "brief_id": existing.get("brief_id", "optimize"),
        "platform": existing.get("platform", "hook_cta_any"),
        "content_type": existing.get("content_type", "education"),
        "core_angle": existing.get("script_body", "")[:200],
        "cta": "",
    }

    # Generate new hooks and CTA
    result = generate_script(brief)
    # Reference the original script
    result["source_script_id"] = existing.get("script_id")

    return result


def save_script(script: dict) -> Path:
    """Save the hook/CTA script to the output directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    script_path = OUTPUT_DIR / f"{script.get('brief_id', 'output')}.json"
    with open(script_path, "w") as f:
        json.dump(script, f, indent=2)
    logger.info("Hook/CTA script saved: %s", script_path)
    return script_path


def main():
    parser = argparse.ArgumentParser(description="Hook-CTA-Specialist Agent")
    parser.add_argument("--brief", type=str, help="Path to content brief JSON")
    parser.add_argument("--auto", action="store_true", help="Process latest brief in intake/")
    parser.add_argument("--optimize", type=str, help="Path to existing script to optimize hooks/CTA")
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

    if args.optimize:
        script_path = Path(args.optimize)
        if not script_path.exists():
            logger.error("Script not found: %s", script_path)
            sys.exit(1)
        logger.info("Optimizing existing script: %s", script_path)
        script = optimize_existing_script(script_path)
        output_path = save_script(script)
        print(json.dumps({"status": "completed", "output": str(output_path), "optimized": True}, indent=2))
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

    logger.info("Generating hooks/CTA for platform=%s content_type=%s",
                brief.get("platform", "any"), brief.get("content_type"))
    script = generate_script(brief)

    issues = validate_script(script)
    if issues:
        logger.warning("Hook/CTA generated with %d issue(s):", len(issues))
        for issue in issues:
            logger.warning("  - %s", issue)
        script["validation_issues"] = issues
    else:
        logger.info("Self-validation passed")

    output_path = save_script(script)
    print(json.dumps({"status": "completed", "output": str(output_path), "issues": len(issues)}, indent=2))


if __name__ == "__main__":
    main()
