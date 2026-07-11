"""Market Research Agent — Analyzes market size, segments, and trends for digital products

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


def _run_all_phases(topic, evidence, results):
    """Run all phases sequentially with shared results dict."""
    pass


def run(topic="nervous system regulation"):
    agent_execution_banner("Market Research Agent", topic, ["Market Sizing", "Segment Analysis", "Trend Mapping", "White Space Identification"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Market Sizing ─────────────────────────────────────────
    print(f"  [Phase 1/4] Market Sizing...")
    result = call_llm_json("""Research the market size and segments for: {topic}

Identify: market size trends, key segments, demographics, psychographics, growth rate.

Output JSON with: market_size_estimate, segments (array with name, size, growth_rate, characteristics), key_trends (array), white_space_opportunities (array).

Only output valid JSON, no markdown."""
    , task="market_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "market_research_agent",
                              source="Market Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "market_research_agent_1",
                                  source="Market Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Segment Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Segment Analysis...")
    result = call_llm_json("""Analyze the customer segments within the {topic} market.

For each segment: name, size_estimate, primary_need, willingness_to_pay (LOW/MEDIUM/HIGH), content_preferences.

Output JSON array."""
    , task="market_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "market_research_agent",
                              source="Market Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "market_research_agent_2",
                                  source="Market Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Trend Mapping ─────────────────────────────────────────
    print(f"  [Phase 3/4] Trend Mapping...")
    result = call_llm_json("""Map 5 emerging trends in {topic} that represent market opportunities.

For each trend: name, description, momentum (RISING/PEAKING/DECLINING), opportunity_size (SMALL/MEDIUM/LARGE), time_to_value (months).

Output JSON array."""
    , task="market_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "market_research_agent",
                              source="Market Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "market_research_agent_3",
                                  source="Market Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: White Space Identification ─────────────────────────────────────────
    print(f"  [Phase 4/4] White Space Identification...")
    result = call_llm_json("""Identify white space opportunities in the {topic} digital product market.

Areas where existing products don't serve customer needs well.

For each: opportunity_name, evidence_gap, target_audience, potential_revenue_model.

Output JSON array."""
    , task="market_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "market_research_agent",
                              source="Market Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "market_research_agent_4",
                                  source="Market Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Market Research Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Market Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
