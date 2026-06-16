#!/usr/bin/env python3
"""Research Agent - finds profitable digital product opportunities.

Uses PydanticAI with Playwright, Firecrawl, and NotebookLM MCP servers
to research markets, analyze competitors, extract SEO keywords,
and validate product ideas.

Output: Products/research-report.md

Usage:
    python agent.py [--niche "AI productivity"] [--output products/research-report.md]
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# Ensure we can import Shared
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Shared.env import load_env, status_banner


async def main():
    parser = argparse.ArgumentParser(description="Research Agent - find profitable digital product opportunities")
    parser.add_argument("--niche", "-n", default="AI tools for creators",
                        help="Market niche to research (default: AI tools for creators)")
    parser.add_argument("--output", "-o", default=None,
                        help="Output path for research report (default: Products/research-report.md)")
    parser.add_argument("--model", "-m", default="openai:gpt-4o",
                        help="Model to use (default: openai:gpt-4o)")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Quick scan mode (fewer sources, faster)")
    args = parser.parse_args()

    # Load env and check readiness
    keys = load_env("Research-Agent")
    status_banner(keys, "Research Agent - Finding Profitable Digital Product Opportunities")
    print(f"  Target Niche: {args.niche}\n")

    if not keys.get("openai") and not keys.get("anthropic"):
        print("ERROR: No API key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY.")
        print("       echo OPENAI_API_KEY=your-key > Business-OS/.env")
        sys.exit(1)

    # Determine output path
    project_root = Path(keys.get("project_root", "."))
    output_path = Path(args.output) if args.output else project_root / "Products" / "research-report.md"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    model_name = args.model
    if keys.get("openai"):
        os.environ["OPENAI_API_KEY"] = keys["openai"]
    elif keys.get("anthropic"):
        # Switch to anthropic if only anthropic key is available
        model_name = "anthropic:claude-sonnet-4-6" if model_name.startswith("openai") else model_name

    try:
        # Try importing PydanticAI with MCPToolset
        print("Initializing Research Agent...")

        # --- STEP 1: Research profitable niches via web search ---
        print(f"\n[1/4] Researching market trends in: {args.niche}")

        # We'll use PydanticAI's agent for structured research
        from pydantic_ai import Agent
        from pydantic_ai.mcp import StdioTransport, FastMCPClient, MCPToolset
        from pydantic_ai.models.openai import OpenAIModel

        # Setup MCP connections
        mcp_servers = []

        # Playwright MCP (browser automation)
        try:
            transport = StdioTransport(command="npx", args=["@playwright/mcp"])
            client = FastMCPClient(transport)
            playwright_toolset = MCPToolset(client, id="playwright")
            mcp_servers.append(playwright_toolset)
            print("  [OK] Playwright MCP connected")
        except Exception as e:
            print(f"  [!] Playwright MCP unavailable: {e}")

        # Firecrawl MCP (web scraping)
        if keys.get("firecrawl"):
            try:
                transport = StdioTransport(
                    command="npx", args=["firecrawl-mcp"],
                    env={"FIRECRAWL_API_KEY": keys["firecrawl"]}
                )
                client = FastMCPClient(transport)
                firecrawl_toolset = MCPToolset(client, id="firecrawl")
                mcp_servers.append(firecrawl_toolset)
                print("  [OK] Firecrawl MCP connected")
            except Exception as e:
                print(f"  [!] Firecrawl MCP unavailable: {e}")
        else:
            print("  [!] Firecrawl skipped (no API key)")

        # Create the research agent
        model = OpenAIModel(model_name.replace("openai:", ""))
        agent = Agent(
            model,
            toolsets=mcp_servers if mcp_servers else None,
            system_prompt=f"""You are a digital product market research specialist.

Your goal is to research profitable digital product opportunities in the niche:
**{args.niche}**

For each opportunity you find, identify:
1. Product type (template, ebook, course, tool, community, etc.)
2. Target audience (who needs this?)
3. Pain point solved
4. Competitor landscape (who else sells this?)
5. Price range ($7-$27, $27-$47, $47-$97, $97-$197+)
6. SEO keywords (5+ keywords with search intent)
7. Revenue potential (low/medium/high)
8. Time to create (hours/days/weeks)

Use the available MCP tools to:
- Browse popular marketplaces (Gumroad, ProductHunt, Etsy)
- Research competitor products
- Find trending topics and pain points
- Extract SEO keyword data

Focus on products that can be created in under 1 week and sell for $17-$97.
Output your findings as structured markdown.
""",
        )

        # Run the research
        print(f"\n  Running research with {model_name}...")
        print("  (this may take 1-3 minutes)\n")

        result = await agent.run(
            f"""Research profitable digital product opportunities in the niche: {args.niche}

Research these specific areas:
1. TOP MARKETPLACES - What digital products are selling well? Check Gumroad, Etsy Digital, ProductHunt
2. PAIN POINTS - What problems does this audience have that they'd pay to solve?
3. COMPETITOR ANALYSIS - Who are the top creators selling to this niche? What formats do they use?
4. SEO OPPORTUNITIES - What keywords have search volume but limited content?
5. PRICING - What price points work for different product types in this niche?

For each opportunity, provide a concrete product idea with:
- Product name idea
- Specific target audience
- Pain point it solves
- Format (template, PDF, course, tool, etc.)
- Suggested price
- Estimated creation time
- 5+ SEO keywords
- Confidence score (1-10)
"""
        )

        print("  Research complete! Saving report...")

        # Format and save the report
        report_content = f"""# Research Report: {args.niche}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Agent:** Research Agent (PydanticAI)
**Model:** {model_name}

---

{result.data if hasattr(result, 'data') else str(result)}

---

## Methodology

- **MCP Tools:** {', '.join([m.id for m in mcp_servers]) if mcp_servers else 'None (web search fallback)'}
- **Research Depth:** {'Quick scan' if args.quick else 'Deep research'}
- **Sources:** Web search, marketplace analysis, competitor research

## Next Steps

This report should be reviewed by the Market Validation Agent or manually validated.
Recommended: Create 1-2 product specs from the top opportunities and build MVP within 1 week.
"""

        output_path.write_text(report_content)
        print(f"\n  Report saved: {output_path.resolve()}")

        # --- STEP 2: Competitor Analysis ---
        print(f"\n[2/4] Running competitor analysis...")
        competitor_agent = Agent(
            model,
            system_prompt=f"""Analyze competitor products in the niche: {args.niche}

For each competitor found, document:
1. Product name and type
2. Price point
3. Target audience
4. Key features / selling points
5. Gaps and weaknesses (what are they missing?)
6. Marketing channels they use
7. Estimated monthly revenue
""",
        )

        comp_result = await competitor_agent.run(
            f"""Research competitor products in the {args.niche} niche.
Focus on digital products priced $7-$197.

Search for:
- Top Gumroad products in this space
- Popular digital products on Etsy
- Trending products on ProductHunt
- Newsletter recommendations in this niche

For each competitor, identify gaps you can exploit and opportunities for differentiation."""
        )

        # Save competitor analysis
        comp_path = output_path.parent / "research-competitors.md"
        comp_content = f"""# Competitor Analysis: {args.niche}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

{comp_result.data if hasattr(comp_result, 'data') else str(comp_result)}
"""
        comp_path.write_text(comp_content)
        print(f"  Competitor analysis saved: {comp_path.resolve()}")

        # --- STEP 3: SEO Keyword Extraction ---
        print(f"\n[3/4] Extracting SEO keywords...")
        seo_agent = Agent(
            model,
            system_prompt=f"""Extract SEO keyword opportunities for: {args.niche}

For each keyword provide:
1. The keyword phrase
2. Search intent (informational / commercial / transactional)
3. Competition level (low/medium/high)
4. Recommended content type (blog post / landing page / product page)
5. Related product opportunity
""",
        )

        seo_result = await seo_agent.run(
            f"""Research SEO keyword opportunities in the {args.niche} niche.

Identify:
- 10 high-volume, low-competition keywords
- 10 long-tail keywords with buying intent
- 5 question-based keywords (people asking about this topic)
- Related keyword clusters

Focus on keywords that indicate purchase intent and could drive traffic to digital products."""
        )

        seo_path = output_path.parent / "research-keywords.md"
        seo_path.write_text(f"""# SEO Keyword Opportunities: {args.niche}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

{seo_result.data if hasattr(seo_result, 'data') else str(seo_result)}
""")
        print(f"  SEO keywords saved: {seo_path.resolve()}")

        # --- STEP 4: Market Validation Summary ---
        print(f"\n[4/4] Generating market validation summary...")
        validation_agent = Agent(
            model,
            system_prompt="You are a market validation expert. Synthesize research into actionable recommendations.",
        )

        val_result = await validation_agent.run(
            f"""Based on all research conducted on the niche "{args.niche}", provide:

1. **TOP 3 PRODUCT RECOMMENDATIONS** - Ranked by:
   - Time to create (fastest first)
   - Revenue potential
   - Competitive advantage
   - Your confidence level

2. **MARKET READINESS** - Is this niche ready for a new entrant? Why or why not?

3. **NEXT ACTION** - What specific product should be built first and what's the 1-week plan to launch it?

Be specific and actionable. This will be used to guide product creation."""
        )

        summary_path = output_path.parent / "research-summary.md"
        summary_path.write_text(f"""# Market Validation Summary: {args.niche}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

{val_result.data if hasattr(val_result, 'data') else str(val_result)}

## Action Items

1. Review all research reports in Products/
2. Select ONE product to build (recommendation above)
3. Run Product Agent to create the product
4. Set up sales page
5. Launch
""")
        print(f"  Validation summary saved: {summary_path.resolve()}")

        print(f"\n{'='*60}")
        print(f"  RESEARCH COMPLETE")
        print(f"  Niche: {args.niche}")
        print(f"  Reports:")
        print(f"    - {output_path.name}")
        print(f"    - {comp_path.name}")
        print(f"    - {seo_path.name}")
        print(f"    - {summary_path.name}")
        print(f"{'='*60}\n")

    except ImportError as e:
        print(f"\nERROR: Missing Python package: {e}")
        print("Install dependencies:")
        print("  cd Agent-Frameworks/PydanticAI")
        print("  .venv/Scripts/pip install -r ../../Agents/Research-Agent/requirements.txt")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
