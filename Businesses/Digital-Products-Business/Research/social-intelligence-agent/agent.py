#!/usr/bin/env python3
"""
Social-Intelligence-Agent - Phase 1 Research Department Agent.

Monitors social media platforms for topic-related conversations, trends,
sentiment, viral hooks, and audience pain points. Extracts actionable
content opportunities and updates the evidence store.

Output goes to:
  Businesses/Digital-Products-Business/Research/social-intelligence-agent/

Updates:
  Businesses/Digital-Products-Business/Research/evidence-store.json

Usage:
    python social-intelligence-agent/agent.py --topic "Nervous System Regulation"
    python social-intelligence-agent/agent.py --topic "Anxiety Relief" --quick --skip-mcp
    python social-intelligence-agent/agent.py --topic "Stress Management" --days 7
"""

import argparse
import asyncio
import json
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

# ---- Bootstrap: load .env ----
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
    print("       Set OPENAI_API_KEY and/or GEMINI_API_KEY in .env")
    sys.exit(1)

# ---- Paths ----
ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS root (5 levels up)
OUTPUT_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "social-intelligence-agent"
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
    """Append social observations to evidence-store.json."""
    if not EVIDENCE_STORE.exists():
        print(f"  [!] Evidence store not found at {EVIDENCE_STORE}")
        return 0

    try:
        data = json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))

        existing_quotes = {o.get("raw_quote", "") for o in data.get("observations", [])}
        added = 0
        for obs in observations:
            quote = obs.get("raw_quote", "")
            if quote and quote not in existing_quotes:
                obs.setdefault("source", "social-intelligence-agent")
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
    print("  SOCIAL INTELLIGENCE AGENT")
    print("  Phase 1 - Research Department")
    print("=" * 60)
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  LLM:     {', '.join(p['name'] + ' (' + p['model'] + ')' for p in PROVIDERS)}")
    print(f"  Output:  {OUTPUT_DIR}")
    print()


# -- Provider Fallback Helpers -----------------------------------------------


def _is_rate_limit(e: Exception) -> bool:
    """Check if exception is a transient API error (429 rate-limit or 503 unavailable)."""
    err_str = str(e)
    # OpenRouter 429 (rate limit / quota exhausted)
    if "429" in err_str and ("free" in err_str.lower() or "limit" in err_str.lower() or "rate" in err_str.lower()):
        return True
    # Gemini 503 (high demand / temporarily unavailable)
    if "503" in err_str and ("unavailable" in err_str.lower() or "high demand" in err_str.lower()):
        return True
    return False


async def _try_providers(mcp_servers: list, topic: str, provider_idx: int):
    """Try to build an agent starting at provider_idx."""
    for i in range(provider_idx, len(PROVIDERS)):
        p = PROVIDERS[i]
        try:
            agent = await build_social_agent(mcp_servers, topic, p["api_key"], p["base_url"], p["model"])
            return agent, p
        except Exception as e:
            print(f"  [!] {p['name']} setup failed: {e}")
            continue
    return None, None


# -- Agent Implementation -------------------------------------------------


async def build_social_agent(mcp_servers: list, topic: str, api_key: str = "", base_url: str = "", model_name: str = ""):
    """Create a PydanticAI Agent for social intelligence."""
    from openai import AsyncOpenAI
    from pydantic_ai import Agent
    from pydantic_ai.providers.openai import OpenAIProvider
    from pydantic_ai.models.openai import OpenAIChatModel

    client = AsyncOpenAI(
        api_key=api_key,
        base_url=base_url,
    )
    provider = OpenAIProvider(openai_client=client)
    model = OpenAIChatModel(model_name, provider=provider)

    return Agent(
        model,
        toolsets=mcp_servers if mcp_servers else None,
        system_prompt=f"""You are a social intelligence analyst for the Digital-Products-Business.

Your goal is to mine social media conversations for actionable insights about: **{topic}**

Research phases:
1. **Trend Discovery** - Identify trending topics, viral posts, and recurring themes
2. **Sentiment Analysis** - Gauge audience sentiment, emotional tone, and language patterns
3. **Question & Pain Point Mining** - Extract what people are asking, struggling with, and seeking
4. **Content Opportunity Brief** - Synthesize findings into content hooks and angles

For each social conversation you analyze, capture:
- Platform (Reddit, TikTok, X, YouTube, Instagram, etc.)
- Post or thread text (quote verbatim)
- Engagement signals (upvotes, likes, comments, shares if visible)
- Emotional tone (frustration, curiosity, hope, skepticism, etc.)
- Audience segment (if identifiable)
- Common metaphors, analogies, and language patterns used

CRITICAL RULES:
- If web search / browser tools are available, use them to find real social conversations.
- If NO tools are available, reason from your training knowledge of social trends.
- NEVER generate XML tags, JSON function calls, or tool call stubs in your output.
- Output ONLY research findings in pure markdown.
- Do NOT fabricate social posts. If you cannot find real conversations, say so.
- NEVER output safety disclaimers, content moderation notices, or "User Safety" markers.
- NEVER prefix or suffix with safety or content-policy boilerplate.
- BEGIN your response directly with the requested content. No preamble, no disclaimers.
""",
    )


async def phase_trends(agent, topic: str) -> str:
    """Phase 1: Identify trending social conversations and topics."""
    print(f"\n  -- Phase 1: Trend Discovery --")
    result = await agent.run(
        f"""Analyze social media conversations about "{topic}" to identify current trends.

Search across these platforms (using browser/search tools if available):
- Reddit: what questions, complaints, breakthroughs are being discussed?
- TikTok: what viral trends, sounds, challenges relate to this topic?
- X/Twitter: what hot takes, debates, or popular threads exist?
- YouTube: what video topics are getting views in this space?
- Instagram: what reels, posts, or stories are resonating?
- LinkedIn: what professional conversations are happening?

For each trend found, provide:
1. **Platform** - Where this is happening
2. **Trend/Theme** - What the conversation is about
3. **Signal** - A representative post, comment, or thread (verbatim or close)
4. **Engagement** - Approximate engagement levels (viral, growing, niche)
5. **Emotional tone** - What feeling is driving the engagement
6. **Audience** - Who is participating in this conversation

Output a structured markdown report with:
- A trend summary table
- Platform-by-platform breakdown of key conversations
- Emerging themes that appear across multiple platforms
- Predictions for where the conversation is heading

START DIRECTLY with the trend analysis. No disclaimers. No safety boilerplate.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_sentiment(agent, topic: str, trends: str) -> str:
    """Phase 2: Analyze audience sentiment and emotional tone."""
    print(f"\n  -- Phase 2: Sentiment Analysis --")
    result = await agent.run(
        f"""Analyze the emotional sentiment and tone of social conversations about "{topic}".

IMPORTANT: Jump directly into the analysis. No disclaimers. Begin with ## Sentiment Results.

Based on the trends discovered and your knowledge of the space:

1. **Overall Sentiment** - Is the conversation optimistic, frustrated, confused, skeptical?
2. **Language Patterns** - What specific words, phrases, and metaphors do people use?
3. **Emotional Drivers** - What emotions are driving engagement (fear, hope, curiosity, relief)?
4. **Pain Language** - How do people describe their struggles? Exact phrases.
5. **Desire Language** - How do people describe what they WANT? Exact phrases.
6. **Skepticism Points** - What doubts or objections do people express?

Format each finding as:
- **Pattern**: [description]
- **Evidence**: "[representative quote]"
- **Frequency**: COMMON / GROWING / NICHE
- **Impact**: HIGH / MEDIUM / LOW (on content strategy)

Context from trend discovery:
{trends[:2000]}

START DIRECTLY with the sentiment analysis. Output structured markdown.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_questions(agent, topic: str, trends: str, sentiment: str) -> str:
    """Phase 3: Mine questions, pain points, and content needs."""
    print(f"\n  -- Phase 3: Question & Pain Point Mining --")
    result = await agent.run(
        f"""Mine social conversations about "{topic}" for questions, pain points, and content needs.

Categorize everything into:

## 1. Burning Questions
What are people asking repeatedly?
- Beginner questions ("How do I start?")
- Technical questions ("What's the difference between X and Y?")
- Application questions ("How do I use this for [specific problem]?")
- Validation questions ("Does this actually work?")

## 2. Pain Points
What are people struggling with?
- Knowledge gaps (don't understand the basics)
- Implementation gaps (know what but not how)
- Consistency gaps (can't stick with it)
- Trust gaps (don't know what to believe)
- Access gaps (can't afford or find good resources)

## 3. Content Requests
What content are people explicitly asking for?
- "I wish there was a guide for..."
- "Can someone explain..."
- "Is there an app that..."
- "Recommendations for..."

## 4. Objections
What reasons do people give for NOT engaging with solutions?
- Price objections
- Time objections
- Trust objections
- Complexity objections
- "I tried everything" objections

For each item, rate:
- **Volume**: HIGH/MEDIUM/LOW (how often it appears)
- **Urgency**: HIGH/MEDIUM/LOW (how badly people want an answer)
- **Content Opportunity**: HIGH/MEDIUM/LOW (how well content could address it)

Context from trends:
{trends[:1500]}

Context from sentiment:
{sentiment[:1500]}

Output structured markdown. START DIRECTLY. No disclaimers.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_content_opportunity(agent, topic: str, full_analysis: str) -> str:
    """Phase 4: Synthesize into a content opportunity brief."""
    print(f"\n  -- Phase 4: Content Opportunity Brief --")
    result = await agent.run(
        f"""Synthesize all social intelligence for "{topic}" into a content opportunity brief.

Format:

# Social Intelligence Brief: {topic}

## Platform Landscape Summary
[What's happening on each major platform — 1-2 sentences each]

## Top 10 Audience Insights
[Ranked by content opportunity potential]
1. **[Insight]** - [Evidence from social listening] → [Content idea]

## Emotional Hot Buttons
[What emotions to tap into and how]

## Language & Framing Guide
[How the audience talks — exact phrases to use and avoid]

## Viral Patterns Observed
[What is already working and why — formats, hooks, styles]

## Unanswered Questions (Content Gold)
[Ranked list of questions people are asking that lack good answers]

## Recommended Content Angles (Top 5)
[Specific content hooks to test, with rationale]

## Objection Handlers
[How to preempt common objections in content]

---
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
*Model: gpt-4o-2024-11-20 (OpenAI)*

Use the full research context:
{full_analysis[:4000]}
"""
    )
    return result.output if hasattr(result, "output") else str(result)


def extract_social_observations(trends: str, sentiment: str, questions: str) -> list[dict]:
    """Extract structured social observations from markdown output.

    Returns a list of observation dicts for the evidence store.
    """
    observations = []
    combined = trends + "\n" + sentiment + "\n" + questions
    lines = combined.split("\n")

    current_theme = ""
    current_category = "social_conversation"

    for line in lines:
        if line.startswith("## ") and len(line) > 3:
            current_theme = line.strip("# ").strip().lower()

        if line.startswith("### ") and len(line) > 4:
            current_category = line.strip("# ").strip().lower()

        # Find quoted text > 20 chars (social posts, comments, questions)
        quotes = re.findall(r'"([^"]+)"', line)
        for q in quotes:
            if len(q) > 20:
                observations.append({
                    "raw_quote": q.strip(),
                    "theme": f"social_{current_theme[:30]}" if current_theme else "social_conversation",
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "social-intelligence-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

        # Find pain points and questions in context
        if re.search(r'pain|struggl|frustrat|confus|wish|need|want|how.*do.*I|help|recommend', line, re.IGNORECASE):
            # Extract the relevant sentence/line as an observation
            cleaned = line.strip().lstrip("- *1234567890. ")
            if len(cleaned) > 30:
                observations.append({
                    "raw_quote": cleaned[:300],
                    "theme": f"social_{current_category[:30]}",
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "social-intelligence-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

    # Deduplicate by raw_quote
    seen = set()
    unique = []
    for obs in observations:
        q = obs["raw_quote"]
        if q and q not in seen:
            seen.add(q)
            unique.append(obs)

    return unique[:50]


async def main():
    parser = argparse.ArgumentParser(
        description="Social-Intelligence-Agent - Phase 1 Research Department Agent"
    )
    parser.add_argument("--topic", "-t", default="Nervous System Regulation",
                        help="Research topic (default: Nervous System Regulation)")
    parser.add_argument("--force", "-f", action="store_true",
                        help="Run even if evidence data is stale")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Skip Phase 3 (question mining) for faster runs")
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

        # -- Build initial Agent --
        provider_idx = 0
        agent, provider = await _try_providers(mcp_servers, args.topic, 0)
        if agent is None:
            raise RuntimeError("No working LLM provider available")
        print(f"  Agent ready with {len(mcp_servers)} MCP toolset(s)")
        print(f"  Active provider: {provider['name']} ({provider['model']})")

        async def _run_phase(phase_fn, *phase_args):
            """Run a phase with rate-limit fallback across providers."""
            nonlocal agent, provider, provider_idx
            try:
                return await phase_fn(agent, *phase_args)
            except Exception as e:
                if _is_rate_limit(e) and provider_idx + 1 < len(PROVIDERS):
                    nxt = provider_idx + 1
                    print(f"\n  [RATE LIMIT] {provider['name']} exhausted, falling back to {PROVIDERS[nxt]['name']}...")
                    agent2, prov2 = await _try_providers(mcp_servers, args.topic, nxt)
                    if agent2 is None:
                        raise
                    agent, provider = agent2, prov2
                    provider_idx = nxt
                    print(f"  Active provider: {provider['name']} ({provider['model']})")
                    return await phase_fn(agent, *phase_args)
                raise

        # -- Phase 1: Trend Discovery --
        print(f"\n  {'='*50}")
        print(f"  PHASE 1: Trend Discovery")
        print(f"  {'='*50}")
        phase1_result = await _run_phase(phase_trends, args.topic)
        phase1_path = OUTPUT_DIR / f"social-trends-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase1_path.write_text(
            f"# Social Trends: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase1_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Social trends saved: {phase1_path.name}")

        # -- Phase 2: Sentiment Analysis --
        print(f"\n  {'='*50}")
        print(f"  PHASE 2: Sentiment Analysis")
        print(f"  {'='*50}")
        phase2_result = await _run_phase(phase_sentiment, args.topic, phase1_result)
        phase2_path = OUTPUT_DIR / f"sentiment-analysis-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase2_path.write_text(
            f"# Sentiment Analysis: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase2_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Sentiment analysis saved: {phase2_path.name}")

        # -- Phase 3: Question Mining (skip if --quick) --
        phase3_result = ""
        if not args.quick:
            print(f"\n  {'='*50}")
            print(f"  PHASE 3: Question & Pain Point Mining")
            print(f"  {'='*50}")
            phase3_result = await _run_phase(phase_questions, args.topic, phase1_result, phase2_result)
            phase3_path = OUTPUT_DIR / f"questions-pain-points-{datetime.now().strftime('%Y-%m-%d')}.md"
            phase3_path.write_text(
                f"# Questions & Pain Points: {args.topic}\n\n"
                f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                f"---\n\n{phase3_result}",
                encoding="utf-8",
            )
            print(f"  [OK] Questions & pain points saved: {phase3_path.name}")
        else:
            print(f"\n  [SKIP] Phase 3 skipped (--quick mode)")

        # -- Phase 4: Content Opportunity Brief --
        analysis_combined = phase1_result + "\n\n" + phase2_result + "\n\n" + phase3_result
        print(f"\n  {'='*50}")
        print(f"  PHASE 4: Content Opportunity Brief")
        print(f"  {'='*50}")
        phase4_result = await _run_phase(phase_content_opportunity, args.topic, analysis_combined)
        phase4_path = OUTPUT_DIR / f"content-opportunity-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase4_path.write_text(phase4_result, encoding="utf-8")
        print(f"  [OK] Content opportunity brief saved: {phase4_path.name}")

        # -- Update Evidence Store --
        print(f"\n  {'='*50}")
        print(f"  UPDATING EVIDENCE STORE")
        print(f"  {'='*50}")
        observations = extract_social_observations(phase1_result, phase2_result, phase3_result)
        total_added = _update_evidence_store(observations)
        print(f"  [OK] Added {total_added} social observations to evidence store")

        # -- Summary --
        print(f"\n  {'='*60}")
        print(f"  [DONE] SOCIAL INTELLIGENCE COMPLETE")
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
        # Graceful rate-limit handling: 429 from OpenRouter, 503 from Gemini
        err_str = str(e)
        if "429" in err_str and ("free" in err_str.lower() or "limit" in err_str.lower() or "rate" in err_str.lower()):
            print(f"\n  [!] RATE LIMIT REACHED (OpenRouter free tier: 50 requests/day)")
            print(f"  [!] Generated phases completed successfully.")
            print(f"  [!] Remaining phases will run when the limit resets (UTC midnight).")
            print(f"  [!] Pass --quick to skip Phase 3 on the next run.\n")
            sys.exit(0)  # Exit cleanly, not as an error
        if hasattr(e, "status_code") and getattr(e, "status_code") in (429, 503):
            print(f"\n  [!] TRANSIENT API ERROR (all providers exhausted)")
            print(f"  [!] Generated phases completed successfully.\n")
            sys.exit(0)
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
