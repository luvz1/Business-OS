"""Keyword Research Agent — Extracts and analyzes high-value keywords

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


def _phases(topic, evidence, results):
    """Run all phases sequentially with shared results dict."""
    pass


def run(topic="nervous system regulation"):
    agent_execution_banner("Keyword Research Agent", topic, ["Seed Expansion", "Volume Assessment", "Intent Classification", "Priority Scoring"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Seed Expansion ─────────────────────────────────────────
    print(f"  [Phase 1/4] Seed Expansion...")
    result = call_llm_json("""Generate 15 keyword seeds for {topic}.

Include head terms, long-tail variations, and question-based queries.

Output JSON array with: keyword, search_volume_estimate (HIGH/MEDIUM/LOW), type (head/long-tail/question), relevance (1-10)."""
    , task="keyword_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "keyword_research_agent",
                              source="Keyword Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "keyword_research_agent_1",
                                  source="Keyword Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Volume Assessment ─────────────────────────────────────────
    print(f"  [Phase 2/4] Volume Assessment...")
    result = call_llm_json("""Classify search intent for each keyword in {topic}.

For each: intent_type (INFORMATIONAL/COMMERCIAL/TRANSACTIONAL/NAVIGATIONAL), user_goal, content_format_needed.

Output JSON array."""
    , task="keyword_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "keyword_research_agent",
                              source="Keyword Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "keyword_research_agent_2",
                                  source="Keyword Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Intent Classification ─────────────────────────────────────────
    print(f"  [Phase 3/4] Intent Classification...")
    result = call_llm_json("""Score and prioritize keywords for {topic} based on opportunity.

Priority = (relevance * demand) / difficulty

For each: keyword, relevance_score (1-10), demand_score (1-10), difficulty_score (1-10), priority_score (calculated), recommendation.

Output JSON array."""
    , task="keyword_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "keyword_research_agent",
                              source="Keyword Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "keyword_research_agent_3",
                                  source="Keyword Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Priority Scoring ─────────────────────────────────────────
    print(f"  [Phase 4/4] Priority Scoring...")
    result = call_llm_json("""Extract related questions and topics for top keywords.

For each keyword: 3 related questions, 2 related topics, 1 content idea.

Output JSON array."""
    , task="keyword_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "keyword_research_agent",
                              source="Keyword Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "keyword_research_agent_4",
                                  source="Keyword Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Keyword Research Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Keyword Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
