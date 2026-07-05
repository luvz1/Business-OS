"""
Retention Director Agent — structures video content for maximum retention.

Divides a video into 5 time segments, each optimized for a specific
retention goal. Uses LLM (NVIDIA -> OpenRouter -> Gemini) to generate
the script and visual direction for each segment, tailored to platform
and audience.

Segments:
  0-3s    — Hook (stop the scroll)
  3-10s   — Credibility (why they should trust/believe)
  10-20s  — Value delivery (the core technique/insight)
  20-40s  — Deepening (expand, differentiate, prove)
  40s-end — CTA (clear, specific action)

Usage:
    from .retention_director import RetentionDirector

    director = RetentionDirector()
    script = director.generate_script(
        topic="Physiological Sigh Technique",
        platform="tiktok",
        audience="anxious professionals",
        hook="The breathing pattern Navy SEALs use to stay calm"
    )
    print(script["segments"])  # Per-segment scripts
    print(script["total_duration"])  # Estimated runtime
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


# ── Retention Segment Definitions ───────────────────────────────────────

SEGMENT_TEMPLATES: dict[str, list[dict[str, Any]]] = {
    "tiktok": [
        {"name": "hook", "time_range": "0-3s", "duration": 3,
         "goal": "Stop the scroll. Pose a question, make a provocative claim, or show the transformation.",
         "visual_style": "Close-up, direct eye contact, text overlay with the hook"},
        {"name": "credibility", "time_range": "3-10s", "duration": 7,
         "goal": "Establish authority. Cite science, personal experience, or social proof.",
         "visual_style": "B-roll of source material, scientific visualization, or demonstration"},
        {"name": "value", "time_range": "10-20s", "duration": 10,
         "goal": "Deliver the core technique or insight. Step-by-step, clear, actionable.",
         "visual_style": "Demonstration, screen recording, or animated diagram"},
        {"name": "deepening", "time_range": "20-40s", "duration": 20,
         "goal": "Expand on the value. Show what makes this different from other solutions.",
         "visual_style": "Comparisons, before/after, testimonials, or deeper explanation"},
        {"name": "cta", "time_range": "40-60s", "duration": 20,
         "goal": "Clear call to action. Save, share, comment, follow. Give a specific reason.",
         "visual_style": "Direct address, text overlay with CTA, countdown or urgency element"},
    ],
    "youtube_short": [
        {"name": "hook", "time_range": "0-3s", "duration": 3,
         "goal": "Stop the scroll with a specific, high-value promise.",
         "visual_style": "High-impact visual + bold text overlay"},
        {"name": "credibility", "time_range": "3-8s", "duration": 5,
         "goal": "Quick authority marker. 1-2 sentences establishing trust.",
         "visual_style": "Visual citation, quick cut to expert source"},
        {"name": "value", "time_range": "8-18s", "duration": 10,
         "goal": "Technique delivery. Dense, fast-paced, visually engaging.",
         "visual_style": "Multi-angle demonstration, rapid cuts, animated overlays"},
        {"name": "deepening", "time_range": "18-35s", "duration": 17,
         "goal": "Why it works, what makes it unique, common mistakes.",
         "visual_style": "Comparison, deeper demo, or relatable scenario"},
        {"name": "cta", "time_range": "35-60s", "duration": 25,
         "goal": "Strong CTA with value proposition. Like, subscribe, share for a reason.",
         "visual_style": "Direct address + subscribe animation"},
    ],
    "instagram": [
        {"name": "hook", "time_range": "0-3s", "duration": 3,
         "goal": "Visually arresting hook. Aesthetic + curiosity.",
         "visual_style": "Cinematic opening shot, beauty lighting, text overlay"},
        {"name": "credibility", "time_range": "3-10s", "duration": 7,
         "goal": "Establish why you should be trusted on this topic.",
         "visual_style": "Polished talking head or credibility visual"},
        {"name": "value", "time_range": "10-22s", "duration": 12,
         "goal": "Core value delivery. Well-paced, visually rich.",
         "visual_style": "Balanced demonstration with polished graphics"},
        {"name": "deepening", "time_range": "22-45s", "duration": 23,
         "goal": "Deeper insight, differentiation, or personal story.",
         "visual_style": "Storytelling montage or lifestyle B-roll"},
        {"name": "cta", "time_range": "45-60s", "duration": 15,
         "goal": "Engagement CTA. Comment, share, save. Community-focused.",
         "visual_style": "Engaging end card with community focus"},
    ],
    "youtube_longform": [
        {"name": "hook", "time_range": "0-30s", "duration": 30,
         "goal": "Strong opening that sets up the problem and promises the solution.",
         "visual_style": "High-energy introduction with preview of value"},
        {"name": "credibility", "time_range": "30-90s", "duration": 60,
         "goal": "Deep authority building. Credentials, research citations, context.",
         "visual_style": "Talking head with source overlays"},
        {"name": "value", "time_range": "90-300s", "duration": 210,
         "goal": "Comprehensive technique delivery. All steps, variations, troubleshooting.",
         "visual_style": "Full demonstration with multiple camera angles"},
        {"name": "deepening", "time_range": "300-480s", "duration": 180,
         "goal": "Advanced insights, science explanation, case studies.",
         "visual_style": "Deep-dive with visual aids, animations, data"},
        {"name": "cta", "time_range": "480-600s", "duration": 120,
         "goal": "Summary + CTA. Recap value, strong subscribe/like/comment ask.",
         "visual_style": "Summary cards, end screen with subscribe button"},
    ],
}


def generate_script(
    topic: str,
    hook: str,
    platform: str = "tiktok",
    audience: str = "",
    max_duration: int = 60,
) -> dict[str, Any]:
    """Generate a full retention-optimized script.

    Args:
        topic: The main topic
        hook: The winning hook to use
        platform: Target platform (tiktok, youtube_short, instagram, youtube_longform)
        audience: Target audience description
        max_duration: Maximum video duration in seconds

    Returns:
        Dict with segments, total_duration, estimated_words, metadata
    """
    segments_template = SEGMENT_TEMPLATES.get(platform, SEGMENT_TEMPLATES["tiktok"])

    # Adjust segments to fit max_duration
    segments = _fit_segments_to_duration(segments_template, max_duration)

    prompt = _build_script_prompt(topic, hook, platform, audience, segments)

    raw = call_llm_for_task(
        prompt=prompt,
        task="scripting",
        temperature=0.7,
        max_tokens=4096,
    )

    if raw:
        parsed = _parse_script_response(raw, segments)
        if parsed:
            return parsed

    # Fallback: generate rule-based script
    return _generate_fallback_script(topic, hook, platform, segments)


def _fit_segments_to_duration(
    segments: list[dict[str, Any]], max_duration: int
) -> list[dict[str, Any]]:
    """Scale segment durations to fit within max_duration while preserving ratios."""
    total_template = sum(s["duration"] for s in segments)
    if total_template <= max_duration:
        return segments

    ratio = max_duration / total_template
    result = []
    remaining = max_duration
    for i, seg in enumerate(segments):
        if i == len(segments) - 1:
            # Last segment gets all remaining time
            dur = max(2, remaining)
        else:
            dur = max(2, int(seg["duration"] * ratio))
            remaining -= dur

        result.append({
            **seg,
            "duration": dur,
            "time_range": _format_time_range(result, dur),
        })
    return result


def _format_time_range(
    previous: list[dict[str, Any]], duration: int
) -> str:
    """Format the time range string for a segment."""
    start = sum(s["duration"] for s in previous)
    end = start + duration
    return f"{start}-{end}s"


def _build_script_prompt(
    topic: str,
    hook: str,
    platform: str,
    audience: str,
    segments: list[dict[str, Any]],
) -> str:
    seg_text = "\n\n".join(
        f"### Segment {i+1}: {s['name'].upper()} ({s['time_range']})\n"
        f"Duration: {s['duration']}s\n"
        f"Goal: {s['goal']}\n"
        f"Visual style: {s['visual_style']}"
        for i, s in enumerate(segments)
    )

    return f"""# Retention-Optimized Script Generation

Topic: {topic}
Platform: {platform}
Target Audience: {audience or 'General'}
Winning Hook: "{hook}"

## Segment Structure (optimized for {platform} retention patterns):
{seg_text}

## Requirements
- Write EXACTLY one script section per segment (not too many words)
- Total estimated words: approximately 2.5 words per second of total duration
- Each segment must flow naturally into the next
- The hook segment MUST start with the provided winning hook (adapt naturally)
- Use natural, conversational language appropriate for {platform}
- Include parenthetical visual/action cues (e.g., "(demonstrate technique on self)")

## Output Format
Return a JSON object with EXACTLY this structure:
{{
  "segments": [
    {{
      "name": "hook",
      "script": "The spoken script for this segment...",
      "visual_cue": "Camera movement, transitions, text overlays...",
      "duration_seconds": 3,
      "text_overlay": "Optional on-screen text"
    }}
  ],
  "total_estimated_words": 150,
  "total_duration_seconds": 60,
  "tone": "calm and authoritative",
  "pace": "moderate",
  "key_visual_elements": ["close-up", "text overlay", "demo"]
}}

CRITICAL: Valid JSON only. No markdown fences, no extra text.
The segments array must have exactly {len(segments)} entries, one per segment."""


def _parse_script_response(
    raw: str, segments: list[dict[str, Any]]
) -> Optional[dict[str, Any]]:
    """Parse LLM script response into structured script dict."""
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

    if not isinstance(data, dict) or "segments" not in data:
        return None

    # Ensure segments match expected count
    expected = len(segments)
    actual = len(data["segments"])
    if actual != expected:
        logger.warning("Expected %d segments, got %d — padding/truncating", expected, actual)

    return {
        "topic": data.get("topic", ""),
        "platform": "",
        "segments": data["segments"][:expected],
        "total_estimated_words": data.get("total_estimated_words", 0),
        "total_duration_seconds": data.get("total_duration_seconds", 0),
        "tone": data.get("tone", ""),
        "pace": data.get("pace", ""),
        "key_visual_elements": data.get("key_visual_elements", []),
        "llm_generated": True,
    }


def _generate_fallback_script(
    topic: str, hook: str, platform: str, segments: list[dict[str, Any]]
) -> dict[str, Any]:
    """Generate a rule-based script when LLM is unavailable."""
    result_segments = []
    total_words = 0

    for s in segments:
        script = _fallback_segment_text(s["name"], topic, hook)
        word_count = len(script.split())
        total_words += word_count
        result_segments.append({
            "name": s["name"],
            "script": script,
            "visual_cue": s["visual_style"],
            "duration_seconds": s["duration"],
            "text_overlay": hook if s["name"] == "hook" else "",
        })

    return {
        "topic": topic,
        "platform": platform,
        "segments": result_segments,
        "total_estimated_words": total_words,
        "total_duration_seconds": sum(s["duration"] for s in segments),
        "tone": "conversational",
        "pace": "moderate",
        "key_visual_elements": ["talking head", "text overlay"],
        "llm_generated": False,
    }


def _fallback_segment_text(segment_name: str, topic: str, hook: str) -> str:
    templates = {
        "hook": f"{hook} Here's what you need to know about {topic.lower()}.",
        "credibility": f"This isn't just another relaxation technique. {topic} is backed by neuroscience research from leading institutions.",
        "value": f"Here's how it works: First, find a comfortable position. Take a deep breath in through your nose for 4 seconds. Hold for 4 seconds. Then exhale slowly through your mouth for 6 seconds. Repeat this cycle 3-5 times.",
        "deepening": f"What makes this different from other techniques is the science behind it. When you extend your exhale, you activate your vagus nerve, which triggers your parasympathetic nervous system — your body's natural relaxation response.",
        "cta": f"Try this tonight before bed. Save this video so you can find it later. Follow for more science-backed techniques like this one.",
    }
    return templates.get(segment_name, templates["value"])


# ── CLI ─────────────────────────────────────────────────────────────────


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    import sys

    topic = sys.argv[1] if len(sys.argv) > 1 else "Physiological Sigh Technique"
    hook = sys.argv[2] if len(sys.argv) > 2 else ""
    platform = sys.argv[3] if len(sys.argv) > 3 else "tiktok"
    audience = sys.argv[4] if len(sys.argv) > 4 else ""

    result = generate_script(topic, hook, platform, audience)

    print("\n" + "=" * 60)
    print("RETENTION DIRECTOR — Script Report")
    print("=" * 60)
    print(f"Topic:    {result.get('topic', topic)}")
    print(f"Platform: {platform}")
    print(f"Duration: {result.get('total_duration_seconds', 0)}s ({result.get('total_estimated_words', 0)} words)")
    print(f"Pace:     {result.get('pace', 'N/A')}")
    print(f"Tone:     {result.get('tone', 'N/A')}")
    print(f"LLM:      {result.get('llm_generated', False)}")
    print()

    for i, seg in enumerate(result.get("segments", []), 1):
        script = seg.get("script", "").encode("ascii", "replace").decode("ascii")
        overlay = seg.get("text_overlay", "").encode("ascii", "replace").decode("ascii")
        print(f"  [{seg['name'].upper()}] ({seg.get('duration_seconds', 0)}s)")
        print(f"  Script:    {script[:150]}")
        print(f"  Visual:    {seg.get('visual_cue', '')}")
        if overlay:
            print(f"  Text:      {overlay}")
        print()
