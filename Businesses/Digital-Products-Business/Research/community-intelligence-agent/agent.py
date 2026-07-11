"""Community Intelligence Agent — Monitors online communities for signals and patterns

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
    agent_execution_banner("Community Intelligence Agent", topic, ["Community Discovery", "Conversation Analysis", "Influencer Mapping", "Engagement Strategy"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Community Discovery ─────────────────────────────────────────
    print(f"  [Phase 1/4] Community Discovery...")
    result = call_llm_json("""Identify key online communities for {topic}.

Forums, Discords, Facebook groups, Slack communities, newsletters.

Output JSON array with: community_name, platform, member_count_estimate, activity_level, focus_areas, content_opportunity.""",
    task="community_intelligence_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "community_intelligence_agent",
                              source="Community Intelligence Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "community_intelligence_agent_1",
                                  source="Community Intelligence Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 2: Conversation Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Conversation Analysis...")
    result = call_llm_json("""Analyze conversations in {topic} communities.

What's being discussed? What questions go unanswered? What resources are shared?

Output JSON with: hot_topics (array), unanswered_questions (array), shared_resources (array), community_needs (array).""",
    task="community_intelligence_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "community_intelligence_agent",
                              source="Community Intelligence Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "community_intelligence_agent_2",
                                  source="Community Intelligence Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 3: Influencer Mapping ─────────────────────────────────────────
    print(f"  [Phase 3/4] Influencer Mapping...")
    result = call_llm_json("""Map influencers and thought leaders in {topic}.

Who drives conversations? Who has authority? Who's underfollowed but valuable?

Output JSON with: influencers (array), authority_score (1-10), content_focus, audience_size_estimate, engagement_rate.""",
    task="community_intelligence_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "community_intelligence_agent",
                              source="Community Intelligence Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "community_intelligence_agent_3",
                                  source="Community Intelligence Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 4: Engagement Strategy ─────────────────────────────────────────
    print(f"  [Phase 4/4] Engagement Strategy...")
    result = call_llm_json("""Generate community engagement strategy for {topic}.

How to add value? What content to share? Which communities to prioritize?

Output JSON with: priority_communities (array), content_strategy, engagement_tactics (array), value_add_ideas (array).""",
    task="community_intelligence_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "community_intelligence_agent",
                              source="Community Intelligence Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "community_intelligence_agent_4",
                                  source="Community Intelligence Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Community Intelligence Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Community Intelligence Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
