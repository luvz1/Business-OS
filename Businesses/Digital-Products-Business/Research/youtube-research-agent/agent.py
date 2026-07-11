"""YouTube Research Agent — YouTube content and trend research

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
    agent_execution_banner("YouTube Research Agent", topic, ["Channel Discovery", "Video Analysis", "Audience Engagement", "Script Opportunity"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Channel Discovery ─────────────────────────────────────────
    print(f"  [Phase 1/4] Channel Discovery...")
    result = call_llm_json("""Identify top YouTube channels in {topic}.

For each: channel_name, subscriber_range, content_style, avg_views, posting_frequency, audience_demographics.

Output JSON array."""
    , task="youtube_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "youtube_research_agent",
                              source="YouTube Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "youtube_research_agent_1",
                                  source="YouTube Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 2: Video Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Video Analysis...")
    result = call_llm_json("""Analyze top-performing videos in {topic} channels.

What makes them work? Title patterns? Thumbnail styles? Hook formulas? Length?

Output JSON with: common_title_patterns (array), thumbnail_elements (array), hook_formulas (array), optimal_length_range, engagement_patterns."""
    , task="youtube_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "youtube_research_agent",
                              source="YouTube Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "youtube_research_agent_2",
                                  source="YouTube Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 3: Audience Engagement ─────────────────────────────────────────
    print(f"  [Phase 3/4] Audience Engagement...")
    result = call_llm_json("""Analyze YouTube comments for {topic} videos.

What questions do viewers ask? What objections do they raise? What do they want more of?

Output JSON with: recurring_questions (array), viewer_objections (array), content_requests (array), sentiment_analysis."""
    , task="youtube_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "youtube_research_agent",
                              source="YouTube Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "youtube_research_agent_3",
                                  source="YouTube Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")


    # ── Phase 4: Script Opportunity ─────────────────────────────────────────
    print(f"  [Phase 4/4] Script Opportunity...")
    result = call_llm_json("""Generate video script opportunities for {topic}.

For each: video_title, target_audience, hook, structure, estimated_engagement, call_to_action.

Output JSON array."""
    , task="youtube_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "youtube_research_agent",
                              source="YouTube Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "youtube_research_agent_4",
                                  source="YouTube Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  YouTube Research Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="YouTube Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
