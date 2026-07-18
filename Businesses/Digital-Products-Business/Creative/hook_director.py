"""
Hook Director Agent — generates, scores, and selects high-performing hooks.

Two-phase process:
  1. Generation: Uses LLM (NVIDIA → OpenRouter → Gemini) to produce 20 hooks
     across 5 hook categories (curiosity, problem/solution, authority,
     relatability, urgency).
  2. Scoring: Each hook is scored on 3 axes by LLM judge:
     - Curiosity gap (1-10): Does it make you need to know more?
     - Emotional impact (1-10): Does it trigger an emotional response?
     - Stop-scroll potential (1-10): Would it make you stop scrolling?
  3. Selection: Returns the top-ranked hook with full scoring breakdown.

Usage:
    from .hook_director import HookDirector

    director = HookDirector()
    result = director.generate_hooks(
        topic="Physiological Sigh Technique",
        platform="tiktok",
        audience="busy professionals with anxiety",
    )
    print(result["top_hook"]["hook"])     # Best hook text
    print(result["top_hook"]["score"])    # Composite score
    print(result["top_hook"]["scores"])   # Per-axis breakdown
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any, Optional

# Resolve path for Creative provider
sys.path.insert(0, str(Path(__file__).resolve().parent))
from provider import call_llm_for_task, check_provider_available

logger = logging.getLogger(__name__)


# ── Hook Categories ─────────────────────────────────────────────────────

HOOK_CATEGORIES = {
    "curiosity": "Pose a question or make a statement that creates an information gap the audience needs to close.",
    "problem_solution": "Name a specific pain point then promise a solution.",
    "authority": "Cite a scientific or expert-backed claim that establishes credibility.",
    "relatability": "Describe a shared experience the audience immediately recognizes.",
    "urgency": "Create a 'right now' or 'before it's too late' feeling.",
}

PLATFORM_GUIDELINES = {
    "tiktok": "Fast-paced, hooks in first 1-2 seconds, emojis ok, 50-80 chars optimal",
    "instagram": "Visually descriptive, 60-100 chars, can be slightly longer",
    "youtube_short": "Clear benefit statement, 40-70 chars, high information density",
    "youtube_longform": "Hook + context, 80-150 chars, sets up a narrative",
    "pinterest": "Search-optimized, keyword-rich, 60-80 chars, actionable",
    "reddit": "Conversational, question-based or provocative statement, 80-120 chars",
    "bluesky": "Slightly longer (100-150 chars), conversational but punchy",
    "medium": "Headline-style, subtitle optional, 60-100 chars for title",
    "quora": "Question-based or answer-tease, 80-120 chars",
}


def generate_hooks(
    topic: str,
    platform: str = "tiktok",
    audience: str = "",
    count: int = 20,
) -> list[dict[str, Any]]:
    """Generate 20 hooks for the given topic+platform+audience.

    Uses 4 LLM calls: one per hook category cluster, each producing 5 hooks.
    Falls back to rule-based hooks if LLM unavailable.

    Returns:
        List of dicts with keys: hook, category, platform
    """
    platform_guide = PLATFORM_GUIDELINES.get(platform, "Standard hook, 50-100 chars")
    audience_desc = audience or "general audience seeking anxiety relief"
    hooks: list[dict[str, Any]] = []

    # Cluster categories into 4 batches of 5 for 4 LLM calls = 20 hooks
    batches = [
        ["curiosity", "problem_solution"],
        ["authority", "relatability"],
        ["urgency"],
        ["curiosity", "authority"],  # Bonus batch for variety
    ]

    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("NVIDIA_API_KEY") or os.environ.get("GEMINI_API_KEY")

    if api_key:
        for batch_idx, categories in enumerate(batches):
            prompt = _build_generation_prompt(
                topic=topic,
                platform=platform,
                platform_guide=platform_guide,
                audience=audience_desc,
                categories=categories,
                batch_size=5,
            )
            raw = call_llm_for_task(
                prompt=prompt,
                task="hooks",
                temperature=0.9,
                max_tokens=2048,
            )
            if raw:
                parsed = _parse_hook_response(raw, platform)
                hooks.extend(parsed)
                logger.info("  Batch %d: %d hooks generated", batch_idx + 1, len(parsed))
            else:
                logger.warning("  Batch %d: LLM returned None", batch_idx + 1)

    # Fallback: fill with rule-based hooks
    if len(hooks) < 20:
        needed = 20 - len(hooks)
        fallback = _generate_fallback_hooks(topic, platform, needed)
        hooks.extend(fallback)
        logger.info("  Added %d fallback hooks (total: %d)", len(fallback), len(hooks))

    return hooks[:20]


def score_hooks(hooks: list[dict[str, Any]], topic: str, platform: str) -> list[dict[str, Any]]:
    """Score each hook on 3 axes using LLM judge.

    For each hook, returns scores for:
      - curiosity_gap (1-10)
      - emotional_impact (1-10)
      - stop_scroll_potential (1-10)
      - composite_score (weighted average)

    Falls back to heuristic scoring if LLM unavailable.
    """
    scored = []

    api_key = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("NVIDIA_API_KEY") or os.environ.get("GEMINI_API_KEY")

    if api_key and hooks:
        # Batch-score all hooks in one LLM call for efficiency
        prompt = _build_scoring_prompt(hooks, topic, platform)
        raw = call_llm_for_task(
            prompt=prompt,
            task="hooks",
            temperature=0.3,
            max_tokens=4096,
        )
        if raw:
            parsed_scores = _parse_scoring_response(raw, hooks)
            scored = parsed_scores
            logger.info("  LLM scored %d hooks", len(scored))

    # Score any unscored hooks with heuristic fallback
    scored_indices = {s.get("index", -1) for s in scored if "index" in s}
    for i, hook in enumerate(hooks):
        if i not in scored_indices:
            hs = _heuristic_score(hook["hook"], topic, platform)
            hs["index"] = i
            hs["hook_data"] = hook
            scored.append(hs)

    # Sort by composite score descending
    scored.sort(key=lambda x: x.get("composite_score", 0), reverse=True)

    return scored


def select_top_hook(
    scored_hooks: list[dict[str, Any]]
) -> dict[str, Any]:
    """Select the highest-scoring hook with full breakdown."""
    if not scored_hooks:
        return {
            "hook": "Try this technique for instant relief.",
            "score": 0,
            "scores": {"curiosity_gap": 0, "emotional_impact": 0, "stop_scroll_potential": 0},
            "category": "fallback",
        }

    top = scored_hooks[0]
    hook_data = top.get("hook_data", {})
    return {
        "hook": hook_data.get("hook", top.get("hook", "")),
        "category": hook_data.get("category", "unknown"),
        "platform": hook_data.get("platform", ""),
        "composite_score": top.get("composite_score", 0),
        "scores": {
            "curiosity_gap": top.get("curiosity_gap", 0),
            "emotional_impact": top.get("emotional_impact", 0),
            "stop_scroll_potential": top.get("stop_scroll_potential", 0),
        },
        "rank": 1,
        "total_candidates": len(scored_hooks),
    }


# ── Hook Generation ────────────────────────────────────────────────────


def _build_generation_prompt(
    topic: str,
    platform: str,
    platform_guide: str,
    audience: str,
    categories: list[str],
    batch_size: int = 5,
) -> str:
    """Build LLM prompt for hook generation."""
    cat_descriptions = "\n".join(
        f"- {cat.replace('_', '/')}: {desc}" for cat, desc in HOOK_CATEGORIES.items()
        if cat in categories
    )

    prompt = f"""# Hook Generation Task

Topic: {topic}
Platform: {platform}
Platform guidelines: {platform_guide}
Target audience: {audience}

## Hook Categories to generate
{cat_descriptions}

Generate {batch_size} hooks total for this topic. Distribute across the categories above.

## Requirements
- Each hook must be a SINGLE sentence or phrase (40-100 chars ideal)
- Must immediately grab attention for {platform}
- Must be relevant to {topic}
- Must resonate with {audience}

## Output Format
Return ONLY a JSON array of objects:
[
  {{
    "hook": "The hook text here",
    "category": "category_name"
  }}
]

CRITICAL: Valid JSON only, no markdown fences, no extra text."""
    return prompt


def _parse_hook_response(raw: str, platform: str) -> list[dict[str, Any]]:
    """Parse LLM response into hook dicts."""
    text = raw.strip()
    # Strip markdown fences
    if text.startswith("```"):
        first = text.find("\n")
        last = text.rfind("```")
        if first != -1 and last != -1:
            text = text[first:last].strip()
        else:
            text = text.replace("```json", "").replace("```", "").strip()

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\[.*\]", text, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError:
                return []
        else:
            return []

    if not isinstance(data, list):
        return []

    results = []
    for item in data:
        if isinstance(item, dict) and "hook" in item:
            results.append({
                "hook": str(item["hook"])[:200],
                "category": str(item.get("category", "unknown")),
                "platform": platform,
            })
    return results


# ── Hook Scoring ────────────────────────────────────────────────────────


def _build_scoring_prompt(
    hooks: list[dict[str, Any]], topic: str, platform: str
) -> str:
    """Build LLM prompt for scoring hooks."""
    hook_lines = "\n".join(
        f"[{i}] Hook: {h['hook']}  (category: {h.get('category', 'unknown')})"
        for i, h in enumerate(hooks)
    )

    return f"""# Hook Scoring Task

Topic: {topic}
Platform: {platform}

Score each hook on 3 axes (1-10 scale):

1. **curiosity_gap** — Does it create an information gap the viewer needs to close?
2. **emotional_impact** — Does it trigger an emotional response (surprise, fear, hope, recognition)?
3. **stop_scroll_potential** — Would it make someone stop scrolling past?

## Hooks to Score:
{hook_lines}

## Output Format
Return a JSON array of objects:
[
  {{
    "index": 0,
    "curiosity_gap": 8,
    "emotional_impact": 7,
    "stop_scroll_potential": 9
  }}
]

CRITICAL: Valid JSON array only. No markdown fences, no extra text.
Score honestly — not all hooks can be 10s."""


def _parse_scoring_response(
    raw: str, hooks: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Parse LLM scoring response into scored hook dicts."""
    text = raw.strip()
    if text.startswith("```"):
        first = text.find("\n")
        last = text.rfind("```")
        if first != -1 and last != -1:
            text = text[first:last].strip()
        else:
            text = text.replace("```json", "").replace("```", "").strip()

    try:
        scores = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\[.*\]", text, re.DOTALL)
        if match:
            try:
                scores = json.loads(match.group(0))
            except json.JSONDecodeError:
                return []
        else:
            return []

    if not isinstance(scores, list):
        return []

    results = []
    for score_item in scores:
        idx = score_item.get("index", -1)
        if 0 <= idx < len(hooks):
            cg = score_item.get("curiosity_gap", 5)
            ei = score_item.get("emotional_impact", 5)
            ssp = score_item.get("stop_scroll_potential", 5)
            composite = round(cg * 0.3 + ei * 0.3 + ssp * 0.4, 1)
            results.append({
                "index": idx,
                "hook_data": hooks[idx],
                "curiosity_gap": cg,
                "emotional_impact": ei,
                "stop_scroll_potential": ssp,
                "composite_score": composite,
            })

    return results


def _heuristic_score(
    hook_text: str, topic: str, platform: str
) -> dict[str, Any]:
    """Score a hook using heuristics when LLM is unavailable."""
    text = hook_text.lower()
    score = {"curiosity_gap": 5, "emotional_impact": 5, "stop_scroll_potential": 5}

    # Curiosity gap signals
    curiosity_words = ["what", "why", "how", "secret", "truth", "actually", "really", "you don't know",
                       "never knew", "the reason", "if you", "the #1", "one thing"]
    for w in curiosity_words:
        if w in text:
            score["curiosity_gap"] += 1
            break

    # Emotional impact signals
    emotion_words = ["anxiety", "stress", "fear", "relief", "panic", "overwhelm", "calm",
                     "can't sleep", "racing", "free", "finally", "struggle", "pain"]
    for w in emotion_words:
        if w in text:
            score["emotional_impact"] += 1
            break

    # Stop-scroll signals
    stop_words = ["stop", "secret", "instant", "seconds", "one", "simple", "powerful",
                  "hack", "trick", "science", "backed", "proven", "actually works"]
    for w in stop_words:
        if w in text:
            score["stop_scroll_potential"] += 1
            break

    # Length penalty (too short = no info, too long = too slow)
    if len(hook_text) < 20:
        score["stop_scroll_potential"] -= 2
    elif len(hook_text) > 150:
        score["stop_scroll_potential"] -= 1

    # Cap at 1-10
    for k in score:
        score[k] = max(1, min(10, score[k]))

    score["composite_score"] = round(
        score["curiosity_gap"] * 0.3 + score["emotional_impact"] * 0.3 + score["stop_scroll_potential"] * 0.4, 1
    )
    return score


# ── Fallback Hooks ──────────────────────────────────────────────────────


def _generate_fallback_hooks(topic: str, platform: str, count: int) -> list[dict[str, Any]]:
    """Generate hooks using templates when LLM is unavailable."""
    templates = [
        ("curiosity", "The #1 thing nobody tells you about {topic}."),
        ("curiosity", "What happens to your {topic} after 30 seconds?"),
        ("problem_solution", "Can't sleep because your {topic} keeps you up?"),
        ("problem_solution", "Stop overwriting your {topic} with this 10-second fix."),
        ("authority", "Science shows: {topic} changes how your body responds to stress."),
        ("authority", "Neuroscientists agree: {topic} is backed by decades of stress research."),
        ("relatability", "If your {topic} is keeping you up at night, you're not alone."),
        ("relatability", "That feeling when your {topic} won't shut up? We've all been there."),
        ("urgency", "Do this NOW: the 10-second {topic} reset."),
        ("urgency", "Your {topic} needs this before bed tonight."),
        ("curiosity", "How your {topic} changes in just one breath."),
        ("curiosity", "The {topic} hack that changed everything."),
        ("problem_solution", "Tired of {topic} ruining your sleep? Try this."),
        ("problem_solution", "The 10-second {topic} technique that actually works."),
        ("authority", "Harvard study: the science behind {topic} and stress relief."),
        ("authority", "Backed by neuroscience: why {topic} works."),
        ("relatability", "If you've tried everything for {topic}, watch this."),
        ("relatability", "Your {topic} isn't broken — here's what's really happening."),
        ("urgency", "Stop what you're doing and try this {topic} technique now."),
        ("urgency", "Before you scroll past: this {topic} trick takes 10 seconds."),
    ]

    topic_lower = topic.lower()
    hooks = []
    for i in range(min(count, len(templates))):
        cat, tmpl = templates[i]
        hook = tmpl.replace("{topic}", topic_lower).replace("{Topic}", topic)
        hooks.append({"hook": hook, "category": cat, "platform": platform})

    return hooks


# ── High-Level API ──────────────────────────────────────────────────────


def generate_hook_report(
    topic: str,
    platform: str = "tiktok",
    audience: str = "",
) -> dict[str, Any]:
    """Full pipeline: generate 20 hooks, score them, select top hook.

    Returns:
        Dict with all_hooks, scored_hooks, top_hook, and metadata.
    """
    logger.info("=" * 60)
    logger.info("HOOK DIRECTOR — Generating hooks for %s on %s", topic, platform)
    logger.info("=" * 60)

    hooks = generate_hooks(topic=topic, platform=platform, audience=audience)
    logger.info("Phase 1: Generated %d hooks", len(hooks))

    scored = score_hooks(hooks, topic=topic, platform=platform)
    logger.info("Phase 2: Scored %d hooks", len(scored))

    top = select_top_hook(scored)
    logger.info("Phase 3: Top hook selected — score=%.1f", top["composite_score"])
    logger.info("  Top hook: \"%s\"", top["hook"])
    logger.info("  Scores: C=%d E=%d S=%d",
                top["scores"]["curiosity_gap"],
                top["scores"]["emotional_impact"],
                top["scores"]["stop_scroll_potential"])

    return {
        "topic": topic,
        "platform": platform,
        "audience": audience,
        "all_hooks": hooks,
        "scored_hooks": scored,
        "top_hook": top,
        "total_generated": len(hooks),
        "total_scored": len(scored),
    }


# ── CLI ─────────────────────────────────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    import sys

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh Technique"
    platform = sys.argv[2] if len(sys.argv) > 2 else "tiktok"
    audience = sys.argv[3] if len(sys.argv) > 3 else ""

    result = generate_hook_report(topic, platform, audience)

    print("\n" + "=" * 60)
    print("HOOK DIRECTOR REPORT")
    print("=" * 60)
    print(f"Topic:    {result['topic']}")
    print(f"Platform: {result['platform']}")
    print(f"Hooks:    {result['total_generated']} generated, {result['total_scored']} scored")
    print()
    print(f"TOP HOOK (score: {result['top_hook']['composite_score']}/10):")
    hook_text = result['top_hook']['hook'].encode('ascii', 'replace').decode('ascii')
    print(f"  \"{hook_text}\"")
    print(f"  Category: {result['top_hook']['category']}")
    print(f"  Scores: curiosity={result['top_hook']['scores']['curiosity_gap']}, "
          f"emotional={result['top_hook']['scores']['emotional_impact']}, "
          f"stop-scroll={result['top_hook']['scores']['stop_scroll_potential']}")
    print()
    print("TOP 10 SCORED HOOKS:")
    for i, s in enumerate(result["scored_hooks"][:10], 1):
        hd = s.get("hook_data", {})
        hook_text = (hd.get('hook', '') or '').encode('ascii', 'replace').decode('ascii')
        print(f"  {i}. [{s['composite_score']:4.1f}] {hook_text[:100]}")
