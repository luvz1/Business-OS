"""
Content Audit — Score, Rank, and Recommend Top 5 for Publication.

Processes 10 content items from NSR topics × platforms through:
1. Direct LLM hook generation (1 call per item instead of 20-hook pipeline)
2. Retention Director (script generation)
3. Visual Director (format recommendation)
4. Quality Scorer (6-dimension scoring)

Outputs: ranked list with full audit data and top-5 recommendations.
"""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

# Fix Windows cp1252 encoding for emoji/special chars
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

from dotenv import load_dotenv
load_dotenv()

# Paths
ROOT = Path(__file__).resolve().parent.parent
CREATIVE = ROOT / "Businesses" / "Digital-Products-Business" / "Creative"
OUTPUT = ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "output"

sys.path.insert(0, str(CREATIVE))

from provider import call_llm_for_task
from retention_director import generate_script
from visual_director import recommend_visual_format
from quality_scorer import score_content, ContentScore

# ── Production Format Mapping ────────────────────────────────────────────

PRODUCTION_FORMATS = {
    "motion_graphics": "text_motion",
    "talking_head": "talking_head",
    "ai_avatar": "avatar",
    "animation": "cinematic",
    "b_roll": "cinematic",
    "infographic": "infographic",
    "storytelling": "slideshow",
}

# ── Topics and Platforms ─────────────────────────────────────────────────

ITEMS = [
    {"topic": "Physiological Sigh", "platform": "tiktok", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Physiological Sigh", "platform": "youtube_short", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Physiological Sigh", "platform": "instagram", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Physiological Sigh", "platform": "pinterest", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Vagus Nerve Stimulation", "platform": "tiktok", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Vagus Nerve Stimulation", "platform": "youtube_short", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Vagus Nerve Stimulation", "platform": "instagram", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Vagus Nerve Stimulation", "platform": "pinterest", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Breathwork for Anxiety Relief", "platform": "tiktok", "audience": "health-conscious adults", "content_type": "educational"},
    {"topic": "Breathwork for Anxiety Relief", "platform": "youtube_short", "audience": "health-conscious adults", "content_type": "educational"},
]

# ── Platform-specific guidance ──────────────────────────────────────────

PLATFORM_GUIDES = {
    "tiktok": "fast-paced, 15-30s, hook in first 2s, trending format",
    "youtube_short": "vertical 60s, hook in first 3s, storytelling arc",
    "instagram": "aesthetic, hook in first 3s, save-able format",
    "pinterest": "text-overlay static, hook as title, infographic style",
}


def generate_hook_direct(item: dict) -> dict | None:
    """Generate a hook, body, and CTA via single LLM call."""
    topic = item["topic"]
    platform = item["platform"]
    audience = item["audience"]
    platform_guide = PLATFORM_GUIDES.get(platform, "standard hook, 50-100 chars")

    prompt = f"""You are a professional content creator for nervous system regulation content.

Topic: {topic}
Platform: {platform}
Platform guidelines: {platform_guide}
Target audience: {audience}
Content type: educational

Generate ONE high-performing hook for this topic on {platform}. The hook must:
- Grab attention in the first 2 seconds
- Create curiosity or emotional impact
- Be 40-100 characters
- Be platform-appropriate for {platform}

Then generate the body text (2-3 sentences of educational content) and a CTA.

Return ONLY valid JSON with no markdown or extra text:
{{
  "hook": "The hook text here",
  "hook_category": "curiosity|problem_solution|authority|relatability|urgency",
  "body": "The educational body content here",
  "cta": "The call to action here"
}}"""

    raw = call_llm_for_task(prompt=prompt, task="hooks")
    if not raw:
        return None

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
        match = re.search(r"\{[^{}]*\}", text, re.DOTALL)
        if match:
            try:
                data = json.loads(match.group(0))
            except json.JSONDecodeError:
                return None
        else:
            return None

    return {
        "hook": data.get("hook", ""),
        "hook_category": data.get("hook_category", "curiosity"),
        "body": data.get("body", ""),
        "cta": data.get("cta", "Follow for more science-backed wellness content"),
    }


def generate_one(item: dict) -> dict | None:
    """Generate hook, script, visual format, and quality score for one item."""
    topic = item["topic"]
    platform = item["platform"]
    audience = item["audience"]
    content_type = item["content_type"]

    print(f"  [{topic[:30]:30s}] [{platform:15s}] ", end="", flush=True)

    # Step 1: Direct hook generation (1 LLM call instead of 20-hook pipeline)
    hook_data = generate_hook_direct(item)
    if not hook_data:
        print("NO HOOK")
        return None

    hook_text = hook_data["hook"]
    body = hook_data.get("body", f"Body content for {topic}")
    cta = hook_data.get("cta", "Follow for more science-backed wellness content")

    # Step 2: Retention Director (script with LLM)
    script_result = generate_script(topic=topic, hook=hook_text, platform=platform, audience=audience)
    segments = script_result.get("segments", []) if script_result else []
    script_body = " ".join(s.get("text", "") for s in segments[1:-1]) if len(segments) > 2 else body
    script_cta = segments[-1].get("text", "") if segments else cta

    # Step 3: Visual Director (format recommendation — usually heuristic, fast)
    visual_result = recommend_visual_format(topic=topic, platform=platform, audience=audience, content_type=content_type)
    vis_format = visual_result.get("format", "motion_graphics") if visual_result else "motion_graphics"
    vis_confidence = visual_result.get("confidence", "medium") if visual_result else "medium"

    # Map to production format
    prod_format = PRODUCTION_FORMATS.get(vis_format, "text_motion")

    # Step 4: Quality Scorer (LLM or heuristic)
    score_result = score_content(
        hook=hook_text,
        body=script_body,
        cta=script_cta,
        platform=platform,
        topic=topic,
        content_id=f"{topic.replace(' ', '_')}_{platform}",
        provider="nvidia",
        fallback_to_heuristic=True,
    )

    item_result = {
        "rank": 0,
        "topic": topic,
        "platform": platform,
        "hook": hook_text,
        "hook_category": hook_data.get("hook_category", ""),
        "script_words": script_result.get("total_estimated_words", 0) if script_result else 0,
        "script_segments": len(segments),
        "visual_format": vis_format,
        "visual_confidence": vis_confidence,
        "production_format": prod_format,
        "composite_score": round(score_result.composite_score, 2),
        "confidence": round(score_result.confidence, 2),
        "recommendation": score_result.recommendation,
        "dimensions": {
            k: {"score": v.score, "rationale": v.rationale[:80]}
            for k, v in score_result.dimensions.items()
        },
    }

    print(f"score={item_result['composite_score']:.1f} | {item_result['recommendation']}", flush=True)
    return item_result


def main():
    print("=" * 70)
    print("CONTENT QUALITY AUDIT — 10 Items")
    print("=" * 70)

    results = []
    start = time.time()

    for i, item in enumerate(ITEMS):
        print(f"\nItem {i+1}/10: ", end="", flush=True)
        result = generate_one(item)
        if result:
            results.append(result)

    elapsed = time.time() - start
    print(f"\n{'='*70}")
    print(f"GENERATION COMPLETE — {len(results)} items in {elapsed:.0f}s")
    print(f"{'='*70}")

    # Rank by composite score descending
    results.sort(key=lambda r: r["composite_score"], reverse=True)
    for i, r in enumerate(results):
        r["rank"] = i + 1

    # ── AUDIT TABLE ──
    print(f"\n{'='*70}")
    print("RANKED CONTENT AUDIT (best → worst)")
    print(f"{'='*70}")
    print(f"{'Rank':>4} {'Topic':22s} {'Platform':14s} {'Score':>5} {'Rec':8s} {'Visual':15s} {'Prod':12s}")
    print("-" * 92)
    for r in results:
        print(f"{r['rank']:>4} {r['topic']:22s} {r['platform']:14s} {r['composite_score']:>5.1f} {r['recommendation']:8s} {r['visual_format']:15s} {r['production_format']:12s}")

    # ── FULL DETAILS ──
    print(f"\n{'='*70}")
    print("FULL SCORING BREAKDOWN")
    print(f"{'='*70}")
    for r in results:
        print(f"\n--- #{r['rank']}: {r['topic']} on {r['platform']} ({r['composite_score']}/10) ---")
        print(f"  Hook:             {r['hook']}")
        print(f"  Visual Format:    {r['visual_format']} ({r['visual_confidence']})")
        print(f"  Production:       {r['production_format']}")
        print(f"  Script:           {r['script_words']} words, {r['script_segments']} segments")
        for dk, dv in r["dimensions"].items():
            label = dk.replace("_", " ").title()
            print(f"  {label:25s}: {dv['score']:.1f}/10 — {dv['rationale']}")

    # ── TOP 5 RECOMMENDATIONS ──
    top5 = results[:5]
    print(f"\n{'='*70}")
    print("TOP 5 — IMMEDIATE PUBLICATION RECOMMENDATIONS")
    print(f"{'='*70}")
    for r in top5:
        print(f"\n  #{r['rank']}: {r['topic']} ({r['platform']}) — Score: {r['composite_score']}/10")
        print(f"  Hook: \"{r['hook']}\"")
        print(f"  Production: {r['production_format']} via {r['visual_format']}")
        print(f"  Hook Category: {r['hook_category']}")
        strengths = [k for k, v in r["dimensions"].items() if v["score"] >= 7]
        weaknesses = [k for k, v in r["dimensions"].items() if v["score"] < 5]
        if strengths:
            print(f"  Strengths: {', '.join(strengths)}")
        if weaknesses:
            print(f"  Weaknesses: {', '.join(weaknesses)}")
        print(f"  Action: {'PUBLISH NOW' if r['composite_score'] >= 7 else 'REVISE AND PUBLISH'}")

    # ── SAVE ──
    audit = {
        "audit_type": "Content Quality Audit — First 10 Pieces",
        "generated": datetime.now(timezone.utc).isoformat(),
        "total_items": len(results),
        "elapsed_seconds": int(elapsed),
        "summary": {
            "average_score": round(sum(r["composite_score"] for r in results) / len(results), 2),
            "highest_score": max(r["composite_score"] for r in results),
            "lowest_score": min(r["composite_score"] for r in results),
            "publish_ready": len([r for r in results if r["recommendation"] == "publish"]),
            "needs_revision": len([r for r in results if r["recommendation"] == "revise"]),
            "discard": len([r for r in results if r["recommendation"] == "discard"]),
        },
        "ranked_items": results,
        "top_5_recommendations": top5,
    }

    audit_path = OUTPUT / "content_audit_report.json"
    OUTPUT.mkdir(parents=True, exist_ok=True)
    with open(audit_path, "w") as f:
        json.dump(audit, f, indent=2, default=str)
    print(f"\nAudit saved: {audit_path}")

    return results


if __name__ == "__main__":
    main()
