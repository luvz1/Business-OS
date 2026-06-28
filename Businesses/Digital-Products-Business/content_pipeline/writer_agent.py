"""
Writer Agent — Step 4 of the content pipeline.

Takes the ContentBrief (from content_agent.py) and brand_style.json,
and produces actual platform-specific content copy via LLM.

Each platform gets a dedicated generation pass with a prompt that
includes the strategic direction, brand voice guidance, and the
platform-specific constraints (character limits, format, tone).

Two paths:
  1. LLM path — calls generator.py's call_llm() per platform
  2. Template fallback — builds valid copy from the strategic brief

Outputs a MasterContent dict with hooks, body, CTA, and hashtags
for every target platform.
"""

from __future__ import annotations

import json
import logging
import os
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from content_pipeline.schema import ContentBrief, PlatformContentPlan, PipelineStep

# ── Extend sys.path for hyphenated directory imports ──────────────────
_WRITER_AGENT_MODULES = (
    Path(__file__).resolve().parent.parent.parent.parent
    / "Agents" / "Content-Agent" / "modules"
)
if str(_WRITER_AGENT_MODULES) not in sys.path:
    sys.path.insert(0, str(_WRITER_AGENT_MODULES))

logger = logging.getLogger("content_pipeline.writer_agent")

# ── Paths ─────────────────────────────────────────────────────────────

BRAND_STYLE_PATH = Path(__file__).resolve().parent.parent / "brand_style.json"
CONTENT_POOL_DIR = Path(__file__).resolve().parent.parent / "content_pool"


def generate_platform_content(
    content_brief: ContentBrief,
    use_llm: Optional[bool] = None,
) -> dict[str, Any]:
    """Generate actual platform content from a ContentBrief.

    Args:
        content_brief: Strategic brief from the Content Agent.
        use_llm: Force LLM or template path. None = auto.

    Returns:
        MasterContent dict with per-platform hooks, body, CTA, hashtags.
        Structure:
        {
            "topic": str,
            "core_message": str,
            "generated_at": str,
            "platforms": {
                "tiktok": { "hook": ..., "body": ..., "cta": ..., "hashtags": [...] },
                "instagram": { ... },
                ...
            },
            "llm_used": bool
        }
    """
    logger.info(
        "Writing content for topic '%s' across %d platforms",
        content_brief.topic, len(content_brief.platform_plans),
    )

    brand = _load_brand_style()

    if use_llm is None:
        use_llm = bool(os.environ.get("OPENROUTER_API_KEY") or os.environ.get("GEMINI_API_KEY"))

    platform_content: dict[str, dict[str, Any]] = {}
    llm_used_any = False

    for plan in content_brief.platform_plans:
        if use_llm:
            content = _llm_platform_content(plan, content_brief, brand)
            if content:
                platform_content[plan.platform] = content
                llm_used_any = True
                logger.info("LLM content generated for %s", plan.platform)
                continue
            logger.warning("LLM failed for %s, using template fallback", plan.platform)

        # Template fallback
        platform_content[plan.platform] = _template_platform_content(plan, content_brief, brand)
        logger.info("Template content generated for %s", plan.platform)

    master = {
        "topic": content_brief.topic,
        "core_message": content_brief.core_message,
        "core_angle": content_brief.core_angle,
        "target_audience": content_brief.target_audience,
        "generated_at": datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ"),
        "platforms": platform_content,
        "llm_used": llm_used_any,
    }

    logger.info(
        "Content generation complete: %d platforms (%d LLM)",
        len(platform_content), sum(1 for p in platform_content.values() if p.get("_llm_generated")),
    )
    return master


# ── Brand Style Loader ────────────────────────────────────────────────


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


# ── LLM Generation Path ───────────────────────────────────────────────


def _llm_platform_content(
    plan: PlatformContentPlan,
    brief: ContentBrief,
    brand: dict[str, Any],
) -> Optional[dict[str, Any]]:
    """Generate platform-specific content via LLM."""
    from generator import call_llm

    prompt = _build_writer_prompt(plan, brief, brand)
    raw = call_llm(prompt, max_retries=2)
    if not raw:
        return None
    return _parse_platform_response(raw, plan.platform)


def _build_writer_prompt(
    plan: PlatformContentPlan,
    brief: ContentBrief,
    brand: dict[str, Any],
) -> str:
    """Build an LLM prompt for a single platform's content."""
    brand_voice = brand.get("voice", {})
    content_style = brand.get("content_style", {})
    platform_adaptations = brand.get("platform_adaptations", {})

    # Platform character limits
    CHAR_LIMITS = {
        "tiktok": 2200,
        "instagram": 2200,
        "instagram_carousel": 2200,
        "pinterest": 500,
        "facebook": 63206,
        "reddit": 40000,
        "quora": 15000,
        "medium": 100000,
        "bluesky": 300,
        "youtube_short": 100,
        "youtube_longform": 5000,
        "x": 280,
    }
    char_limit = CHAR_LIMITS.get(plan.platform, 1000)

    sections = [
        "# Role",
        "You are a professional content writer for The Calm Mind Blueprint, a science-backed anxiety relief brand.",
        "",
        f"# Your Task",
        f"Write {plan.content_type} content for **{plan.platform}** about: **{brief.topic}**",
        "",
        f"Character limit: {char_limit} characters",
        "",
        "# Strategic Direction",
        f"Core message: {brief.core_message}",
        f"Target audience: {brief.target_audience}",
        f"Target emotion: {brief.target_emotion}",
        f"Core angle: {brief.core_angle}",
        f"Hook direction: {plan.hook_direction}",
        f"CTA strategy: {plan.cta_strategy}",
        f"Tone: {plan.tone}",
        f"Angle: {plan.angle}",
        "",
    ]

    # Brand voice
    if brand_voice:
        sections.append("# Brand Voice")
        sections.append(f"Personality: {brand_voice.get('personality', '')}")
        qualities = brand_voice.get("qualities", [])
        if qualities:
            sections.append("Qualities: " + ", ".join(qualities))
        rules_do = brand_voice.get("do", [])
        rules_dont = brand_voice.get("dont", [])
        if rules_do:
            sections.append("DO: " + "; ".join(rules_do))
        if rules_dont:
            sections.append("DON'T: " + "; ".join(rules_dont))

    # Hook templates
    if content_style:
        hook_templates = content_style.get("hook_templates", [])
        if hook_templates:
            sections.append("")
            sections.append("# Hook Templates (adapt to topic)")
            for ht in hook_templates:
                sections.append(f"- {ht}")

        cta_patterns = content_style.get("cta_patterns", {})
        if cta_patterns:
            sections.append("")
            sections.append("# CTA Patterns")
            for name, text in cta_patterns.items():
                sections.append(f"- {name}: {text}")

        word_bank = content_style.get("word_bank", {})
        if word_bank:
            preferred = word_bank.get("preferred", [])
            avoid = word_bank.get("avoid", [])
            if preferred:
                sections.append(f"Preferred words: {', '.join(preferred)}")
            if avoid:
                sections.append(f"AVOID these words: {', '.join(avoid)}")

    # Key points to include
    if plan.key_points:
        sections.append("")
        sections.append("# Key Points to Cover")
        for i, kp in enumerate(plan.key_points, 1):
            sections.append(f"{i}. {kp}")

    # Evidence to reference
    if brief.evidence_to_use:
        sections.append("")
        sections.append("# Evidence That Can Be Referenced")
        for ev in brief.evidence_to_use[:3]:
            sections.append(f"- {ev[:200]}")

    # Platform-specific adaptation
    sections.append("")
    sections.append(f"# {plan.platform.upper()} - Platform Constraints")
    adaptation = platform_adaptations.get(plan.platform, {})
    if adaptation:
        fmt = adaptation.get("format", "")
        if fmt:
            sections.append(f"Format: {fmt}")
        tone = adaptation.get("tone", "")
        if tone:
            sections.append(f"Expected tone: {tone}")
        cta_style = adaptation.get("cta_style", "")
        if cta_style:
            sections.append(f"CTA style: {cta_style}")
        notes = adaptation.get("notes", "")
        if notes:
            sections.append(f"Notes: {notes}")

    sections.append(f"Character limit: {char_limit}")

    # Hashtag guidance
    if plan.platform in ("tiktok", "instagram", "youtube_short"):
        sections.append("")
        sections.append("# Hashtags")
        ht_clusters = content_style.get("hashtag_clusters", {}) if content_style else {}
        if ht_clusters:
            sections.append("Brand hashtag clusters (use 3-6 total):")
            for cluster, tags in ht_clusters.items():
                if isinstance(tags, list):
                    sections.append(f"  {cluster}: {' '.join(tags[:5])}")
        sections.append("Include #calmmind and topic-relevant tags.")

    # Output format
    sections.append("")
    sections.append("# Output Format")
    sections.append("""Return ONLY a JSON object with these fields:
{
  "hook": "The opening hook — grab attention immediately",
  "body": "The main content body",
  "cta": "The call to action",
  "hashtags": ["tag1", "tag2"],
  "media_prompt": "Brief description of ideal supporting visual/audio",
  "notes": "Any delivery or performance notes"
}""")
    sections.append("")
    sections.append("CRITICAL: Return ONLY valid JSON. No markdown fences, no extra text.")

    return "\n".join(sections)


def _parse_platform_response(
    raw: str, platform: str
) -> Optional[dict[str, Any]]:
    """Parse LLM response into a platform content dict."""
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
        # Try extracting {...} block
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError:
                logger.error("Failed to parse writer response for %s", platform)
                return None
        else:
            logger.error("No JSON object in writer response for %s", platform)
            return None

    # Normalize fields
    return {
        "platform": platform,
        "hook": str(data.get("hook", data.get("headline", ""))),
        "body": str(data.get("body", data.get("content", ""))),
        "cta": str(data.get("cta", data.get("call_to_action", ""))),
        "hashtags": data.get("hashtags", data.get("tags", [])),
        "media_prompt": str(data.get("media_prompt", "")),
        "notes": str(data.get("notes", "")),
        "seo_title": str(data.get("seo_title", "")),
        "_llm_generated": True,
    }


# ── Template Fallback Path ────────────────────────────────────────────


def _template_platform_content(
    plan: PlatformContentPlan,
    brief: ContentBrief,
    brand: dict[str, Any],
) -> dict[str, Any]:
    """Build valid platform content from templates without LLM."""
    content_style = brand.get("content_style", {})
    cta_patterns = content_style.get("cta_patterns", {})
    hook_templates = content_style.get("hook_templates", [])
    hashtag_clusters = content_style.get("hashtag_clusters", {})
    cta_text = cta_patterns.get(plan.cta_strategy, cta_patterns.get("top_of_funnel", ""))

    # Hook from templates
    hook = f"Your {plan.hook_direction} hook about {brief.topic}"
    if hook_templates:
        template = hook_templates[0] if plan.hook_direction == "curiosity" else hook_templates[-1]
        hook = template.replace("{topic}", brief.topic)

    # Body from key points
    body_parts = []
    for kp in plan.key_points or []:
        body_parts.append(f"✓ {kp}")
    if not body_parts:
        body_parts.append(f"Science-backed {brief.topic[:60]} techniques for daily life.")
    body = "\n\n".join(body_parts)

    # CTA
    cta = cta_text or f"Follow @thecalmmindz for more {brief.topic[:30]} tips."

    # Hashtags
    hashtags = ["#calmmind"]
    if hashtag_clusters:
        for cluster, tags in hashtag_clusters.items():
            if isinstance(tags, list) and tags:
                hashtags.append(tags[0])
    hashtags.extend([f"#{w.strip()}" for w in brief.topic.split()[:3]])

    return {
        "platform": plan.platform,
        "hook": hook,
        "body": body,
        "cta": cta,
        "hashtags": list(set(hashtags)),
        "media_prompt": f"Visual content about {brief.topic} for {plan.platform}",
        "notes": f"Template-generated content for {plan.platform}",
        "_llm_generated": False,
    }


# ── Save Output ───────────────────────────────────────────────────────


def save_master_content(
    master: dict[str, Any],
    output_dir: Path,
) -> Path:
    """Save MasterContent to a JSON file."""
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / f"master-content-{master['topic'].lower().replace(' ', '-')[:40]}.json"
    path.write_text(json.dumps(master, indent=2), encoding="utf-8")
    logger.info("MasterContent saved to %s", path)
    return path


# ── CLI Entry Point (for testing) ─────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from content_pipeline.research_brief_builder import build_research_brief
    from content_pipeline.content_agent import build_content_brief

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh Technique"
    research_brief = build_research_brief(topic)
    content_brief = build_content_brief(research_brief, topic)
    master = generate_platform_content(content_brief)

    print(f"Topic: {master['topic']}")
    print(f"Core message: {master['core_message'][:80]}...")
    print(f"LLM used: {master['llm_used']}")
    print(f"\nPlatforms generated: {list(master['platforms'].keys())}")
    for plat, content in master['platforms'].items():
        print(f"\n  [{plat.upper()}] Hook: {content['hook'][:60]}...")
        print(f"  [{plat.upper()}] Body: {len(content['body'])} chars")
        print(f"  [{plat.upper()}] CTA: {content['cta'][:50]}...")
        print(f"  [{plat.upper()}] Hashtags: {content['hashtags']}")
