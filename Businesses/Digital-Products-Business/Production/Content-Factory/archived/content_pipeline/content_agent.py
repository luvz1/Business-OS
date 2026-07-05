"""
Content Agent — Step 3 of the content pipeline.

Takes the ResearchBrief (from research_brief_builder.py) and brand_style.json,
and produces a ContentBrief with per-platform strategic plans.

Two paths:
  1. LLM path — uses OpenRouter/Gemini via generator.py to produce
     a rich, brand-aligned ContentBrief
  2. Rule-based fallback — derives a valid ContentBrief from available
     data when no LLM is available

Always returns a valid ContentBrief.
"""

from __future__ import annotations

import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Optional

from content_pipeline.schema import (
    ContentBrief,
    PlatformContentPlan,
    ResearchBrief,
    PipelineStep,
)

# ── Extend sys.path for hyphenated directory imports ──────────────────
# Generator.py lives in Agents/Content-Agent/modules/ — the hyphen makes
# it unimportable via dotted path, so we resolve and insert it manually.
_CONTENT_AGENT_MODULES = (
    Path(__file__).resolve().parent.parent.parent.parent
    / "Agents" / "Content-Agent" / "modules"
)
if str(_CONTENT_AGENT_MODULES) not in sys.path:
    sys.path.insert(0, str(_CONTENT_AGENT_MODULES))

logger = logging.getLogger("content_pipeline.content_agent")

# ── Paths ─────────────────────────────────────────────────────────────

BRAND_STYLE_PATH = Path(__file__).resolve().parent.parent / "brand_style.json"
CONTENT_POOL_DIR = Path(__file__).resolve().parent.parent / "content_pool"


def build_content_brief(
    research_brief: ResearchBrief,
    topic: str,
    platforms: Optional[list[str]] = None,
    use_llm: Optional[bool] = None,
) -> ContentBrief:
    """Build a strategic ContentBrief from research + brand identity.

    Args:
        research_brief: ResearchBrief from the research stage.
        topic: Content topic.
        platforms: Target platforms (defaults from research or brand defaults).
        use_llm: Force LLM or rule-based path. None = auto (LLM if key available).

    Returns:
        ContentBrief with per-platform strategic plans.
    """
    logger.info("Building content brief for topic: %s", topic)

    # Load brand style
    brand = _load_brand_style()

    # Determine target platforms
    target_platforms = platforms or research_brief.target_platforms or _default_platforms()

    # Decide path
    if use_llm is None:
        use_llm = bool(os.environ.get("OPENROUTER_API_KEY") or os.environ.get("GEMINI_API_KEY"))

    if use_llm:
        brief = _llm_content_brief(research_brief, brand, topic, target_platforms)
        if brief:
            logger.info("LLM content brief generated successfully")
            return brief
        logger.warning("LLM content brief failed, falling back to rule-based")

    return _rule_content_brief(research_brief, brand, topic, target_platforms)


def _load_brand_style() -> dict[str, Any]:
    """Load brand_style.json, returning empty dict if unavailable."""
    if not BRAND_STYLE_PATH.exists():
        logger.warning("brand_style.json not found at %s", BRAND_STYLE_PATH)
        return {}
    try:
        return json.loads(BRAND_STYLE_PATH.read_text(encoding="utf-8"))
    except Exception as exc:
        logger.warning("Failed to load brand_style.json: %s", exc)
        return {}


def _default_platforms() -> list[str]:
    """Default platform list when no research data is available."""
    return ["tiktok", "instagram", "pinterest", "reddit", "bluesky", "medium"]


# ── LLM Path ──────────────────────────────────────────────────────────


def _llm_content_brief(
    research_brief: ResearchBrief,
    brand: dict[str, Any],
    topic: str,
    platforms: list[str],
) -> Optional[ContentBrief]:
    """Use LLM to generate a strategic ContentBrief."""
    from generator import call_llm

    prompt = _build_llm_prompt(research_brief, brand, topic, platforms)
    raw = call_llm(prompt, max_retries=2)
    if not raw:
        return None

    return _parse_llm_response(raw, topic, platforms)


def _build_llm_prompt(
    research_brief: ResearchBrief,
    brand: dict[str, Any],
    topic: str,
    platforms: list[str],
) -> str:
    """Build the LLM prompt for the Content Agent.

    Feeds the LLM with:
      - Brand identity (voice, tone, values, hook templates, CTA patterns)
      - Audience intelligence (pain points, language, profile)
      - Evidence claims and competitor gaps
      - Target platforms list

    Returns a prompt that asks for structured ContentBrief JSON.
    """
    brand_voice = brand.get("voice", {})
    content_style = brand.get("content_style", {})
    platform_adaptations = brand.get("platform_adaptations", {})

    sections = [
        "# Role",
        "You are a senior content strategist for The Calm Mind Blueprint, a science-backed anxiety relief brand.",
        "",
        "# Your Task",
        f"Create a strategic ContentBrief for the topic: **{topic}**",
        "",
        "You will produce a JSON object with:",
        "- core_message: One sentence capturing the essential insight",
        "- target_audience: Who this content is for",
        "- target_emotion: The feeling the content should evoke",
        "- core_angle: The strategic narrative angle",
        "- hook_direction: 'curiosity', 'problem', 'authority', 'urgency', or 'relatability'",
        "- cta_strategy: 'top_of_funnel', 'middle_of_funnel', 'bottom_of_funnel', or 'engagement'",
        "- platform_plans: array of objects, one per platform",
        "  Each platform plan has: platform, content_type, hook_direction, tone,",
        "  cta_strategy, angle, key_points (list of 3-5), media_type",
        "- evidence_to_use: list of the most compelling evidence quotes",
        "- keyword_targets: list of 5-10 SEO keywords",
        "",
        "Return ONLY valid JSON — no markdown fences, no commentary.",
        "",
    ]

    # Brand voice section
    if brand_voice:
        sections.append("# Brand Voice")
        sections.append(f"Personality: {brand_voice.get('personality', '')}")
        sections.append("Qualities: " + ", ".join(brand_voice.get("qualities", [])))
        sections.append("Core Values: " + "; ".join(brand_voice.get("core_values", [])))
        sections.append("Do: " + "; ".join(brand_voice.get("do", [])))
        sections.append("Don't: " + "; ".join(brand_voice.get("dont", [])))

        tone_matrix = brand_voice.get("tone_matrix", {})
        if tone_matrix:
            sections.append("")
            sections.append("# Tone Reference")
            for tone_name, tone_data in tone_matrix.items():
                if isinstance(tone_data, dict):
                    sections.append(f"- {tone_name}: {tone_data.get('tone', '')} — \"{tone_data.get('voice_example', '')}\"")

    # Content style section
    if content_style:
        sections.append("")
        sections.append("# Content Patterns")
        hook_templates = content_style.get("hook_templates", [])
        if hook_templates:
            sections.append("Hook templates (adapt to topic):")
            for ht in hook_templates:
                sections.append(f"- {ht}")

        cta_patterns = content_style.get("cta_patterns", {})
        if cta_patterns:
            sections.append("CTA patterns:")
            for name, text in cta_patterns.items():
                sections.append(f"- {name}: {text}")

        word_bank = content_style.get("word_bank", {})
        if word_bank:
            preferred = word_bank.get("preferred", [])
            avoid = word_bank.get("avoid", [])
            if preferred:
                sections.append(f"Preferred words: {', '.join(preferred)}")
            if avoid:
                sections.append(f"Avoid words: {', '.join(avoid)}")

    # Audience section from research
    sections.append("")
    sections.append("# Audience Intelligence")
    if research_brief.audience_profile:
        sections.append(f"Profile: {research_brief.audience_profile}")
    if research_brief.pain_points:
        sections.append("Pain points:")
        for pp in research_brief.pain_points[:5]:
            sections.append(f"- {pp}")
    if research_brief.audience_language:
        sections.append("Audience language patterns:")
        for al in research_brief.audience_language[:5]:
            sections.append(f"- \"{al}\"")

    # Evidence section
    if research_brief.evidence_claims:
        sections.append("")
        sections.append("# Evidence Claims")
        for ec in research_brief.evidence_claims[:5]:
            quote = ec.get("quote", "")[:150]
            theme = ec.get("theme", "")
            sections.append(f"- [{theme}] {quote}")

    # Competitor gaps
    if research_brief.content_gaps:
        sections.append("")
        sections.append("# Competitive Gaps to Exploit")
        for cg in research_brief.content_gaps[:3]:
            sections.append(f"- {cg}")

    # Intelligence headlines
    if research_brief.intel_headlines:
        sections.append("")
        sections.append("# Current Intelligence / Trends")
        for h in research_brief.intel_headlines[:3]:
            sections.append(f"- {h}")

    # Platform adaptations
    sections.append("")
    sections.append("# Target Platforms")
    for p in platforms:
        adaptation = platform_adaptations.get(p, {})
        if adaptation:
            fmt = adaptation.get("format", "")
            tone = adaptation.get("tone", "")
            cta = adaptation.get("cta_style", "")
            sections.append(f"\n## {p}")
            if fmt:
                sections.append(f"Format: {fmt}")
            if tone:
                sections.append(f"Tone: {tone}")
            if cta:
                sections.append(f"CTA style: {cta}")

    # Output format
    sections.append("")
    sections.append("# Output Format")
    sections.append("```json")
    sections.append("""{
  "core_message": "...",
  "target_audience": "...",
  "target_emotion": "...",
  "core_angle": "...",
  "hook_direction": "...",
  "cta_strategy": "...",
  "platform_plans": [
    {
      "platform": "tiktok",
      "content_type": "video",
      "hook_direction": "curiosity",
      "tone": "...",
      "cta_strategy": "...",
      "angle": "...",
      "key_points": ["...", "..."],
      "media_type": "video"
    }
  ],
  "evidence_to_use": ["..."],
  "keyword_targets": ["..."]
}""")
    sections.append("```")
    sections.append("")
    sections.append("CRITICAL: Return ONLY valid JSON. No markdown fences, no extra text.")

    return "\n".join(sections)


def _parse_llm_response(
    raw: str, topic: str, platforms: list[str]
) -> Optional[ContentBrief]:
    """Parse LLM response into ContentBrief."""
    # Remove markdown fences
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
        import re
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError:
                logger.error("Failed to parse LLM response as JSON")
                return None
        else:
            logger.error("No JSON object found in LLM response")
            return None

    # Build PlatformContentPlans
    plans_raw = data.get("platform_plans", [])
    plans = []
    for pr in plans_raw:
        plans.append(PlatformContentPlan(
            platform=pr.get("platform", ""),
            content_type=pr.get("content_type", "post"),
            hook_direction=pr.get("hook_direction", "curiosity"),
            tone=pr.get("tone", ""),
            cta_strategy=pr.get("cta_strategy", "top_of_funnel"),
            angle=pr.get("angle", ""),
            key_points=pr.get("key_points", []),
            media_type=pr.get("media_type", "text"),
        ))

    # Ensure all requested platforms have a plan
    # (LLM may skip some — fill them in with defaults)
    existing = {p.platform for p in plans}
    for p in platforms:
        if p not in existing:
            plans.append(_default_platform_plan(p))

    return ContentBrief(
        topic=topic,
        core_message=data.get("core_message", f"Content about {topic}"),
        target_audience=data.get("target_audience", ""),
        target_emotion=data.get("target_emotion", "calm"),
        core_angle=data.get("core_angle", ""),
        hook_direction=data.get("hook_direction", "curiosity"),
        cta_strategy=data.get("cta_strategy", "top_of_funnel"),
        platform_plans=plans,
        evidence_to_use=data.get("evidence_to_use", []),
        keyword_targets=data.get("keyword_targets", []),
        llm_used=True,
    )


# ── Rule-Based Fallback Path ──────────────────────────────────────────


def _rule_content_brief(
    research_brief: ResearchBrief,
    brand: dict[str, Any],
    topic: str,
    platforms: list[str],
) -> ContentBrief:
    """Derive a valid ContentBrief from data without LLM calls."""
    voice = brand.get("voice", {})
    content_style = brand.get("content_style", {})
    platform_adaptations = brand.get("platform_adaptations", {})

    # Core message from research or brand tagline
    brand_info = brand.get("brand", {})
    core_message = f"Learn how {topic} can help with anxiety relief."
    if research_brief.audience_profile:
        core_message = f"{topic} — {research_brief.audience_profile[:100]}"

    # Build audience from research
    target_audience = research_brief.audience_profile or "Adults seeking science-backed anxiety relief"

    # Core angle from first competitor gap or first suggested angle
    core_angle = ""
    if research_brief.content_gaps:
        core_angle = research_brief.content_gaps[0]
    elif research_brief.suggested_angles:
        core_angle = research_brief.suggested_angles[0]
    else:
        core_angle = f"Science-backed {topic} techniques for immediate anxiety relief"

    # Per-platform plans
    plans = []
    for p in platforms:
        adaptation = platform_adaptations.get(p, {})

        # Determine tone from brand
        default_tone = "educational"
        if p in ("tiktok",):
            default_tone = "direct, urgent"
        elif p in ("bluesky", "reddit"):
            default_tone = "conversational"
        elif p in ("medium", "youtube_longform"):
            default_tone = "authoritative, narrative"

        # Determine content type
        media_type = "text"
        if adaptation.get("format", "").startswith("9:16"):
            media_type = "video"
        elif adaptation.get("format", "").startswith("16:"):
            media_type = "video"
        elif adaptation.get("format", "").startswith("2:3"):
            media_type = "image"

        # Key points from evidence
        key_points = []
        for ec in research_brief.evidence_claims[:5]:
            snippet = ec.get("snippet", ec.get("quote", ""))[:120]
            if snippet:
                key_points.append(snippet)
        if not key_points:
            key_points = [f"Science-backed {topic} technique", f"Practical application for daily life"]

        plans.append(_default_platform_plan(p, tone=default_tone, media_type=media_type, key_points=key_points))

    brief = ContentBrief(
        topic=topic,
        core_message=core_message,
        target_audience=target_audience,
        target_emotion="calm",
        core_angle=core_angle,
        hook_direction="curiosity" if len(plans) > 1 else "problem",
        cta_strategy="top_of_funnel",
        platform_plans=plans,
        evidence_to_use=[c.get("quote", "")[:200] for c in research_brief.evidence_claims[:3]],
        keyword_targets=research_brief.keyword_targets or [topic, "anxiety relief", "nervous system regulation"],
        llm_used=False,
    )

    return brief


def _default_platform_plan(
    platform: str,
    tone: str = "educational",
    media_type: str = "text",
    key_points: Optional[list[str]] = None,
) -> PlatformContentPlan:
    """Create a sensible default PlatformContentPlan for any platform."""
    ctas = {
        "tiktok": "Save for later. Follow @thecalmmindz for more.",
        "instagram": "Save this post. Link in bio for the full guide.",
        "pinterest": "Save this pin to your anxiety toolkit board.",
        "reddit": "Hope this helps. What techniques work for you?",
        "bluesky": "What's your experience with this?",
        "medium": "Read the full article at the link below.",
        "quora": "I hope this explanation helps.",
    }

    hooks = {
        "tiktok": "curiosity",
        "instagram": "problem",
        "pinterest": "problem",
        "reddit": "relatability",
        "bluesky": "curiosity",
        "medium": "authority",
        "quora": "authority",
    }

    return PlatformContentPlan(
        platform=platform,
        content_type="post",
        hook_direction=hooks.get(platform, "curiosity"),
        tone=tone,
        cta_strategy="top_of_funnel",
        angle="",
        key_points=key_points or ["Science-backed technique", "Practical daily application"],
        media_type=media_type,
    )


# ── CLI Entry Point (for testing) ─────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
    from content_pipeline.research_brief_builder import build_research_brief

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh Technique"
    research_brief = build_research_brief(topic)
    brief = build_content_brief(research_brief, topic)
    print(brief.to_json(indent=2))
    print(f"\nLLM used: {brief.llm_used}")
    print(f"Platform plans: {len(brief.platform_plans)}")
    print(f"Core angle: {brief.core_angle[:80]}...")
