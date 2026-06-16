#!/usr/bin/env python3
"""Product Agent - generates digital product outlines, structures, and packages.

Uses CrewAI sequential pipeline to research -> outline -> create -> package
digital products ready for sale.

Output: Products/product-v1/

Usage:
    python agent.py --name "10 AI Prompts for Content Creators" --type template
"""

import argparse
import json
import os
import sys
import shutil
from datetime import datetime
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Shared.env import load_env, status_banner


def main():
    parser = argparse.ArgumentParser(description="Product Agent - generate digital products")
    parser.add_argument("--name", "-n", required=True,
                        help="Product name (e.g., '10 AI Prompts for Content Creators')")
    parser.add_argument("--type", "-t", default="template",
                        choices=["template", "pdf-guide", "ebook", "checklist", "worksheet",
                                 "mini-course", "software-tool", "notion-template", "bundle"],
                        help="Product type (default: template)")
    parser.add_argument("--niche", "-c", default="AI productivity",
                        help="Market niche / category")
    parser.add_argument("--price", "-p", default="17",
                        help="Target price (default: $17)")
    parser.add_argument("--format", "-f", default="markdown",
                        choices=["markdown", "pdf", "html"],
                        help="Output format (default: markdown)")
    parser.add_argument("--output", "-o", default=None,
                        help="Output directory (default: Products/product-v1/)")
    parser.add_argument("--description", "-d", default="",
                        help="Brief product description")
    parser.add_argument("--from-research", "-r", default=None,
                        help="Path to research report to use as source")
    args = parser.parse_args()

    keys = load_env("Product-Agent")
    status_banner(keys, f"Product Agent - Creating: {args.name}")

    if not keys.get("openai") and not keys.get("anthropic"):
        print("ERROR: No API key found. Set OPENAI_API_KEY or ANTHROPIC_API_KEY.")
        sys.exit(1)

    project_root = Path(keys.get("project_root", "."))
    output_dir = Path(args.output) if args.output else project_root / "Products" / "product-v1"
    output_dir.mkdir(parents=True, exist_ok=True)

    product_slug = args.name.lower().replace(" ", "-").replace("/", "-")[:40]
    models_subdir = output_dir / product_slug
    models_subdir.mkdir(parents=True, exist_ok=True)

    os.environ.pop("OPENAI_API_KEY", None)
    if keys.get("openai"):
        os.environ["OPENAI_API_KEY"] = keys["openai"]
    os.environ["OPENAI_MODEL_NAME"] = "gpt-4o"

    # Load optional research data
    research_context = ""
    if args.from_research:
        research_path = Path(args.from_research)
        if research_path.exists():
            research_context = research_path.read_text()[:3000]
            print(f"  Loaded research context from: {research_path}")

    try:
        from crewai import Agent as CrewAgent, Task, Crew, Process

        print(f"\n[1/5] Researching product structure...")
        researcher = CrewAgent(
            role="Digital Product Researcher",
            goal=f"Research what makes successful {args.type} products in {args.niche}",
            backstory=f"You have analyzed thousands of top-selling digital products in {args.niche}. "
                       f"You know what structures, formats, and content sells best.",
            verbose=True,
        )

        research_task = Task(
            description=f"""Research the optimal structure for a {args.type} called "{args.name}"
in the niche "{args.niche}" with a target price of ${args.price}.

{research_context}

Focus on:
1. What top-selling products in this category include
2. Optimal structure and sections
3. Content depth and length expectations
4. What makes them valuable enough to charge ${args.price}
5. Common elements (covers, TOC, worksheets, templates, bonuses)

Output a detailed product structure plan.""",
            agent=researcher,
            expected_output="A comprehensive product structure plan with sections, content outline, and format recommendations",
        )

        # Step 2: Outline creation
        print(f"\n[2/5] Creating product outline...")
        planner = CrewAgent(
            role="Product Outline Creator",
            goal=f"Create a detailed outline for {args.name}",
            backstory="You specialize in structuring digital products for maximum value and clarity.",
            verbose=True,
        )

        outline_task = Task(
            description=f"""Create a detailed outline for the {args.type} called "{args.name}".

Product description: {args.description or f'A {args.type} about {args.niche}'}
Target price: ${args.price}

Include:
1. Title and subtitle options
2. Full table of contents with chapter/section breakdown
3. What each section covers (3-5 bullet points per section)
4. Estimated word count per section
5. Bonus content ideas (to increase perceived value)
6. Single action item per section

Make it comprehensive enough to justify ${args.price}.""",
            agent=planner,
            expected_output="A complete product outline with sections, subsections, and content descriptions",
        )

        # Step 3: Content creation
        print(f"\n[3/5] Generating product content...")
        writer = CrewAgent(
            role="Digital Product Creator",
            goal=f"Write complete content for {args.name}",
            backstory="You are a top digital product creator who has authored hundreds of bestselling products. "
                       "Your content is practical, actionable, and valuable.",
            verbose=True,
        )

        content_task = Task(
            description=f"""Write the COMPLETE content for the {args.type} "{args.name}".

This is a digital product priced at ${args.price} in the {args.niche} niche.
It must be comprehensive enough that customers feel it's worth every penny.

Write in a clear, direct, actionable style. Include:
1. Introduction that sets expectations
2. Each section with practical, usable content
3. Examples, templates, or screenshots where relevant
4. Action steps and worksheets
5. Summary and next steps for each section
6. Conclusion that inspires action

Total length should be substantial (2,000-5,000 words depending on product type).
Make every section deliver real value - no fluff, no filler.""",
            agent=writer,
            expected_output="Complete product content ready for packaging",
        )

        # Step 4: Packaging
        print(f"\n[4/5] Packaging product...")
        packager = CrewAgent(
            role="Product Packager",
            goal="Package the product with professional formatting",
            backstory="You format digital products to look professional and command premium prices.",
            verbose=True,
        )

        package_task = Task(
            description=f"""Package the completed product "{args.name}" for distribution.

Create the following:
1. A professional product description (100-200 words for sales page)
2. A bullet-point list of what's included
3. Key benefits (how customer's life improves)
4. Target audience description
5. Suggested bonuses or upgrades
6. Product file structure / what's in the download

Format everything for a sales page.""",
            agent=packager,
            expected_output="Packaged product with sales copy, benefits, and file structure",
        )

        # Step 5: Sales copy
        print(f"\n[5/5] Creating sales materials...")
        marketer = CrewAgent(
            role="Product Marketer",
            goal="Create compelling sales copy",
            backstory="You write sales copy that converts browsers into buyers for digital products.",
            verbose=True,
        )

        sales_task = Task(
            description=f"""Create compelling sales copy for "{args.name}".

Product type: {args.type}
Price: ${args.price}
Niche: {args.niche}

Create:
1. Attention-grabbing headline (5+ options)
2. Subheadline
3. Pain point / agitate / solution sequence
4. Feature-benefit table
5. Social proof / testimonials (placeholder)
6. Risk reversal / guarantee
7. Call to action
8. Bonus stack
9. Pricing options (single vs bundle)

Write copy that converts.""",
            agent=marketer,
            expected_output="Complete sales copy package",
        )

        # Run the pipeline
        print(f"\n  Running CrewAI pipeline (5 agents)...")
        print(f"  This may take 2-5 minutes depending on content length.\n")

        crew = Crew(
            agents=[researcher, planner, writer, packager, marketer],
            tasks=[research_task, outline_task, content_task, package_task, sales_task],
            process=Process.sequential,
            verbose=True,
        )

        result = crew.kickoff()

        # Save results
        print(f"\n  Saving product to: {models_subdir}")

        result_text = str(result)

        # Save full product
        product_file = models_subdir / "product.md"
        product_file.write_text(f"""# {args.name}

**Type:** {args.type}
**Niche:** {args.niche}
**Price:** ${args.price}
**Created:** {datetime.now().strftime('%Y-%m-%d %H:%M')}

---

{result_text}

---

*Generated by Business-OS Product Agent (CrewAI)*
""")

        # Save product info JSON
        info = {
            "name": args.name,
            "type": args.type,
            "niche": args.niche,
            "price": f"${args.price}",
            "description": args.description,
            "created": datetime.now().isoformat(),
            "files": [str(product_file)],
        }
        (models_subdir / "product.json").write_text(json.dumps(info, indent=2))

        # Create sales page placeholder
        if args.format == "html":
            html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><title>{args.name}</title>
<style>
body {{ font-family: system-ui, sans-serif; max-width: 800px; margin: 0 auto; padding: 2rem; line-height: 1.6; }}
h1 {{ font-size: 2.5rem; margin-bottom: 0.5rem; }}
.price {{ font-size: 2rem; color: #059669; font-weight: bold; }}
.cta {{ display: inline-block; background: #059669; color: white; padding: 1rem 2rem;
        text-decoration: none; border-radius: 0.5rem; font-size: 1.2rem; margin: 1rem 0; }}
.cta:hover {{ background: #047857; }}
</style></head>
<body>
<h1>{args.name}</h1>
<p class="price">${args.price}</p>
<p>A premium {args.type} for {args.niche}</p>
<a class="cta" href="#">Buy Now - ${args.price}</a>
<hr>
{result_text[:2000]}
</body></html>"""
            (models_subdir / "sales-page.html").write_text(html)

        # Copy to top-level product directory
        (output_dir / "product.md").write_text(f"# {args.name}\n\nSee: {product_slug}/product.md")

        print(f"\n{'='*60}")
        print(f"  PRODUCT CREATION COMPLETE")
        print(f"  Product: {args.name}")
        print(f"  Type: {args.type}")
        print(f"  Price: ${args.price}")
        print(f"  Location: {models_subdir}")
        print(f"  Files:")
        for f in sorted(models_subdir.iterdir()):
            print(f"    - {f.name} ({f.stat().st_size:,} bytes)")
        print(f"{'='*60}\n")

    except ImportError as e:
        print(f"\nERROR: Missing package: {e}")
        print("Install CrewAI dependencies:")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
