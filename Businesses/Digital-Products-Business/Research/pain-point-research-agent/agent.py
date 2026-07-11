"""Pain Point Research Agent — Identifies and validates customer pain points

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
    agent_execution_banner("Pain Point Research Agent", topic, ["Pain Point Mining", "Severity Assessment", "Solution Mapping", "Validation"])
    evidence = load_evidence()
    results = {}

    # Phase 1: Pain Point Mining
    print(f"  [Phase 1/4] Pain Point Mining...")
    result = call_llm_json("""Mine pain points for {topic} from customer conversations.

What frustrates people? What keeps them up at night? What have they tried?

Output JSON array with: pain_point, source, evidence, emotional_weight (1-10), frequency."""
    , task="pain_point_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pain_point_research_agent",
                              source="Pain Point Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pain_point_research_agent_1",
                                  source="Pain Point Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # Phase 2: Severity Assessment
    print(f"  [Phase 2/4] Severity Assessment...")
    result = call_llm_json("""Assess severity of pain points in {topic}.

For each pain point: severity (CRITICAL/HIGH/MEDIUM/LOW), urgency, affected_demographics, willingness_to_pay_for_solution.

Output JSON array."""
    , task="pain_point_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pain_point_research_agent",
                              source="Pain Point Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pain_point_research_agent_2",
                                  source="Pain Point Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # Phase 3: Solution Mapping
    print(f"  [Phase 3/4] Solution Mapping...")
    result = call_llm_json("""Map solutions to pain points in {topic}.

For each pain point: current_solutions (array), solution_gaps (array), ideal_solution_characteristics, product_opportunity.

Output JSON array."""
    , task="pain_point_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pain_point_research_agent",
                              source="Pain Point Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pain_point_research_agent_3",
                                  source="Pain Point Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # Phase 4: Validation
    print(f"  [Phase 4/4] Validation...")
    result = call_llm_json("""Validate top pain points against evidence store.

Which pain points have the most evidence? Which are most actionable?

Output JSON with: validated_pain_points (array), evidence_counts (object), recommendations (array)."""
    , task="pain_point_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pain_point_research_agent",
                              source="Pain Point Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pain_point_research_agent_4",
                                  source="Pain Point Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Pain Point Research Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Pain Point Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
