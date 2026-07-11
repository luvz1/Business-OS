"""Review Mining Agent — Mines product reviews for intelligence and opportunities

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
    agent_execution_banner("Review Mining Agent", topic, ["Review Collection", "Sentiment Analysis", "Feature Extraction", "Opportunity Mining"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Review Collection ─────────────────────────────────────────
    print(f"  [Phase 1/4] Review Collection...")
    result = call_llm_json("""Collect review insights for products in {topic} space.

What are common themes across reviews?

Output JSON with: sources (array), total_reviews_analyzed, common_themes (array)."""
    , task="review_mining_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "review_mining_agent",
                              source="Review Mining Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "review_mining_agent_1",
                                  source="Review Mining Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Sentiment Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Sentiment Analysis...")
    result = call_llm_json("""Analyze sentiment in product reviews for {topic}.

What drives positive reviews? What drives negative?

Output JSON with: positive_drivers (array), negative_drivers (array), sentiment_distribution (object), net_promoter_estimate."""
    , task="review_mining_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "review_mining_agent",
                              source="Review Mining Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "review_mining_agent_2",
                                  source="Review Mining Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Feature Extraction ─────────────────────────────────────────
    print(f"  [Phase 3/4] Feature Extraction...")
    result = call_llm_json("""Extract feature requests from product reviews in {topic}.

What do customers wish existed?

Output JSON array with: feature_request, frequency, product_type, potential_impact."""
    , task="review_mining_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "review_mining_agent",
                              source="Review Mining Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "review_mining_agent_3",
                                  source="Review Mining Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Opportunity Mining ─────────────────────────────────────────
    print(f"  [Phase 4/4] Opportunity Mining...")
    result = call_llm_json("""Mine reviews for product opportunities in {topic}.

What's consistently missing? What would people pay for?

Output JSON with: opportunities (array), evidence (array), market_fit_estimate."""
    , task="review_mining_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "review_mining_agent",
                              source="Review Mining Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "review_mining_agent_4",
                                  source="Review Mining Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Review Mining Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Review Mining Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
