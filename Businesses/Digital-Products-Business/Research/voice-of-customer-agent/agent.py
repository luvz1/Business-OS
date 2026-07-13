#!/usr/bin/env python3
"""
Voice-of-Customer-Agent - Phase 1 Research Department Agent (Agent 5 of 5).

Synthesizes raw research into deep audience intelligence: customer personas,
pain points, desire signals, emotional drivers, and content positioning
opportunities. Transforms scattered observations into a unified understanding
of who the audience is and what they truly need.

Output goes to:
  Businesses/Digital-Products-Business/Research/voice-of-customer-agent/

Updates:
  Businesses/Digital-Products-Business/Research/evidence-store.json

Usage:
    python voice-of-customer-agent/agent.py --topic "Nervous System Regulation"
    python voice-of-customer-agent/agent.py --topic "Stress" --quick --skip-mcp
    python voice-of-customer-agent/agent.py --topic "Anxiety" --force
"""

import argparse
import asyncio
import json
import os
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    from dotenv import load_dotenv
    _dpb_env = Path(__file__).resolve().parent.parent.parent.parent / ".env"
    load_dotenv(_dpb_env, override=True)
except ImportError:
    pass

# ---- Bootstrap: alias OpenRouter key to OPENAI_API_KEY ----
if not os.environ.get("OPENAI_API_KEY") and os.environ.get("OPENROUTER_API_KEY"):
    os.environ["OPENAI_API_KEY"] = os.environ["OPENROUTER_API_KEY"]

# ---- Provider chain: Gemini -> OpenRouter ----
PROVIDERS = []
g_key = os.environ.get("GEMINI_API_KEY", "")
if g_key:
    PROVIDERS.append({
        "name": "Gemini",
        "api_key": g_key,
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.5-flash",
    })
if g_key:
    PROVIDERS.append({
        "name": "Gemini 2.0 Flash",
        "api_key": g_key,
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "model": "gemini-2.0-flash",
    })
o_key = os.environ.get("OPENAI_API_KEY", "")
if o_key:
    PROVIDERS.append({
        "name": "OpenRouter",
        "api_key": o_key,
        "base_url": "https://openrouter.ai/api/v1",
        "model": "openai/gpt-4o-2024-11-20",
    })
if not PROVIDERS:
    print("ERROR: No LLM API key found.")
    print("       Set OPENAI_API_KEY or GEMINI_API_KEY in .env")
    sys.exit(1)

# ---- Paths ----
ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
OUTPUT_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "voice-of-customer-agent"
EVIDENCE_STORE = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "evidence-store.json"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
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


def _update_evidence_store(observations: list[dict]) -> int:
    """Append observations to evidence-store.json, dedup by raw_quote."""
    if not EVIDENCE_STORE.exists():
        print(f"  [W] Evidence store not found at {EVIDENCE_STORE}")
        return 0
    try:
        data = json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))
        existing_quotes = {o.get("raw_quote", "") for o in data.get("observations", [])}
        added = 0
        for obs in observations:
            quote = obs.get("raw_quote", "")
            if quote and quote not in existing_quotes:
                obs.setdefault("theme", "voice_of_customer")
                obs.setdefault("frequency", "MEDIUM")
                obs.setdefault("confidence", "MEDIUM")
                obs.setdefault("source", "voice-of-customer-agent")
                obs.setdefault("source_url", "")
                obs.setdefault("evidence_snippet", "")
                obs.setdefault("date_collected", datetime.now().strftime("%Y-%m-%d"))
                data.setdefault("observations", []).append(obs)
                existing_quotes.add(quote)
                added += 1
        data.setdefault("sources_consulted", [])
        src = __file__
        if src not in data["sources_consulted"]:
            data["sources_consulted"].append(src)
        data.setdefault("status", {})
        data["status"]["observations_count"] = len(data["observations"])
        data["status"]["last_updated"] = datetime.now().strftime("%Y-%m-%d")
        EVIDENCE_STORE.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        return added
    except Exception as exc:
        print(f"  [W] Failed to update evidence store: {exc}")
        return 0


def _status_banner():
    print()
    print("=" * 60)
    print("  VOICE OF CUSTOMER AGENT")
    print("  Phase 1 - Research Department")
    print("=" * 60)
    print(f"  Started:  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    primary = PROVIDERS[0]
    print(f"  LLM:      {primary['name']} ({primary['model']})")
    if len(PROVIDERS) > 1:
        print(f"  Fallback: {PROVIDERS[1]['name']} ({PROVIDERS[1]['model']})")
    print(f"  Output:   {OUTPUT_DIR}")
    print()


# -- Agent Implementation -------------------------------------------------


def _build_provider_client(provider: dict):
    """Build an AsyncOpenAI client + OpenAIChatModel for one provider."""
    from openai import AsyncOpenAI
    from pydantic_ai.providers.openai import OpenAIProvider
    from pydantic_ai.models.openai import OpenAIChatModel
    client = AsyncOpenAI(api_key=provider["api_key"], base_url=provider["base_url"])
    p = OpenAIProvider(openai_client=client)
    return OpenAIChatModel(provider["model"], provider=p)


async def _try_providers(mcp_servers: list, topic: str, provider_index: int = 0) -> tuple:
    """Try to build and run with providers[provider_index]; fall back on 429."""
    from pydantic_ai import Agent

    if provider_index >= len(PROVIDERS):
        print(f"\n  [W] All providers exhausted. Cannot continue.\n")
        return None, None

    provider = PROVIDERS[provider_index]
    print(f"\n  Initializing agent with {provider['name']} ({provider['model']})...")
    model = _build_provider_client(provider)

    agent = Agent(
        model,
        toolsets=mcp_servers if mcp_servers else None,
        system_prompt=f"""You are a Voice-of-Customer specialist for the Digital-Products-Business.

Your mission is to synthesize raw audience research into deep customer
intelligence about: **{topic}**

You transform scattered observations, social signals, competitor data, and
comment threads into coherent audience understanding: who they are, what
they feel, what they truly need, and how to speak to them.

Research phases:
1. **Persona Discovery** - Build detailed audience personas from research signals
2. **Pain Point Extraction** - Map the hierarchy of pains (surface vs root)
3. **Desire Signal Mapping** - Identify what the audience truly wants (stated vs unstated)
4. **Content Positioning Brief** - Turn VOC intelligence into strategic positioning

For every insight you produce, ground it in real evidence:
- Quote actual language from the audience
- Reference the platform or source
- Distinguish between what people SAY and what their behavior REVEALS

CRITICAL RULES:
- If web search / browser tools are available, use them to find real discussions.
- If NO tools are available, reason from your training knowledge of real audiences.
- NEVER generate XML tags, JSON function calls, or tool call stubs in your output.
- Output ONLY research findings in pure markdown.
- Do NOT fabricate customer quotes. If you cannot find real signals, say so.
- NEVER output safety disclaimers, content moderation notices, or similar boilerplate.
- BEGIN your response directly with the requested content. No preamble, no disclaimers.
""",
    )

    return agent, provider


def _is_rate_limit(e: Exception) -> bool:
    """Check if an exception is an LLM rate-limit (429) error."""
    err_str = str(e)
    return "429" in err_str and ("free" in err_str.lower() or "limit" in err_str.lower() or "rate" in err_str.lower())


async def _run_with_fallback(
    phase_fn, mcp_servers, topic, provider_idx, *args
):
    """Run a phase; on 429 create agent with next provider and retry once."""
    agent, provider = await _try_providers(mcp_servers, topic, provider_idx)
    if agent is None:
        return None, provider_idx, agent
    print(f"  Active provider: {provider['name']} ({provider['model']})")
    try:
        result = await phase_fn(agent, *args)
        return result, provider_idx, agent
    except Exception as e:
        if _is_rate_limit(e) and provider_idx + 1 < len(PROVIDERS):
            nxt = provider_idx + 1
            print(f"\n  [RATE LIMIT] {provider['name']} exhausted, falling back to {PROVIDERS[nxt]['name']}...")
            agent2, prov2 = await _try_providers(mcp_servers, topic, nxt)
            if agent2 is None:
                raise
            print(f"  Active provider: {prov2['name']} ({prov2['model']})")
            result = await phase_fn(agent2, *args)
            return result, nxt, agent2
        raise


async def phase_personas(agent, topic: str) -> str:
    """Phase 1: Build detailed audience personas from research signals."""
    print(f"\n  -- Phase 1: Persona Discovery --")
    result = await agent.run(
        f"""Build detailed audience personas for people interested in "{topic}".

Synthesize every research signal available to you — social media discussions,
comments, competitor audiences, review sites, forums — into cohesive personas.

For each persona, include:

## Persona: [Name/Archetype]

### Identity
- **Demographics** (estimated age range, profession, life stage)
- **Platforms** (where they hang out online)
- **Content They Consume** (what they watch, read, follow)
- **Current Solutions** (what they use or do now)

### Psychographics
- **Core Belief** about {topic}
- **Emotional State** (how they feel right now)
- **Primary Frustration** (what bugs them most)
- **Hidden Fear** (what they worry about but don't say)
- **Aspiration** (what they really want)

### Voice Signals
- **Words They Use** (exact phrases, metaphors, slang)
- **Tone** (how they talk about their problem)
- **Communication Style** (rational, emotional, urgent, analytical)

### Purchase Behavior
- **Buying Triggers** (what makes them finally take action)
- **Objections** (why they hesitate or say no)
- **Price Sensitivity** (low/medium/high, what they've spent before)
- **Trust Factors** (what would make them trust a solution)

### Content That Resonates
- **Format Preferences** (video, text, audio, interactive)
- **Length Preferences** (quick tips, deep dives)
- **Tone Preferences** (professional, casual, scientific, empathetic)

Generate 3-5 distinct personas that cover the full audience spectrum for {topic}.

START DIRECTLY with persona descriptions. No disclaimers. No safety boilerplate.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_pain_points(agent, topic: str, personas: str) -> str:
    """Phase 2: Map the hierarchy of pains (surface vs root)."""
    print(f"\n  -- Phase 2: Pain Point Extraction --")
    result = await agent.run(
        f"""Extract and map the complete pain hierarchy for people interested in "{topic}".

Structure your analysis:

## Surface-Level Pains (What People SAY)
The obvious, stated frustrations people express openly.
[For each: pain statement -> where it appears -> how often -> who says it]

## Intermediate Pains (What They IMPLY)
The frustrations beneath the surface complaints. What's really bothering them?
[For each: implied pain -> evidence from their language -> connection to surface]

## Root Pains (What They DON'T Say)
The deep emotional/psychological core issues driving everything above.
[For each: root pain -> why it hurts -> why they don't talk about it]

## Pain Frequency Map
[Rank pains by how often they appear across platforms and personas]

## Pain-Product Opportunity Matrix
[For each significant pain -> what kind of product/content would solve it]

Ground every pain point in real audience language. Quote actual phrases people use.

Context from persona research:
{personas[:2000]}

START DIRECTLY with surface-level pains. Output structured markdown.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_desire_signals(agent, topic: str, personas: str, pains: str) -> str:
    """Phase 3: Identify what the audience truly wants (stated vs unstated)."""
    print(f"\n  -- Phase 3: Desire Signal Mapping --")
    result = await agent.run(
        f"""Map the complete desire landscape for people interested in "{topic}".

Analyze across these dimensions:

## Stated Desires (What They ASK For)
Explicit wishes, requests, and wants expressed in comments and discussions.
[Specific quotes: "I wish...", "If only...", "What I need is..."]

## Unstated Desires (What Their Behavior REVEALS)
Hidden wants that show through engagement patterns, not direct statements.
[Behavior evidence: what they click, save, share, and how they engage]

## Emotional Desires (What They WANT to Feel)
The emotional outcomes they're really seeking, not the feature requests.
[Validation, relief, control, hope, belonging, clarity, confidence]

## Transformation Arc
Where they are NOW -> What they actually WANT -> What that looks like IN PRACTICE
[The journey from current state to desired state]

## Desire Intensity Map
[Rank desires by: urgency, frequency of mention, emotional charge, purchase intent]

## Content Desire Matrix
[For each desire -> what type of content would satisfy it -> what format]

Context from persona research:
{personas[:1500]}

Context from pain point analysis:
{pains[:1500]}

START DIRECTLY with stated desires. Output structured markdown with evidence.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_positioning(agent, topic: str, full_research: str) -> str:
    """Phase 4: Turn VOC intelligence into strategic positioning."""
    print(f"\n  -- Phase 4: Content Positioning Brief --")
    result = await agent.run(
        f"""Synthesize all Voice-of-Customer research for "{topic}" into a strategic
content positioning brief.

Use this structure:

# VOC Positioning Brief: {topic}

## Audience Landscape Summary
[One-paragraph overview of WHO the audience is]

## The 3 Core Audiences
[Three primary personas with one-line each + their dominant emotional driver]

## Pain-Aspiration Map
[What hurts most -> What they secretly believe is possible]

## The Unspoken Truth
[The one thing almost nobody says out loud that changes everything]

## Language Lexicon: Words That Work
[Audience-owned words and phrases -> How to use them in content]

## Emotional Hot Buttons
[Emotions that drive action -> Specific triggers in language/framing]

## Trust Building Hierarchy
[What this audience needs to believe before they buy]

## Positioning Statement
[Single sentence: For [audience] who [core pain], our [solution] provides [core benefit] because [reason to believe]]

## Content Pillars (Top 5)
[Five content themes that map to the audience's deepest needs]

## Objection Preemption Strategy
[For each major objection -> How to answer it before they ask]

## Immediate Content Opportunities (Top 3)
[Three pieces of content you should create RIGHT NOW based on VOC intelligence]

---
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
*Model: openrouter/free (OpenRouter)*

Full research context:
{full_research[:5000]}
"""
    )
    return result.output if hasattr(result, "output") else str(result)


def extract_voc_observations(personas: str, pains: str, desires: str) -> list[dict]:
    """Extract structured VOC observations for the evidence store."""
    observations = []
    combined = personas + "\n" + pains + "\n" + desires
    lines = combined.split("\n")
    current_theme = ""

    for line in lines:
        if line.startswith("## Persona") or line.startswith("## Persona:"):
            current_theme = "persona"
        elif line.startswith("## Surface"):
            current_theme = "surface_pain"
        elif line.startswith("## Intermediate"):
            current_theme = "intermediate_pain"
        elif line.startswith("## Root"):
            current_theme = "root_pain"
        elif line.startswith("## Stated"):
            current_theme = "stated_desire"
        elif line.startswith("## Unstated"):
            current_theme = "unstated_desire"
        elif line.startswith("## Emotional"):
            current_theme = "emotional_desire"

        # Strategy 1: Quoted text > 25 chars
        quotes = re.findall(r'"([^"]+)"', line)
        for q in quotes:
            if len(q) > 25:
                observations.append({
                    "raw_quote": q.strip(),
                    "theme": f"voc_{current_theme}" if current_theme else "voc_insight",
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "voice-of-customer-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

        # Strategy 2: Aspiration / core belief / frustration / fear markers
        if re.search(r'\b(Aspiration|Core Belief|Primary Frustration|Hidden Fear)\b', line, re.IGNORECASE):
            cleaned = line.strip().lstrip("- *1234567890. ")
            if len(cleaned) > 30 and cleaned not in [o.get("raw_quote", "") for o in observations]:
                observations.append({
                    "raw_quote": cleaned[:300],
                    "theme": f"voc_{current_theme}_persona_detail" if current_theme else "voc_persona_detail",
                    "frequency": "HIGH",
                    "confidence": "MEDIUM",
                    "source": "voice-of-customer-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

        # Strategy 3: Strong emotional language
        if re.search(r'\b(exhausted|frustrated|overwhelm|desperate|hopeless|anxious|stuck|trapped|numb|burned out|scared|worried)\b', line, re.IGNORECASE):
            cleaned = line.strip().lstrip("- *1234567890. ")
            if len(cleaned) > 30 and cleaned not in [o.get("raw_quote", "") for o in observations]:
                observations.append({
                    "raw_quote": cleaned[:300],
                    "theme": f"voc_emotional_{current_theme}" if current_theme else "voc_emotional_signal",
                    "frequency": "HIGH",
                    "confidence": "HIGH",
                    "source": "voice-of-customer-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

    seen = set()
    unique = []
    for obs in observations:
        q = obs["raw_quote"]
        if q and q not in seen:
            seen.add(q)
            unique.append(obs)
    return unique[:60]


async def main():
    parser = argparse.ArgumentParser(
        description="Voice-of-Customer-Agent - Phase 1 Research Department Agent (Agent 5 of 5)"
    )
    parser.add_argument("--topic", "-t", default="Nervous System Regulation",
                        help="Research topic (default: Nervous System Regulation)")
    parser.add_argument("--force", "-f", action="store_true",
                        help="Run even if evidence data is stale")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Skip Phase 3 (desire signal mapping) for faster runs")
    parser.add_argument("--skip-mcp", action="store_true",
                        help="Skip MCP tools, use LLM only")
    args = parser.parse_args()

    _status_banner()
    print(f"  Topic:  {args.topic}")
    print(f"  Mode:   {'Quick' if args.quick else 'Full depth'}")

    stale, reason = _evidence_is_stale()
    if stale and not args.force:
        print(f"\n  [W] Evidence data may be stale: {reason}")
        print("  Run with --force to proceed anyway.\n")
    else:
        print(f"  Evidence: {reason}")

    # -- MCP Connection Setup --
    mcp_servers = []
    if not args.skip_mcp:
        try:
            from pydantic_ai.mcp import StdioTransport, FastMCPClient, MCPToolset
            try:
                transport = StdioTransport(command="npx", args=["@playwright/mcp"])
                pt = MCPToolset(FastMCPClient(transport), id="playwright")
                mcp_servers.append(pt)
                print(f"  [OK] Playwright MCP connected")
            except Exception as e:
                print(f"  [W] Playwright MCP unavailable: {e}")
            fc_key = os.environ.get("FIRECRAWL_API_KEY", "")
            if fc_key:
                try:
                    transport = StdioTransport(command="npx", args=["firecrawl-mcp"],
                                               env={"FIRECRAWL_API_KEY": fc_key})
                    fc = MCPToolset(FastMCPClient(transport), id="firecrawl")
                    mcp_servers.append(fc)
                    print(f"  [OK] Firecrawl MCP connected")
                except Exception as e:
                    print(f"  [W] Firecrawl MCP unavailable: {e}")
            else:
                print(f"  [W] Firecrawl skipped (no FIRECRAWL_API_KEY)")
        except ImportError:
            print(f"  [W] MCP import failed (pydantic_ai.mcp not available)")

    # -- Execute phases with provider fallback --
    provider_idx = 0
    topic = args.topic

    async def _exec(phase_fn, *phase_args):
        """Run one phase with automatic provider fallback on 429."""
        nonlocal provider_idx
        result, new_idx, new_agent = await _run_with_fallback(
            phase_fn, mcp_servers, topic, provider_idx, *phase_args
        )
        if result is None:
            raise RuntimeError("No working LLM provider")
        provider_idx = new_idx
        return result

    try:
        # -- Phase 1 --
        print(f"\n  {'='*50}")
        print(f"  PHASE 1: Persona Discovery")
        print(f"  {'='*50}")
        phase1_result = await _exec(phase_personas, args.topic)
        phase1_path = OUTPUT_DIR / f"audience-personas-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase1_path.write_text(
            f"# Audience Personas: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase1_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Persona research saved: {phase1_path.name}")

        # -- Phase 2 --
        print(f"\n  {'='*50}")
        print(f"  PHASE 2: Pain Point Extraction")
        print(f"  {'='*50}")
        phase2_result = await _exec(phase_pain_points, args.topic, phase1_result)
        phase2_path = OUTPUT_DIR / f"pain-point-analysis-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase2_path.write_text(
            f"# Pain Point Analysis: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase2_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Pain point analysis saved: {phase2_path.name}")

        # -- Phase 3 (skip if --quick) --
        phase3_result = ""
        if not args.quick:
            print(f"\n  {'='*50}")
            print(f"  PHASE 3: Desire Signal Mapping")
            print(f"  {'='*50}")
            phase3_result = await _exec(phase_desire_signals, args.topic, phase1_result, phase2_result)
            phase3_path = OUTPUT_DIR / f"desire-signal-map-{datetime.now().strftime('%Y-%m-%d')}.md"
            phase3_path.write_text(
                f"# Desire Signal Map: {args.topic}\n\n"
                f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                f"---\n\n{phase3_result}",
                encoding="utf-8",
            )
            print(f"  [OK] Desire signal map saved: {phase3_path.name}")
        else:
            print(f"\n  [SKIP] Phase 3 skipped (--quick mode)")

        # -- Phase 4 --
        analysis_combined = phase1_result + "\n\n" + phase2_result + "\n\n" + phase3_result
        print(f"\n  {'='*50}")
        print(f"  PHASE 4: Content Positioning Brief")
        print(f"  {'='*50}")
        phase4_result = await _exec(phase_positioning, args.topic, analysis_combined)
        phase4_path = OUTPUT_DIR / f"positioning-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase4_path.write_text(phase4_result, encoding="utf-8")
        print(f"  [OK] Positioning brief saved: {phase4_path.name}")

        # -- Update evidence store --
        print(f"\n  {'='*50}")
        print(f"  UPDATING EVIDENCE STORE")
        print(f"  {'='*50}")
        observations = extract_voc_observations(phase1_result, phase2_result, phase3_result)
        total_added = _update_evidence_store(observations)
        print(f"  [OK] Added {total_added} VOC observations to evidence store")

        # -- Summary --
        print(f"\n  {'='*60}")
        print(f"  [DONE] VOICE OF CUSTOMER ANALYSIS COMPLETE")
        print(f"  Topic:   {args.topic}")
        print(f"  Reports:")
        print(f"    - {phase1_path.name}")
        print(f"    - {phase2_path.name}")
        if not args.quick:
            print(f"    - {phase3_path.name}")
        print(f"    - {phase4_path.name}")
        print(f"  Location: {OUTPUT_DIR}")
        print(f"  Evidence: {total_added} observations added")
        print(f"  {'='*60}")
        print()

    except ImportError as e:
        print(f"\nERROR: Missing Python package: {e}")
        print("Install dependencies:")
        print(f"  pip install pydantic-ai python-dotenv openai")
        sys.exit(1)
    except Exception as e:
        err_str = str(e)
        if _is_rate_limit(e):
            print(f"\n  [RATE LIMIT] All LLM providers exhausted ({len(PROVIDERS)} tried).")
            print(f"  Wait for OpenRouter UTC midnight reset or add more API keys.\n")
        else:
            print(f"\nERROR: {e}")
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
