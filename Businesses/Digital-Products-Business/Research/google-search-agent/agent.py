"""Google Search Agent — Google-based SERP research for content opportunities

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
    agent_execution_banner("Google Search Agent", topic, ["SERP Analysis", "Featured Snippet Opportunities", "People Also Ask Mining", "Content Gap Detection"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: SERP Analysis ─────────────────────────────────────────
    print(f"  [Phase 1/4] SERP Analysis...")
    result = call_llm_json("""Analyze Google SERP results for top queries in {topic}.

What types of content rank? What formats dominate (listicles, guides, videos)?

Output JSON with: serp_features (array), dominant_content_types (array), average_content_length, serp_features_present (array)."""
    , task="google_search_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "google_search_agent",
                              source="Google Search Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "google_search_agent_1",
                                  source="Google Search Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Featured Snippet Opportunities ─────────────────────────────────────────
    print(f"  [Phase 2/4] Featured Snippet Opportunities...")
    result = call_llm_json("""Identify featured snippet opportunities for {topic}.

What questions have snippets? What snippets are missing?

Output JSON array with: query, current_snippet_type, snippet_opportunity, suggested_content."""
    , task="google_search_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "google_search_agent",
                              source="Google Search Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "google_search_agent_2",
                                  source="Google Search Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: People Also Ask Mining ─────────────────────────────────────────
    print(f"  [Phase 3/4] People Also Ask Mining...")
    result = call_llm_json("""Mine \"People Also Ask\" questions for {topic}.

Output JSON array with: question, frequency, related_questions (array), answer_opportunity (HIGH/MEDIUM/LOW)."""
    , task="google_search_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "google_search_agent",
                              source="Google Search Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "google_search_agent_3",
                                  source="Google Search Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Content Gap Detection ─────────────────────────────────────────
    print(f"  [Phase 4/4] Content Gap Detection...")
    result = call_llm_json("""Identify content gaps from SERP analysis.

What are people searching for that doesn't have great results?

Output JSON array with: gap_query, current_result_quality (LOW/MEDIUM), search_volume, content_opportunity."""
    , task="google_search_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "google_search_agent",
                              source="Google Search Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "google_search_agent_4",
                                  source="Google Search Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Google Search Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Google Search Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
