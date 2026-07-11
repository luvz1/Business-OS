"""Customer Research Agent — Deep customer analysis across demographics and psychographics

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
    agent_execution_banner("Customer Research Agent", topic, ["Persona Development", "Behavior Analysis", "Motivation Mapping", "Objection Catalog"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Persona Development ─────────────────────────────────────────
    print(f"  [Phase 1/4] Persona Development...")
    result = call_llm_json("""Develop 3 detailed buyer personas for {topic} digital products.

For each: name, age_range, occupation, income_level, goals, frustrations, preferred_content_format, buying_triggers, objections.

Output JSON array."""
    , task="customer_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "customer_research_agent",
                              source="Customer Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "customer_research_agent_1",
                                  source="Customer Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Behavior Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Behavior Analysis...")
    result = call_llm_json("""Analyze buying behavior for {topic} digital products.

What makes someone buy? What delays purchase? What format do they prefer (PDF, video, course)?

Output JSON with: buying_triggers (array), common_delays (array), preferred_formats (object with percentages), decision_factors (array)."""
    , task="customer_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "customer_research_agent",
                              source="Customer Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "customer_research_agent_2",
                                  source="Customer Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Motivation Mapping ─────────────────────────────────────────
    print(f"  [Phase 3/4] Motivation Mapping...")
    result = call_llm_json("""Map the emotional journey of someone seeking help with {topic}.

From first awareness to purchase decision. What are they feeling at each stage?

Output JSON array with: stage, emotion, need, barrier, potential_intervention."""
    , task="customer_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "customer_research_agent",
                              source="Customer Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "customer_research_agent_3",
                                  source="Customer Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Objection Catalog ─────────────────────────────────────────
    print(f"  [Phase 4/4] Objection Catalog...")
    result = call_llm_json("""Catalog the top 10 objections people have when considering a purchase for {topic} digital products.

For each: objection_text, frequency (HIGH/MEDIUM/LOW), underlying_fear, effective_response.

Output JSON array."""
    , task="customer_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "customer_research_agent",
                              source="Customer Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "customer_research_agent_4",
                                  source="Customer Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Customer Research Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Customer Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
