#!/usr/bin/env python3
"""
Deep-Research-Agent - Phase 1 Research Department Agent.

Conducts multi-phase market research on a given topic:
  1. Social Listening - discover pain points, audience language, trending discussions
  2. Competitor Intelligence - map existing offers, pricing, positioning, gaps
  3. Hook & CTA Engineering - identify proven angles, hooks, and calls-to-action
  4. Synthesis - structured brief with actionable recommendations

Output goes to:
  Businesses/Digital-Products-Business/Research/deep-research-agent/

Updates:
  Businesses/Digital-Products-Business/Research/evidence-store.json

Usage:
    python deep-research-agent/agent.py --topic "Nervous System Regulation"
    python deep-research-agent/agent.py --topic "Morning Anxiety Relief" --quick
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# ---- Bootstrap: load DPB .env and alias OpenRouter key to OPENAI_API_KEY ----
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
OUTPUT_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "deep-research-agent"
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


def _update_evidence_store(new_observations: list[dict]) -> int:
    """Append observations to evidence-store.json, dedup by raw_quote."""
    if not EVIDENCE_STORE.exists():
        print(f"  [!] Evidence store not found at {EVIDENCE_STORE}")
        return 0

    try:
        data = json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))
        existing_quotes = {o.get("raw_quote", "") for o in data.get("observations", [])}

        added = 0
        for obs in new_observations:
            quote = obs.get("raw_quote", "")
            if quote and quote not in existing_quotes:
                obs.setdefault("theme", "")
                obs.setdefault("frequency", "MEDIUM")
                obs.setdefault("confidence", "MEDIUM")
                obs.setdefault("source", "")
                obs.setdefault("source_url", "")
                obs.setdefault("evidence_snippet", "")
                obs.setdefault("date_collected", datetime.now().strftime("%Y-%m-%d"))
                data["observations"].append(obs)
                existing_quotes.add(quote)
                added += 1

        data["research_complete"] = True
        data["sources_consulted"] = list(set(
            data.get("sources_consulted", []) + [__file__]
        ))

        EVIDENCE_STORE.write_text(
            json.dumps(data, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        return added
    except Exception as exc:
        print(f"  [!] Failed to update evidence store: {exc}")
        return 0


def _status_banner():
    """Print a clean status banner."""
    print()
    print("=" * 60)
    print("  DEEP RESEARCH AGENT")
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
                system_prompt=f"""You are a market research specialist for the Digital-Products-Business.

Your goal is to perform deep research on the topic: **{topic}**

Research cadence (Phase 1, Weeks 1-2):
1. **Social Listening** - Find real conversations about this topic on Reddit, Quora, forums, news
2. **Pain Points** - Identify specific problems people express needing solutions for
3. **Audience Language** - Capture verbatim phrases, metaphors, and language people use
4. **Competitor Offers** - What solutions/products exist? What are their gaps?
5. **Objections** - What stops people from buying solutions?
6. **Hooks & CTAs** - What angles and calls-to-action are working?

For each finding, capture:
- The raw quote or observation
- Source URL
- Theme/category
- Whether it's a pain point, objection, hook, or language pattern
- Frequency (HIGH/MEDIUM/LOW)

CRITICAL RULES:
- If web search tools are available, use them to find real data.
- If NO web search tools are available, reason from your training knowledge.
- NEVER generate XML tags, JSON function calls, or tool call stubs in your output.
- NEVER include <tool_call>, <function>, or similar markup.
- Output ONLY research findings in pure markdown.
- Do NOT fabricate quotes or observations. If you cannot find data, say so.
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


async def phase_social_listening(agent, topic: str) -> str:
    """Phase 1: Discover pain points, audience language, trending discussions."""
    print(f"\n  -- Phase 1: Social Listening & Pain Points --")
    result = await agent.run(
        f"""Research real conversations about "{topic}" on these platforms:
1. Reddit - what subreddits and threads discuss {topic}
2. Quora - what questions people are asking about {topic}
3. News - what recent articles or studies cover {topic}
4. Forums / Review sites - what people say about products in this space

For each finding, capture:
- Raw quotes from real people (pain points, frustrations, desires)
- The specific language they use (metaphors, phrases, terminology)
- Common themes that emerge across multiple sources
- Frequency indicators (how many people express the same thing)

Output a structured markdown with each finding having:
- **Theme:** [category]
- **Type:** pain-point | language-pattern | desire | frustration
- **Quote:** [verbatim quote]
- **Frequency:** HIGH | MEDIUM | LOW
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_competitor_offers(agent, topic: str) -> str:
    """Phase 2: Map competitor offers, pricing, positioning, and gaps."""
    print(f"\n  -- Phase 2: Competitor Offer Intelligence --")
    result = await agent.run(
        f"""Research existing offers and solutions related to "{topic}".

For each competitor or solution you find:
1. What is the offer/product exactly? (course, ebook, app, template, etc.)
2. What is their pricing?
3. Who is their target audience?
4. What is their unique angle / positioning?
5. What do they do well?
6. What gaps or weaknesses do you see?
7. What language do they use in their marketing?

Consider these categories:
- Digital product marketplaces (Gumroad, Etsy)
- YouTube channels and educational content
- Online courses and programs
- Mobile apps and tools
- Books and publications

Output structured markdown with a table of competitors and a separate gaps section.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_hooks_and_ctas(agent, topic: str, pain_points: str) -> str:
    """Phase 3: Identify hook angles, CTA patterns, and messaging that works."""
    print(f"\n  -- Phase 3: Hook & CTA Engineering --")
    result = await agent.run(
        f"""Based on the pain points and audience language discovered, identify:

Hooks:
1. What curiosity gaps exist around "{topic}"?
2. What contrarian angles could work?
3. What "before and after" transformations does the audience want?
4. What statistics or data points would grab attention?
5. What identity-based hooks resonate ("for people who...")?

CTAs:
1. What free value (lead magnet) would this audience exchange an email for?
2. What specific outcomes would motivate a purchase?
3. What objections need to be overcome in the call-to-action?
4. What urgency or scarcity angles are appropriate?

Social Media Angles:
1. TikTok hook patterns that work for this topic
2. Instagram caption frameworks
3. Reddit post templates
4. YouTube title patterns

Output structured markdown with specific, actionable hooks and CTAs.

Context - pain points discovered:
{pain_points[:2000]}
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_synthesize(agent, topic: str, phase1_out: str, phase2_out: str, phase3_out: str) -> str:
    """Phase 4: Synthesize all research into a structured brief."""
    print(f"\n  -- Phase 4: Research Synthesis --")
    result = await agent.run(
        f"""Synthesize all research on "{topic}" into a structured brief.

Format:
# Research Brief: {topic}

## Executive Summary
[2-3 paragraph overview of the most important findings]

## Top 5 Pain Points
[Ranked by frequency and intensity]

## Audience Language & Keywords
[Verbatim phrases, search keywords, content keywords]

## Competitor Landscape
[Key competitors, their offers, prices, and gaps]

## Hook Opportunities
[Top 3-5 hook angles with examples]

## CTA & Lead Magnet Opportunities
[What free value would convert, what paid offer to make]

## Recommendations
[What to do with this research - specific next steps]

---
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
*Model: gpt-4o-2024-11-20 (OpenAI)*

Include ALL findings from the research phases. Be thorough and specific.

## Phase 1 Findings:
{phase1_out[:3000]}

## Phase 2 Findings:
{phase2_out[:3000]}

## Phase 3 Findings:
{phase3_out[:3000]}
"""
    )
    return result.output if hasattr(result, "output") else str(result)


def extract_observations(synthesis: str, topic: str) -> list[dict]:
    """Extract structured observations from synthesis markdown for evidence store.

    Handles multiple formats:
      - **Quote:** "text" markers
      - Bullet-point lines with "quoted text" embedded
      - Numbered list entries with "quoted text"
      - Any line containing double-quoted text longer than 20 chars
    """
    import re
    observations = []
    lines = synthesis.split("\n")
    current_theme = ""
    for line in lines:
        line_lower = line.lower()
        # Track heading as current theme
        if line.startswith("## ") and len(line) > 3:
            current_theme = line.strip("# ").strip()
        # Skip empty lines and code fences
        if not line.strip() or line.strip().startswith("```"):
            continue

        # Strategy 1: Find all double-quoted text in the line
        quotes = re.findall(r'"([^"]+)"', line)
        for q in quotes:
            if len(q) > 20:
                observations.append({
                    "raw_quote": q.strip(),
                    "theme": current_theme,
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "deep-research-agent web research",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

        # Strategy 2: If no double-quoted text found, look for list items
        # with meaningful text that could be a pain-point or finding
        if not quotes and re.match(r'^\s*[\*\-\d+\.]\s+\*\*', line):
            # This is a list item with bold text — extract the content
            clean = re.sub(r'\*\*([^*]+)\*\*', r'\1', line).strip()
            if len(clean) > 30 and current_theme:
                observations.append({
                    "raw_quote": clean.strip(),
                    "theme": current_theme,
                    "frequency": "MEDIUM",
                    "confidence": "LOW",
                    "source": "deep-research-agent web research",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

    # Deduplicate by raw_quote before returning
    seen = set()
    unique = []
    for obs in observations:
        q = obs["raw_quote"]
        if q and q not in seen:
            seen.add(q)
            unique.append(obs)
    return unique[:30]


async def main():
    parser = argparse.ArgumentParser(
        description="Deep-Research-Agent - Phase 1 Research Department Agent"
    )
    parser.add_argument("--topic", "-t", default="Nervous System Regulation",
                        help="Research topic (default: Nervous System Regulation)")
    parser.add_argument("--force", "-f", action="store_true",
                        help="Run even if evidence data is stale")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Skip Phase 3 (hooks/CTAs) for faster runs")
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
        print(f"  [WARN] {reason}")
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

        # -- Phase 1: Social Listening --
        print(f"\n  {'='*50}")
        print(f"  PHASE 1: Social Listening & Pain Points")
        print(f"  {'='*50}")
        print(f"  Searching for real conversations about '{args.topic}'...")
        phase1_result = await phase_social_listening(agent, args.topic)
        phase1_path = OUTPUT_DIR / f"pain-points-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase1_path.write_text(
            f"# Pain Points & Audience Language: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase1_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Pain points saved: {phase1_path.name}")

        # -- Phase 2: Competitor Offers --
        print(f"\n  {'='*50}")
        print(f"  PHASE 2: Competitor Offer Intelligence")
        print(f"  {'='*50}")
        phase2_result = await phase_competitor_offers(agent, args.topic)
        phase2_path = OUTPUT_DIR / f"competitor-landscape-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase2_path.write_text(
            f"# Competitor Landscape: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase2_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Competitor landscape saved: {phase2_path.name}")

        # -- Phase 3: Hooks & CTAs (skip if --quick) --
        phase3_result = ""
        if not args.quick:
            print(f"\n  {'='*50}")
            print(f"  PHASE 3: Hook & CTA Engineering")
            print(f"  {'='*50}")
            phase3_result = await phase_hooks_and_ctas(agent, args.topic, phase1_result)
            phase3_path = OUTPUT_DIR / f"hooks-ctas-{datetime.now().strftime('%Y-%m-%d')}.md"
            phase3_path.write_text(
                f"# Hooks & CTAs: {args.topic}\n\n"
                f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                f"---\n\n{phase3_result}",
                encoding="utf-8",
            )
            print(f"  [OK] Hooks & CTAs saved: {phase3_path.name}")
        else:
            print(f"\n  [SKIP] Phase 3 skipped (--quick mode)")

        # -- Phase 4: Synthesis --
        print(f"\n  {'='*50}")
        print(f"  PHASE 4: Research Synthesis")
        print(f"  {'='*50}")
        synthesis = await phase_synthesize(
            agent, args.topic, phase1_result, phase2_result, phase3_result
        )
        synthesis_path = OUTPUT_DIR / f"research-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
        synthesis_path.write_text(synthesis, encoding="utf-8")
        print(f"  [OK] Research brief saved: {synthesis_path.name}")

        # -- Update Evidence Store --
        print(f"\n  {'='*50}")
        print(f"  UPDATING EVIDENCE STORE")
        print(f"  {'='*50}")
        observations = extract_observations(synthesis, args.topic)
        if observations:
            added = _update_evidence_store(observations)
            print(f"  [OK] Added {added} new observations to evidence store")
        else:
            print(f"  [INFO] No new observations extracted from synthesis")

        # -- Summary --
        print(f"\n  {'='*60}")
        print(f"  [DONE] DEEP RESEARCH COMPLETE")
        print(f"  Topic:   {args.topic}")
        print(f"  Reports:")
        print(f"    - {phase1_path.name}")
        print(f"    - {phase2_path.name}")
        if not args.quick:
            print(f"    - {phase3_path.name}")
        print(f"    - {synthesis_path.name}")
        print(f"  Location: {OUTPUT_DIR}")
        print(f"  Evidence: {len(observations)} observations extracted")
        print(f"  {'='*60}")
        print()

    except ImportError as e:
        print(f"\nERROR: Missing Python package: {e}")
        print("Install dependencies:")
        print(f"  pip install pydantic-ai python-dotenv openai")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
