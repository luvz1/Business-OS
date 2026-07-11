"""TikTok Trend Agent — TikTok-specific trend monitoring and content research

Part of the Research Department certification (25-agent requirement).
Uses unified research_base.py infrastructure.
"""

import json
import os
import sys
from pathlib import Path

BUSINESS_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BUSINESS_DIR / "Research"))
from research_base import (
    agent_execution_banner, load_evidence, save_evidence, add_observation,
    add_competitor, mark_source_consulted, call_llm, call_llm_json, now_iso, today_str,
)

EVIDENCE_FILE = BUSINESS_DIR / "Research" / "evidence-store.json"


def run(topic="nervous system regulation"):
    agent_execution_banner("TikTok Trend Agent", topic, ["Trend Scanning", "Format Analysis", "Sound and Style Research", "Content Blueprint"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Trend Scanning ─────────────────────────────────────────
    print(f"  [Phase 1/4] Trend Scanning...")
    result = call_llm_json("""Scan TikTok for current trends in {topic}.

What formats are trending? What sounds? What creators are leading?

Output JSON with: trending_formats (array), trending_sounds (array), leading_creators (array), trend_velocity (object)."""
    , task="tiktok_trend_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "tiktok_trend_agent",
                              source="TikTok Trend Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "tiktok_trend_agent_1",
                                  source="TikTok Trend Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Format Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Format Analysis...")
    result = call_llm_json("""Analyze TikTok video formats that work for {topic}.

For each format: type (educational/story/humorous/visual), avg_metrics, why_it_works, adaptation_angle.

Output JSON array."""
    , task="tiktok_trend_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "tiktok_trend_agent",
                              source="TikTok Trend Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "tiktok_trend_agent_2",
                                  source="TikTok Trend Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Sound and Style Research ─────────────────────────────────────────
    print(f"  [Phase 3/4] Sound and Style Research...")
    result = call_llm_json("""Research sound and style trends on TikTok for {topic}.

What audio styles perform? What visual aesthetics? What editing patterns?

Output JSON with: audio_trends (array), visual_styles (array), editing_patterns (array), color_palettes (array)."""
    , task="tiktok_trend_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "tiktok_trend_agent",
                              source="TikTok Trend Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "tiktok_trend_agent_3",
                                  source="TikTok Trend Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Content Blueprint ─────────────────────────────────────────
    print(f"  [Phase 4/4] Content Blueprint...")
    result = call_llm_json("""Create TikTok content blueprints for {topic}.

For each: hook_idea, format, sound_suggestion, visual_style, key_message, call_to_action, estimated_metrics.

Output JSON array."""
    , task="tiktok_trend_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "tiktok_trend_agent",
                              source="TikTok Trend Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "tiktok_trend_agent_4",
                                  source="TikTok Trend Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  TikTok Trend Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="TikTok Trend Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
