"""Trend Research Agent — Monitors and analyzes emerging trends across platforms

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
    agent_execution_banner("Trend Research Agent", topic, ["Trend Discovery", "Velocity Assessment", "Platform Distribution", "Actionable Insights"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Trend Discovery ─────────────────────────────────────────
    print(f"  [Phase 1/4] Trend Discovery...")
    result = call_llm_json("""Identify 7 currently trending topics in {topic}.

For each: trend_name, platform_it_started_on, current_momentum (EXPLODING/RISING/STABLE/DECLINING), evidence, why_it_matters.

Output JSON array."""
    , task="trend_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "trend_research_agent",
                              source="Trend Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "trend_research_agent_1",
                                  source="Trend Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Velocity Assessment ─────────────────────────────────────────
    print(f"  [Phase 2/4] Velocity Assessment...")
    result = call_llm_json("""Assess the velocity and lifecycle stage of these trends in {topic}.

For each trend: velocity_score (1-10), lifecycle_stage (EMERGING/GROWING/PEAKING/DECLINING), expected_peak_date, signal_strength.

Output JSON array."""
    , task="trend_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "trend_research_agent",
                              source="Trend Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "trend_research_agent_2",
                                  source="Trend Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Platform Distribution ─────────────────────────────────────────
    print(f"  [Phase 3/4] Platform Distribution...")
    result = call_llm_json("""Map how trends in {topic} distribute across platforms.

Which platforms are leading vs following? Where should content be planted?

Output JSON with: platform_trend_map (object), leading_platforms (array), lagging_platforms (array), opportunity_platforms (array)."""
    , task="trend_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "trend_research_agent",
                              source="Trend Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "trend_research_agent_3",
                                  source="Trend Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Actionable Insights ─────────────────────────────────────────
    print(f"  [Phase 4/4] Actionable Insights...")
    result = call_llm_json("""Convert 5 trends in {topic} into actionable content strategies.

For each: trend, content_angle, platform, format, hook_concept, urgency (NOW/SOON/WATCH).

Output JSON array."""
    , task="trend_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "trend_research_agent",
                              source="Trend Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "trend_research_agent_4",
                                  source="Trend Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Trend Research Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Trend Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
