#!/usr/bin/env python3
"""Feedback Loop Engine — Connects audience monitoring to the product/content pipeline.

The closed-loop feedback system:
  1. Monitor → Collects comments/questions/objections from Reddit/Bluesky/Quora
  2. Analyze → Categorizes findings by theme, urgency, and opportunity
  3. Report → Generates structured insight briefs for each research agent
  4. Act → Triggers content updates, product improvements, messaging changes

Usage:
    python Scripts/monitoring/feedback_loop.py               # Full feedback cycle
    python Scripts/monitoring/feedback_loop.py --analyze     # Analyze existing data only
    python Scripts/monitoring/feedback_loop.py --report      # Generate insight briefs
    python Scripts/monitoring/feedback_loop.py --status      # Check loop health
"""

import json
import os
import sys
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from collections import Counter

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent
MONITOR_DIR = ROOT / "Analytics" / "monitoring"
INSIGHTS_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "audience-insights"
AGENTS_DIR = ROOT / "Agents"
SCRIPTS_DIR = ROOT / "Scripts"

# Known agent directories for routing insights
AGENT_ROUTES = {
    "pain_points": "Voice-of-Customer-Agent",
    "objections": "Voice-of-Customer-Agent",
    "questions": "Demand-Discovery-Agent",
    "language_patterns": "Voice-of-Customer-Agent",
    "content_gaps": "Gap-Analysis-Agent",
    "opportunities": "Product-Opportunity-Agent",
    "competitor_mentions": "Competition-Mining-Agent",
    "trends": "Trend-Monitoring-Agent",
}


def log(message: str, level: str = "INFO"):
    """Log feedback loop activity."""
    ts = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    print(f"  [{level}] {message}")


def run_monitor() -> bool:
    """Run the comment monitor to collect fresh data."""
    log("Running comment monitor...")
    monitor_script = SCRIPTS_DIR / "monitoring" / "comment_monitor.py"
    if not monitor_script.exists():
        log("Monitor script not found", "FAIL")
        return False
    result = subprocess.run([sys.executable, str(monitor_script), "--report"], capture_output=True)
    if result.returncode == 0:
        log("Comment monitor complete")
        return True
    else:
        log(f"Monitor failed: {result.stderr[:200]}", "FAIL")
        return False


def collect_monitoring_data(days_back: int = 7) -> list[dict]:
    """Collect all monitoring data from the last N days."""
    entries = []
    for i in range(days_back):
        d = datetime.now()
        from datetime import timedelta
        date_str = (d - timedelta(days=i)).strftime("%Y-%m-%d")
        monitor_file = MONITOR_DIR / f"monitor-{date_str}.jsonl"
        if monitor_file.exists():
            for line in monitor_file.read_text(encoding="utf-8").strip().split("\n"):
                if line.strip():
                    try:
                        entries.append(json.loads(line))
                    except json.JSONDecodeError:
                        pass
    return entries


def analyze_data(entries: list[dict]) -> dict:
    """Analyze collected monitoring data and categorize findings."""
    log(f"Analyzing {len(entries)} monitoring entries...")

    analysis = {
        "pain_points": Counter(),
        "questions": [],
        "objections": [],
        "language_patterns": Counter(),
        "topics": Counter(),
        "platform_activity": Counter(),
        "engagement_types": Counter(),
        "urgent_findings": [],
    }

    for entry in entries:
        platform = entry.get("platform", "unknown")
        event_type = entry.get("type", "unknown")
        data = entry.get("data", {})
        text = data.get("text", "") or ""

        analysis["platform_activity"][platform] += 1
        analysis["engagement_types"][event_type] += 1

        if not text:
            continue

        # Detect pain points
        pain_patterns = {
            "anxiety": ["anxiety", "anxious", "panic", "dread"],
            "sleep": ["sleep", "insomnia", "can't sleep", "wake up"],
            "overwhelm": ["overwhelm", "too much", "can't cope"],
            "rumination": ["ruminate", "spiral", "overthink", "racing thoughts"],
            "physical": ["tight", "tense", "chest", "heart", "sweat", "dizzy"],
            "focus": ["focus", "concentrate", "distracted"],
            "social": ["social", "people", "crowd", "public"],
            "work": ["work", "job", "career", "deadline"],
        }

        text_lower = text.lower()
        for category, keywords in pain_patterns.items():
            if any(kw in text_lower for kw in keywords):
                analysis["pain_points"][category] += 1

        # Detect questions
        if "?" in text:
            analysis["questions"].append({
                "text": text[:200],
                "platform": platform,
                "timestamp": entry.get("timestamp", ""),
            })

        # Detect objections
        objection_patterns = [
            "doesn't work", "does not work", "not working", "waste",
            "too expensive", "scam", "fake", "doubt", "skeptical",
            "tried everything", "nothing helps",
        ]
        if any(p in text_lower for p in objection_patterns):
            analysis["objections"].append({
                "text": text[:200],
                "platform": platform,
            })

        # Extract language patterns (common phrases)
        phrases = [p.strip() for p in text.split(".") if len(p.strip()) > 20 and len(p.strip()) < 100]
        for phrase in phrases:
            analysis["language_patterns"][phrase.lower().strip()] += 1

    # Detect urgent findings
    if analysis["pain_points"]:
        top_pain = analysis["pain_points"].most_common(1)[0]
        if top_pain[1] >= 3:
            analysis["urgent_findings"].append(
                f"High frequency pain point '{top_pain[0]}' ({top_pain[1]} mentions) — needs content response"
            )

    if len(analysis["questions"]) >= 5:
        analysis["urgent_findings"].append(
            f"{len(analysis['questions'])} questions detected — Content Research agents should address top queries"
        )

    return analysis


def route_insights(analysis: dict) -> dict[str, str]:
    """Route findings to the appropriate agents as structured insight briefs."""
    briefs = {}
    INSIGHTS_DIR.mkdir(parents=True, exist_ok=True)

    # Voice of Customer brief
    if analysis["pain_points"] or analysis["objections"]:
        voic_content = f"""# Voice of Customer — Insight Brief
**Generated:** {datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}

## Pain Points Detected
{chr(10).join(f'- **{k}**: {v} mentions' for k, v in analysis['pain_points'].most_common(10))}

## Objections Raised
{chr(10).join(f'- {o["text"][:100]}' for o in analysis['objections'][:5])}

## Language Patterns (Common Phrases)
{chr(10).join(f'- {phrase[:80]}' for phrase, count in analysis['language_patterns'].most_common(10))}

## Action Items
1. Update messaging to address top pain points
2. Prepare objection-handling content
3. Use audience language in next content batch
"""
        brief_path = INSIGHTS_DIR / f"insight-brief-voc-{datetime.now().strftime('%Y%m%d')}.md"
        brief_path.write_text(voic_content, encoding="utf-8")
        briefs["Voice-of-Customer-Agent"] = str(brief_path)
        log(f"Voice of Customer brief written")

    # Demand Discovery brief
    if analysis["questions"]:
        demand_content = f"""# Demand Discovery — Insight Brief
**Generated:** {datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}

## Questions People Are Asking
{chr(10).join(f'- [{q["platform"]}] {q["text"][:150]}' for q in analysis['questions'][:15])}

## Topic Demand Signals
{chr(10).join(f'- {k}: {v}' for k, v in analysis['pain_points'].most_common(10))}

## Action Items
1. Create content answering top questions
2. Add FAQ section to product page
3. Feed questions to Content Research agents for next cycle
"""
        brief_path = INSIGHTS_DIR / f"insight-brief-demand-{datetime.now().strftime('%Y%m%d')}.md"
        brief_path.write_text(demand_content, encoding="utf-8")
        briefs["Demand-Discovery-Agent"] = str(brief_path)
        log(f"Demand Discovery brief written")

    # Product Opportunity brief (if enough data)
    if len(analysis["questions"]) + len(analysis["objections"]) >= 5:
        opp_content = f"""# Product Opportunity — Insight Brief
**Generated:** {datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}

## Signals Summary
- Questions detected: {len(analysis['questions'])}
- Objections raised: {len(analysis['objections'])}
- Top pain points: {', '.join(k for k, _ in analysis['pain_points'].most_common(5))}

## Potential Opportunities
{chr(10).join(f'- Address: {k} (mentioned {v} times)' for k, v in analysis['pain_points'].most_common(3))}

## Competitor Signals
Check if competitors are addressing these topics.
[Manual review recommended]

## Recommended Actions
1. Evaluate creating new content modules for top pain points
2. Consider product updates based on recurring questions
3. Monitor competitor response to same topics
"""
        brief_path = INSIGHTS_DIR / f"insight-brief-opportunity-{datetime.now().strftime('%Y%m%d')}.md"
        brief_path.write_text(opp_content, encoding="utf-8")
        briefs["Product-Opportunity-Agent"] = str(brief_path)
        log(f"Product Opportunity brief written")

    # Gap Analysis brief
    gap_content = f"""# Gap Analysis — Insight Brief
**Generated:** {datetime.now(timezone.utc).isoformat().replace('+00:00', 'Z')}

## Content Gaps Identified
{chr(10).join(f'- **{k}**: {v} mentions — may need more content coverage' for k, v in analysis['pain_points'].most_common(5) if v >= 2)}

## Unanswered Questions
{chr(10).join(f'- {q["text"][:100]}' for q in analysis['questions'][:5] if '?' in q['text'] and 'More tools are inside' not in q['text'])}

## Action Items
1. Check if current Product covers top pain points
2. Identify content topics with high demand but low coverage
3. Feed gaps to Content Research for next cycle
"""
    brief_path = INSIGHTS_DIR / f"insight-brief-gaps-{datetime.now().strftime('%Y%m%d')}.md"
    brief_path.write_text(gap_content, encoding="utf-8")
    briefs["Gap-Analysis-Agent"] = str(brief_path)
    log(f"Gap Analysis brief written")

    return briefs


def update_agent_memory(agent_name: str, brief_path: str):
    """Append insight brief reference to the agent's memory.md."""
    agent_dir = AGENTS_DIR / agent_name
    if not agent_dir.exists():
        log(f"Agent directory not found: {agent_name}", "WARN")
        return

    memory_file = agent_dir / "memory.md"
    if not memory_file.exists():
        log(f"Memory file not found for {agent_name}", "WARN")
        return

    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M UTC")
    brief_rel = str(Path(brief_path).relative_to(ROOT))

    entry = f"\n| {timestamp} | New insight brief: [{brief_rel}](/{brief_rel}) | insight |"

    try:
        with open(memory_file, "a", encoding="utf-8") as f:
            f.write(entry)
        log(f"Updated {agent_name} memory with insight reference")
    except Exception as e:
        log(f"Failed to update {agent_name} memory: {e}", "FAIL")


def check_loop_health():
    """Check the health of the feedback loop pipeline."""
    print(f"\n{'='*60}")
    print(f"  FEEDBACK LOOP HEALTH CHECK")
    print(f"{'='*60}")

    # Check monitor data exists
    today = datetime.now().strftime("%Y-%m-%d")
    monitor_file = MONITOR_DIR / f"monitor-{today}.jsonl"
    if monitor_file.exists():
        lines = [l for l in monitor_file.read_text().strip().split("\n") if l]
        print(f"\n  Today's monitor data: {len(lines)} entries")
    else:
        print(f"\n  Today's monitor data: None (run --cycle to collect)")

    # Check insight files
    insight_files = list(INSIGHTS_DIR.glob("insight-brief-*.md"))
    print(f"  Insight briefs: {len(insight_files)} files")

    # Check agent memory files are updated
    for agent_name in AGENT_ROUTES.values():
        agent_dir = AGENTS_DIR / agent_name
        if agent_dir.exists():
            memory_file = agent_dir / "memory.md"
            if memory_file.exists():
                content = memory_file.read_text(encoding="utf-8")
                has_insights = "insight brief" in content.lower() or "insight-brief" in content.lower()
                status = "[UPDATED]" if has_insights else "[NO INSIGHTS]"
                print(f"  {agent_name:30s}: memory.md {status}")
            else:
                print(f"  {agent_name:30s}: [NO MEMORY FILE]")
        else:
            print(f"  {agent_name:30s}: [NOT CREATED]")

    # Check all pipeline stages
    print(f"\n  Pipeline Status:")
    stages = [
        ("1. Monitor", SCRIPTS_DIR / "monitoring" / "comment_monitor.py"),
        ("2. Analyze", SCRIPTS_DIR / "monitoring" / "feedback_loop.py"),
        ("3. Route Insights", INSIGHTS_DIR),
        ("4. Agent Memory", AGENTS_DIR / "Voice-of-Customer-Agent" / "memory.md"),
    ]
    for name, path in stages:
        status = "[OK]" if path.exists() else "[MISSING]"
        print(f"  {name:25s}: {status}")

    print()


def main():
    import argparse
    parser = argparse.ArgumentParser(description="Feedback Loop Engine")
    parser.add_argument("--analyze", action="store_true", help="Analyze existing data only")
    parser.add_argument("--report", action="store_true", help="Generate insight briefs from existing data")
    parser.add_argument("--status", action="store_true", help="Check loop health")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  FEEDBACK LOOP ENGINE")
    print(f"{'='*60}")

    if args.status:
        check_loop_health()
        return

    if args.analyze:
        entries = collect_monitoring_data()
        if not entries:
            log("No monitoring data found. Run comment_monitor.py first.", "WARN")
            return
        analysis = analyze_data(entries)
        log(f"Analysis complete: {len(analysis['pain_points'])} pain points, "
            f"{len(analysis['questions'])} questions, {len(analysis['objections'])} objections")
        return

    if args.report:
        entries = collect_monitoring_data()
        if not entries:
            log("No monitoring data found.", "WARN")
            return
        analysis = analyze_data(entries)
        briefs = route_insights(analysis)
        for agent, brief_path in briefs.items():
            update_agent_memory(agent, brief_path)
        log(f"Generated {len(briefs)} insight briefs")
        return

    # Full cycle: monitor -> analyze -> route -> update agent memory
    log("Starting full feedback cycle...")

    # Step 1: Monitor
    log("Step 1/4: Collecting audience data...")
    run_monitor()

    # Step 2: Analyze
    log("Step 2/4: Analyzing findings...")
    entries = collect_monitoring_data()
    if not entries:
        log("No data collected. Skipping brief generation.", "WARN")
        return
    analysis = analyze_data(entries)

    # Step 3: Route
    log("Step 3/4: Generating insight briefs...")
    briefs = route_insights(analysis)

    # Step 4: Update agent memory
    log("Step 4/4: Updating agent memory...")
    for agent, brief_path in briefs.items():
        update_agent_memory(agent, brief_path)

    # Summary
    print(f"\n  {'='*50}")
    print(f"  FEEDBACK CYCLE COMPLETE")
    print(f"  {'='*50}")
    print(f"  Data analyzed: {len(entries)} entries")
    print(f"  Pain points: {len(analysis['pain_points'])} categories")
    print(f"  Questions: {len(analysis['questions'])}")
    print(f"  Objections: {len(analysis['objections'])}")
    print(f"  Briefs generated: {len(briefs)}")
    for agent in briefs:
        print(f"    -> {agent}")
    print()


if __name__ == "__main__":
    main()
