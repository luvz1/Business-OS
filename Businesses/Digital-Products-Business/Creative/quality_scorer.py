"""
Content Quality Scoring Agent — scores content on 6 revenue-relevant dimensions.

Dimensions:
1. Hook Strength (1-10) — Does it stop the scroll?
2. Curiosity (1-10) — Does it make them want to know more?
3. Emotional Impact (1-10) — Does it evoke emotion?
4. Retention (1-10) — Will they watch/listen to the end?
5. Shareability (1-10) — Will they share it?
6. Purchase Intent (1-10) — Does it move them toward a purchase?

Each dimension has weighted sub-criteria. Composite score = weighted average.
"""
from __future__ import annotations

import json
import logging
import os
import sys
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger("quality_scorer")

# ── Scoring Dimensions ───────────────────────────────────────────────────

DIMENSIONS = {
    "hook_strength": {
        "label": "Hook Strength",
        "weight": 0.25,
        "description": "Does the opening grab attention and stop the scroll?",
        "sub_criteria": [
            ("attention_grab", "Grabs attention in first 3 seconds", 0.3),
            ("curiosity_gap", "Creates an information gap", 0.25),
            ("relevance", "Relevant to target audience pain point", 0.25),
            ("uniqueness", "Fresh angle or surprising claim", 0.2),
        ],
    },
    "curiosity": {
        "label": "Curiosity",
        "weight": 0.15,
        "description": "Does the content make them want to know more?",
        "sub_criteria": [
            ("information_gap", "Opens a question the content answers", 0.3),
            ("intrigue", "Generates 'tell me more' feeling", 0.25),
            ("specificity", "Uses specific, intriguing details", 0.25),
            ("hook_question", "Poses compelling unanswered question", 0.2),
        ],
    },
    "emotional_impact": {
        "label": "Emotional Impact",
        "weight": 0.15,
        "description": "Does it evoke emotion (urgency, relief, awe, fear, hope)?",
        "sub_criteria": [
            ("urgency", "Creates 'need to know now' feeling", 0.3),
            ("relief", "Promises relief from pain point", 0.25),
            ("awe", "Inspiring or impressive claim", 0.2),
            ("relatability", "Audience sees themselves in it", 0.25),
        ],
    },
    "retention": {
        "label": "Retention",
        "weight": 0.2,
        "description": "Will they watch/listen to the end?",
        "sub_criteria": [
            ("pacing", "Good pacing — no dead moments", 0.2),
            ("value_density", "High value-per-second ratio", 0.25),
            ("structure", "Clear progression with payoff", 0.2),
            ("visual_engagement", "Visual variety supports retention", 0.15),
            ("cta_alignment", "CTA feels earned, not forced", 0.2),
        ],
    },
    "shareability": {
        "label": "Shareability",
        "weight": 0.15,
        "description": "Will viewers share this with others?",
        "sub_criteria": [
            ("surprise", "Surprising/novel information", 0.25),
            ("practical_value", "High practical takeaway value", 0.3),
            ("identity_reinforcement", "Makes sharer look knowledgeable", 0.2),
            ("emotion_driven", "Emotional reaction drives share", 0.25),
        ],
    },
    "purchase_intent": {
        "label": "Purchase Intent",
        "weight": 0.1,
        "description": "Does the content build desire for a product/solution?",
        "sub_criteria": [
            ("problem_awareness", "Elevates pain point awareness", 0.2),
            ("solution_desire", "Makes solution seem necessary", 0.25),
            ("trust_building", "Builds authority and credibility", 0.25),
            ("cta_compulsion", "CTA creates genuine desire to act", 0.15),
            ("scarcity_urgency", "Appropriate urgency/limited availability", 0.15),
        ],
    },
}


@dataclass
class SubScore:
    key: str
    label: str
    score: float  # 1-10
    rationale: str = ""


@dataclass
class DimensionScore:
    key: str
    label: str
    score: float  # weighted composite 1-10
    weight: float
    sub_scores: dict[str, SubScore] = field(default_factory=dict)
    rationale: str = ""


@dataclass
class ContentScore:
    """Complete quality score for one piece of content."""

    content_id: str
    hook: str
    body: str
    cta: str
    platform: str
    topic: str

    dimensions: dict[str, DimensionScore] = field(default_factory=dict)
    composite_score: float = 0.0
    confidence: float = 0.0  # 0-1 how confident the model is
    recommendation: str = ""  # publish, revise, discard

    llm_provider: str = ""
    raw_llm_response: str = ""

    def to_dict(self) -> dict:
        return {
            "content_id": self.content_id,
            "hook": self.hook,
            "body": self.body[:100] + "..." if len(self.body) > 100 else self.body,
            "cta": self.cta,
            "platform": self.platform,
            "topic": self.topic,
            "dimensions": {k: asdict(v) for k, v in self.dimensions.items()},
            "composite_score": round(self.composite_score, 2),
            "confidence": round(self.confidence, 2),
            "recommendation": self.recommendation,
            "llm_provider": self.llm_provider,
        }


# ── LLM Scoring ──────────────────────────────────────────────────────────


def _build_scoring_prompt(hook: str, body: str, cta: str, platform: str, topic: str) -> str:
    """Build prompt for LLM-based content quality scoring."""
    return f"""You are a professional content quality analyst. Score this content on 6 dimensions.

Content to score:
- Topic: {topic}
- Platform: {platform}
- Hook: {hook}
- Body: {body[:500]}
- CTA: {cta}

For each dimension, score 1-10 (10 = best) AND provide a 1-sentence rationale:

1. **hook_strength** (weight 0.25) — Does the opening stop the scroll?
2. **curiosity** (weight 0.15) — Does it create an information gap?
3. **emotional_impact** (weight 0.15) — Does it evoke emotion?
4. **retention** (weight 0.20) — Will they watch to the end?
5. **shareability** (weight 0.15) — Will they share it?
6. **purchase_intent** (weight 0.10) — Does it move toward purchase?

Respond with ONLY valid JSON matching this schema:
{{
    "dimensions": {{
        "hook_strength": {{"score": 1-10, "rationale": "..."}},
        "curiosity": {{"score": 1-10, "rationale": "..."}},
        "emotional_impact": {{"score": 1-10, "rationale": "..."}},
        "retention": {{"score": 1-10, "rationale": "..."}},
        "shareability": {{"score": 1-10, "rationale": "..."}},
        "purchase_intent": {{"score": 1-10, "rationale": "..."}}
    }},
    "composite_score": 0.0,
    "confidence": 0.5,
    "recommendation": "publish|revise|discard"
}}

No markdown fences, no extra text, raw JSON only."""


def score_content(
    hook: str,
    body: str,
    cta: str,
    platform: str,
    topic: str,
    content_id: str = "",
    provider: str = "nvidia",
    fallback_to_heuristic: bool = True,
) -> ContentScore:
    """Score content quality using LLM, with heuristic fallback.

    Args:
        hook: The hook line
        body: The body text
        cta: Call to action
        platform: Target platform
        topic: Content topic
        content_id: Optional ID
        provider: LLM provider key ('nvidia', 'openrouter', 'gemini')
        fallback_to_heuristic: Use heuristic scoring if LLM unavailable

    Returns:
        ContentScore with all dimensions
    """
    result = ContentScore(
        content_id=content_id,
        hook=hook,
        body=body,
        cta=cta,
        platform=platform,
        topic=topic,
    )

    prompt = _build_scoring_prompt(hook, body, cta, platform, topic)
    llm_result = _call_llm_for_scoring(prompt, provider)

    if llm_result:
        try:
            data = json.loads(llm_result)
            dims = data.get("dimensions", {})

            for dim_key, dim_config in DIMENSIONS.items():
                dim_data = dims.get(dim_key, {})
                raw_score = float(dim_data.get("score", 5))
                rationale = dim_data.get("rationale", "")
                sub_scores = {}
                for sub_key, sub_label, sub_weight in dim_config["sub_criteria"]:
                    sub_scores[sub_key] = SubScore(
                        key=sub_key,
                        label=sub_label,
                        score=raw_score,  # Use dimension score as proxy
                        rationale="",
                    )
                result.dimensions[dim_key] = DimensionScore(
                    key=dim_key,
                    label=dim_config["label"],
                    score=raw_score,
                    weight=dim_config["weight"],
                    sub_scores=sub_scores,
                    rationale=rationale,
                )

            result.composite_score = float(data.get("composite_score", 0))
            result.confidence = float(data.get("confidence", 0.5))
            result.recommendation = data.get("recommendation", "revise")
            result.llm_provider = provider
            result.raw_llm_response = llm_result

        except (json.JSONDecodeError, ValueError, TypeError) as exc:
            logger.warning("Failed to parse LLM scoring response: %s", exc)
            if fallback_to_heuristic:
                _apply_heuristic_scores(result)

    elif fallback_to_heuristic:
        _apply_heuristic_scores(result)

    # Ensure composite score is calculated if LLM didn't provide it
    if not result.composite_score and not result.dimensions:
        _apply_heuristic_scores(result)

    if not result.composite_score and result.dimensions:
        result.composite_score = sum(
            d.score * d.weight for d in result.dimensions.values()
        )

    return result


def _call_llm_for_scoring(prompt: str, provider: str = "nvidia") -> str | None:
    """Call LLM provider to score content.

    Uses task-based model routing so each provider gets a compatible model.
    Falls back to default models if the specified provider fails.
    """
    try:
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "Creative"))
        from provider import call_llm_for_task, call_llm
    except ImportError:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        try:
            from provider import call_llm_for_task, call_llm
        except ImportError:
            logger.error("provider.py not found — cannot call LLM")
            return None

    # Use task routing so each provider picks its own model
    return call_llm_for_task(prompt=prompt, task="strategy", max_retries=2)


def _apply_heuristic_scores(result: ContentScore) -> None:
    """Apply heuristic scoring when LLM is unavailable."""
    hook = result.hook.lower()
    body = result.body.lower()
    cta = result.cta.lower()

    # Heuristic: keyword-based scoring
    hook_strong_words = ["you", "your", "secret", "stop", "never", "how", "why", "number", "seconds", "minutes"]
    emotional_words = ["anxiety", "stress", "panic", "calm", "relief", "peace", "fear", "hope", "struggle", "pain"]
    share_words = ["share", "tag", "send", "friend", "someone", "they", "them"]
    purchase_words = ["get", "start", "join", "access", "download", "program", "course", "guide", "tool"]

    hook_strength = _score_word_match(hook, hook_strong_words, 7, 4)
    curiosity = 5 + (2 if "?" in hook else 0) + (1 if "..." in hook or "—" in hook else 0)
    emotional_impact = _score_word_match(hook + " " + body, emotional_words, 8, 4)
    retention = _score_content_length(body, result.platform)
    shareability = _score_word_match(body + " " + cta, share_words, 7, 3) + (1 if result.platform in ("tiktok", "instagram") else 0)
    purchase_intent = _score_word_match(cta + " " + body, purchase_words, 8, 2)

    for dim_key, dim_config in DIMENSIONS.items():
        score_map = {
            "hook_strength": min(10, hook_strength),
            "curiosity": min(10, curiosity),
            "emotional_impact": min(10, emotional_impact),
            "retention": min(10, retention),
            "shareability": min(10, shareability),
            "purchase_intent": min(10, purchase_intent),
        }
        score = score_map.get(dim_key, 5)
        sub_scores = {}
        for sub_key, sub_label, sub_weight in dim_config["sub_criteria"]:
            sub_scores[sub_key] = SubScore(
                key=sub_key, label=sub_label, score=score, rationale="heuristic"
            )
        result.dimensions[dim_key] = DimensionScore(
            key=dim_key,
            label=dim_config["label"],
            score=score,
            weight=dim_config["weight"],
            sub_scores=sub_scores,
            rationale="heuristic score",
        )

    result.composite_score = sum(
        d.score * d.weight for d in result.dimensions.values()
    )
    result.confidence = 0.4
    result.recommendation = "publish" if result.composite_score >= 6.5 else "revise" if result.composite_score >= 4.5 else "discard"
    result.llm_provider = "heuristic"


def _score_word_match(text: str, words: list[str], high: int, low: int) -> int:
    """Score content based on keyword presence."""
    matches = sum(1 for w in words if w in text)
    if matches >= 4:
        return high
    elif matches >= 2:
        return (high + low) // 2
    else:
        return low


def _score_content_length(body: str, platform: str) -> float:
    """Score retention based on content length matching platform norms."""
    word_count = len(body.split())
    targets = {"tiktok": (60, 120), "youtube_short": (80, 180), "instagram": (80, 200), "pinterest": (40, 100)}
    target = targets.get(platform, (60, 150))
    if target[0] <= word_count <= target[1]:
        return 8
    elif word_count > target[1]:
        return 6  # Too long — may lose retention
    else:
        return 5  # Too short


def batch_score_content(
    items: list[dict[str, Any]],
    provider: str = "nvidia",
) -> list[ContentScore]:
    """Score multiple content items.

    Args:
        items: List of dicts with hook, body, cta, platform, topic keys
        provider: LLM provider

    Returns:
        List of ContentScore results
    """
    results = []
    for i, item in enumerate(items):
        result = score_content(
            hook=item.get("hook", ""),
            body=item.get("body", ""),
            cta=item.get("cta", ""),
            platform=item.get("platform", "tiktok"),
            topic=item.get("topic", ""),
            content_id=item.get("content_id", f"item_{i}"),
            provider=provider,
        )
        results.append(result)
    return results


# ── Analysis & Ranking ───────────────────────────────────────────────────


def rank_by_score(results: list[ContentScore], top_n: int = 10) -> list[ContentScore]:
    """Rank content by composite score descending."""
    return sorted(results, key=lambda r: r.composite_score, reverse=True)[:top_n]


def best_hooks(results: list[ContentScore], top_n: int = 5) -> list[ContentScore]:
    """Best hooks by hook_strength dimension."""
    return sorted(
        [r for r in results if "hook_strength" in r.dimensions],
        key=lambda r: r.dimensions["hook_strength"].score,
        reverse=True,
    )[:top_n]


def best_by_dimension(
    results: list[ContentScore], dimension: str, top_n: int = 5
) -> list[ContentScore]:
    """Best content by specific dimension."""
    return sorted(
        [r for r in results if dimension in r.dimensions],
        key=lambda r: r.dimensions[dimension].score,
        reverse=True,
    )[:top_n]


def publish_recommendations(
    results: list[ContentScore], min_score: float = 6.5
) -> list[ContentScore]:
    """Get content recommended for publication."""
    return [r for r in results if r.composite_score >= min_score]


# ── CLI ──────────────────────────────────────────────────────────────────


def main():
    """Score content from stdin or file."""
    import argparse

    parser = argparse.ArgumentParser(description="Content Quality Scoring Agent")
    parser.add_argument("--input", type=str, help="JSON file with content items")
    parser.add_argument("--provider", type=str, default="nvidia", choices=["nvidia", "openrouter", "gemini", "heuristic"])
    parser.add_argument("--top", type=int, default=10, help="Show top N results")
    parser.add_argument("--output", type=str, help="Save results to JSON file")

    args = parser.parse_args()

    if args.input:
        with open(args.input) as f:
            items = json.load(f)
        if isinstance(items, dict) and "items" in items:
            items = items["items"]
    else:
        # Example items
        items = [
            {"hook": "Stop panic attacks in 5 seconds with this Navy SEAL trick", "body": "The physiological sigh is a breathing pattern that instantly calms your nervous system. Double inhale through nose, long exhale through mouth. Do it 3 times.", "cta": "Save this for your next panic moment. Follow for more science-backed calm.", "platform": "tiktok", "topic": "Physiological Sigh"},
            {"hook": "Your vagus nerve is the OFF switch for anxiety", "body": "Most people don't know they have a biological off switch for stress. The vagus nerve runs from your brainstem to your abdomen, and when activated, it triggers your parasympathetic nervous system.", "cta": "Download our free nervous system regulation guide to learn more techniques.", "platform": "instagram", "topic": "Vagus Nerve"},
        ]

    print(f"Scoring {len(items)} content items...")
    results = batch_score_content(items, provider=args.provider)

    print(f"\nResults ({len(results)} items scored):")
    for r in rank_by_score(results, args.top):
        print(f"\n  [{r.composite_score:.1f}/10] {r.hook[:60]}...")
        for dk, dv in r.dimensions.items():
            print(f"    {dv.label}: {dv.score:.1f}/10 ({dv.rationale[:60] if dv.rationale else 'no rationale'})")
        print(f"    Recommendation: {r.recommendation}")

    if args.output:
        output_data = {
            "results": [r.to_dict() for r in results],
            "top_hooks": [r.to_dict() for r in best_hooks(results)],
            "publish_recommendations": [r.to_dict() for r in publish_recommendations(results)],
        }
        with open(args.output, "w") as f:
            json.dump(output_data, f, indent=2)
        print(f"\nResults saved: {args.output}")


if __name__ == "__main__":
    main()
