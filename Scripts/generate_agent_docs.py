#!/usr/bin/env python3
"""
Agent Documentation Generator
Generates role.md, goals.md, memory.md, tools.md, workflows.md for all 13 agents.
"""
import os

BASE = r"C:\Users\tnduk\Business-OS\Agents"

AGENTS = {
    "Demand-Discovery-Agent": {
        "icon": "🔍", "domain": "Demand discovery, search trend analysis, topic validation",
        "role": "Identifies what people are searching for in the wellness niche",
        "goals": ["5+ new high-demand topics identified daily", "90% of topics validated by search volume",
                   "0.1% early signal detection on emerging trends", "Feed 10+ validated topics/week to product pipeline"],
        "time": "10:00 AM", "handoff": "Competition-Mining-Agent",
        "tools": ["playwright (browser)", "firecrawl (web scraping)", "WebSearch (trend validation)", "python-dotenv", "pandas"],
        "memory": "Trend history, search volume baselines, seasonal patterns in wellness searches",
        "workflows": ["Morning trend scan (Google Trends + Reddit)", "Afternoon deep-dive validation", "Weekly pattern report"]
    },
    "Competition-Mining-Agent": {
        "icon": "🏆", "domain": "Competitor analysis, market positioning, competitive intelligence",
        "role": "Analyzes competitor products, strategies, and gaps",
        "goals": ["3-5 competitor products analyzed daily", "Competitor strategy brief updated weekly",
                   "Feature gap report generated weekly", "Price positioning map maintained monthly"],
        "time": "10:30 AM", "handoff": "Voice-of-Customer-Agent",
        "tools": ["playwright (browser)", "firecrawl (web scraping)", "WebSearch (competitor intel)", "python-dotenv"],
        "memory": "Competitor database, feature comparison matrix, pricing intelligence",
        "workflows": ["Daily competitor sweep", "Weekly strategic analysis", "Monthly market positioning review"]
    },
    "Comment-Mining-Agent": {
        "icon": "💬", "domain": "Social listening, comment analysis, pain point extraction",
        "role": "Extracts pain points, objections, and language patterns from audience comments",
        "goals": ["50+ comments scanned daily", "10+ pain points extracted and categorized",
                   "5+ language/objection patterns documented", "24h turnaround from comment to insight"],
        "time": "11:00 AM", "handoff": "Voice-of-Customer-Agent",
        "tools": ["playwright (browser)", "firecrawl (web scraping)", "chrome-devtools (browser automation)", "python-dotenv"],
        "memory": "Comment lexicon, recurring objection patterns, audience language archive",
        "workflows": ["Morning comment sweep", "Afternoon categorization", "Evening insight compilation"]
    },
    "Voice-of-Customer-Agent": {
        "icon": "🗣️", "domain": "Customer insights, feedback synthesis, persona development",
        "role": "Synthesizes all feedback sources into actionable customer insights",
        "goals": ["3+ synthesized insight briefs delivered weekly", "Pain point severity scoring maintained",
                   "Customer persona updates monthly", "Feedback source coverage across 4+ channels"],
        "time": "11:30 AM", "handoff": "Gap-Analysis-Agent",
        "tools": ["WebSearch (validation)", "python-dotenv"],
        "memory": "Customer persona files, pain point severity ratings, insight brief archive",
        "workflows": ["Daily feedback aggregation", "Insight brief generation", "Monthly persona refresh"]
    },
    "Gap-Analysis-Agent": {
        "icon": "🔎", "domain": "Market gap analysis, content gap identification, opportunity sizing",
        "role": "Identifies gaps between customer needs and current offerings",
        "goals": ["3+ content gaps identified weekly", "2+ product gaps identified monthly",
                   "Gap severity scoring maintained", "Competitor gap map updated weekly"],
        "time": "12:00 PM", "handoff": "Product-Opportunity-Agent",
        "tools": ["playwright (browser)", "firecrawl (web scraping)", "WebSearch", "python-dotenv"],
        "memory": "Gap severity scores, competitor-content matrix, unmet needs tracker",
        "workflows": ["Daily gap scan", "Weekly gap report", "Monthly opportunity mapping"]
    },
    "Product-Opportunity-Agent": {
        "icon": "💡", "domain": "Opportunity identification, product recommendation, market timing",
        "role": "Turns validated gaps into actionable product/content recommendations",
        "goals": ["3+ validated opportunity briefs weekly", "80% recommendation accuracy rate",
                   "Opportunity scoring model maintained", "Feasibility assessment for each opportunity"],
        "time": "2:00 PM", "handoff": "Product-Builder-Agent",
        "tools": ["firecrawl (web scraping)", "WebSearch (market validation)", "python-dotenv", "pandas"],
        "memory": "Opportunity scoring model, past recommendation outcomes, seasonal opportunity calendar",
        "workflows": ["Daily opportunity pipeline review", "Opportunity validation", "Weekly recommendation batch"]
    },
    "Product-Builder-Agent": {
        "icon": "🏗️", "domain": "Product creation, content development, asset production",
        "role": "Creates product assets: ebook updates, worksheets, toolkit additions",
        "goals": ["1 product update or new asset created per week",
                   "All assets follow brand template standards",
                   "Assets delivered within 48h of opportunity assignment",
                   "Version control maintained on all product files"],
        "time": "3:00 PM", "handoff": "Offer-Creation-Agent",
        "tools": ["python-dotenv"],
        "memory": "Asset templates, version history, product file inventory",
        "workflows": ["Product creation from opportunity brief", "Asset revision cycle", "Version and archive management"]
    },
    "Offer-Creation-Agent": {
        "icon": "🎁", "domain": "Offer creation, messaging formulation, hook development, CTA optimization",
        "role": "Creates compelling offers, hooks, and positioning from product features",
        "goals": ["2+ offer variants per product", "Hook A/B testing framework maintained",
                   "Offer positioning aligned with audience pain points", "CTA optimization cycle weekly"],
        "time": "4:00 PM", "handoff": "Content Department (Marketing)",
        "tools": ["python-dotenv"],
        "memory": "Hook library, offer template archive, past offer performance",
        "workflows": ["Offer creation from product brief", "Hook variant generation", "CTA effectiveness review"]
    },
    "Content-Template-Mining-Agent": {
        "icon": "📐", "domain": "Content template research, format analysis, pattern recognition",
        "role": "Identifies winning content templates and formats in the wellness niche",
        "goals": ["3+ winning templates identified weekly", "Template performance data tracked",
                   "New format discovery monthly", "Template library organized by content type"],
        "time": "10:00 AM", "handoff": "Ideas-Agent, Viral-Content-Generator-Agent",
        "tools": ["playwright (browser)", "firecrawl (web scraping)", "WebSearch", "python-dotenv"],
        "memory": "Template library, format performance scores, niche-specific format patterns",
        "workflows": ["Daily template discovery", "Template performance analysis", "Weekly format trend report"]
    },
    "Viral-Pattern-Research-Agent": {
        "icon": "📈", "domain": "Viral content analysis, hook research, emotional trigger mapping",
        "role": "Analyzes viral content patterns, hooks, and emotional triggers",
        "goals": ["5+ viral patterns analyzed weekly", "Hook formula database maintained",
                   "Emotional trigger mapping for wellness niche", "Pattern freshness check weekly"],
        "time": "10:30 AM", "handoff": "Hooks-Scripts-Agent, Viral-Content-Generator-Agent",
        "tools": ["playwright (browser)", "firecrawl (web scraping)", "WebSearch", "python-dotenv"],
        "memory": "Viral pattern archive, hook formula library, trigger-response mapping",
        "workflows": ["Daily viral content analysis", "Hook formula extraction", "Weekly pattern trend report"]
    },
    "Trend-Monitoring-Agent": {
        "icon": "📊", "domain": "Trend monitoring, emerging topic detection, real-time awareness",
        "role": "Monitors emerging trends in wellness, digital health, and personal development",
        "goals": ["3+ emerging trends flagged weekly", "Trend relevance scoring maintained",
                   "Cross-platform trend detection (Reddit, TikTok, YouTube, Google Trends)",
                   "24h alert on breakout trends"],
        "time": "11:00 AM", "handoff": "Ideas-Agent, Strategy-Agent",
        "tools": ["playwright (browser)", "firecrawl (web scraping)", "WebSearch", "python-dotenv", "pandas"],
        "memory": "Trend velocity tracker, seasonal trend calendar, breakout prediction archive",
        "workflows": ["Morning trend scan (all platforms)", "Afternoon trend validation", "Weekly trend forecast report"]
    },
    "Viral-Content-Generator-Agent": {
        "icon": "🚀", "domain": "Short-form viral content, social media scripts, viral hooks",
        "role": "Generates short-form viral content pieces using templates and patterns",
        "goals": ["5+ short-form content pieces generated daily", "80%+ content passes brand audit",
                   "Hook retention rate >40%", "Multi-platform adaptation per piece"],
        "time": "2:00 PM", "handoff": "Social-Media-Agent, KIE-Agent, Video-Agent",
        "tools": ["python-dotenv"],
        "memory": "Viral content template library, hook performance database, platform-specific formats",
        "workflows": ["Daily batch content generation", "Platform adaptation", "Performance review and iteration"]
    },
    "YouTube-Script-Agent": {
        "icon": "🎬", "domain": "Long-form YouTube scriptwriting, video strategy, content research",
        "role": "Creates high-retention YouTube scripts with skills: problem_agitation, review_jacking, authority_jacking",
        "goals": ["1-2 YouTube scripts weekly", "Script retention score >50%",
                   "Title CTR optimization (5%+ target)", "Skill-based script rotation maintained"],
        "time": "2:30 PM", "handoff": "Video-Agent, KIE-Agent",
        "tools": ["python-dotenv"],
        "memory": "Script archive, title performance tracker, skill usage history, voice guidelines",
        "workflows": ["Script creation from opportunity brief", "Skill-based script generation", "Performance review cycle"]
    }
}

ROLE_TEMPLATE = """# {icon} {name} — {domain}

> **Purpose:** {role}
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

GOALS_TEMPLATE = """# 🎯 {name} — Goals & KPIs

> **Purpose:** Strategic objectives and success metrics
> **Owner:** Digital-Products-Business

---

## Primary Goals

{goals}

## Success Metrics

| Metric | Target | Measurement |
|--------|--------|-------------|
{metrics}
"""

MEMORY_TEMPLATE = """# 🧠 {name} — Memory

> **Purpose:** Persistent context and operational state
> **Owner:** Digital-Products-Business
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
> **Owner:** Digital-Products-Business

---

## 1. Available Tools

{tools}

## 2. Data Sources

{data_sources}

## 3. Dependencies

{deps}
"""

WORKFLOWS_TEMPLATE = """# ⚙️ {name} — Workflows

> **Purpose:** Standard operating workflows
> **Owner:** Digital-Products-Business

---

{workflows}

## Related Agents

{related}
"""


def make_agent_docs(name, info):
    """Generate all 5 documentation files for an agent."""
    agent_dir = os.path.join(BASE, name)
    os.makedirs(agent_dir, exist_ok=True)

    icon = info["icon"]
    domain = info["domain"]
    role_desc = info["role"]
    goals_list = info["goals"]
    tools_list = info["tools"]
    memory_desc = info["memory"]
    workflows_list = info["workflows"]
    time = info["time"]
    handoff = info["handoff"]

    # ─── role.md ───
    mission = f"To {role_desc.lower()} through systematic {domain.lower()}, feeding validated data into the product and content pipelines to drive revenue growth."

    responsibilities = "\n".join(f"- {g}" for g in goals_list)

    # Scope in/out based on agent type
    if "Discover" in name or "Mining" in name or "Monitoring" in name:
        scope_in = "| Research data collection | Content creation |"
        scope_out = "| Product development | Customer support |"
        data_focus = "Raw research data"
    elif "Voice" in name or "Gap" in name:
        scope_in = "| Data synthesis and analysis | Hands-on content writing |"
        scope_out = "| Raw data collection | Final product decisions |"
        data_focus = "Analyzed insights and gap reports"
    elif "Opportunity" in name or "Builder" in name or "Creation" in name:
        scope_in = "| Product recommendation/creation | Daily content generation |"
        scope_out = "| Raw data collection | Platform posting |"
        data_focus = "Product briefs and offer packages"
    elif "Template" in name or "Pattern" in name or "Trend" in name:
        scope_in = "| Content format/trend research | Direct content creation |"
        scope_out = "| Product development | Customer support |"
        data_focus = "Format and pattern research"
    else:
        scope_in = "| Content generation | Data analysis |"
        scope_out = "| Infrastructure management | Customer support |"
        data_focus = "Generated content assets"

    supports = f"\n".join(f"| **{handoff}** | Receives {data_focus.lower()} for downstream processing |")

    outputs = f"- Daily {data_focus.lower()} reports\n- Weekly trend summaries\n- Processed data handoffs to {handoff}"

    role_content = ROLE_TEMPLATE.format(
        icon=icon, name=name, domain=domain, role=role_desc,
        mission=mission, responsibilities=responsibilities,
        scope_in=scope_in, scope_out=scope_out,
        supports=supports, outputs=outputs
    )

    with open(os.path.join(agent_dir, "role.md"), "w", encoding="utf-8") as f:
        f.write(role_content)

    # ─── goals.md ───
    goal_items = []
    for i, g in enumerate(goals_list):
        priority = "🔴 Critical" if i == 0 else "🟡 High" if i < 3 else "🟢 Medium"
        goal_items.append(f"| {i+1} | {g} | Measured weekly | {priority} |")

    goals_content = GOALS_TEMPLATE.format(
        name=name,
        goals="\n".join(f"| # | Goal | Success Criteria | Priority |\n|---|------|-----------------|----------|\n" +
               "\n".join(goal_items)),
        metrics=f"\n".join(f"| {g} | 100% compliance | Weekly audit |" for g in goals_list[:5])
    )

    with open(os.path.join(agent_dir, "goals.md"), "w", encoding="utf-8") as f:
        f.write(goals_content)

    # ─── memory.md ───
    state_notes = f"\n".join([
        f"| Agent Readiness | 🟢 Active | role.md, goals.md, memory.md, tools.md, workflows.md complete |",
        f"| Daily Schedule | Active at {time} | Handoff to {handoff} |",
        f"| Data Sources | Configured | Tools connected |"
    ])

    decisions = f"| 2026-06-20 | Agent activated | Full documentation created during business activation |"

    memory_content = MEMORY_TEMPLATE.format(
        name=name, memory=memory_desc,
        state_notes=state_notes, decisions=decisions
    )

    with open(os.path.join(agent_dir, "memory.md"), "w", encoding="utf-8") as f:
        f.write(memory_content)

    # ─── tools.md ───
    tool_entries = "\n".join(f"| **{t}** | Research and data collection |" for t in tools_list[:4])
    if not tool_entries:
        tool_entries = "| **Claude Code** | Primary execution environment |"

    tools_content = TOOLS_TEMPLATE.format(
        icon=icon, name=name,
        tools=f"| Tool | Purpose |\n|---|---|\n{tool_entries}",
        data_sources="- Search engine data (Google Trends, Reddit)\n- Social media feeds\n- Competitor websites\n- Customer feedback channels\n- Platform analytics dashboards",
        deps="- .env configuration for API keys\n- Python 3.11+\n- MCP server availability\n- Access to target platforms"
    )

    with open(os.path.join(agent_dir, "tools.md"), "w", encoding="utf-8") as f:
        f.write(tools_content)

    # ─── workflows.md ───
    wf_blocks = []
    for i, wf in enumerate(workflows_list):
        wf_blocks.append(f"### Workflow {i+1}: {wf}\n\n```\nTRIGGER: Daily schedule\n→ Step 1: Initialize data collection from available tools\n→ Step 2: Process and analyze collected data\n→ Step 3: Format results for handoff to {handoff}\n→ Step 4: Log results to agent memory\n```\n")

    workflows_content = WORKFLOWS_TEMPLATE.format(
        name=name,
        workflows="\n".join(wf_blocks),
        related=f"- **{handoff}** — Primary downstream consumer\n- **COO-Agent** — Workflow orchestration and scheduling\n- **Daily-Report-Agent** — Performance reporting"
    )

    with open(os.path.join(agent_dir, "workflows.md"), "w", encoding="utf-8") as f:
        f.write(workflows_content)

    return f"{name}: ✅ role.md, goals.md, memory.md, tools.md, workflows.md"


if __name__ == "__main__":
    print("=" * 60)
    print("  AGENT DOCUMENTATION GENERATOR")
    print(f"  Generating docs for {len(AGENTS)} agents = {len(AGENTS)*5} files")
    print("=" * 60)

    for name, info in AGENTS.items():
        result = make_agent_docs(name, info)
        print(f"  {result}")

    print("=" * 60)
    print(f"  ✅ All {len(AGENTS)*5} documentation files created")
    print("=" * 60)
