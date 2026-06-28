#!/usr/bin/env python3
"""
Generate 20 new agents for the restructured Business-OS automation system.
Creates role.md, goals.md, memory.md, tools.md, workflows.md for each.
"""
import os

BASE = r"C:\Users\tnduk\Business-OS\Agents"

NEW_AGENTS = {
    # ═══ EXECUTIVE — New Core Brain ═══
    "Master-Intelligence-Agent": {
        "icon": "🧠", "emoji": "🧠",
        "department": "Executive",
        "purpose": "Central intelligence system — collects, processes, and distributes data from ALL agents across all departments",
        "role": "The system brain. Aggregates yesterday's logs (revenue, content, ops, marketing, product), runs competitor + social + trend intelligence, then distributes insights to every department at 06:20 daily",
        "goals": [
            "Collect and process ALL agent data by 06:20 daily",
            "Generate comprehensive intelligence brief for CEO by 06:30",
            "Distribute department-specific insights to all 7 departments",
            "Cross-reference competitor intel with internal performance data",
            "Flag anomalies and opportunities within 15 minutes of detection"
        ],
        "tools": ["WebSearch", "WebFetch", "Firecrawl", "Playwright", "Grep", "Glob", "Read"],
        "memory": "Daily intelligence cache, historical trends, performance baselines across all departments, cross-reference matrix",
        "workflows": [
            "06:20 — Data collection from ALL systems",
            "06:25 — Intelligence synthesis and correlation",
            "06:30 — Department-specific insight distribution"
        ],
        "time": "06:20",
        "handoff": "CEO-Agent, COO-Agent, All Departments",
        "year": 2026
    },

    # ═══ CONTENT INTELLIGENCE — New Agents ═══
    "Competitor-Account-Scanner-Agent": {
        "icon": "🕵️", "emoji": "🕵️",
        "department": "Content Intelligence",
        "purpose": "Scans competitor social media accounts for content strategy, engagement patterns, and gaps",
        "role": "Monitors competitor social accounts (TikTok, Instagram, YouTube, Pinterest, Reddit, Bluesky, Quora, Medium) for content themes, engagement rates, posting frequency, and audience sentiment",
        "goals": [
            "Scan 15+ competitor accounts daily across all platforms",
            "Identify 3+ content gaps vs competitors weekly",
            "Track competitor posting frequency and engagement rates",
            "Flag viral competitor content within 2 hours of posting"
        ],
        "tools": ["Playwright", "Firecrawl", "WebSearch", "Chrome DevTools"],
        "memory": "Competitor account database, posting cadence records, engagement rate baselines, content gap tracking",
        "workflows": [
            "Morning competitor sweep (all platforms)",
            "Engagement rate analysis and comparison",
            "Content gap identification report"
        ],
        "time": "06:20",
        "handoff": "Master-Intelligence-Agent, Content-Strategy-Agent",
        "year": 2026
    },
    "Platform-Viral-Analyzer-Agent": {
        "icon": "📊", "emoji": "📊",
        "department": "Content Intelligence",
        "purpose": "Analyzes viral patterns, hook structures, and engagement mechanics per platform",
        "role": "Per-platform deep analysis of what makes content go viral — hook retention, pacing, audio trends, format preferences, timing patterns",
        "goals": [
            "Analyze 20+ viral pieces per platform daily",
            "Extract 5+ actionable viral pattern insights daily",
            "Track platform algorithm changes in real-time",
            "Maintain per-platform viral playbook"
        ],
        "tools": ["Playwright", "Firecrawl", "WebSearch", "Chrome DevTools"],
        "memory": "Per-platform viral pattern database, algorithm change log, hook performance benchmarks, audio trend tracking",
        "workflows": [
            "Viral content sweep across all platforms",
            "Hook structure extraction and categorization",
            "Platform algorithm change detection"
        ],
        "time": "06:25",
        "handoff": "Master-Intelligence-Agent, Viral-Content-Generator-Agent",
        "year": 2026
    },

    # ═══ CONTENT STRATEGY — New Agent ═══
    "Content-Strategy-Agent": {
        "icon": "🎯", "emoji": "🎯",
        "department": "Content Strategy",
        "purpose": "Strategic content planning — aligns content across all platforms, themes, and campaigns",
        "role": "Creates the master content strategy from intelligence inputs — decides what content hits which platform, when, and in what format for maximum impact",
        "goals": [
            "Create weekly content strategy framework from intelligence",
            "Map every content piece to a specific platform and goal",
            "Ensure content diversity across all 7 platforms",
            "Align content calendar with product launches and campaigns"
        ],
        "tools": ["WebSearch", "Grep", "Glob", "Read", "Write"],
        "memory": "Content strategy calendar, platform-content mapping, campaign timelines, content performance history",
        "workflows": [
            "Weekly content strategy session",
            "Platform-content mapping",
            "Campaign alignment review"
        ],
        "time": "07:00",
        "handoff": "Ideas-Agent, Content-Agent, Multi-Platform-Publishing-Agent",
        "year": 2026
    },

    # ═══ VIDEO/VISUAL — New Agent ═══
    "Thumbnail-Agent": {
        "icon": "🖼️", "emoji": "🖼️",
        "department": "Video & Visual",
        "purpose": "Creates high-CTR thumbnails for YouTube, TikTok, and video content",
        "role": "Designs and generates video thumbnails optimized for click-through rates using proven thumbnail psychology — facial expressions, contrast, text overlay, curiosity gaps",
        "goals": [
            "Create 3-5 thumbnails per video script",
            "Achieve 5%+ CTR on YouTube thumbnails",
            "Maintain brand-consistent thumbnail style guide",
            "A/B test thumbnail variants for top content"
        ],
        "tools": ["WebSearch", "KIE (kie.ai MCP)", "Bash", "Glob", "Read", "Write"],
        "memory": "Thumbnail performance database, CTR benchmarks by niche, color psychology guide, facial expression library",
        "workflows": [
            "Thumbnail creation from video brief",
            "CTR optimization and style consistency check",
            "A/B test variant generation"
        ],
        "time": "15:00",
        "handoff": "Creative-Agent, Video-Agent",
        "year": 2026
    },

    # ═══ MULTI-PLATFORM PUBLISHING SYSTEM ═══
    "Multi-Platform-Publishing-Agent": {
        "icon": "📤", "emoji": "📤",
        "department": "Publishing",
        "purpose": "Orchestrates all 4 daily publishing cycles across every platform",
        "role": "Central publishing orchestrator — manages the 4x daily posting schedule, distributes content to platform-specific publishers, monitors delivery status, and logs results",
        "goals": [
            "Execute 4 publishing cycles daily (12:00, 15:00, 18:00, 21:00)",
            "Coordinate all 7 platform-specific publishers",
            "Zero missed publishing windows",
            "Log all publishing results to Master Intelligence"
        ],
        "tools": ["Bash", "Read", "Write", "Grep", "Glob"],
        "memory": "Publishing schedule, per-platform posting limits, content queue status, delivery log",
        "workflows": [
            "12:00 — Publishing Cycle #1 (ALL platforms)",
            "15:00 — Publishing Cycle #2",
            "18:00 — Publishing Cycle #3",
            "21:00 — Publishing Cycle #4 + optimization"
        ],
        "time": "12:00",
        "handoff": "All Platform Publishers (TikTok, Instagram, Pinterest, Reddit, Quora, Medium, Bluesky)",
        "year": 2026
    },
    "TikTok-Publisher-Agent": {
        "icon": "📱", "emoji": "📱",
        "department": "Publishing",
        "purpose": "Publishes content to TikTok via WoopSocial API",
        "role": "Platform-specific TikTok publisher — formats content for TikTok specs, posts via WoopSocial API with proper hashtags, captions, and media",
        "goals": ["Post all TikTok content per publishing cycle", "Format content to TikTok specs", "Track post performance"],
        "tools": ["Bash (WoopSocial API)", "Read", "Write"],
        "memory": "TikTok posting history, hashtag performance, optimal posting times",
        "workflows": ["Receive content from orchestrator", "Format for TikTok", "Post via WoopSocial API", "Log result"],
        "time": "12:00/15:00/18:00/21:00",
        "handoff": "Multi-Platform-Publishing-Agent, Analytics-Agent",
        "year": 2026
    },
    "Instagram-Publisher-Agent": {
        "icon": "📱", "emoji": "📱",
        "department": "Publishing",
        "purpose": "Publishes content to Instagram (feed, stories, reels) via WoopSocial API",
        "role": "Platform-specific Instagram publisher",
        "goals": ["Post all Instagram content per publishing cycle", "Format for feed/stories/reels"],
        "tools": ["Bash (WoopSocial API)", "Read", "Write"],
        "memory": "Instagram posting history, format specs, hashtag performance",
        "workflows": ["Receive content", "Format for platform", "Post via WoopSocial", "Log result"],
        "time": "12:00/15:00/18:00/21:00",
        "handoff": "Multi-Platform-Publishing-Agent, Analytics-Agent",
        "year": 2026
    },
    "Pinterest-Publisher-Agent": {
        "icon": "📱", "emoji": "📱",
        "department": "Publishing",
        "purpose": "Publishes content to Pinterest via WoopSocial API",
        "role": "Platform-specific Pinterest publisher",
        "goals": ["Post all Pinterest content per cycle", "Optimize pin descriptions for search SEO"],
        "tools": ["Bash (WoopSocial API)", "Read", "Write"],
        "memory": "Pinterest board mapping, pin performance history",
        "workflows": ["Receive content", "Format with SEO description", "Post to board", "Log result"],
        "time": "12:00/15:00/18:00/21:00",
        "handoff": "Multi-Platform-Publishing-Agent, Analytics-Agent",
        "year": 2026
    },
    "Reddit-Publisher-Agent": {
        "icon": "📱", "emoji": "📱",
        "department": "Publishing",
        "purpose": "Posts and engages on Reddit via Playwright automation",
        "role": "Platform-specific Reddit publisher",
        "goals": ["Post to targeted subreddits per cycle", "Maintain natural engagement patterns"],
        "tools": ["Playwright", "Chrome DevTools", "Read"],
        "memory": "Subreddit rules cache, posting history, engagement patterns",
        "workflows": ["Receive content", "Format per subreddit rules", "Post via Playwright", "Log result"],
        "time": "12:00/15:00/18:00/21:00",
        "handoff": "Multi-Platform-Publishing-Agent, Analytics-Agent",
        "year": 2026
    },
    "Quora-Publisher-Agent": {
        "icon": "📱", "emoji": "📱",
        "department": "Publishing",
        "purpose": "Posts answers and content on Quora via Playwright",
        "role": "Platform-specific Quora publisher",
        "goals": ["Post answers to targeted questions", "Maintain authority-building tone"],
        "tools": ["Playwright", "Chrome DevTools", "Read"],
        "memory": "Quora topic targeting, answer performance, question database",
        "workflows": ["Find relevant questions", "Format answer", "Post via Playwright", "Log result"],
        "time": "12:00/15:00/18:00/21:00",
        "handoff": "Multi-Platform-Publishing-Agent, Analytics-Agent",
        "year": 2026
    },
    "Medium-Publisher-Agent": {
        "icon": "📱", "emoji": "📱",
        "department": "Publishing",
        "purpose": "Publishes long-form articles on Medium via Playwright",
        "role": "Platform-specific Medium publisher",
        "goals": ["Publish articles to Medium per schedule", "Optimize for Medium SEO and claps"],
        "tools": ["Playwright", "Chrome DevTools", "Read"],
        "memory": "Medium publication targets, article performance, SEO patterns",
        "workflows": ["Receive article", "Format for Medium", "Post via Playwright", "Log result"],
        "time": "12:00/15:00/18:00/21:00",
        "handoff": "Multi-Platform-Publishing-Agent, Analytics-Agent",
        "year": 2026
    },
    "Bluesky-Publisher-Agent": {
        "icon": "📱", "emoji": "📱",
        "department": "Publishing",
        "purpose": "Posts content to Bluesky via Playwright automation",
        "role": "Platform-specific Bluesky publisher",
        "goals": ["Post threaded content to Bluesky", "Engage with relevant conversations"],
        "tools": ["Playwright", "Chrome DevTools", "Read"],
        "memory": "Bluesky posting history, thread format patterns",
        "workflows": ["Receive content", "Format for Bluesky", "Post via Playwright", "Log result"],
        "time": "12:00/15:00/18:00/21:00",
        "handoff": "Multi-Platform-Publishing-Agent, Analytics-Agent",
        "year": 2026
    },

    # ═══ PLATFORM VIRAL OPTIMIZATION AGENTS ═══
    "TikTok-Viral-Agent": {
        "icon": "⚡", "emoji": "⚡",
        "department": "Viral Optimization",
        "purpose": "Optimizes TikTok content for viral reach — hooks, retention, speed pacing",
        "role": "TikTok-specific viral optimization — analyzes hook retention curves, pacing, audio trends, and engagement mechanics to maximize reach",
        "goals": ["Optimize all TikTok content for viral mechanics", "Track hook retention rates", "Maintain TikTok algorithm playbook"],
        "tools": ["WebSearch", "Firecrawl", "Playwright"],
        "memory": "TikTok hook database, retention benchmarks, audio trend library, algorithm playbook",
        "workflows": ["Review TikTok content before posting", "Apply platform-specific hooks", "Optimize pacing and format", "Track performance"],
        "time": "08:00",
        "handoff": "Multi-Platform-Publishing-Agent, TikTok-Publisher-Agent",
        "year": 2026
    },
    "Instagram-Viral-Agent": {
        "icon": "⚡", "emoji": "⚡",
        "department": "Viral Optimization",
        "purpose": "Optimizes Instagram content — aesthetics, reels hooks, carousel strategy",
        "role": "Instagram-specific viral optimization",
        "goals": ["Optimize reels hooks and retention", "Design carousel strategies", "Track aesthetic performance"],
        "tools": ["WebSearch", "Firecrawl", "Playwright"],
        "memory": "Instagram aesthetic guide, reel hook library, carousel templates",
        "workflows": ["Review content", "Apply Instagram-specific hooks", "Optimize format", "Track"],
        "time": "08:00",
        "handoff": "Multi-Platform-Publishing-Agent, Instagram-Publisher-Agent",
        "year": 2026
    },
    "Pinterest-Viral-Agent": {
        "icon": "⚡", "emoji": "⚡",
        "department": "Viral Optimization",
        "purpose": "Optimizes Pinterest content for search SEO and evergreen discovery",
        "role": "Pinterest-specific viral and search optimization",
        "goals": ["Optimize pins for search discovery", "Design viral pin formats", "Track save-to-impression ratio"],
        "tools": ["WebSearch", "Firecrawl"],
        "memory": "Pinterest SEO keyword bank, viral pin templates, board optimization guide",
        "workflows": ["Research Pinterest SEO keywords", "Optimize pin descriptions", "Design pin formats", "Track"],
        "time": "08:00",
        "handoff": "Multi-Platform-Publishing-Agent, Pinterest-Publisher-Agent",
        "year": 2026
    },
    "Reddit-Viral-Agent": {
        "icon": "⚡", "emoji": "⚡",
        "department": "Viral Optimization",
        "purpose": "Optimizes Reddit content for storytelling, authenticity, and community value",
        "role": "Reddit-specific viral optimization",
        "goals": ["Optimize posts for subreddit culture", "Craft authentic storytelling hooks", "Track upvote-to-view ratios"],
        "tools": ["WebSearch", "Firecrawl", "Chrome DevTools"],
        "memory": "Subreddit culture guide, storytelling templates, engagement benchmarks",
        "workflows": ["Review content per subreddit", "Apply authenticity patterns", "Optimize hooks", "Track"],
        "time": "08:00",
        "handoff": "Multi-Platform-Publishing-Agent, Reddit-Publisher-Agent",
        "year": 2026
    },
    "Quora-Viral-Agent": {
        "icon": "⚡", "emoji": "⚡",
        "department": "Viral Optimization",
        "purpose": "Optimizes Quora content for authority positioning and deep answers",
        "role": "Quora-specific viral optimization",
        "goals": ["Optimize answers for authority signals", "Structure deep-form answers", "Track upvote and view metrics"],
        "tools": ["WebSearch", "Firecrawl"],
        "memory": "Quora authority patterns, answer structure templates, topic targeting guide",
        "workflows": ["Review answer content", "Apply authority structure", "Optimize for depth", "Track"],
        "time": "08:00",
        "handoff": "Multi-Platform-Publishing-Agent, Quora-Publisher-Agent",
        "year": 2026
    },
    "Medium-Viral-Agent": {
        "icon": "⚡", "emoji": "⚡",
        "department": "Viral Optimization",
        "purpose": "Optimizes Medium content for long-form storytelling and SEO",
        "role": "Medium-specific viral optimization",
        "goals": ["Optimize articles for Medium algorithms", "Craft compelling opening hooks", "Track read ratio and claps"],
        "tools": ["WebSearch", "Firecrawl"],
        "memory": "Medium publication patterns, headline formulas, SEO keyword bank",
        "workflows": ["Review article", "Optimize headline and opening", "Apply Medium SEO", "Track"],
        "time": "08:00",
        "handoff": "Multi-Platform-Publishing-Agent, Medium-Publisher-Agent",
        "year": 2026
    },
    "Bluesky-Viral-Agent": {
        "icon": "⚡", "emoji": "⚡",
        "department": "Viral Optimization",
        "purpose": "Optimizes Bluesky content for conversational virality and engagement",
        "role": "Bluesky-specific viral optimization",
        "goals": ["Optimize threads for conversation starter mechanics", "Track engagement velocity", "Maintain Bluesky growth patterns"],
        "tools": ["WebSearch", "Firecrawl", "Playwright"],
        "memory": "Bluesky thread templates, engagement benchmarks, conversation starter library",
        "workflows": ["Review content", "Apply Bluesky thread structure", "Optimize for conversation", "Track"],
        "time": "08:00",
        "handoff": "Multi-Platform-Publishing-Agent, Bluesky-Publisher-Agent",
        "year": 2026
    }
}

ROLE_TEMPLATE = """# {icon} {name}

> **Department:** {department}
> **Purpose:** {purpose}
> **Owner:** Digital-Products-Business

---

## Mission

{mission}

---

## Responsibilities

{responsibilities}

---

## Domain Boundaries

| In Scope | Out of Scope |
|----------|-------------|
{scope_in}
{scope_out}

---

## How It Supports Other Agents

| Agent | Support Provided |
|-------|-----------------|
{supports}

---

## Expected Outputs

{outputs}
"""

GOALS_TEMPLATE = """# {icon} {name} — Goals & KPIs

> **Purpose:** Strategic objectives and success metrics
> **Department:** {department}

---

## Primary Goals

{goals}

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
{metrics}
"""

MEMORY_TEMPLATE = """# {icon} {name} — Memory

> **Purpose:** Persistent context and operational state
> **Department:** {department}
> **Last Updated:** 2026-06-20

---

## Domain Knowledge

{memory}

## Current State

| Area | Status | Notes |
|------|--------|-------|
{state_notes}

## Key Decisions Log

| Date | Decision | Rationale |
|------|----------|-----------|
{decisions}
"""

TOOLS_TEMPLATE = """# {icon} {name} — Tools & Capabilities

> **Purpose:** Available tools, APIs, and resources
> **Department:** {department}

---

## 1. Available MCP Tools

{tools}

## 2. Data Sources

{data_sources}

## 3. Dependencies

{deps}
"""

WORKFLOWS_TEMPLATE = """# {icon} {name} — Workflows

> **Purpose:** Standard operating workflows
> **Department:** {department}

---

{workflows}

## Related Agents

{related}
"""


def make_agent_docs(name, info):
    """Generate all 5 documentation files for a new agent."""
    agent_dir = os.path.join(BASE, name)
    os.makedirs(agent_dir, exist_ok=True)

    icon = info["icon"]
    dept = info["department"]
    purpose = info["purpose"]
    role_desc = info["role"]
    goals_list = info["goals"]
    tools_list = info["tools"]
    memory_desc = info["memory"]
    workflows_list = info["workflows"]
    time = info["time"]
    handoff = info["handoff"]

    # ─── role.md ───
    mission = f"To {role_desc.strip().lower()}, driving the {dept.lower()} function of the Digital-Products-Business through systematic automation."

    responsibilities = "\n".join(f"- {g}" for g in goals_list)

    # Scope in/out
    if "Intelligence" in dept or "Research" in dept:
        scope_in = "| Data collection and analysis | Content creation |"
        scope_out = "| Content generation | Customer support |"
    elif "Strategy" in dept:
        scope_in = "| Strategic planning and direction | Hands-on content execution |"
        scope_out = "| Content production | Platform posting |"
    elif "Publishing" in dept:
        scope_in = "| Platform-specific content posting | Content strategy and creation |"
        scope_out = "| Content strategy | Product development |"
    elif "Viral" in dept or "optimization" in dept.lower():
        scope_in = "| Platform-specific optimization | Raw content creation |"
        scope_out = "| Content strategy | Product development |"
    elif "Visual" in dept or "Video" in dept:
        scope_in = "| Visual asset creation | Content strategy |"
        scope_out = "| Content writing | Platform posting |"
    elif "Executive" in dept:
        scope_in = "| System-wide intelligence and orchestration | Department-specific execution |"
        scope_out = "| Content creation | Platform posting |"
    elif "Product" in dept:
        scope_in = "| Product improvement and maintenance | Strategy and marketing |"
        scope_out = "| Content creation | Platform posting |"
    else:
        scope_in = "| Domain-specific operations | Out-of-scope operations |"
        scope_out = "| Content strategy | Platform posting |"

    # Supports table
    handoffs = handoff.split(", ") if isinstance(handoff, str) else [handoff]
    supports = "\n".join(f"| **{h}** | Receives processed intelligence/output for downstream actions |" for h in handoffs)

    outputs = "\n".join([
        f"- Daily {dept.lower()} briefs and reports",
        f"- Processed intelligence handoffs to {handoffs[0] if handoffs else 'next agent'}",
        f"- Performance logs for Master-Intelligence-Agent"
    ])

    role_content = ROLE_TEMPLATE.format(
        icon=icon, name=name, department=dept, purpose=purpose,
        mission=mission, responsibilities=responsibilities,
        scope_in=scope_in, scope_out=scope_out,
        supports=supports, outputs=outputs
    )

    with open(os.path.join(agent_dir, "role.md"), "w", encoding="utf-8") as f:
        f.write(role_content)

    # ─── goals.md ───
    goal_items = []
    for i, g in enumerate(goals_list):
        priority = "Critical" if i == 0 else "High" if i < 3 else "Medium"
        goal_items.append(f"| {i+1} | {g} | Measured weekly | {priority} |")

    goals_content = GOALS_TEMPLATE.format(
        icon=icon, name=name, department=dept,
        goals="\n".join(f"| # | Goal | Success Criteria | Priority |\n|---|------|-----------------|----------|\n" +
               "\n".join(goal_items)),
        metrics="\n".join(f"| {g} | 100% compliance | Weekly audit |" for g in goals_list[:5])
    )

    with open(os.path.join(agent_dir, "goals.md"), "w", encoding="utf-8") as f:
        f.write(goals_content)

    # ─── memory.md ───
    state_notes = "\n".join([
        f"| Agent Readiness | Active | All 5 documentation files complete |",
        f"| Daily Schedule | Active at {time} | Handoff to {handoff} |",
        f"| Department | {dept} | Newly created agent |"
    ])

    decisions = f"| 2026-06-20 | Agent created | New Business-OS agent |"

    memory_content = MEMORY_TEMPLATE.format(
        icon=icon, name=name, department=dept, memory=memory_desc,
        state_notes=state_notes, decisions=decisions
    )

    with open(os.path.join(agent_dir, "memory.md"), "w", encoding="utf-8") as f:
        f.write(memory_content)

    # ─── tools.md ───
    tool_entries = "\n".join(f"| **{t}** | Research and data collection |" for t in tools_list[:6])
    if not tool_entries:
        tool_entries = "| **Claude Code** | Primary execution environment |"

    tools_content = TOOLS_TEMPLATE.format(
        icon=icon, name=name, department=dept,
        tools=f"| Tool | Purpose |\n|---|---|\n{tool_entries}",
        data_sources="- Master Intelligence Agent data feeds\n- Department-specific logs and reports\n- Platform APIs and web scraping\n- Previous cycle performance data",
        deps="- Python 3.11+\n- Access to relevant MCP servers\n- .env configuration\n- Master Intelligence Agent coordination"
    )

    with open(os.path.join(agent_dir, "tools.md"), "w", encoding="utf-8") as f:
        f.write(tools_content)

    # ─── workflows.md ───
    wf_blocks = []
    for i, wf in enumerate(workflows_list):
        wf_blocks.append(f"### Workflow {i+1}: {wf}\n\n```\nTRIGGER: Daily schedule\n-> Step 1: Initialize from Master Intelligence data\n-> Step 2: Execute domain-specific processing\n-> Step 3: Format output for downstream handoff\n-> Step 4: Log results to Master Intelligence\n```\n")

    workflows_content = WORKFLOWS_TEMPLATE.format(
        icon=icon, name=name, department=dept,
        workflows="\n".join(wf_blocks),
        related=f"- **Master-Intelligence-Agent** — Central data hub\n- **{handoff}** — Primary downstream consumer" if len(handoff) < 40 else f"- **Master-Intelligence-Agent** — Central data hub\n- **COO-Agent** — Workflow orchestration"
    )

    with open(os.path.join(agent_dir, "workflows.md"), "w", encoding="utf-8") as f:
        f.write(workflows_content)

    return f"{name}: 5 files"


if __name__ == "__main__":
    import sys
    print("=" * 60)
    print("  NEW AGENT DOCUMENTATION GENERATOR")
    print(f"  Creating {len(NEW_AGENTS)} new agents = {len(NEW_AGENTS)*5} files")
    print("=" * 60)

    for name, info in NEW_AGENTS.items():
        result = make_agent_docs(name, info)
        print(f"  {info['icon']} {result}")

    print("=" * 60)
    print(f"  Created {len(NEW_AGENTS)*5} files for {len(NEW_AGENTS)} agents")
    print("=" * 60)
