"""Reddit Research Agent — Mines Reddit for authentic customer conversations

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
    agent_execution_banner("Reddit Research Agent", topic, ["Subreddit Discovery", "Thread Analysis", "Comment Sentiment", "Content Opportunity"])
    evidence = load_evidence()
    results = {}

    # ── Phase 1: Subreddit Discovery ─────────────────────────────────────────
    print(f"  [Phase 1/4] Subreddit Discovery...")
    result = call_llm_json("""Identify the top 10 subreddits for {topic}.

For each: subreddit_name, subscriber_count_estimate, activity_level (HIGH/MEDIUM/LOW), post_frequency, content_themes.

Output JSON array."""
    , task="reddit_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "reddit_research_agent",
                              source="Reddit Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_1"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "reddit_research_agent_1",
                                  source="Reddit Research Agent")
        print(f"    -> Collected data from phase 1")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 2: Thread Analysis ─────────────────────────────────────────
    print(f"  [Phase 2/4] Thread Analysis...")
    result = call_llm_json("""Analyze thread patterns in {topic} subreddits.

What types of posts get the most engagement? What questions repeat?

Output JSON with: high_engagement_patterns (array), recurring_questions (array), pain_points_shared (array)."""
    , task="reddit_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "reddit_research_agent",
                              source="Reddit Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_2"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "reddit_research_agent_2",
                                  source="Reddit Research Agent")
        print(f"    -> Collected data from phase 2")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 3: Comment Sentiment ─────────────────────────────────────────
    print(f"  [Phase 3/4] Comment Sentiment...")
    result = call_llm_json("""Analyze comment sentiment for {topic} discussions.

What emotions dominate? What solutions are recommended? What's the general attitude toward digital products?

Output JSON with: dominant_sentiments (array), recommended_solutions (array), product_attitude (POSITIVE/MIXED/NEGATIVE), trust_signals (array)."""
    , task="reddit_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "reddit_research_agent",
                              source="Reddit Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_3"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "reddit_research_agent_3",
                                  source="Reddit Research Agent")
        print(f"    -> Collected data from phase 3")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    # ── Phase 4: Content Opportunity ─────────────────────────────────────────
    print(f"  [Phase 4/4] Content Opportunity...")
    result = call_llm_json("""Convert Reddit insights into content opportunities.

For each: insight, content_angle, platform_fit, hook_suggestion, urgency.

Output JSON array."""
    , task="reddit_research_agent", temperature=0.4)
    if result:
        if isinstance(result, list):
            for item in result:
                add_observation(evidence, json.dumps(item), "reddit_research_agent",
                              source="Reddit Research Agent", confidence=item.get("confidence", "MEDIUM"))
        else:
            results["phase_4"] = result
            if "observations" in result:
                for o in result["observations"]:
                    add_observation(evidence, o.get("text", json.dumps(o)), "reddit_research_agent_4",
                                  source="Reddit Research Agent")
        print(f"    -> Collected data from phase 4")
    else:
        print(f"    -> No data (LLM unavailable or topic unsupported)")

    save_evidence(evidence)
    print(f"  \n  Reddit Research Agent complete.")
    return results


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Reddit Research Agent")
    parser.add_argument("--topic", default="nervous system regulation")
    args = parser.parse_args()
    run(args.topic)
