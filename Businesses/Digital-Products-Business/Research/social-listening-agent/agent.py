"""Social Listening Agent — Monitors social media for brand and topic signals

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
    agent_execution_banner("Social Listening Agent", topic, ["Mention Scanning", "Sentiment Tracking", "Trend Correlation", "Alert Generation"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Mention Scanning ─────────────────────────────────────────
    print(f"  [Phase 1/4] Mention Scanning...")
    result = call_llm_json("""Scan social media for mentions and discussions of {topic}.

What's being said? Where? By whom?

Output JSON with: platforms (array), mention_volume, key_discussions (array), sentiment_breakdown (object)."""
    , task="social_listening_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "social_listening_agent",
                              source="Social Listening Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "social_listening_agent_1",
                                  source="Social Listening Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Sentiment Tracking ─────────────────────────────────────────
    print(f"  [Phase 2/4] Sentiment Tracking...")
    result = call_llm_json("""Track sentiment trends for {topic} across social platforms.

Is sentiment improving or declining? What drives sentiment shifts?

Output JSON with: overall_trend (IMPROVING/DECLINING/STABLE), platform_breakdown (object), sentiment_drivers (array), volatility."""
    , task="social_listening_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "social_listening_agent",
                              source="Social Listening Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "social_listening_agent_2",
                                  source="Social Listening Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Trend Correlation ─────────────────────────────────────────
    print(f"  [Phase 3/4] Trend Correlation...")
    result = call_llm_json("""Correlate social trends with market signals for {topic}.

What social trends match market opportunities?

Output JSON array with: social_trend, market_signal, correlation_strength (1-10), opportunity, timing."""
    , task="social_listening_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "social_listening_agent",
                              source="Social Listening Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "social_listening_agent_3",
                                  source="Social Listening Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Alert Generation ─────────────────────────────────────────
    print(f"  [Phase 4/4] Alert Generation...")
    result = call_llm_json("""Generate alerts based on social listening for {topic}.

What should the business act on NOW vs SOON vs WATCH?

Output JSON with: alerts (array with type, priority, signal, recommended_action)."""
    , task="social_listening_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "social_listening_agent",
                              source="Social Listening Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "social_listening_agent_4",
                                  source="Social Listening Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Social Listening Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Social Listening Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
