"""News Monitoring Agent — Monitors news sources for relevant industry developments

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
    agent_execution_banner("News Monitoring Agent", topic, ["Source Scanning", "Article Analysis", "Impact Assessment", "Brief Generation"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Source Scanning ─────────────────────────────────────────
    print(f"  [Phase 1/4] Source Scanning...")
    result = call_llm_json("""Scan news sources for developments in {topic}.

What's happening? New research? Policy changes? Major publications?

Output JSON with: recent_developments (array), sources (array), topics (array), significance_levels."""
    , task="news_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "news_monitoring_agent",
                              source="News Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "news_monitoring_agent_1",
                                  source="News Monitoring Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Article Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Article Analysis...")
    result = call_llm_json("""Analyze key articles related to {topic}.

For each: headline, source, key_findings, implications, credibility (HIGH/MEDIUM/LOW).

Output JSON array."""
    , task="news_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "news_monitoring_agent",
                              source="News Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "news_monitoring_agent_2",
                                  source="News Monitoring Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Impact Assessment ─────────────────────────────────────────
    print(f"  [Phase 3/4] Impact Assessment...")
    result = call_llm_json("""Assess impact of news developments on {topic} business.

What changes mean opportunity? What changes mean threat?

Output JSON with: opportunities (array), threats (array), neutral_developments (array), recommended_actions (array)."""
    , task="news_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "news_monitoring_agent",
                              source="News Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "news_monitoring_agent_3",
                                  source="News Monitoring Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Brief Generation ─────────────────────────────────────────
    print(f"  [Phase 4/4] Brief Generation...")
    result = call_llm_json("""Generate news brief for {topic}.

Executive summary of key developments, impact analysis, recommended responses.

Output JSON with: executive_summary, key_developments (array), impact_matrix (object), recommended_actions (array)."""
    , task="news_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "news_monitoring_agent",
                              source="News Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "news_monitoring_agent_4",
                                  source="News Monitoring Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  News Monitoring Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="News Monitoring Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
