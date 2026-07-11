"""Gumroad Research Agent — Gumroad marketplace intelligence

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
    agent_execution_banner("Gumroad Research Agent", topic, ["Product Discovery", "Pricing Analysis", "Competitor Mapping", "Strategy"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Product Discovery ─────────────────────────────────────────
    print(f"  [Phase 1/4] Product Discovery...")
    result = call_llm_json("""Analyze Gumroad products in {topic} space.

Top products, formats, pricing, sales patterns.

Output JSON with: products (array), common_formats (array), price_range, top_sellers_characteristics."""
    , task="gumroad_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "gumroad_research_agent",
                              source="Gumroad Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "gumroad_research_agent_1",
                                  source="Gumroad Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Pricing Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Pricing Analysis...")
    result = call_llm_json("""Analyze pricing strategies on Gumroad for {topic}.

Price anchoring, tier structures, upsell patterns.

Output JSON with: pricing_tiers (array), common_anchors, upsell_patterns, bundle_strategies."""
    , task="gumroad_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "gumroad_research_agent",
                              source="Gumroad Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "gumroad_research_agent_2",
                                  source="Gumroad Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Competitor Mapping ─────────────────────────────────────────
    print(f"  [Phase 3/4] Competitor Mapping...")
    result = call_llm_json("""Map Gumroad competitors in {topic}.

For each: store_name, product_name, price, estimated_sales (if visible), rating, description_quality, cover_quality.

Output JSON array."""
    , task="gumroad_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "gumroad_research_agent",
                              source="Gumroad Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "gumroad_research_agent_3",
                                  source="Gumroad Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Strategy ─────────────────────────────────────────
    print(f"  [Phase 4/4] Strategy...")
    result = call_llm_json("""Generate Gumroad go-to-market strategy for {topic}.

Optimal pricing, product format, cover style, description structure, launch strategy.

Output JSON."""
    , task="gumroad_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "gumroad_research_agent",
                              source="Gumroad Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "gumroad_research_agent_4",
                                  source="Gumroad Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Gumroad Research Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Gumroad Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
