"""
LLM Prompt Assembler — Build prompts targeting generator.py's {"content": [...]} JSON schema.

This module is the bridge between ContentBrief (from content_brief_builder.py) and
generator.py's LLM generation pipeline. It produces a single prompt string that,
when sent to an LLM, yields JSON parseable by generator.parse_generated_content().

Do NOT modify prompt_assembler.py — assemble_writer_prompt() is preserved for the
template-based writer path.
"""

from typing import Any, Optional


def assemble_llm_prompt(brief: dict) -> str:
    """Build a prompt targeting generator.py's {"content": [...]} JSON schema.

    The prompt instructs the LLM to return ONLY a raw JSON object matching:
      {"content": [{"hook", "body", "cta", "hashtags", "media_prompt", "notes"}]}

    Args:
        brief: Serialized ContentBrief dict with at minimum:
               topic, platform, format, content_type, core_angle, key_points,
               hook_direction, brand_voice, tone, target_audience, cta

    Returns:
        A complete LLM prompt string whose output can be parsed by
        generator.parse_generated_content().
    """
    # ── Extract brief fields ──────────────────────────────────────────────
    topic = brief.get("topic", "")
    platform = brief.get("platform", "unknown")
    content_format = brief.get("format", "")
    content_type = brief.get("content_type", "education")
    core_angle = brief.get("core_angle", "")
    key_points = brief.get("key_points", [])
    hook_direction = brief.get("hook_direction", "curiosity")
    brand_voice = brief.get("brand_voice", "")
    tone = brief.get("tone", "")
    audience = brief.get("target_audience", "")
    cta = brief.get("cta", "")
    visual_notes = brief.get("visual_notes", "")
    constraints = brief.get("constraints", {})

    # ── Build prompt sections ─────────────────────────────────────────────

    # Role and task
    lines = [
        "You are a professional content creator. Your task is to write one piece of ",
        f"high-quality {platform} content about:\n",
        f"  TOPIC: {topic}\n",
    ]

    # Strategic direction
    if core_angle:
        lines.append(f"\n--- STRATEGIC DIRECTION ---\n{core_angle}\n")

    # Key points
    if key_points:
        lines.append("\n--- KEY POINTS TO COVER ---")
        for i, kp in enumerate(key_points, 1):
            # Strip generic template phrases when topic is available
            cleaned = _clean_key_point(kp, topic)
            lines.append(f"  {i}. {cleaned}")
        lines.append("")

    # Hook direction
    lines.append(f"\n--- HOOK DIRECTION ---\n{hook_direction}\n")

    # Brand voice and tone
    if brand_voice:
        lines.append(f"--- BRAND VOICE ---\n{brand_voice}\n")
    if tone:
        lines.append(f"--- TONE ---\n{tone}\n")

    # Target audience
    if audience:
        lines.append(f"--- TARGET AUDIENCE ---\n{audience}\n")

    # CTA
    if cta:
        lines.append(f"--- CALL TO ACTION ---\n{cta}\n")

    # Platform format constraints
    char_limit = constraints.get("character_limit", 2200)
    media_type = constraints.get("media_type", "text")
    lines.append(f"--- FORMAT CONSTRAINTS ---\n")
    lines.append(f"  Platform: {platform}\n")
    lines.append(f"  Format: {content_format}\n")
    lines.append(f"  Media type: {media_type}\n")
    lines.append(f"  Character limit: {char_limit} characters per body\n")

    if visual_notes and visual_notes != "Standard format production":
        lines.append(f"--- VISUAL NOTES ---\n{visual_notes}\n")

    # Content structure guidance
    lines.append("--- CONTENT STRUCTURE ---\n")
    lines.append("Write exactly ONE content piece with the following elements:\n")
    lines.append("  1. HOOK — A compelling opening that grabs attention (1-2 sentences)\n")
    lines.append(f"  2. BODY — The main content ({char_limit} chars max), delivering on the angle\n")
    lines.append("  3. CTA — A clear call to action\n")
    lines.append("  4. HASHTAGS — 3-7 relevant hashtags\n")
    _add_media_guidance(lines, content_format, platform)
    lines.append("  5. NOTES — Any production notes or disclaimers\n")

    # JSON output requirement — the critical section
    lines.append("\n--- OUTPUT FORMAT (CRITICAL) ---\n")
    lines.append("Return ONLY a raw JSON object. No markdown fences, no code blocks,\n")
    lines.append("no commentary, no backticks. The JSON must match this exact schema:\n")
    lines.append("""
{
  "content": [
    {
      "hook": "Your compelling hook sentence here.",
      "body": "The full body content here...",
      "cta": "Your call to action here.",
      "hashtags": ["#Hashtag1", "#Hashtag2", "#Hashtag3"],
      "media_prompt": "Optional: description of visual media to accompany this content.",
      "notes": "Optional: production notes."
    }
  ]
}
""")

    lines.append("Rules:\n")
    lines.append("  - Output MUST be parseable by json.loads()\n")
    lines.append("  - Do NOT wrap in ```json ... ```\n")
    lines.append("  - Do NOT include any text before or after the JSON\n")
    lines.append(f"  - Body MUST stay under {char_limit} characters\n")
    lines.append("  - Hook MUST be specific and compelling — no generic openers\n")
    lines.append("  - CTA MUST be actionable and match the topic\n")
    lines.append("  - Hashtags MUST be relevant to the topic and platform\n")

    return "".join(lines)


def _clean_key_point(kp: str, topic: str) -> str:
    """Remove generic template phrasing from key points when a real topic exists.

    Key points from strategy_builder contain generic phrases like
    'The problem this solves' or 'Step-by-step framework or process'.
    When a real topic is available, contextualize them.
    """
    if not topic:
        return kp
    generic_phrases = [
        "The problem this solves",
        "Step-by-step framework or process",
        "Real-world example or case study",
        "Common mistakes to avoid",
        "Key takeaway and action items",
        "The surprising stat or hook that grabs attention",
        "Why this matters now",
        "The core insight or revelation",
        "A practical takeaway or next step",
        "How this connects to bigger trends",
        "The pain point this addresses",
        "How it works",
        "Proof: results, testimonials, data",
        "Clear call to action",
        "Relatable opening scenario",
        "Shared values or mission alignment",
        "Behind-the-scenes or authentic moment",
        "Social proof or community signal",
        "Invitation to join or participate",
    ]
    if kp in generic_phrases:
        return f"{kp} (specific to {topic})"
    return kp


def _add_media_guidance(lines: list, content_format: str, platform: str) -> None:
    """Add media_prompt guidance based on format and platform."""
    is_video = any(v in content_format for v in ["video", "reel", "short", "webinar", "podcast"])
    is_carousel = "carousel" in content_format
    is_image = any(p in platform for p in ["pinterest", "instagram"]) and not is_video

    if is_video:
        lines.append("  4. MEDIA_PROMPT — A visual scene description for video production (1-2 sentences)\n")
    elif is_carousel:
        lines.append("  4. MEDIA_PROMPT — Description of slide imagery or graphics\n")
    elif is_image:
        lines.append("  4. MEDIA_PROMPT — Description of accompanying image\n")
    else:
        lines.append("  4. MEDIA_PROMPT — Leave empty for text-only content\n")
