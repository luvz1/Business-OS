"""Search Intent Agent — Classifies and analyzes search intent patterns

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
    agent_execution_banner("Search Intent Agent", topic, ["Intent Discovery", "Intent-Content Mapping", "Journey Stage Analysis", "Optimization"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Intent Discovery ─────────────────────────────────────────
    print(f"  [Phase 1/4] Intent Discovery...")
    result = call_llm_json("""Analyze search intent patterns for {topic}.

What intents drive searches? How do they break down?

Output JSON with: intent_distribution (object with informational/commercial/transactional/navigational percentages), example_queries_per_intent (object)."""
    , task="search_intent_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "search_intent_agent",
                              source="Search Intent Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "search_intent_agent_1",
                                  source="Search Intent Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Intent-Content Mapping ─────────────────────────────────────────
    print(f"  [Phase 2/4] Intent-Content Mapping...")
    result = call_llm_json("""Map content types to search intents for {topic}.

What content format satisfies each intent?

Output JSON array with: intent, best_content_formats (array), examples, success_metrics."""
    , task="search_intent_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "search_intent_agent",
                              source="Search Intent Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "search_intent_agent_2",
                                  source="Search Intent Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Journey Stage Analysis ─────────────────────────────────────────
    print(f"  [Phase 3/4] Journey Stage Analysis...")
    result = call_llm_json("""Map search intents to buyer journey stages for {topic}.

Which intents correspond to awareness, consideration, decision?

Output JSON with: journey_map (object with stages), intent_progression (array), content_needs_per_stage (object)."""
    , task="search_intent_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "search_intent_agent",
                              source="Search Intent Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "search_intent_agent_3",
                                  source="Search Intent Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Optimization ─────────────────────────────────────────
    print(f"  [Phase 4/4] Optimization...")
    result = call_llm_json("""Generate search intent optimization recommendations for {topic}.

For each intent: content_recommendations, title_optimization, structure_tips, success_criteria.

Output JSON array."""
    , task="search_intent_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "search_intent_agent",
                              source="Search Intent Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "search_intent_agent_4",
                                  source="Search Intent Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Search Intent Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Search Intent Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
