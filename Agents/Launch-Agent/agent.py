#!/usr/bin/env python3
"""Launch Agent - orchestrates product launches with sales pages, posting schedules,
and distribution checklists.

Uses OpenAI Agents SDK to generate launch plans, selling strategies, and
posting schedules for new digital products.

Output: Launch/{product-name}-launch-plan.md

Usage:
    python agent.py --product "10 AI Prompts for Content Creators" --price 17
    python agent.py --product "Twitter Growth Kit" --price 27 --platforms twitter,email
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Shared.env import load_env, status_banner


async def main():
    parser = argparse.ArgumentParser(description="Launch Agent - plan and execute product launches")
    parser.add_argument("--product", "-p", required=True,
                        help="Product name to launch")
    parser.add_argument("--price", "-r", default="17",
                        help="Product price (default: $17)")
    parser.add_argument("--type", "-t", default="template",
                        help="Product type (template, ebook, course, etc.)")
    parser.add_argument("--niche", "-n", default="AI productivity",
                        help="Market niche")
    parser.add_argument("--audience", "-a", default="digital creators",
                        help="Target audience")
    parser.add_argument("--platforms", "-f", default="twitter,instagram,email",
                        help="Promotion platforms (comma-separated)")
    parser.add_argument("--revenue-target", "-g", default="500",
                        help="Revenue target in $ (default: 500)")
    parser.add_argument("--output", "-o", default=None,
                        help="Output directory (default: Launch/)")
    args = parser.parse_args()

    keys = load_env("Launch-Agent")
    product_slug = args.product.lower().replace(" ", "-").replace("/", "-")[:40]
    status_banner(keys, f"Launch Agent - Planning launch for: {args.product}")

    if not keys.get("openai") and not keys.get("anthropic"):
        print("ERROR: No API key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY.")
        sys.exit(1)

    project_root = Path(keys.get("project_root", "."))
    output_dir = Path(args.output) if args.output else project_root / "Launch"
    output_dir.mkdir(parents=True, exist_ok=True)

    os.environ.pop("OPENAI_API_KEY", None)
    if keys.get("openai"):
        os.environ["OPENAI_API_KEY"] = keys["openai"]

    platform_list = [p.strip() for p in args.platforms.split(",")]

    try:
        from agents import Agent as OpenAIAgent, Runner, MCPServerStdio

        # --- STEP 1: Launch Strategy ---
        print(f"\n[1/3] Building launch strategy for '{args.product}'...")

        launch_agent = OpenAIAgent(
            name="Launch Strategist",
            instructions=f"""You are a digital product launch strategist.
You have launched over 100 digital products and generated over $1M in revenue.
Your specialty is creating lean, high-impact launch plans that work even with
small audiences.

Product: {args.product}
Price: ${args.price}
Type: {args.type}
Niche: {args.niche}
Target Audience: {args.audience}
Promotion Platforms: {', '.join(platform_list)}
Revenue Target: ${args.revenue_target}

Create a comprehensive launch plan:

1. **LAUNCH TIMELINE** (7-day launch)
   - Day -7 to Day -1: Pre-launch (build anticipation)
   - Day 0: Launch day (sales open)
   - Day +1 to +7: Follow-up (overcome objections, scarcity)

2. **PRICING STRATEGY**
   - Launch discount recommendation
   - Bundle upsell options
   - Bonus stack (what free bonuses add perceived value)

3. **PLATFORM-SPECIFIC POSTING SCHEDULE**
   For each platform listed, create a day-by-day posting plan
   with specific content angles and CTAs.

4. **SALES PAGE STRUCTURE**
   Outline the essential sections every sales page needs
   (in order of conversion impact).

5. **DISTRIBUTION CHANNELS**
   - Where to post (beyond the listed platforms)
   - Who to reach out to (partners, affiliates, communities)
   - Where the audience hangs out online

6. **CONVERSION OPTIMIZATION**
   - Pricing psychology tips
   - Urgency tactics (that don't feel sleazy)
   - Follow-up sequence for abandoned carts

7. **SUCCESS METRICS**
   - What to track daily
   - What good looks like (views, clicks, conversions)
   - When to pivot vs when to stay the course

Make the plan actionable and specific. Include exact copy angles and timing.""",
        )

        launch_result = await Runner.run(launch_agent, "Create a detailed launch plan.")
        launch_strategy = str(launch_result.final_output)

        # Save launch plan
        launch_file = output_dir / f"{product_slug}-launch-plan.md"
        launch_file.write_text(f"""# Launch Plan: {args.product}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Price:** ${args.price}
**Type:** {args.type}
**Niche:** {args.niche}
**Audience:** {args.audience}
**Revenue Target:** ${args.revenue_target}
**Promotion Platforms:** {', '.join(platform_list)}

---

{launch_strategy}

---

*Generated by Business-OS Launch Agent (OpenAI Agents SDK)*
""")
        print(f"  Launch plan saved: {launch_file}")

        # --- STEP 2: Posting Schedule ---
        print(f"\n[2/3] Creating detailed posting schedule...")

        schedule_agent = OpenAIAgent(
            name="Content Scheduler",
            instructions=f"""You are a content scheduling specialist for digital product launches.
Create a detailed posting calendar for launching: {args.product}

Platforms: {', '.join(platform_list)}
Audience: {args.audience}
Price: ${args.price}

Create a 7-day posting schedule with:
- Day and time for each post
- Platform
- Content type (hook, educational, testimonial, CTA, etc.)
- Specific angle for each post
- Call to action for each post
- Any visuals needed (screenshot, video, graphic, text-only)

Make the schedule realistic (2-3 posts per platform per day max).
Focus on quality over quantity.""",
        )

        schedule_result = await Runner.run(schedule_agent, "Create a detailed 7-day posting schedule.")
        schedule_content = str(schedule_result.final_output)

        # Save schedule
        schedule_file = output_dir / f"{product_slug}-posting-schedule.md"
        schedule_file.write_text(f"""# Posting Schedule: {args.product}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

{schedule_content}

---

*Generated by Business-OS Launch Agent (OpenAI Agents SDK)*
""")
        print(f"  Posting schedule saved: {schedule_file}")

        # --- STEP 3: Sales & Distribution ---
        print(f"\n[3/3] Generating sales and distribution plan...")

        sales_agent = OpenAIAgent(
            name="Sales Optimizer",
            instructions=f"""You are a digital product sales specialist.
Your job is to maximize revenue from the launch of: {args.product}

Price: ${args.price}
Type: {args.type}
Niche: {args.niche}
Revenue Target: ${args.revenue_target}

Create a sales and distribution plan:

1. **SALES FUNNEL**
   - How traffic flows to the sales page
   - What happens after purchase (delivery, upsell, thank you)
   - Abandoned cart recovery sequence (3 emails)

2. **AFFILIATE / PARTNER PLAN**
   - Who to recruit as affiliates
   - Commission structure
   - Outreach email template

3. **COMMUNITY DISTRIBUTION**
   - 5 communities/forums where the audience hangs out
   - How to share value without being spammy
   - Specific post templates for each community

4. **PAID PROMOTION** (if budget allows)
   - Which platform ads work best for this type of product
   - Estimated CPC and conversion rates
   - Minimum budget recommendation

5. **REVENUE PROJECTION**
   - Conversion rate estimates by platform
   - Revenue forecast (conservative / moderate / aggressive)
   - Break-even point for paid promotion

Make every recommendation specific and actionable.""",
        )

        sales_result = await Runner.run(sales_agent, "Create a sales and distribution plan.")
        sales_content = str(sales_result.final_output)

        # Save sales plan
        sales_file = output_dir / f"{product_slug}-sales-plan.md"
        sales_file.write_text(f"""# Sales & Distribution Plan: {args.product}

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

{sales_content}

---

*Generated by Business-OS Launch Agent (OpenAI Agents SDK)*
""")
        print(f"  Sales plan saved: {sales_file}")

        # Save launch summary
        summary = {
            "product": args.product,
            "price": f"${args.price}",
            "type": args.type,
            "niche": args.niche,
            "audience": args.audience,
            "platforms": platform_list,
            "revenue_target": f"${args.revenue_target}",
            "generated": datetime.now().isoformat(),
            "files": [
                str(launch_file),
                str(schedule_file),
                str(sales_file),
            ],
        }
        (output_dir / f"{product_slug}-launch-summary.json").write_text(json.dumps(summary, indent=2))

        print(f"\n{'='*60}")
        print(f"  LAUNCH PLAN COMPLETE")
        print(f"  Product: {args.product}")
        print(f"  Revenue Target: ${args.revenue_target}")
        print(f"  Files:")
        for f in [launch_file, schedule_file, sales_file]:
            print(f"    - {f.name} ({f.stat().st_size:,} bytes)")
        print(f"{'='*60}\n")

    except ImportError as e:
        print(f"\nERROR: Missing package: {e}")
        print("Install OpenAI Agents SDK:")
        print("  pip install openai-agents")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
