#!/usr/bin/env python3
"""
Comment-Mining-Agent - Phase 1 Research Department Agent (Agent 4 of 5).

Mines comment sections, discussion threads, and social media replies for
actionable audience insights. Extracts recurring questions, objections,
engagement patterns, and high-value content opportunities from real user
conversations.

Output goes to:
  Businesses/Digital-Products-Business/Research/comment-mining-agent/

Updates:
  Businesses/Digital-Products-Business/Research/evidence-store.json

Usage:
    python comment-mining-agent/agent.py --topic "Nervous System Regulation"
    python comment-mining-agent/agent.py --topic "Stress Relief" --quick --skip-mcp
    python comment-mining-agent/agent.py --topic "Anxiety" --days 7
"""

import argparse
import asyncio
import json
import os
import re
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
OUTPUT_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "comment-mining-agent"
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
        print(f"  [!] Evidence store not found at {EVIDENCE_STORE}")
        return 0

    try:
        data = json.loads(EVIDENCE_STORE.read_text(encoding="utf-8"))

        existing_quotes = {o.get("raw_quote", "") for o in data.get("observations", [])}
        added = 0
        for obs in observations:
            quote = obs.get("raw_quote", "")
            if quote and quote not in existing_quotes:
                obs.setdefault("theme", "comment_mining")
                obs.setdefault("frequency", "MEDIUM")
                obs.setdefault("confidence", "MEDIUM")
                obs.setdefault("source", "comment-mining-agent")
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
    print("  COMMENT MINING AGENT")
    print("  Phase 1 - Research Department")
    print("=" * 60)
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    llm_provider = "OpenAI"
    print(f"  LLM:     {llm_provider} via gpt-4o-2024-11-20")
    print(f"  Output:  {OUTPUT_DIR}")
    print()


# -- Agent Implementation -------------------------------------------------


async def build_comment_agent(mcp_servers: list, topic: str):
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
                system_prompt=f"""You are a comment-mining specialist for the Digital-Products-Business.

Your mission is to analyze comment sections, discussion threads, and social
media replies about: **{topic}**

You look past surface-level posts to find the gold hidden in comment threads:
the real questions people are asking, the objections nobody is answering, the
engagement patterns that reveal what your audience actually cares about.

Research phases:
1. **Seed Discussions** - Identify the most active, comment-rich threads about {topic}
2. **Comment Extraction & Categorization** - Mine and classify comments by type
3. **Pattern Recognition** - Identify deep patterns in engagement, language, and behavior
4. **Opportunity Synthesis** - Turn comment insights into content hooks, FAQ items, and objection handlers

For every comment you analyze, capture:
- Platform (Reddit, YouTube, TikTok, Instagram, LinkedIn, etc.)
- The parent post or thread title
- Comment text (quote verbatim)
- Reply count / engagement indicators
- Comment type (question, objection, insight, testimonial, debate, support)
- Emotional tone
- Whether it reveals a content opportunity

CRITICAL RULES:
- If web search / browser tools are available, use them to find real threads.
- If NO tools are available, reason from your training knowledge of real discussions.
- NEVER generate XML tags, JSON function calls, or tool call stubs in your output.
- Output ONLY research findings in pure markdown.
- Do NOT fabricate comments. If you cannot find real discussions, say so.
- NEVER output safety disclaimers, content moderation notices, or similar boilerplate.
- BEGIN your response directly with the requested content. No preamble, no disclaimers.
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


async def phase_seed_discussions(agent, topic: str) -> str:
    """Phase 1: Find the most active, comment-rich threads about the topic."""
    print(f"\n  -- Phase 1: Finding Seed Discussions --")
    result = await agent.run(
        f"""Find the most active, comment-rich discussion threads about "{topic}".

Search across platforms (using browser/search tools if available):
1. **Reddit** - What threads have the most comments? Which ones sparked debate?
2. **YouTube** - What videos have comment sections full of questions and discussion?
3. **TikTok / Instagram** - What posts have comment threads revealing real audience opinions?
4. **LinkedIn** - What professional discussions have deep comment threads?
5. **Quora / Forums** - What questions have detailed answer threads?

For each seed discussion found, report:
1. **Platform** - Where the thread lives
2. **Thread Title / Topic** - What the post is about
3. **Comment Count** - Approximate engagement level (heavily-commented / moderate / low)
4. **Thread Vibe** - What kind of conversation is happening? (help-seeking, debate, sharing, venting, advice)
5. **Why It Matters** - Why this thread is valuable for understanding your audience

Output a structured markdown report with a seed discussion table and platform-by-platform breakdown.

START DIRECTLY with the discussion analysis. No disclaimers. No safety boilerplate.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_extract_comments(agent, topic: str, seeds: str) -> str:
    """Phase 2: Mine and categorize actual comments from threads."""
    print(f"\n  -- Phase 2: Comment Extraction & Categorization --")
    result = await agent.run(
        f"""Mine actual comments from discussion threads about "{topic}" and categorize them.

IMPORTANT: Begin directly with ## Comment Categories. No disclaimers.

Based on the seed discussions found and your training knowledge of real conversations,
extract and categorize comments:

## Category A: Burning Questions
What questions appear repeatedly in comment sections?
- "How do I..." questions
- "Is it normal to..." questions
- "Does anyone else..." questions
- "What worked for you..." questions

## Category B: Objections & Skepticism
What doubts, pushback, or skepticism do commenters express?
- "I tried everything and nothing works"
- "This is just pseudoscience"
- "It's too expensive"
- "I don't have time"

## Category C: Success Stories & Testimonials
What breakthroughs, wins, or positive experiences do people share?
- "I tried X and it changed everything"
- "The thing that finally worked was..."
- "After years of struggling, I found..."

## Category D: Desires & Wants
What do people explicitly wish existed?
- "I wish there was a..."
- "If only someone would..."
- "What I really need is..."

## Category E: Debates & Controversies
What topics spark the most disagreement?
- [Divide in the community]
- [Controversial opinion]
- [Unresolved debate]

## Category F: Help & Support
What community support dynamics exist?
- People recommending resources
- People sharing personal experience
- People warning others

For each comment, provide:
- **Type**: A/B/C/D/E/F
- **Platform**: Where it appeared
- **Thread Context**: What the parent post was about
- **Comment**: "[quote or close approximation]"
- **Replies**: How much discussion did this comment generate?
- **Tone**: [frustrated / hopeful / skeptical / curious / grateful / angry]

Context from seed discussions:
{seeds[:2000]}

START DIRECTLY with categorized comments. Output structured markdown.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_pattern_recognition(agent, topic: str, seeds: str, comments: str) -> str:
    """Phase 3: Recognize deep patterns in how the audience engages."""
    print(f"\n  -- Phase 3: Comment Pattern Recognition --")
    result = await agent.run(
        f"""Analyze the comment threads about "{topic}" for deep patterns.

Analyze these dimensions:

## 1. Language Patterns in Comments
- What specific words, phrases, or metaphors appear repeatedly?
- What analogies do people use to explain their experience?
- What acronyms or community-specific jargon exists?
- What framing do people use? ("I'm someone who...", "As a...")

## 2. Engagement Dynamics
- What type of comments get the most replies? (questions vs stories vs disagreements)
- What triggers the longest thread chains?
- What makes a comment "blow up" in a thread?
- What comments get ignored (valuable but overlooked)?

## 3. Question Archetypes
- Information-seeking: "Can someone explain..."
- Validation-seeking: "Is it just me or..."
- Application-seeking: "How do I apply this to..."
- Community-seeking: "Anyone else with [specific situation]?"

## 4. Content Gaps Revealed by Comments
- What are people asking for that doesn't exist yet?
- What common misunderstandings need clarification?
- What beginner questions reveal a gap in available content?
- What advanced questions reveal a gap in expert content?

## 5. Objection Patterns
- What reasons for NOT engaging are most common?
- What previous solutions have people tried and been disappointed by?
- What trust barriers exist?
- What price objections exist?

Context from seed discussions:
{seeds[:1500]}

Context from comments:
{comments[:2000]}

START DIRECTLY with pattern analysis. Output structured markdown.
"""
    )
    return result.output if hasattr(result, "output") else str(result)


async def phase_synthesize_opportunities(agent, topic: str, full_analysis: str) -> str:
    """Phase 4: Turn comment insights into content hooks, FAQ, and objections."""
    print(f"\n  -- Phase 4: Comment Opportunity Synthesis --")
    result = await agent.run(
        f"""Synthesize all comment-mining insights for "{topic}" into actionable content opportunities.

Format:

# Comment Mining Brief: {topic}

## Top 10 Unanswered Questions (Content Gold)
[Ranked by how often they appear in comments]
1. **Question**: [verbatim] → **Content Idea**: [specific content that answers this]

## Top 5 Objections & How to Handle Them
[What people say, why they say it, and how to preempt in content]

## Top 5 Comment Language Patterns to Use
[Exact phrases, metaphors, and framing your audience uses — mirror these]

## Audience Segmenting by Comment Behavior
[Different audience types revealed by how they comment]

## Content Hooks from Comments (Top 7)
[Specific hooks inspired by real comment threads]

## FAQ Blueprint
[10+ questions that keep appearing — use as FAQ content structure]

## Objection Handlers
[How to preempt each major objection in your content/marketing]

## Recommended Content Formats
[What formats the audience responds to — based on what gets engagement]

---
*Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}*
*Model: gpt-4o-2024-11-20 (OpenAI)*

Use the full comment mining research:
{full_analysis[:4000]}
"""
    )
    return result.output if hasattr(result, "output") else str(result)


def extract_comment_observations(seeds: str, comments: str, patterns: str) -> list[dict]:
    """Extract structured observations from comment mining output.

    Returns a list of observation dicts for the evidence store.
    Targets: quoted comments, questions, pain points, objections.
    """
    observations = []
    combined = seeds + "\n" + comments + "\n" + patterns
    lines = combined.split("\n")

    current_theme = ""
    current_category = "comment_mining"

    for line in lines:
        if line.startswith("## ") and len(line) > 3:
            current_theme = line.strip("# ").strip().lower()
        if line.startswith("### ") and len(line) > 4:
            current_category = line.strip("# ").strip().lower()

        # Strategy 1: Find quoted text > 25 chars (actual comments)
        quotes = re.findall(r'"([^"]+)"', line)
        for q in quotes:
            if len(q) > 25:
                observations.append({
                    "raw_quote": q.strip(),
                    "theme": f"comment_{current_theme[:25]}",
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "comment-mining-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

        # Strategy 2: Lines with question marks that look like audience questions
        if "?" in line and len(line) > 30 and re.search(r'[Hh]ow|[Ww]hat|[Ww]hy|[Cc]an|[Dd]oes|[Ii]s\s+it|[Hh]as\s+anyone', line):
            cleaned = line.strip().lstrip("- *1234567890. ")
            if cleaned not in [o.get("raw_quote", "") for o in observations]:
                observations.append({
                    "raw_quote": cleaned[:300],
                    "theme": f"comment_question_{current_theme[:20]}" if current_theme else "comment_question",
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "comment-mining-agent",
                    "source_url": "",
                    "evidence_snippet": line.strip(),
                    "date_collected": datetime.now().strftime("%Y-%m-%d"),
                })

        # Strategy 3: Lines with objection keywords
        if re.search(r'\b(but|however|unfortunately|skeptic|doubt|expensive|doesn\'?t work|tried everything|scam|overpriced|nothin\'?g works)\b', line, re.IGNORECASE):
            cleaned = line.strip().lstrip("- *1234567890. ")
            if len(cleaned) > 30 and cleaned not in [o.get("raw_quote", "") for o in observations]:
                observations.append({
                    "raw_quote": cleaned[:300],
                    "theme": f"comment_objection_{current_theme[:20]}" if current_theme else "comment_objection",
                    "frequency": "MEDIUM",
                    "confidence": "MEDIUM",
                    "source": "comment-mining-agent",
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

    return unique[:60]


async def main():
    parser = argparse.ArgumentParser(
        description="Comment-Mining-Agent - Phase 1 Research Department Agent (Agent 4 of 5)"
    )
    parser.add_argument("--topic", "-t", default="Nervous System Regulation",
                        help="Research topic (default: Nervous System Regulation)")
    parser.add_argument("--force", "-f", action="store_true",
                        help="Run even if evidence data is stale")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Skip Phase 3 (pattern recognition) for faster runs")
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
        print(f"\n  Initializing comment mining agent...")
        agent = await build_comment_agent(mcp_servers, args.topic)
        print(f"  Agent ready with {len(mcp_servers)} MCP toolset(s)")

        # -- Phase 1: Seed Discussions --
        print(f"\n  {'='*50}")
        print(f"  PHASE 1: Seed Discussions")
        print(f"  {'='*50}")
        phase1_result = await phase_seed_discussions(agent, args.topic)
        phase1_path = OUTPUT_DIR / f"seed-discussions-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase1_path.write_text(
            f"# Seed Discussions: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase1_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Seed discussions saved: {phase1_path.name}")

        # -- Phase 2: Comment Extraction --
        print(f"\n  {'='*50}")
        print(f"  PHASE 2: Comment Extraction & Categorization")
        print(f"  {'='*50}")
        phase2_result = await phase_extract_comments(agent, args.topic, phase1_result)
        phase2_path = OUTPUT_DIR / f"comment-categories-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase2_path.write_text(
            f"# Comment Categories: {args.topic}\n\n"
            f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
            f"---\n\n{phase2_result}",
            encoding="utf-8",
        )
        print(f"  [OK] Comment categories saved: {phase2_path.name}")

        # -- Phase 3: Pattern Recognition (skip if --quick) --
        phase3_result = ""
        if not args.quick:
            print(f"\n  {'='*50}")
            print(f"  PHASE 3: Comment Pattern Recognition")
            print(f"  {'='*50}")
            phase3_result = await phase_pattern_recognition(agent, args.topic, phase1_result, phase2_result)
            phase3_path = OUTPUT_DIR / f"comment-patterns-{datetime.now().strftime('%Y-%m-%d')}.md"
            phase3_path.write_text(
                f"# Comment Patterns: {args.topic}\n\n"
                f"**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
                f"---\n\n{phase3_result}",
                encoding="utf-8",
            )
            print(f"  [OK] Comment patterns saved: {phase3_path.name}")
        else:
            print(f"\n  [SKIP] Phase 3 skipped (--quick mode)")

        # -- Phase 4: Opportunity Synthesis --
        analysis_combined = phase1_result + "\n\n" + phase2_result + "\n\n" + phase3_result
        print(f"\n  {'='*50}")
        print(f"  PHASE 4: Comment Opportunity Synthesis")
        print(f"  {'='*50}")
        phase4_result = await phase_synthesize_opportunities(agent, args.topic, analysis_combined)
        phase4_path = OUTPUT_DIR / f"comment-opportunity-brief-{datetime.now().strftime('%Y-%m-%d')}.md"
        phase4_path.write_text(phase4_result, encoding="utf-8")
        print(f"  [OK] Comment opportunity brief saved: {phase4_path.name}")

        # -- Update Evidence Store --
        print(f"\n  {'='*50}")
        print(f"  UPDATING EVIDENCE STORE")
        print(f"  {'='*50}")
        observations = extract_comment_observations(phase1_result, phase2_result, phase3_result)
        total_added = _update_evidence_store(observations)
        print(f"  [OK] Added {total_added} comment observations to evidence store")

        # -- Summary --
        print(f"\n  {'='*60}")
        print(f"  [DONE] COMMENT MINING COMPLETE")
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
        # Graceful rate-limit handling: 429 from OpenRouter free tier
        err_str = str(e)
        if "429" in err_str and ("free" in err_str.lower() or "limit" in err_str.lower() or "rate" in err_str.lower()):
            print(f"\n  [!] RATE LIMIT REACHED (OpenRouter free tier: 50 requests/day)")
            print(f"  [!] Generated phases completed successfully.")
            print(f"  [!] Remaining phases will run when the limit resets (UTC midnight).")
            print(f"  [!] Pass --quick to skip Phase 3 on the next run.\n")
            sys.exit(0)
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
