"""
Visual Director Agent — automatically selects the optimal visual format for a
piece of content based on topic, audience, and platform.

Scoring is done via LLM or heuristic fallback across 7 visual formats:
  - talking_head: Presenter speaks directly to camera
  - ai_avatar: AI-generated avatar presents the content
  - motion_graphics: Animated text, icons, and diagrams
  - animation: Full 2D/3D animated explainer
  - b_roll: Primary footage overlaid with supporting footage
  - infographic: Data visualization and information design
  - storytelling: Narrative-driven mini-documentary style

Usage:
    from .visual_director import recommend_visual_format

    recommendation = recommend_visual_format(
        topic="Physiological Sigh",
        platform="tiktok",
        audience="anxious professionals",
        content_type="educational",
    )
    print(recommendation["format"])  # e.g. "motion_graphics"
    print(recommendation["rationale"])  # Explanation
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent))
from provider import call_llm_for_task

logger = logging.getLogger(__name__)


# ── Visual Formats ──────────────────────────────────────────────────────

VISUAL_FORMATS = {
    "talking_head": {
        "description": "Presenter speaks directly to camera. Best for authority and personal connection.",
        "strengths": ["authority", "trust", "personal connection", "low production cost"],
        "weaknesses": ["lower retention without strong scripting", "requires on-camera personality"],
        "best_for": ["educational", "thought_leadership", "personal_story", "expert_advice"],
        "platform_fit": {"tiktok": 7, "youtube_short": 8, "instagram": 8, "youtube_longform": 10, "linkedin": 9, "pinterest": 3},
        "avg_cpm": 8.50,
        "production_time_hours": 2,
        "equipment_needed": ["camera", "lighting", "microphone"],
    },
    "ai_avatar": {
        "description": "AI-generated avatar presents content. Scales without needing human talent.",
        "strengths": ["scalable", "consistent output", "no talent needed", "multilingual"],
        "weaknesses": ["lower trust/connection", "can feel artificial", "avatar quality varies"],
        "best_for": ["educational", "how_to", "faq", "faceless_channels"],
        "platform_fit": {"tiktok": 6, "youtube_short": 7, "instagram": 5, "youtube_longform": 4, "linkedin": 4, "pinterest": 3},
        "avg_cpm": 6.00,
        "production_time_hours": 1,
        "equipment_needed": ["kie.ai account", "reference image"],
    },
    "motion_graphics": {
        "description": "Animated text, icons, diagrams and visual explanations. High information density.",
        "strengths": ["high retention", "explains complex topics visually", "shareable"],
        "weaknesses": ["requires animation skills", "longer production time", "can feel generic"],
        "best_for": ["educational", "explainer", "data_driven", "comparison"],
        "platform_fit": {"tiktok": 9, "youtube_short": 9, "instagram": 8, "youtube_longform": 7, "linkedin": 6, "pinterest": 5},
        "avg_cpm": 10.00,
        "production_time_hours": 6,
        "equipment_needed": ["after effects", "or motion software", "icons/assets"],
    },
    "animation": {
        "description": "Full 2D/3D animated explainer. Highest engagement but most expensive.",
        "strengths": ["highest engagement", "explains anything", "highly shareable", "timeless"],
        "weaknesses": ["expensive", "slow production", "requires specialist skills"],
        "best_for": ["explainer", "storytelling", "product_demo", "metaphor_driven"],
        "platform_fit": {"tiktok": 8, "youtube_short": 9, "instagram": 7, "youtube_longform": 9, "linkedin": 5, "pinterest": 4},
        "avg_cpm": 12.00,
        "production_time_hours": 40,
        "equipment_needed": ["animation software", "voiceover artist"],
    },
    "b_roll": {
        "description": "Voiceover with supporting footage layered over primary content. Standard documentary style.",
        "strengths": ["versatile", "visually engaging", "good retention", "moderate cost"],
        "weaknesses": ["needs good footage library", "can be time-consuming to source clips"],
        "best_for": ["educational", "documentary", "review", "travel", "lifestyle"],
        "platform_fit": {"tiktok": 8, "youtube_short": 7, "instagram": 8, "youtube_longform": 9, "linkedin": 5, "pinterest": 6},
        "avg_cpm": 7.00,
        "production_time_hours": 4,
        "equipment_needed": ["footage library", "video editor"],
    },
    "infographic": {
        "description": "Data visualization and information design. Best for statistics and comparisons.",
        "strengths": ["high information density", "shareable", "authoritative", "evergreen"],
        "weaknesses": ["can be dry without narrative", "limited emotional connection"],
        "best_for": ["data_driven", "comparison", "research", "tips", "list"],
        "platform_fit": {"tiktok": 7, "youtube_short": 6, "instagram": 9, "youtube_longform": 5, "linkedin": 8, "pinterest": 10},
        "avg_cpm": 9.00,
        "production_time_hours": 5,
        "equipment_needed": ["design software", "data", "templates"],
    },
    "storytelling": {
        "description": "Narrative-driven mini-documentary style. Personal stories, case studies, transformations.",
        "strengths": ["highest emotional connection", "memorable", "high shareability"],
        "weaknesses": ["needs compelling story", "longer format", "harder to script"],
        "best_for": ["personal_transformation", "case_study", "journey", "behind_the_scenes"],
        "platform_fit": {"tiktok": 9, "youtube_short": 8, "instagram": 9, "youtube_longform": 10, "linkedin": 7, "pinterest": 4},
        "avg_cpm": 8.00,
        "production_time_hours": 8,
        "equipment_needed": ["camera", "editing software", "subject"],
    },
}

CONTENT_TYPE_SCORES = {
    "educational": {"talking_head": 8, "ai_avatar": 7, "motion_graphics": 10, "animation": 8, "b_roll": 7, "infographic": 9, "storytelling": 6},
    "entertainment": {"talking_head": 7, "ai_avatar": 4, "motion_graphics": 8, "animation": 9, "b_roll": 8, "infographic": 3, "storytelling": 9},
    "thought_leadership": {"talking_head": 10, "ai_avatar": 3, "motion_graphics": 5, "animation": 4, "b_roll": 5, "infographic": 6, "storytelling": 8},
    "how_to": {"talking_head": 8, "ai_avatar": 8, "motion_graphics": 9, "animation": 7, "b_roll": 9, "infographic": 7, "storytelling": 4},
    "personal_story": {"talking_head": 10, "ai_avatar": 2, "motion_graphics": 3, "animation": 5, "b_roll": 7, "infographic": 2, "storytelling": 10},
    "product_demo": {"talking_head": 7, "ai_avatar": 5, "motion_graphics": 8, "animation": 9, "b_roll": 8, "infographic": 6, "storytelling": 5},
    "data_driven": {"talking_head": 5, "ai_avatar": 4, "motion_graphics": 9, "animation": 7, "b_roll": 4, "infographic": 10, "storytelling": 4},
    "comparison": {"talking_head": 6, "ai_avatar": 5, "motion_graphics": 9, "animation": 7, "b_roll": 5, "infographic": 10, "storytelling": 5},
}


def recommend_visual_format(
    topic: str,
    platform: str = "tiktok",
    audience: str = "",
    content_type: str = "educational",
    budget_level: str = "moderate",
) -> dict[str, Any]:
    """Recommend the optimal visual format for a piece of content.

    Args:
        topic: Content topic
        platform: Target platform
        audience: Target audience description
        content_type: Type of content (educational, entertainment, etc.)
        budget_level: low, moderate, high

    Returns:
        Dict with recommended format, alternatives, rationale, and production specs
    """
    # First try LLM-based recommendation
    prompt = _build_recommendation_prompt(topic, platform, audience, content_type, budget_level)
    raw = call_llm_for_task(
        prompt=prompt,
        task="strategy",
        temperature=0.3,
        max_tokens=2048,
    )

    if raw:
        parsed = _parse_recommendation(raw)
        if parsed:
            return parsed

    # Fallback: scoring-based recommendation
    return _heuristic_recommend(topic, platform, audience, content_type, budget_level)


def _build_recommendation_prompt(
    topic: str, platform: str, audience: str, content_type: str, budget_level: str
) -> str:
    format_descriptions = "\n".join(
        f"- {name}: {info['description']} (best for: {', '.join(info['best_for'])})"
        for name, info in VISUAL_FORMATS.items()
    )

    return f"""# Visual Format Recommendation Task

Topic: {topic}
Platform: {platform}
Target Audience: {audience or 'General'}
Content Type: {content_type}
Budget Level: {budget_level}

## Available Visual Formats
{format_descriptions}

## Task
Recommend the single best visual format for this content. Consider:
1. Platform-specific performance (what works on {platform})
2. Content type suitability (what's best for {content_type} content)
3. Audience expectations ({audience or 'general audience'})
4. Budget constraints ({budget_level})
5. Production timeline

## Output Format
Return a JSON object:
{{
    "format": "motion_graphics",
    "rationale": "2-3 sentence explanation of why this format was chosen",
    "platform_fit_score": 9,
    "content_type_score": 10,
    "confidence": "high",
    "alternative_formats": ["b_roll", "talking_head"],
    "production_notes": "Key production requirements and timeline notes",
    "estimated_hours": 6,
    "equipment_needed": ["list", "of", "equipment"]
}}

CRITICAL: Valid JSON only. No markdown fences, no extra text.
Choose from these exact format names: {', '.join(VISUAL_FORMATS.keys())}.
Score platform_fit_score and content_type_score 1-10, confidence as 'low'/'medium'/'high'."""


def _parse_recommendation(raw: str) -> Optional[dict[str, Any]]:
    text = raw.strip()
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
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
        else:
            return None

    if not isinstance(data, dict) or "format" not in data:
        return None

    fmt = data["format"]
    if fmt not in VISUAL_FORMATS:
        logger.warning("LLM returned unknown format '%s'", fmt)
        return None

    return {
        **data,
        "format_info": VISUAL_FORMATS.get(fmt, {}),
        "llm_generated": True,
    }


def _heuristic_recommend(
    topic: str, platform: str, audience: str, content_type: str, budget_level: str
) -> dict[str, Any]:
    """Score all formats and return the highest-ranked."""
    budget_multipliers = {"low": 0.5, "moderate": 1.0, "high": 2.0}
    bm = budget_multipliers.get(budget_level, 1.0)

    content_scores = CONTENT_TYPE_SCORES.get(content_type, CONTENT_TYPE_SCORES["educational"])

    scored = []
    for fmt_name, fmt_info in VISUAL_FORMATS.items():
        pf = fmt_info["platform_fit"].get(platform, 5)
        ct = content_scores.get(fmt_name, 5)

        # Budget penalty: if estimated hours * $50 > budget allowance
        time_cost = fmt_info["production_time_hours"] * 50
        budget_penalty = 0
        if bm < 1.0 and time_cost > 200 * bm:
            budget_penalty = 1
        if bm >= 2.0 and time_cost < 100:
            budget_penalty = -1  # Bonus for high budget

        composite = round(pf * 0.4 + ct * 0.4 - budget_penalty * 0.2, 1)
        scored.append((composite, fmt_name, pf, ct))

    scored.sort(key=lambda x: x[0], reverse=True)
    best = scored[0]

    return {
        "format": best[1],
        "format_info": VISUAL_FORMATS[best[1]],
        "platform_fit_score": best[2],
        "content_type_score": best[3],
        "composite_score": best[0],
        "confidence": "medium",
        "alternative_formats": [s[1] for s in scored[1:4]],
        "rationale": f"Format '{best[1]}' scores highest for {content_type} content on {platform} "
                     f"with {budget_level} budget.",
        "production_notes": f"Estimated {VISUAL_FORMATS[best[1]]['production_time_hours']} hours of production time.",
        "estimated_hours": VISUAL_FORMATS[best[1]]["production_time_hours"],
        "equipment_needed": VISUAL_FORMATS[best[1]]["equipment_needed"],
        "llm_generated": False,
    }


def score_all_formats(
    topic: str, platform: str, content_type: str
) -> list[dict[str, Any]]:
    """Score all visual formats for a given topic + platform + content type."""
    content_scores = CONTENT_TYPE_SCORES.get(content_type, CONTENT_TYPE_SCORES["educational"])
    results = []
    for name, info in VISUAL_FORMATS.items():
        pf = info["platform_fit"].get(platform, 5)
        ct = content_scores.get(name, 5)
        composite = round(pf * 0.4 + ct * 0.4, 1)
        results.append({
            "format": name,
            "platform_fit": pf,
            "content_type_fit": ct,
            "composite_score": composite,
            "description": info["description"],
            "production_time_hours": info["production_time_hours"],
        })
    results.sort(key=lambda x: x["composite_score"], reverse=True)
    return results


# ── CLI ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    import sys

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh"
    platform = sys.argv[2] if len(sys.argv) > 2 else "tiktok"
    content_type = sys.argv[3] if len(sys.argv) > 3 else "educational"
    audience = sys.argv[4] if len(sys.argv) > 4 else ""
    budget = sys.argv[5] if len(sys.argv) > 5 else "moderate"

    rec = recommend_visual_format(topic, platform, audience, content_type, budget)
    scores = score_all_formats(topic, platform, content_type)

    print("\n" + "=" * 60)
    print("VISUAL DIRECTOR — Format Recommendation")
    print("=" * 60)
    print(f"Topic:       {topic}")
    print(f"Platform:    {platform}")
    print(f"Content:     {content_type}")
    print(f"Budget:      {budget}")
    print(f"LLM:         {rec.get('llm_generated', False)}")
    print()
    print(f"RECOMMENDED: {rec['format'].replace('_', ' ').title()}")
    print(f"  Platform fit:      {rec.get('platform_fit_score', 'N/A')}/10")
    print(f"  Content type fit:  {rec.get('content_type_score', 'N/A')}/10")
    print(f"  Confidence:        {rec.get('confidence', 'medium')}")
    rationale = rec.get('rationale', '').encode('ascii', 'replace').decode('ascii')
    print(f"  Rationale:         {rationale}")
    print(f"  Est. hours:        {rec.get('estimated_hours', 'N/A')}")
    print(f"  Equipment:         {', '.join(rec.get('equipment_needed', []))}")
    if rec.get('alternative_formats'):
        alts = [f.replace('_', ' ').title() for f in rec['alternative_formats']]
        print(f"  Alternatives:      {', '.join(alts)}")
    print()
    print("FORMAT SCORING:")
    for s in scores:
        name = s['format'].replace('_', ' ').title()
        bar = "=" * max(1, int(s['composite_score']))
        print(f"  {s['composite_score']:4.1f}/10  {name:25s} [{bar}]")
