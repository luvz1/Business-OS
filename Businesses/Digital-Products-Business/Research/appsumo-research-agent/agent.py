"""AppSumo Research Agent — AppSumo deal and product trend analysis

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
    agent_execution_banner("AppSumo Research Agent", topic, ["Deal Analysis", "Category Trends", "Pricing Patterns", "Opportunity"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Deal Analysis ─────────────────────────────────────────
    print(f"  [Phase 1/4] Deal Analysis...")
    result = call_llm_json("""Analyze AppSumo deals related to {topic} or adjacent categories.

What's selling? What formats? What price points?

Output JSON with: deals (array), common_categories, price_range, deal_structure_patterns."""
    , task="appsumo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "appsumo_research_agent",
                              source="AppSumo Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "appsumo_research_agent_1",
                                  source="AppSumo Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Category Trends ─────────────────────────────────────────
    print(f"  [Phase 2/4] Category Trends...")
    result = call_llm_json("""Identify category trends on AppSumo relevant to {topic}.

What categories are heating up? What's declining?

Output JSON with: trending_categories (array), declining_categories (array), adjacent_opportunities (array)."""
    , task="appsumo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "appsumo_research_agent",
                              source="AppSumo Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "appsumo_research_agent_2",
                                  source="AppSumo Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Pricing Patterns ─────────────────────────────────────────
    print(f"  [Phase 3/4] Pricing Patterns...")
    result = call_llm_json("""Analyze pricing patterns on AppSumo for digital products.

Lifetime deals vs subscriptions, discount depths, tier structures.

Output JSON with: pricing_patterns (object), common_tiers, discount_ranges, upsell_strategies."""
    , task="appsumo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "appsumo_research_agent",
                              source="AppSumo Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "appsumo_research_agent_3",
                                  source="AppSumo Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Opportunity ─────────────────────────────────────────
    print(f"  [Phase 4/4] Opportunity...")
    result = call_llm_json("""Generate AppSumo-ready product opportunity for {topic}.

Product concept, ideal pricing, tier structure, launch strategy.

Output JSON."""
    , task="appsumo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "appsumo_research_agent",
                              source="AppSumo Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "appsumo_research_agent_4",
                                  source="AppSumo Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  AppSumo Research Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="AppSumo Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
