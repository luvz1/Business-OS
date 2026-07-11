"""Amazon Book Research Agent — Researches Amazon book market for competitive intelligence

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
    agent_execution_banner("Amazon Book Research Agent", topic, ["Category Analysis", "Top Seller Review", "Review Mining", "Opportunity Assessment"])
    evidence = load_evidence()
    results = {}

    # -- Phase 1: Category Analysis ------------------------------------------------
    print(f"  [Phase 1/4] Category Analysis...")
    result = call_llm_json("""Analyze the Amazon book market for {topic}.

Top categories, bestsellers, pricing ranges, review patterns.

Output JSON with: top_categories (array), price_range, avg_rating, avg_review_count, market_concentration."""
    , task="amazon_book_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "amazon_book_research_agent",
                              source="Amazon Book Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "amazon_book_research_agent_1",
                                  source="Amazon Book Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # -- Phase 2: Top Seller Review ------------------------------------------------
    print(f"  [Phase 2/4] Top Seller Review...")
    result = call_llm_json("""Review top 10 books on Amazon for {topic}.

For each: title, author, price, rating, review_count, format (paperback/Kindle/audio), table_of_contents_themes.

Output JSON array."""
    , task="amazon_book_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "amazon_book_research_agent",
                              source="Amazon Book Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "amazon_book_research_agent_2",
                                  source="Amazon Book Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # -- Phase 3: Review Mining ----------------------------------------------------
    print(f"  [Phase 3/4] Review Mining...")
    result = call_llm_json("""Mine Amazon reviews for {topic} books.

What do readers love? What do they complain about? What do they wish was different?

Output JSON with: common_praise (array), common_criticisms (array), feature_requests (array), emotional_triggers (array)."""
    , task="amazon_book_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "amazon_book_research_agent",
                              source="Amazon Book Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "amazon_book_research_agent_3",
                                  source="Amazon Book Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # -- Phase 4: Opportunity Assessment -------------------------------------------
    print(f"  [Phase 4/4] Opportunity Assessment...")
    result = call_llm_json("""Assess product opportunity vs Amazon books in {topic}.

What's missing from the market? What angle isn't covered?

Output JSON with: gap_analysis (array), opportunity_score (1-10), recommended_approach."""
    , task="amazon_book_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "amazon_book_research_agent",
                              source="Amazon Book Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "amazon_book_research_agent_4",
                                  source="Amazon Book Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Amazon Book Research Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Amazon Book Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
