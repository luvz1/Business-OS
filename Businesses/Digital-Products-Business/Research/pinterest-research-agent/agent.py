"""Pinterest Research Agent — Pinterest trend and content research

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
    agent_execution_banner("Pinterest Research Agent", topic, ["Trend Discovery", "Pin Analysis", "Board Strategy", "Visual Content Ideas"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Trend Discovery ─────────────────────────────────────────
    print(f"  [Phase 1/4] Trend Discovery...")
    result = call_llm_json("""Analyze Pinterest trends for {topic}.

What's trending? What pin formats perform best? What seasonal patterns exist?

Output JSON with: trends (array), top_performing_formats (array), seasonal_patterns (array)."""
    , task="pinterest_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pinterest_research_agent",
                              source="Pinterest Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pinterest_research_agent_1",
                                  source="Pinterest Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Pin Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Pin Analysis...")
    result = call_llm_json("""Analyze top-performing pins in {topic}.

What makes them successful? Title patterns? Image styles? Descriptions?

Output JSON with: common_patterns (object), title_formulas (array), image_styles (array), description_length_avg."""
    , task="pinterest_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pinterest_research_agent",
                              source="Pinterest Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pinterest_research_agent_2",
                                  source="Pinterest Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Board Strategy ─────────────────────────────────────────
    print(f"  [Phase 3/4] Board Strategy...")
    result = call_llm_json("""Design a Pinterest board strategy for {topic}.

Which board categories? What pin mix? Posting frequency?

Output JSON with: board_categories (array), pin_mix (object), posting_frequency, optimization_tips (array)."""
    , task="pinterest_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pinterest_research_agent",
                              source="Pinterest Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pinterest_research_agent_3",
                                  source="Pinterest Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Visual Content Ideas ─────────────────────────────────────────
    print(f"  [Phase 4/4] Visual Content Ideas...")
    result = call_llm_json("""Generate visual content ideas for Pinterest in {topic}.

For each: concept, visual_style, text_overlay, target_board, hook.

Output JSON array."""
    , task="pinterest_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "pinterest_research_agent",
                              source="Pinterest Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "pinterest_research_agent_4",
                                  source="Pinterest Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Pinterest Research Agent complete.")
    return results

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Pinterest Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
