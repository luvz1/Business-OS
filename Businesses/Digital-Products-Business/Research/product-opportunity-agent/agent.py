"""Product Opportunity Agent — Identifies new product opportunities from market gaps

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
    agent_execution_banner("Product Opportunity Agent", topic, ["Gap Analysis", "Opportunity Scoring", "Competitive Positioning", "Recommendation"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Gap Analysis ─────────────────────────────────────────
    print(f"  [Phase 1/4] Gap Analysis...")
    result = call_llm_json("""Analyze product gaps in the {topic} market.

What needs do customers have that aren't well served? What product formats are underutilized?

Output JSON array with: gap_description, evidence, underserved_audience, opportunity_size (1-10), suggested_format (PDF/video/course/tool)."""
    , task="product_opportunity_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "product_opportunity_agent",
                              source="Product Opportunity Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "product_opportunity_agent_1",
                                  source="Product Opportunity Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 2: Opportunity Scoring ─────────────────────────────────────────
    print(f"  [Phase 2/4] Opportunity Scoring...")
    result = call_llm_json("""Score 5 product opportunities for {topic}.

For each: product_name, concept, target_audience, price_point, estimated_demand (HIGH/MEDIUM/LOW), differentiation, time_to_create.

Output JSON array."""
    , task="product_opportunity_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "product_opportunity_agent",
                              source="Product Opportunity Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "product_opportunity_agent_2",
                                  source="Product Opportunity Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 3: Competitive Positioning ─────────────────────────────────────────
    print(f"  [Phase 3/4] Competitive Positioning...")
    result = call_llm_json("""Analyze competitive positioning for a new product in {topic}.

Compare against 3 key competitors. What unique angle could win?

Output JSON with: competitive_landscape (array), differentiation_strategy, positioning_statement."""
    , task="product_opportunity_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "product_opportunity_agent",
                              source="Product Opportunity Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "product_opportunity_agent_3",
                                  source="Product Opportunity Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 4: Recommendation ─────────────────────────────────────────
    print(f"  [Phase 4/4] Recommendation...")
    result = call_llm_json("""Generate a product recommendation for {topic}.

Recommend the single best product opportunity with: name, description, target, price, format, key_features, go_to_market_angle.

Output JSON."""
    , task="product_opportunity_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "product_opportunity_agent",
                              source="Product Opportunity Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "product_opportunity_agent_4",
                                  source="Product Opportunity Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Product Opportunity Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Product Opportunity Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
