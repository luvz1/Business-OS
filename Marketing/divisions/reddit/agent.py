"""
Reddit Division Agent

Purpose:
    Platform-specific strategic direction for Reddit.
    Consumes a PlatformDecision (from PDE) and enriches it with Reddit-specific
    strategy: subreddit targeting, post-type selection, title strategy,
    community tone, flair recommendations, and engagement planning.

    Outputs a reddit_content_brief.json to the Content-Agent intake pipeline.

    Does NOT duplicate PDE decision logic.
    Does NOT generate content (text/posts).
    Only produces strategic direction for Content-Agent consumption.

Owner:
    Marketing Architecture

Dependencies:
    - Marketing.pde (make_decision, build_production_requirements, load_research, load_product_brief)
    - Scripts.platform_rules (check_constraints)
    - Python 3.11+

Usage:
    python -m Marketing.divisions.reddit.agent \\
        --research path/to/research_package.json \\
        --product-brief path/to/product_brief.json \\
        [--platform-decision path/to/platform_decision.json] \\
        [--output-dir Businesses/Digital-Products-Business/Marketing/PDE/output/]
"""

import json
import os
import sys
from datetime import datetime, timezone
from typing import Any
from pathlib import Path

# ── Add project root to path ──
_PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(_PROJECT_ROOT))

# ── Imports ──
try:
    from Marketing.pde import make_decision, build_production_requirements, load_research, load_product_brief
    from Marketing.pde import validate_decision, validate_production_requirements, validate_and_write
except ImportError:
    print("[Reddit-Division] ERROR: Marketing.pde not importable. Is MARKETING/ on the path?")
    make_decision = None
    build_production_requirements = None
    load_research = None
    load_product_brief = None
    validate_decision = None
    validate_production_requirements = None
    validate_and_write = None

try:
    from Scripts.platform_rules import check_constraints, get_formatting_guidelines, get_key_principles
except ImportError:
    print("[Reddit-Division] WARNING: Scripts.platform_rules not importable. Constraint checks disabled.")
    check_constraints = None

# ──────────────────────────────────────────────
# Reddit Strategic Data
# ──────────────────────────────────────────────

# Content types mapped to recommended subreddit categories
_CONTENT_TYPE_SUBREDDITS = {
    "discovery": ["r/learn<topic>", "r/explainlikeimfive", "r/<topic>101"],
    "education": ["r/<topic>", "r/learn<topic>", "r/howto"],
    "product": ["r/<topic>", "r/<product>", "r/SideProject", "r/SaaS", "r/Entrepreneur"],
    "trust": ["r/<topic>", "r/<niche>community", "r/<industry>pro"],
    "entertainment": ["r/<topic>memes", "r/interestingasfuck", "r/todayilearned", "r/<topic>"],
    "community": ["r/<topic>", "r/<industry>", "r/<topic>community"],
}

# Post type recommendations per content type
_CONTENT_TYPE_POST_TYPES = {
    "discovery": {
        "post_type": "text",
        "recommended": "Self-post with story-driven exploration",
        "title_style": "Curiosity-gap question or statement",
        "engagement_goal": "Discussion and questions",
    },
    "education": {
        "post_type": "text",
        "recommended": "Guide-style self-post with clear structure",
        "title_style": "How-to or comprehensive guide format",
        "engagement_goal": "Saves and follow-up questions",
    },
    "product": {
        "post_type": "mixed",
        "recommended": "Case-study text post or link to landing page",
        "title_style": "Result-driven or problem-solution format",
        "engagement_goal": "Clicked-through and trial signups",
    },
    "trust": {
        "post_type": "text",
        "recommended": "Personal story or behind-the-scenes post",
        "title_style": "Personal narrative or lessons-learned format",
        "engagement_goal": "Community building and long-term trust",
    },
    "entertainment": {
        "post_type": "image_video",
        "recommended": "Image/video post with short caption",
        "title_style": "Hook-driven or punchline format",
        "engagement_goal": "Shares and upvotes",
    },
    "community": {
        "post_type": "text",
        "recommended": "Discussion prompt or question to community",
        "title_style": "Open-ended question format",
        "engagement_goal": "Comment volume and community participation",
    },
}

# Best posting times (Eastern Time)
_BEST_POSTING_TIMES = {
    "weekday": ["07:00 ET", "12:00 ET", "17:00 ET"],
    "weekend": ["09:00 ET", "14:00 ET", "20:00 ET"],
}

# Flair mapping per content type (common flairs)
_FLAIR_RECOMMENDATIONS = {
    "discovery": ["Discussion", "Question", "ELI5"],
    "education": ["Guide", "Tutorial", "Resource", "Tip"],
    "product": ["Case Study", "Tool", "Feedback Requested", "Showcase"],
    "trust": ["Story", "Behind the Scenes", "Milestone"],
    "entertainment": ["Meme", "Humor", "Video", "Image"],
    "community": ["Discussion", "Question", "Meta", "Poll"],
}

# Community rules template
_COMMUNITY_RULES = [
    "Read and follow each subreddit's rules before posting",
    "Self-promotion must stay within 10% of total activity (reddit-wide rule)",
    "Be transparent about affiliation — no astroturfing",
    "Engage authentically in comments — redditors can spot marketing speak",
    "Never delete a post that gains traction — let it ride",
    "Do not post the same content to multiple subreddits simultaneously",
]


# ──────────────────────────────────────────────
# Core Strategy Functions
# ──────────────────────────────────────────────


def suggest_subreddits(content_type: str, topic: str, product_name: str = "") -> list[str]:
    """
    Generate subreddit suggestions based on content type and topic.

    Args:
        content_type: Content type string (discovery, education, etc.)
        topic: The content topic.
        product_name: Optional product name for product-type posts.

    Returns:
        List of subreddit name suggestions (with placeholders resolved).
    """
    template = _CONTENT_TYPE_SUBREDDITS.get(content_type, ["r/<topic>"])
    resolved = [s.replace("<topic>", topic.lower().replace(" ", "")) for s in template]

    if product_name and content_type == "product":
        product_resolved = [s.replace("<product>", product_name.lower().replace(" ", "")) for s in resolved]
        resolved = product_resolved

    return resolved[:5]


def suggest_post_type(content_type: str) -> dict:
    """
    Return Reddit-specific post type recommendation for the given content type.

    Returns:
        Dict with post_type, recommendation, title_style, engagement_goal
    """
    return _CONTENT_TYPE_POST_TYPES.get(content_type, _CONTENT_TYPE_POST_TYPES["education"])


def suggest_best_timing() -> dict:
    """
    Return best posting times for Reddit.

    Returns:
        Dict with weekday and weekend time recommendations.
    """
    return _BEST_POSTING_TIMES


def suggest_flairs(content_type: str) -> list[str]:
    """Return recommended flair tags for the content type."""
    return _FLAIR_RECOMMENDATIONS.get(content_type, ["Discussion"])


def get_title_guidelines() -> list[str]:
    """Return Reddit-specific title best practices."""
    return [
        "Keep titles under 300 characters (hard limit)",
        "Use curiosity gaps — spark interest without giving everything away",
        "Avoid ALL CAPS and clickbait patterns",
        "Front-load the key hook in the first 60 characters",
        "Match the subreddit's typical title style",
        "Never use emoji in titles on serious subreddits",
        "Question format works best for educational/community content",
        "Numbered lists in titles perform well ('5 ways to...')",
    ]


def get_community_guidelines() -> list[str]:
    """Return general Reddit community guidelines for content strategy."""
    return _COMMUNITY_RULES.copy()


# ──────────────────────────────────────────────
# Engagement Strategy
# ──────────────────────────────────────────────


def build_engagement_strategy(content_type: str, post_type: str) -> dict:
    """
    Build a Reddit-specific engagement plan.

    Args:
        content_type: Content type (discovery, education, etc.)
        post_type: Post type (text, image_video, mixed)

    Returns:
        Dict with comment strategy, monitoring, and follow-up plan.
    """
    base_strategies = {
        "education": {
            "comment_strategy": "Reply to every question within 2 hours. Add supplementary info in comments.",
            "monitoring_window": "48 hours",
            "escalation_plan": "If post gains >50 comments, create a follow-up post addressing common questions.",
        },
        "discovery": {
            "comment_strategy": "Ask clarifying questions to spark discussion. Share personal take.",
            "monitoring_window": "24 hours",
            "escalation_plan": "If post hits front page, prepare an AMA-style follow-up.",
        },
        "product": {
            "comment_strategy": "Reply to every comment. Be helpful, not salesy. Address criticism directly.",
            "monitoring_window": "72 hours",
            "escalation_plan": "If negative feedback appears, engage constructively — don't delete.",
        },
        "trust": {
            "comment_strategy": "Thank commenters. Share additional context. Build relationships.",
            "monitoring_window": "48 hours",
            "escalation_plan": "If post resonates, offer to do a deeper-dive post.",
        },
        "entertainment": {
            "comment_strategy": "Ride the wave. Engage with humor. Keep it light.",
            "monitoring_window": "24 hours",
            "escalation_plan": "Capitalize on viral engagement with timely follow-ups.",
        },
        "community": {
            "comment_strategy": "Seed discussion with follow-up questions. Celebrate participation.",
            "monitoring_window": "72 hours",
            "escalation_plan": "If participation is high, create a recurring community thread.",
        },
    }

    return base_strategies.get(content_type, base_strategies["education"])


# ──────────────────────────────────────────────
# Main Pipeline
# ──────────────────────────────────────────────


def build_reddit_content_brief(
    decision: dict,
    platform_decision_path: str = "",
    output_brief: bool = True,
    output_dir: str = "",
) -> dict | None:
    """
    Build a Reddit-specific content brief from a PlatformDecision.

    Args:
        decision: A PlatformDecision dict (from PDE make_decision()).
        platform_decision_path: Optional path where the PlatformDecision was loaded from (for traceability).
        output_brief: If True, write the brief to disk.
        output_dir: Directory to write the brief to. Required if output_brief=True.

    Returns:
        The enriched reddit_content_brief dict, or None on failure.
    """
    if not decision:
        print("[Reddit-Division] ERROR: No PlatformDecision provided.")
        return None

    platform = decision.get("platform", "")
    if platform != "reddit":
        print(f"[Reddit-Division] WARNING: PlatformDecision is for '{platform}', not 'reddit'. Proceeding anyway.")

    content_type = decision.get("content_type", "education")
    topic = decision.get("content_angle", "")

    # Extract product name from brand_constraints or source
    brand = decision.get("brand_constraints", {})
    product_name = brand.get("brand_voice", "")

    # --- Build Reddit-specific strategy ---
    subreddit_suggestions = suggest_subreddits(content_type, topic, product_name)
    post_type_guide = suggest_post_type(content_type)
    flairs = suggest_flairs(content_type)
    timing = suggest_best_timing()
    title_guidelines = get_title_guidelines()
    community_guidelines = get_community_guidelines()
    engagement_strategy = build_engagement_strategy(content_type, post_type_guide["post_type"])

    # --- Assemble enriched brief ---
    brief = {
        "brief_id": f"reddit-{decision.get('decision_id', 'unknown')}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "source": {
            "platform_decision_id": decision.get("decision_id", ""),
            "platform_decision_path": platform_decision_path,
            "produced_by": "Marketing/divisions/reddit/agent.py",
        },
        "platform": "reddit",
        "format": decision.get("format", "reddit_post"),
        "content_type": content_type,
        "content_angle": decision.get("content_angle", ""),
        "core_angle": decision.get("content_angle", ""),
        "key_points": decision.get("key_points", []),
        "hook_direction": decision.get("hook_direction", "story"),
        "cta": decision.get("cta", {"text": "Learn more", "intent": "engage"}),
        "cta_intent": decision.get("cta_intent", "engage"),
        "target_audience": decision.get("target_audience", "Reddit community"),
        "tone": decision.get("video_personality", {}).get("tone", "conversational"),
        "distribution_strategy": decision.get("distribution_strategy", {}),

        # --- Reddit-specific strategy ---
        "reddit_strategy": {
            "suggested_subreddits": subreddit_suggestions,
            "post_type_guide": post_type_guide,
            "suggested_flairs": flairs,
            "best_posting_times": timing,
            "title_guidelines": title_guidelines,
            "community_guidelines": community_guidelines,
            "engagement_strategy": engagement_strategy,
            "flair_recommendations": flairs,
        },

        # --- Brand constraints (passthrough) ---
        "brand_constraints": decision.get("brand_constraints", {}),

        # --- Pipeline routing metadata ---
        "routing": {
            "target_agent": "Content-Agent",
            "target_format": "content_brief",
            "pipeline_stage": "division_enrichment",
        },
    }

    # --- Write to disk ---
    if output_brief:
        if not output_dir:
            print("[Reddit-Division] ERROR: output_dir required when output_brief=True")
            return brief  # Return data anyway, just don't write

        os.makedirs(output_dir, exist_ok=True)
        brief_path = os.path.join(output_dir, f"reddit_content_brief_{decision.get('decision_id', 'unknown')}.json")
        with open(brief_path, "w", encoding="utf-8") as f:
            json.dump(brief, f, indent=2, ensure_ascii=False)
        print(f"[Reddit-Division] Wrote: {brief_path}")

        # Also write production_requirements.json for Content-Agent (if PDE can)
        if build_production_requirements is not None:
            reqs = build_production_requirements(decision)
            if reqs:
                reqs_path = os.path.join(output_dir, f"production_requirements_reddit_{decision.get('decision_id', 'unknown')}.json")
                if validate_production_requirements is not None:
                    validate_and_write(reqs, reqs_path, validate_production_requirements)
                else:
                    with open(reqs_path, "w", encoding="utf-8") as f:
                        json.dump(reqs, f, indent=2, ensure_ascii=False)
                    print(f"[Reddit-Division] Wrote production_requirements: {reqs_path}")
        else:
            print("[Reddit-Division] WARNING: PDE build_production_requirements not available — skipping production_requirements output.")

    return brief


def run_pipeline(
    research_path: str = "",
    product_brief_path: str = "",
    platform_decision_path: str = "",
    output_dir: str = "",
    decision: dict | None = None,
) -> int:
    """
    Full Reddit Division pipeline.

    Args:
        research_path: Path to research_package.json
        product_brief_path: Path to product_brief.json
        platform_decision_path: Path to an existing PlatformDecision JSON (optional)
        output_dir: Output directory for all files.
        decision: Pre-loaded PlatformDecision dict (alternative to path loading).

    Returns:
        0 on success, 1 on failure.
    """
    # 1. Load or create PlatformDecision
    resolved_decision = decision

    if resolved_decision is None and platform_decision_path:
        # Load existing decision
        if os.path.isfile(platform_decision_path):
            try:
                with open(platform_decision_path, "r", encoding="utf-8") as f:
                    resolved_decision = json.load(f)
                print(f"[Reddit-Division] Loaded PlatformDecision from: {platform_decision_path}")
            except (json.JSONDecodeError, IOError) as e:
                print(f"[Reddit-Division] ERROR: Failed to load PlatformDecision: {e}")
                return 1
        else:
            print(f"[Reddit-Division] ERROR: PlatformDecision file not found: {platform_decision_path}")
            return 1

    if resolved_decision is None:
        # Run PDE from scratch
        if make_decision is None:
            print("[Reddit-Division] ERROR: PDE not importable. Provide --platform-decision or fix imports.")
            return 1

        research = load_research(research_path) if load_research else {}
        product_brief = load_product_brief(product_brief_path) if load_product_brief else {}

        if not research and not product_brief:
            print("[Reddit-Division] ERROR: No research, product brief, or platform decision provided.")
            return 1

        print("[Reddit-Division] Running PDE to generate PlatformDecision...")
        resolved_decision = make_decision(research, product_brief, "reddit")
        if resolved_decision is None:
            print("[Reddit-Division] ERROR: PDE failed to produce a decision.")
            return 1

        # Validate and write the decision
        if validate_decision is not None:
            errors = validate_decision(resolved_decision)
            if errors:
                print("[Reddit-Division] WARNING: PDE PlatformDecision has validation errors:")
                for e in errors:
                    print(f"  - {e}")
                # Continue anyway — the decision is still usable
            else:
                print("[Reddit-Division] PDE PlatformDecision validated successfully.")

        if output_dir:
            decision_path = os.path.join(output_dir, f"platform_decision_reddit_{resolved_decision.get('decision_id', 'unknown')}.json")
            with open(decision_path, "w", encoding="utf-8") as f:
                json.dump(resolved_decision, f, indent=2, ensure_ascii=False)
            print(f"[Reddit-Division] Wrote PlatformDecision: {decision_path}")

    # 2. Enrich with Reddit strategy
    brief = build_reddit_content_brief(
        resolved_decision,
        platform_decision_path=platform_decision_path,
        output_brief=True,
        output_dir=output_dir,
    )

    if brief is None:
        print("[Reddit-Division] ERROR: Failed to build Reddit content brief.")
        return 1

    # 3. Run constraint validation if available
    if check_constraints is not None:
        sample_text = f"{brief.get('core_angle', '')}\n{' '.join(brief.get('key_points', []))}"
        constraint_results = check_constraints(sample_text, "reddit", "reddit_post")
        failed = [r for r in constraint_results if not r["valid"]]

        if failed:
            print(f"[Reddit-Division] Constraint checks: {len(failed)} failure(s):")
            for f_result in failed:
                print(f"  ✗ {f_result['check']}: {f_result['detail']}")
        else:
            print(f"[Reddit-Division] All constraint checks passed ({len(constraint_results)} checks).")

    print(f"[Reddit-Division] Pipeline complete.")
    return 0


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────


def main():
    """CLI entry point for Reddit Division Agent."""
    import argparse

    parser = argparse.ArgumentParser(description="Reddit Division Agent — strategic content briefing")
    parser.add_argument("--research", dest="research_path", help="Path to research_package.json")
    parser.add_argument("--product-brief", dest="product_brief_path", help="Path to product_brief.json")
    parser.add_argument("--platform-decision", dest="platform_decision_path", help="Path to existing PlatformDecision.json")
    parser.add_argument("--output-dir", dest="output_dir", default="Businesses/Digital-Products-Business/Marketing/PDE/output", help="Output directory for briefs")

    args = parser.parse_args()

    # Validate args
    if not args.platform_decision_path and not (args.research_path and args.product_brief_path):
        parser.error("Provide --platform-decision OR (--research AND --product-brief)")

    return run_pipeline(
        research_path=args.research_path or "",
        product_brief_path=args.product_brief_path or "",
        platform_decision_path=args.platform_decision_path or "",
        output_dir=args.output_dir,
        decision=None,
    )


if __name__ == "__main__":
    sys.exit(main())
