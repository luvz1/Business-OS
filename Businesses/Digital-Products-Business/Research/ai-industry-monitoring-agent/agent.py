"""AI Industry Monitoring Agent — Monitors AI industry developments relevant to the business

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
    agent_execution_banner("AI Industry Monitoring Agent", topic, ["AI News Scanning", "Tool Discovery", "Application Assessment", "Integration Strategy"])
    evidence = load_evidence()
    results = {}

    # -- Phase 1: AI News Scanning -----------------------------------------
    print(f"  [Phase 1/4] AI News Scanning...")
    result = call_llm_json("""Scan AI industry news relevant to {topic} and digital content creation.

New tools, capabilities, API changes, policy developments.

Output JSON with: developments (array), relevance_levels, sources, timeline."""
    , task="ai_industry_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "ai_industry_monitoring_agent",
                              source="AI Industry Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "ai_industry_monitoring_agent_1",
                                  source="AI Industry Monitoring Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # -- Phase 2: Tool Discovery -----------------------------------------
    print(f"  [Phase 2/4] Tool Discovery...")
    result = call_llm_json("""Discover AI tools and platforms that could benefit {topic} content creation.

New LLMs, image generators, video tools, research tools.

Output JSON array with: tool_name, capability, relevance_to_business, adoption_difficulty, cost_estimate."""
    , task="ai_industry_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "ai_industry_monitoring_agent",
                              source="AI Industry Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "ai_industry_monitoring_agent_2",
                                  source="AI Industry Monitoring Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # -- Phase 3: Application Assessment -----------------------------------------
    print(f"  [Phase 3/4] Application Assessment...")
    result = call_llm_json("""Assess AI applications for {topic} business.

How can new AI capabilities improve content, research, product development?

Output JSON with: applications (array), impact_estimate, implementation_complexity, priority."""
    , task="ai_industry_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "ai_industry_monitoring_agent",
                              source="AI Industry Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "ai_industry_monitoring_agent_3",
                                  source="AI Industry Monitoring Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # -- Phase 4: Integration Strategy -----------------------------------------
    print(f"  [Phase 4/4] Integration Strategy...")
    result = call_llm_json("""Generate AI integration strategy for {topic} business.

What to adopt now? What to watch? What to ignore?

Output JSON with: adopt_now (array), watch_list (array), ignore_list (array), strategic_recommendations."""
    , task="ai_industry_monitoring_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "ai_industry_monitoring_agent",
                              source="AI Industry Monitoring Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "ai_industry_monitoring_agent_4",
                                  source="AI Industry Monitoring Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  AI Industry Monitoring Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="AI Industry Monitoring Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
