"""Question Research Agent — Extracts and categorizes customer questions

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
    agent_execution_banner("Question Research Agent", topic, ["Question Harvesting", "Frequency Analysis", "Intent Classification", "Answer Blueprint"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Question Harvesting ─────────────────────────────────────────
    print(f"  [Phase 1/4] Question Harvesting...")
    result = call_llm_json("""Harvest customer questions about {topic} from all sources.

What are people asking? On Reddit? In reviews? On social media?

Output JSON array with: question, source, context, frequency (HIGH/MEDIUM/LOW)."""
    , task="question_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "question_research_agent",
                              source="Question Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "question_research_agent_1",
                                  source="Question Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Frequency Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Frequency Analysis...")
    result = call_llm_json("""Analyze question frequency patterns for {topic}.

Which questions repeat most? Which indicate purchase intent?

Output JSON with: high_frequency_questions (array), purchase_intent_questions (array), informational_questions (array)."""
    , task="question_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "question_research_agent",
                              source="Question Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "question_research_agent_2",
                                  source="Question Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Intent Classification ─────────────────────────────────────────
    print(f"  [Phase 3/4] Intent Classification...")
    result = call_llm_json("""Classify questions by search intent for {topic}.

For each question: intent (INFORMATIONAL/COMMERCIAL/TRANSACTIONAL), user_stage (AWARENESS/CONSIDERATION/DECISION), content_opportunity.

Output JSON array."""
    , task="question_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "question_research_agent",
                              source="Question Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "question_research_agent_3",
                                  source="Question Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Answer Blueprint ─────────────────────────────────────────
    print(f"  [Phase 4/4] Answer Blueprint...")
    result = call_llm_json("""Create answer blueprints for top questions in {topic}.

For each: question, answer_format, key_points (array), content_angle, seo_opportunity.

Output JSON array."""
    , task="question_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "question_research_agent",
                              source="Question Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "question_research_agent_4",
                                  source="Question Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Question Research Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Question Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
