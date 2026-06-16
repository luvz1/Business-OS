#!/usr/bin/env python3
"""Content Agent - generates multi-platform content for digital product promotion.

Uses PydanticAI to generate platform-optimized content for Twitter/X, Instagram,
TikTok, Blog posts, and Email sequences. Designed to drive traffic to digital
products created by the Product Agent.

Output: Content/{platform}/{product-name}-*.md

Usage:
    python agent.py --product "10 AI Prompts for Content Creators" --platform twitter
    python agent.py --product "10 AI Prompts" --platform all --count 5
"""

import argparse
import asyncio
import os
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Shared.env import load_env, status_banner


# Platform-specific prompt templates
PLATFORM_PROMPTS = {
    "twitter": """Write {count} Twitter/X posts to promote: "{product}"

Product type: {product_type}
Target audience: {audience}
Price: {price}

Each post must:
- Be under 280 characters
- Hook in the first line
- Include a call to action (link in bio, DM, etc.)
- Use conversational tone, not salesy
- Include 2-3 relevant hashtags
- Be unique (don't repeat the same angle)

Vary the angles: pain point, benefit, curiosity, social proof, scarcity.

Output each post on a new line with "---" between posts.""",

    "instagram": """Write {count} Instagram posts to promote: "{product}"

Product type: {product_type}
Target audience: {audience}
Price: {price}

For each post include:
1. CAPTION (150-220 chars) with hook, body, CTA, and 5-8 relevant hashtags
2. CONTENT IDEA for the image/video (what should the visual show?)
3. STORY IDEA (a quick behind-the-scenes or tip for Stories)

Make captions conversational, value-first, with the CTA natural (not pushy).

Output each post with "---" between them.""",

    "tiktok": """Write {count} TikTok video scripts to promote: "{product}"

Product type: {product_type}
Target audience: {audience}
Price: {price}

For each video include:
1. HOOK (first 3 seconds - what stops the scroll?)
2. BODY (15-30 seconds - the value/content)
3. CTA (last 3 seconds - what to do next)
4. ON-SCREEN TEXT suggestions
5. SOUND/MUSIC vibe suggestion
6. HASHTAGS (3-5)

TikTok style: raw, authentic, educational or entertaining. Not polished.
Make each script fit in 60 seconds max.

Output each script with "---" between them.""",

    "blog": """Write a complete blog post to promote: "{product}"

Product type: {product_type}
Target audience: {audience}
Price: {price}

Blog post structure:
1. SEO TITLE (60 chars max, include target keyword)
2. META DESCRIPTION (155 chars max)
3. INTRODUCTION (200-300 words - hook the reader, introduce the problem)
4. BODY (800-1200 words across 4-6 sections with H2 headers)
   - Each section: problem -> solution -> value
   - Naturally weave in the product as a solution
5. PRODUCT SECTION (200-300 words - what it is, who it's for, what's included)
6. CONCLUSION (150-200 words - summarize, CTA to buy)
7. AUTHOR BIO (2 sentences)
8. TAGS (5-8 relevant tags)

SEO keywords to target: {keywords}
Write in an authoritative but friendly tone. No fluff.""",

    "email": """Write {count} email sequence to promote: "{product}"

Product type: {product_type}
Target audience: {audience}
Price: {price}

Write a {count}-email launch sequence:

Email 1: PROBLEM AGITATION
- Subject line (open率 hook)
- Relate to the pain point
- Tease the solution (don't sell yet)
- P.S. with a preview of what's coming

Email 2: SOLUTION REVEAL
- Subject line
- Introduce the product naturally
- Feature -> benefit breakdown
- Social proof / results
- CTA to buy

Email 3: OVERCOME OBJECTIONS
- Subject line
- Address top 3 objections directly
- Risk reversal / guarantee
- Testimonial or case study
- Strong CTA

Email 4 (if applicable): SCARCITY / BONUS
- Subject line
- Limited-time bonus
- Deadline urgency
- Final CTA

Email 5 (if applicable): LAST CHANCE
- Subject line with urgency
- Brief reminder of transformation
- Final CTA

Make each email feel personal, not templated. Write like one human to another.
Output each email with "---" between them.""",
}


async def main():
    parser = argparse.ArgumentParser(description="Content Agent - generate multi-platform promotional content")
    parser.add_argument("--product", "-p", required=True,
                        help="Product name to promote")
    parser.add_argument("--platform", "-f",
                        choices=["twitter", "instagram", "tiktok", "blog", "email", "all"],
                        default="all",
                        help="Target platform (default: all)")
    parser.add_argument("--count", "-c", type=int, default=3,
                        help="Number of posts to generate (default: 3)")
    parser.add_argument("--type", "-t", default="template",
                        help="Product type (template, ebook, course, etc.)")
    parser.add_argument("--audience", "-a", default="digital creators",
                        help="Target audience description")
    parser.add_argument("--price", "-p", default="$17",
                        help="Product price")
    parser.add_argument("--keywords", "-k", default="",
                        help="SEO keywords for blog posts (comma-separated)")
    parser.add_argument("--output", "-o", default=None,
                        help="Output directory (default: Content/)")
    args = parser.parse_args()

    keys = load_env("Content-Agent")
    status_banner(keys, f"Content Agent - Generating {args.platform} content for: {args.product}")

    if not keys.get("openai") and not keys.get("anthropic"):
        print("ERROR: No API key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY.")
        sys.exit(1)

    project_root = Path(keys.get("project_root", "."))
    output_dir = Path(args.output) if args.output else project_root / "Content"
    output_dir.mkdir(parents=True, exist_ok=True)

    os.environ.pop("OPENAI_API_KEY", None)
    if keys.get("openai"):
        os.environ["OPENAI_API_KEY"] = keys["openai"]

    # Determine which platforms to generate
    platforms = ["twitter", "instagram", "tiktok", "blog", "email"] if args.platform == "all" else [args.platform]

    try:
        from pydantic_ai import Agent
        from pydantic_ai.models.openai import OpenAIModel

        model = OpenAIModel("gpt-4o")

        for platform in platforms:
            print(f"\n[{platform.upper()}] Generating {args.count} posts for '{args.product}'...")

            product_slug = args.product.lower().replace(" ", "-").replace("/", "-")[:30]
            platform_dir = output_dir / platform / product_slug
            platform_dir.mkdir(parents=True, exist_ok=True)

            prompt_template = PLATFORM_PROMPTS.get(platform, PLATFORM_PROMPTS["twitter"])
            prompt = prompt_template.format(
                count=args.count,
                product=args.product,
                product_type=args.type,
                audience=args.audience,
                price=args.price,
                keywords=args.keywords or "digital products, productivity, AI tools",
            )

            content_agent = Agent(
                model,
                system_prompt=f"""You are a world-class content marketer specializing in {platform} content.
You have generated millions of impressions and thousands of sales through your content.
You write content that stops the scroll, provides value, and converts readers into buyers.

You are promoting: {args.product}
Target audience: {args.audience}
Price: {args.price}

Write content that feels native to {platform} - match the platform's tone, format, and style.
Never sound like a template. Make each piece feel original and tailored.""",
            )

            result = await content_agent.run(prompt)
            content = str(result.data if hasattr(result, 'data') else result)

            # Save to file
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            content_file = platform_dir / f"{platform}-{product_slug}-{timestamp}.md"
            content_file.write_text(f"""# {args.product} - {platform.upper()} Content

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}
**Platform:** {platform}
**Product:** {args.product}
**Type:** {args.type}
**Audience:** {args.audience}
**Price:** {args.price}

---

{content}

---

*Generated by Business-OS Content Agent (PydanticAI)*
""")
            print(f"  Saved: {content_file} ({content_file.stat().st_size:,} bytes)")

        # Save index
        index_file = output_dir / "content-index.md"
        products = set()
        for p in Path(output_dir).iterdir():
            if p.is_dir() and p.name in platforms:
                for sub in p.iterdir():
                    if sub.is_dir():
                        products.add(sub.name)
        index_file.write_text(f"""# Content Index

**Generated:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

## Products with content

{chr(10).join(f'- {p}' for p in sorted(products)) if products else '(no content generated yet)'}

## Platform directories

{chr(10).join(f'- {p}/' for p in platforms)}
""")

        print(f"\n{'='*60}")
        print(f"  CONTENT GENERATION COMPLETE")
        print(f"  Product: {args.product}")
        print(f"  Platforms: {', '.join(platforms)}")
        print(f"  Posts per platform: {args.count}")
        print(f"  Output: {output_dir}")
        print(f"{'='*60}\n")

    except ImportError as e:
        print(f"\nERROR: Missing package: {e}")
        print("Install PydanticAI:")
        print("  cd Agent-Frameworks/PydanticAI")
        print("  .venv/Scripts/pip install pydantic-ai>=1.107.0")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
