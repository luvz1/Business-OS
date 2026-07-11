"""Etsy Research Agent — Etsy marketplace product and trend research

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
    agent_execution_banner("Etsy Research Agent", topic, ["Category Scan", "Product Analysis", "Review Research", "Opportunity Mapping"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Category Scan ─────────────────────────────────────────
    print(f"  [Phase 1/4] Category Scan...")
    result = call_llm_json("""Scan Etsy for products in {topic} category.

Top listings, formats, pricing, materials/format types.

Output JSON with: top_listings (array), common_formats (array), price_range (object), popular_materials, seasonal_patterns."""
    , task="etsy_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "etsy_research_agent",
                              source="Etsy Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "etsy_research_agent_1",
                                  source="Etsy Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Product Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Product Analysis...")
    result = call_llm_json("""Analyze top Etsy products in {topic}.

What makes them successful? Title optimization? Tags? Photography?

Output JSON with: title_patterns (array), tag_strategies (array), photo_styles (array), description_patterns."""
    , task="etsy_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "etsy_research_agent",
                              source="Etsy Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "etsy_research_agent_2",
                                  source="Etsy Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Review Research ─────────────────────────────────────────
    print(f"  [Phase 3/4] Review Research...")
    result = call_llm_json("""Research Etsy reviews for {topic} products.

What do buyers love? What's missing? What would they buy more of?

Output JSON with: praise_themes (array), complaint_themes (array), unmet_needs (array), quality_signals (array)."""
    , task="etsy_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "etsy_research_agent",
                              source="Etsy Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "etsy_research_agent_3",
                                  source="Etsy Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Opportunity Mapping ─────────────────────────────────────────
    print(f"  [Phase 4/4] Opportunity Mapping...")
    result = call_llm_json("""Map Etsy product opportunities in {topic}.

What product types are underserved? What formats are trending up?

Output JSON with: opportunities (array), recommended_products (array), differentiation_angle."""
    , task="etsy_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "etsy_research_agent",
                              source="Etsy Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "etsy_research_agent_4",
                                  source="Etsy Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Etsy Research Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Etsy Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
