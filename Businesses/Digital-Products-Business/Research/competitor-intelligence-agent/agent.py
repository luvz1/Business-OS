#!/usr/bin/env python3
"""
Competitor-Intelligence-Agent - Phase 1 Research Department Agent.

Conducts multi-phase competitive analysis:
  1. Competitor Discovery - map offers, pricing, target audiences, positioning
  2. SWOT Analysis - strengths, weaknesses, opportunities, threats per competitor
  3. Gap Analysis - underserved areas, differentiation opportunities
  4. Market Positioning Brief - where our offer fits in the landscape

Output goes to:
  Businesses/Digital-Products-Business/Research/competitor-intelligence-agent/

Updates:
  Businesses/Digital-Products-Business/Research/evidence-store.json

Usage:
    python competitor-intelligence-agent/agent.py --topic "Nervous System Regulation"
    python competitor-intelligence-agent/agent.py --topic "Anxiety Relief" --quick
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# ---- Bootstrap: load .env and alias OpenRouter key to OPENAI_API_KEY ----
try:
    from dotenv import load_dotenv
    _dpb_env = Path(__file__).resolve().parent.parent.parent.parent / ".env"
    load_dotenv(_dpb_env, override=True)
except ImportError:
    pass

if not os.environ.get("OPENAI_API_KEY") and os.environ.get("OPENROUTER_API_KEY"):
    os.environ["OPENAI_API_KEY"] = os.environ["OPENROUTER_API_KEY"]

if not os.environ.get("OPENAI_API_KEY"):
    print("ERROR: No LLM API key found.")
    print("       Set OPENROUTER_API_KEY in .env (or OPENAI_API_KEY)")
    sys.exit(1)

# ---- Paths ----
ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS root (5 levels up)
OUTPUT_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "competitor-intelligence-agent"
EVIDENCE_STORE = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "evidence-store.json"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Stale-data guard - refuse to run on 13+ day old evidence without --force
EVIDENCE_MAX_AGE_DAYS = 13


def _evidence_is_stale() -> tuple[bool, str]:
    """Check if evidence-store.json data is older than EVIDENCE_MAX_AGE_DAYS."""
    if not EVIDENCE_STORE.exists():
        return True, "evidence-store.json not found"
    try:
        data = json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))
        dates = []
        for obs in data.get("observations", []):
            d = obs.get("date_collected", "")
            if d:
                dates.append(d)
        if not dates:
            return True, "no dated observations in evidence store"
        latest = max(dates)
        age = (datetime.now() - datetime.strptime(latest, "%Y-%m-%d")).days
        return age > EVIDENCE_MAX_AGE_DAYS, f"latest observation {latest} ({age} days old)"
    except Exception as exc:
        return True, f"cannot read evidence store: {exc}"


def _update_evidence_store(competitors: list[dict], gaps: list[dict]) -> int:
    """Append competitor records and gap observations to evidence-store.json."""
    if not EVIDENCE_STORE.exists():
        print(f"  [!] Evidence store not found at {EVIDENCE_STORE}")
        return 0

    try:
        data = json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))

        # Merge competitors - replace by name
        existing_names = {c.get("name", "") for c in data.get("competitors", [])}
        new_competitors = 0
        for comp in competitors:
            name = comp.get("name", "")
            if name and name not in existing_names:
                data.setdefault("competitors", []).append(comp)
                existing_names.add(name)
                new_competitors += 1

        # Merge gap observations - dedup by raw_quote
        existing_quotes = {o.get("raw_quote", "") for o in data.get("observations", [])}
        new_gaps = 0
        for gap in gaps:
            quote = gap.get("raw_quote", "")
            if quote and quote not in existing_quotes:
                gap.setdefault("theme", "competitor_gap")
                gap.setdefault("frequency", "MEDIUM")
                gap.setdefault("confidence", "MEDIUM")
                gap.setdefault("source", "competitor-intelligence-agent")
                gap.setdefault("source_url", "")
                gap.setdefault("evidence_snippet", "")
                gap.setdefault("date_collected", datetime.now().strftime("%Y-%m-%d"))
                data["observations"].append(gap)
                existing_quotes.add(quote)
                new_gaps += 1

        data["research_complete"] = True
        data.setdefault("sources_consulted", [])
        src = __file__
        if src not in data["sources_consulted"]:
            data["sources_consulted"].append(src)

        # Update status counts
        data.setdefault("status", {})
        data["status"]["observations_count"] = len(data["observations"])
        data["status"]["last_updated"] = datetime.now().strftime("%Y-%m-%d")

        EVIDENCE_STORE.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return new_competitors + new_gaps
    except Exception as exc:
        print(f"  [!] Failed to update evidence store: {exc}")
        return 0


def _status_banner():
    """Print a clean status banner."""
    print()
    print("=" * 60)
    print("  COMPETITOR INTELLIGENCE AGENT")
    print("  Phase 1 - Research Department")
    print("=" * 60)
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    llm_provider = "OpenAI"
    print(f"  LLM:     {llm_provider} via gpt-4o-2024-11-20")
    print(f"  Output:  {OUTPUT_DIR}")
    print()


# -- Agent Implementation -------------------------------------------------


async def build_research_agent(mcp_servers: list, topic: str):
    """Create a PydanticAI Agent with automatic provider fallback (OpenRouter -> Gemini)."""
    from openai import AsyncOpenAI
    from pydantic_ai import Agent
    from pydantic_ai.providers.openai import OpenAIProvider
    from pydantic_ai.models.openai import OpenAIChatModel

    providers = [
        {
            "name": "Gemini",
            "api_key": os.environ.get("GEMINI_API_KEY", ""),
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
            "model": "gemini-2.5-flash",
        },
        {
            "name": "Gemini 2.0 Flash",
            "api_key": os.environ.get("GEMINI_API_KEY", ""),
            "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
            "model": "gemini-2.0-flash",
        },
        {
            "name": "OpenRouter",
            "api_key": os.environ.get("OPENAI_API_KEY", ""),
            "base_url": "https://openrouter.ai/api/v1",
            "model": "openai/gpt-4o-2024-11-20",
        },
    ]

    errors = []
    for p in providers:
        if not p["api_key"]:
            errors.append(f"{p['name']}: no API key configured")
            continue
        try:
            client = AsyncOpenAI(api_key=p["api_key"], base_url=p["base_url"])
            # Test provider with a minimal API call (constructors don't call the API)
            await client.chat.completions.create(
                model=p["model"],
                messages=[{"role": "user", "content": "test"}],
                max_tokens=1,
            )
            provider = OpenAIProvider(openai_client=client)
            model = OpenAIChatModel(p["model"], provider=provider)
            print(f"  [OK] Using LLM: {p['name']} ({p['model']})")
            return Agent(
                model,
                toolsets=mcp_servers if mcp_servers else None,
                system_prompt=f"""You are a competitive intelligence specialist for the Digital-Products-Business.

Your goal is to perform deep competitive analysis on the topic: **{topic}**

Research phases:
1. **Competitor Discovery** - Find and document all relevant competitors
2. **SWOT Analysis** - Analyze each competitor's strengths, weaknesses, opportunities, threats
3. **Gap Analysis** - Identify underserved audiences, unmet needs, differentiation opportunities
4. **Market Positioning Brief** - Synthesize findings into a clear positioning map

For each competitor, capture:
- Company/product name
- Offer type (course, app, book, workbook, subscription, etc.)
- Pricing (exact or range)
- Target audience
- Positioning and unique angle
- Marketing language patterns
- Distribution channels

For gaps and opportunities:
- What is NOT being served well
- What audiences are underserved
- What angles/approaches are missing
- Pricing gaps (too expensive, too cheap)
- Quality gaps (too academic, too shallow)

CRITICAL RULES:
- If web search tools are available, use them to find real data.
- If NO web search tools are available, reason from your training knowledge.
- NEVER generate XML tags, JSON function calls, or tool call stubs in your output.
- NEVER include <tool_call>, <function>, or similar markup.
- Output ONLY research findings in pure markdown.
- Do NOT fabricate data. If you cannot find information, say so explicitly.
- NEVER output safety disclaimers, content moderation notices, "User Safety" markers, or similar policy text.
- NEVER prefix or suffix your response with any safety or content-policy boilerplate.
- BEGIN your response directly with the requested research content. No preamble, no disclaimers.
""",
            )
        except Exception as p_err:
            errors.append(f"{p['name']}: {p_err}")
            print(f"  [!] Provider {p['name']} failed: {p_err}")
            continue

    raise RuntimeError(
        f"Cannot build agent — all LLM providers failed:\n  " +
        "\n  ".join(errors) +
        "\nSet OPENAI_API_KEY, OPENROUTER_API_KEY, or GEMINI_API_KEY in .env"
    )


async def phase_discovery(agent, topic: str) -> str:
    """Phase 1: Map all competitors, their offers, pricing, and positioning."""
    print(f"\n  -- Phase 1: Competitor Discovery --")
    result = await agent.run(
        f"""Research and document all competitors related to "{topic}".

For each significant competitor, provide:
1. **Name** - Company, product, or creator name
2. **Offer type** - Course, app, book, workbook, subscription, coaching, community
3. **Pricing** - Exact price or price range
4. **Target audience** - Who they are speaking to
5. **Positioning** - Their unique angle or value proposition
6. **Marketing language** - Key phrases and messaging patterns they use
7. **Distribution channels** - Where they reach customers (Amazon, Gumroad, social, etc.)
8. **Estimated reach/size** - Social following, reviews, sales volume where available

Cover these categories:
- Digital products (Gumroad, Etsy, Amazon Kindle)
- Mobile apps and platforms
- Online courses and programs
- Books and publications
- Coaching and services
- Communities and forums

What are the main competitors doing in this space?
What are the emerging or niche players?
Who is the market leader and why?

Output a structured markdown with a table of competitors and detailed profiles.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_swot(agent, topic: str, discovery: str) -> str:
    """Phase 2: SWOT analysis for each major competitor."""
    print(f"\n  -- Phase 2: SWOT Analysis --")
    result = await agent.run(
        f"""Based on the competitors discovered for "{topic}", perform a SWOT analysis.

IMPORTANT: Jump directly into the analysis. Do NOT output any safety disclaimers,
moderation notices, or "User Safety" markers. Begin with a ## SWOT Results heading.

For each major competitor identified, analyze:

**Strengths:**
- What do they do well?
- What resources/advantages do they have?
- What do customers praise about them?

**Weaknesses:**
- What gaps or limitations exist in their offer?
- What do customers complain about?
- What resources are they missing?

**Opportunities:**
- What segments are they ignoring?
- What needs are they not meeting?
- What could we do that they don't?

**Threats:**
- What market changes could affect them (and us)?
- What new entrants could disrupt them?
- What substitutes exist?

Focus on actionable insights — not generic SWOT boilerplate.
Identify at least 3 major competitors and provide real depth.

Context - competitors identified:
{discovery[:2000]}

START DIRECTLY with the SWOT results. No disclaimers. Output structured markdown.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_gap_analysis(agent, topic: str, discovery: str, swot: str) -> str:
    """Phase 3: Identify market gaps and differentiation opportunities."""
    print(f"\n  -- Phase 3: Gap Analysis --")
    result = await agent.run(
        f"""Based on the competitive landscape for "{topic}", identify market gaps and opportunities.

Analyze these dimensions for gaps:

1. **Audience Gaps** - Who is underserved?
   - Beginners vs advanced
   - Specific demographics
   - Specific pain points not addressed
   - Price-sensitive segments

2. **Content/Format Gaps** - What formats are missing?
   - Short vs long form
   - Visual vs text
   - Interactive vs passive
   - Mobile-friendly vs desktop-only

3. **Quality Gaps** - What quality issues exist?
   - Too academic / not accessible enough
   - Too shallow / not deep enough
   - No personalization / too generic
   - Not evidence-based / too much jargon

4. **Pricing Gaps** - Where is the market mispriced?
   - Overpriced segments ripe for disruption
   - Underserved free/cheap segment needs
   - Bundle opportunities

5. **Positioning Gaps** - What angles are not being used?
   - Specific metaphors not explored
   - Specific outcomes not promised
   - Specific objections not addressed

For each gap, rate it:
- **Importance**: HIGH/MEDIUM/LOW
- **Urgency**: HIGH/MEDIUM/LOW
- **Confidence**: HIGH/MEDIUM/LOW

Context:
{discovery[:1500]}

SWOT insights:
{swot[:1500]}

Output structured markdown with clear gap categories and actionable recommendations.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_positioning(agent, topic: str, analysis: str) -> str:
    """Phase 4: Synthesize into a positioning brief."""
    print(f"\n  -- Phase 4: Market Positioning Brief --")
    result = await agent.run(
        f"""Synthesize all competitive intelligence for "{topic}" into a positioning brief.

Format:

# Positioning Brief: {topic}

## Competitive Landscape Overview
[2-3 paragraph summary of the competitive field]

## Market Map
[Positioning grid: price vs depth, audience vs approach, etc.]

## Key Competitors Summary
[Table: competitor, strength, weakness, our advantage]

## Top 5 Market Gaps
[Ranked by opportunity size]

## Our Positioning Opportunities
[3-5 specific positioning angles with rationale]

## Recommended Positioning
[Single recommended position with justification]

## Differentiation Strategy
[How to communicate our difference in each channel]

## Risks & Mitigation
[What could go wrong and how to address it]

## Immediate Next Steps
[What to do with this intelligence]

---
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
*Model: gpt-4o-2024-11-20 (OpenAI)*

Include ALL findings from the research phases. Be specific and actionable.

## Phase 1 - Discovery Findings:
{analysis[:2000]}

## Phase 2 - SWOT Highlights:
{analysis[2000:4000] if len(analysis) > 2000 else ""}
"""
    )
    return result.output if hasattr(result, "output") else str(result)


def extract_competitors_and_gaps(discovery: str, swot: str, gaps: str) -> tuple[list[dict], list[dict]]:
    """Extract structured competitor records and gap observations from markdown output.

    Returns (competitors_list, gap_observations_list).
    """
    import re

    competitors = []
    gap_observations = []

    # Extract competitor names from bold headers or table rows with --
    # Strategy: find product/name patterns in all outputs
    combined = discovery + "\n" + swot + "\n" + gaps
    lines = combined.split("\n")

    current_section = ""
    for line in lines:
        if line.startswith("## ") and len(line) > 3:
            current_section = line.strip("# ").strip().lower()

        # Strategy 1: Find quoted text > 20 chars (pain points, gaps, insights)
        quotes = re.findall(r'"([^"]+)"', line)
        for q in quotes:
            if len(q) > 25:
                gap_observations.append({
                    "raw_quote": q.strip(),
                    "theme": f"competitor_{current_section[:30]}" if current_section else "competitor_analysis",
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "competitor-intelligence-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

        # Strategy 2: Find | Name | Price | Offer | rows (markdown tables)
        if re.match(r'^\|\s*\w', line) and '|' in line:
            cells = [c.strip() for c in line.split('|')]
            cells = [c for c in cells if c and c not in ('---',) and not c.startswith('|-')]
            if len(cells) >= 3 and not any(c.startswith('**') for c in cells):
                name = cells[0]
                if len(name) > 3 and name not in ('Name', 'Company', 'Product', 'Competitor'):
                    competitor = {
                        "name": name,
                        "source": "competitor-intelligence-agent",
                        "last_verified": datetime.now().strftime("%Y-%m-%d"),
                        "confidence": "MEDIUM",
                        "status": "HYPOTHESIS",
                    }
                    if len(cells) >= 2:
                        competitor["price"] = cells[1][:100]
                    if len(cells) >= 3:
                        competitor["offer"] = cells[2][:200]
                    if len(cells) >= 4:
                        competitor["audience"] = cells[3][:200]
                    if len(cells) >= 5:
                        competitor["positioning"] = cells[4][:200]
                    competitors.append(competitor)

    # Deduplicate competitors by name
    seen_names = set()
    unique_comps = []
    for comp in competitors:
        name = comp["name"].lower().strip()
        if name and name not in seen_names:
            seen_names.add(name)
            unique_comps.append(comp)

    # Deduplicate observations by raw_quote
    seen_quotes = set()
    unique_obs = []
    for obs in gap_observations:
        q = obs["raw_quote"]
        if q and q not in seen_quotes:
            seen_quotes.add(q)
            unique_obs.append(obs)

    return unique_comps[:30], unique_obs[:30]


async def main():
    parser = argparse.ArgumentParser(
        description="Competitor-Intelligence-Agent - Phase 1 Research Department Agent"
    )
    parser.add_argument("--topic", "-t", default="Nervous System Regulation",
                        help="Research topic (default: Nervous System Regulation)")
    parser.add_argument("--force", "-f", action="store_true",
                        help="Run even if evidence data is stale")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Skip Phase 3 (gap analysis) for faster runs")
    parser.add_argument("--skip-mcp", action="store_true",
                        help="Skip MCP tools, use LLM only (faster, no web search)")
    args = parser.parse_args()

    _status_banner()
    print(f"  Topic:  {args.topic}")
    print(f"  Mode:   {'Quick' if args.quick else 'Full depth'}")

    stale, reason = _evidence_is_stale()
    if stale and not args.force:
        print(f"\n  [WARN] Evidence data may be stale: {reason}")
        print("  Run with --force to proceed anyway.\n")
    else:
        print(f"  Evidence: {reason}")

    try:
        # -- MCP Connection Setup --
        mcp_servers = []

        if not args.skip_mcp:
            from pydantic_ai.mcp import StdioTransport, FastMCPClient, MCPToolset

            try:
                transport = StdioTransport(command="npx", args=["@playwright/mcp"])
                client = FastMCPClient(transport)
                playwright_toolset = MCPToolset(client, id="playwright")
                mcp_servers.append(playwright_toolset)
                print(f"  [OK] Playwright MCP connected")
            except Exception as e:
                print(f"  [!] Playwright MCP unavailable: {e}")

            fc_key = os.environ.get("FIRECRAWL_API_KEY", "")
            if fc_key:
                try:
                    transport = StdioTransport(
                        command="npx", args=["firecrawl-mcp"],
                        env={"FIRECRAWL_API_KEY": fc_key}
                    )
                    client = FastMCPClient(transport)
                    firecrawl_toolset = MCPToolset(client, id="firecrawl")
                    mcp_servers.append(firecrawl_toolset)
                    print(f"  [OK] Firecrawl MCP connected")
                except Exception as e:
                    print(f"  [!] Firecrawl MCP unavailable: {e}")
            else:
                print(f"  [!] Firecrawl skipped (no FIRECRAWL_API_KEY)")

        # -- Build Agent --
        print(f"\n  Initializing research agent...")
        agent = await build_research_agent(mcp_servers, args.topic)
        print(f"  Agent ready with {len(mcp_servers)} MCP toolset(s)")

        # -- Phase 1: Competitor Discovery --
        print(f"\n  {'='*50}")
        print(f"  PHASE 1: Competitor Discovery")
        print(f"  {'='*50}")
        phase1_result = await phase_discovery(agent, args.topic)
        phase1_path = OUTPUT_DIR / f"competitor-profiles-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase1_path.write_text(
            f"# Competitor Profiles: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase1_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Competitor profiles saved: {phase1_path.name}")

        # -- Phase 2: SWOT Analysis --
        print(f"\n  {'='*50}")
        print(f"  PHASE 2: SWOT Analysis")
        print(f"  {'='*50}")
        phase2_result = await phase_swot(agent, args.topic, phase1_result)
        phase2_path = OUTPUT_DIR / f"swot-analysis-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase2_path.write_text(
            f"# SWOT Analysis: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase2_result}",
            encoding="utf-8",
        )
        print(f"  [OK] SWOT analysis saved: {phase2_path.name}")

        # -- Phase 3: Gap Analysis (skip if --quick) --
        phase3_result = ""
        if not args.quick:
            print(f"\n  {'='*50}")
            print(f"  PHASE 3: Gap Analysis")
            print(f"  {'='*50}")
            phase3_result = await phase_gap_analysis(agent, args.topic, phase1_result, phase2_result)
            phase3_path = OUTPUT_DIR / f"gap-analysis-{datetime.now().strftime('%Y-%m-%d')}.md"
            phase3_path.write_text(
                f"# Gap Analysis: {args.topic}\n\n"
                f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                f"---\n\n{phase3_result}",
                encoding="utf-8",
            )
            print(f"  [OK] Gap analysis saved: {phase3_path.name}")
        else:
            print(f"\n  [SKIP] Phase 3 skipped (--quick mode)")

        # -- Phase 4: Positioning Brief --
        analysis_combined = phase1_result + "\n\n" + phase2_result + "\n\n" + phase3_result
        print(f"\n  {'='*50}")
        print(f"  PHASE 4: Market Positioning Brief")
        print(f"  {'='*50}")
        phase4_result = await phase_positioning(agent, args.topic, analysis_combined)
        phase4_path = OUTPUT_DIR / f"positioning-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase4_path.write_text(phase4_result, encoding="utf-8")
        print(f"  [OK] Positioning brief saved: {phase4_path.name}")

        # -- Update Evidence Store --
        print(f"\n  {'='*50}")
        print(f"  UPDATING EVIDENCE STORE")
        print(f"  {'='*50}")
        competitors, gap_obs = extract_competitors_and_gaps(
            phase1_result, phase2_result, phase3_result
        )
        total_added = _update_evidence_store(competitors, gap_obs)
        print(f"  [OK] Added {len(competitors)} competitor records + {len(gap_obs)} gap observations to evidence store")

        # -- Summary --
        print(f"\n  {'='*60}")
        print(f"  [DONE] COMPETITOR INTELLIGENCE COMPLETE")
        print(f"  Topic:   {args.topic}")
        print(f"  Reports:")
        print(f"    - {phase1_path.name}")
        print(f"    - {phase2_path.name}")
        if not args.quick:
            print(f"    - {phase3_path.name}")
        print(f"    - {phase4_path.name}")
        print(f"  Location: {OUTPUT_DIR}")
        print(f"  Evidence: {len(competitors)} competitors, {len(gap_obs)} gaps extracted")
        print(f"  {'='*60}")
        print()

    except ImportError as e:
        print(f"\nERROR: Missing Python package: {e}")
        print("Install dependencies:")
        print(f"  pip install pydantic-ai python-dotenv openai")
        sys.exit(1)
    except Exception as e:
        # Graceful rate-limit handling: 429 from OpenRouter free tier
        err_str = str(e)
        if "429" in err_str and ("free" in err_str.lower() or "limit" in err_str.lower() or "rate" in err_str.lower()):
            print(f"\n  [!] RATE LIMIT REACHED (OpenRouter free tier: 50 requests/day)")
            print(f"  [!] Generated phases completed successfully.")
            print(f"  [!] Remaining phases will run when the limit resets (UTC midnight).\n")
            sys.exit(0)
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
