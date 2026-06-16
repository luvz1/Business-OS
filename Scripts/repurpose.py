#!/usr/bin/env python3
"""Repurposing Engine — one idea into all formats.

Takes a core insight/technique and generates platform-optimized versions
for TikTok, Instagram, Pinterest, Reddit, Quora, Medium, and Bluesky.

Usage:
    python Scripts/repurpose.py "Your core idea here"
    python Scripts/repurpose.py --from-dir Research/daily-insights.md
"""

import argparse
import json
import os
import sys
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parent.parent

CTA = "More tools are inside The Calm Mind Blueprint."
URL = "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint"

TEMPLATES = {
    "tiktok": """## TikTok Repurposed

**Hook (0-3s):** <draw them in with a relatable pain point>
**Body (3-45s):** <walk through the technique/insight>
**Text overlay:** <key line from the body>
**CTA:** {CTA}
**Sound:** Trending calm audio or original voiceover

**Production notes:**
- Soft lighting, eye-level camera
- Text overlays for each step
- End screen with text
""",
    "instagram_reel": """## Instagram Reel Repurposed

**Hook:** <first line of caption>
**Format:** Talking head (30s) or text-to-speech with stock footage
**Text overlays:**
1. <step 1>
2. <step 2>
3. <step 3>

**Caption:** <hook> {CTA}
**Hashtags:** #anxietyrelief #overthinking #grounding #mentalhealth
""",
    "instagram_carousel": """## Instagram Carousel Repurposed

**Slide 1:** Title card — <core insight/technique>
**Slide 2:** The problem this addresses
**Slide 3:** What it is (definition)
**Slide 4:** How to do it (step-by-step)
**Slide 5:** Why it works (science)
**Slide 6:** {CTA}
""",
    "pinterest": """## Pinterest Pin Repurposed

**Title:** <SEO keyword-rich title>
**Description:** <2-3 sentence description with keywords>
**Format:** Vertical pin (1000×1500px)
**Colors:** Soft blues, sage green, calming palette
**Keywords:** anxiety relief, <technique>, overthinking help, calm mind
""",
    "reddit_post": """## Reddit Post Repurposed

**Subreddit:** r/Anxiety or r/selfimprovement
**Title:** <conversational question or "I tried X and here's what happened">
**Body:** <personal tone, share the technique freely>
**No link unless asked.**
""",
    "medium_article": """## Medium Article Repurposed

**Title:** <SEO title containing the technique>
**Subtitle:** <one-line hook>
**Word count:** ~1,200
**Structure:** Intro → What it is → How it works → Step-by-step → When to use → CTA
""",
    "bluesky": """## Bluesky Post Repurposed

<1-3 sentence post explaining the insight. Direct, conversational.>
{CTA}
""",
    "quora": """## Quora Answer Repurposed

**Question:** <top-funnel question about this topic>
**Answer:** Direct, helpful, no gatekeeping. Give the technique freely.
{CTA}
""",
}


def main():
    parser = argparse.ArgumentParser(description="Repurpose one idea across platforms")
    parser.add_argument("idea", nargs="?", help="The core idea/technique to repurpose")
    parser.add_argument("--from-dir", help="Read from a research file")
    args = parser.parse_args()

    if args.from_dir:
        source_path = Path(args.from_dir)
        if not source_path.exists():
            print(f"File not found: {source_path}")
            sys.exit(1)
        source = source_path.read_text()
        idea = f"Repurposed from: {args.from_dir}"
        print(f"Read source ({len(source)} chars)\n")
    elif args.idea:
        idea = args.idea
        print(f"Repurposing: {idea}\n")
    else:
        print("Usage: python Scripts/repurpose.py 'your idea here'")
        print("   or: python Scripts/repurpose.py --from-dir Research/daily-insights.md")
        sys.exit(1)

    today = datetime.now().strftime("%Y-%m-%d")
    output_dir = ROOT / "Repurposing" / today
    output_dir.mkdir(parents=True, exist_ok=True)

    for platform, template in TEMPLATES.items():
        content = template.format(CTA=CTA)
        file_path = output_dir / f"{platform}.md"
        file_path.write_text(content)
        print(f"  {platform:20s} -> {file_path}")

    print(f"\nDone. All repurposed content in: {output_dir}")


if __name__ == "__main__":
    main()
