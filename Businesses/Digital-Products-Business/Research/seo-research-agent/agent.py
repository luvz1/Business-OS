"""SEO Research Agent — SEO opportunity research for content planning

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
    agent_execution_banner("SEO Research Agent", topic, ["Keyword Gap", "Content Audit", "Ranking Factors", "Recommendation"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Keyword Gap ─────────────────────────────────────────
    print(f"  [Phase 1/4] Keyword Gap...")
    result = call_llm_json("""Analyze SEO keyword gaps for {topic}.

What keywords should rank but don't? What are competitors ranking for?

Output JSON with: keyword_gaps (array), competitor_keywords (array), opportunity_scores (array)."""
    , task="seo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "seo_research_agent",
                              source="SEO Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "seo_research_agent_1",
                                  source="SEO Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Content Audit ─────────────────────────────────────────
    print(f"  [Phase 2/4] Content Audit...")
    result = call_llm_json("""Audit content opportunities for {topic} from an SEO perspective.

What content types are missing? What topics have low competition?

Output JSON with: content_gaps (array), low_competition_topics (array), quick_win_keywords (array)."""
    , task="seo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "seo_research_agent",
                              source="SEO Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "seo_research_agent_2",
                                  source="SEO Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Ranking Factors ─────────────────────────────────────────
    print(f"  [Phase 3/4] Ranking Factors...")
    result = call_llm_json("""Analyze ranking factors for {topic} search results.

What correlates with top rankings? Content length? Authority signals? Format?

Output JSON with: ranking_factors (object), content_length_range, authority_signals (array), format_preferences."""
    , task="seo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "seo_research_agent",
                              source="SEO Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "seo_research_agent_3",
                                  source="SEO Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Recommendation ─────────────────────────────────────────
    print(f"  [Phase 4/4] Recommendation...")
    result = call_llm_json("""Generate SEO content recommendations for {topic}.

For each: target_keyword, recommended_content_type, suggested_title, content_outline, internal_linking_strategy.

Output JSON array."""
    , task="seo_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "seo_research_agent",
                              source="SEO Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "seo_research_agent_4",
                                  source="SEO Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  SEO Research Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="SEO Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
