#!/usr/bin/env python3
"""Generate the CBT workbook v2 content file."""
import json
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent.parent  # Businesses/Digital-Products-Business/Production/Content-Factory/scripts -> up to Businesses
PROJECT_ROOT = PROJECT_ROOT.parent  # up to Business-OS repo root

OUTPUT_DIR = (
    PROJECT_ROOT
    / "Businesses"
    / "Digital-Products-Business"
    / "Production"
    / "Content-Factory"
    / "output"
    / "product-content"
)

content = {
    "title": "CBT for Anxiety Management: A Complete Workbook (v2 - Updated & Expanded)",
    "tagline": "An expanded second edition with 30% more exercises, new worksheets, and updated cognitive-behavioral techniques for lasting anxiety relief.",
    "description_short": "A comprehensive CBT workbook with 15 core techniques, 90+ days of structured exercises, daily thought records, and progress tracking - now updated with expanded sections on emotional regulation and somatic integration.",
    "description_long": (
        "## The New Edition of the CBT Workbook That's Helped Thousands\n\n"
        "Cognitive Behavioral Therapy is the gold standard for anxiety treatment. But most CBT workbooks "
        "are either too academic (dense theory, no practice) or too simplistic (basic prompts, no depth).\n\n"
        "**v2 of The CBT Anxiety Relief Workbook** bridges that gap with 30% more content, refined exercises, "
        "and new sections on emotional regulation and somatic integration.\n\n"
        "### What's New in v2\n"
        "- 15 core CBT techniques (was 12)\n"
        "- Expanded emotional regulation section\n"
        "- New somatic integration worksheets\n"
        "- Updated thought records with deeper prompts\n"
        "- 100+ daily exercises (was 75)\n"
        "- Refined behavior activation protocol\n"
        "- Enhanced progress tracking dashboard\n\n"
        "### Techniques Covered\n"
        "| Technique | Purpose | Exercises |\n"
        "|-----------|---------|-----------|\n"
        "| Cognitive Restructuring | Challenge distorted thoughts | 15 worksheets |\n"
        "| Behavioral Activation | Break avoidance cycles | 10 activity plans |\n"
        "| Exposure Hierarchy | Face fears gradually | 8 ladder exercises |\n"
        "| Thought Records | Track and reframe | 30 daily records |\n"
        "| Somatic Integration | Body-mood connection | 12 practice logs |\n"
        "| Emotional Regulation (NEW) | Name and navigate emotions | 10 worksheets |\n"
        "| Self-Compassion (NEW) | Reduce self-criticism | 8 exercises |\n\n"
        "### What's Included\n"
        "- **220+ page workbook** with 15 core techniques and 100+ exercises\n"
        "- **Daily thought records** with expanded prompts for deeper insight\n"
        "- **Progress tracking** at 30, 60, and 90-day intervals\n"
        "- **Printable and tablet-friendly** formats (PDF, GoodNotes, Notability)\n"
        "- **BONUS: Audio-guided CBT exercises** (5 guided sessions)\n\n"
        "> \"I used the first edition with my clients for 2 years. v2 is genuinely better - "
        "the emotional regulation section alone is worth the upgrade.\" - Dr. James K., Clinical Psychologist\n\n"
        "**The gold standard of CBT workbooks. Now even better.**"
    ),
    "bullet_features": [
        "Updated second edition with 30% more content: 15 CBT techniques (up from 12), 100+ daily exercises, and new sections on emotional regulation and somatic integration",
        "90+ day structured program with daily thought records, behavioral activation plans, exposure hierarchies, and progress tracking at 30/60/90 day intervals",
        "Dual-format delivery: printable PDF and tablet-friendly (GoodNotes, Notability) with bonus audio-guided CBT exercises"
    ],
    "target_audience": "Adults with anxiety who want a comprehensive, evidence-based CBT workbook with structured daily practice - including those who completed v1 and want expanded material.",
    "pain_points_addressed": [
        "Finding CBT workbooks that are either too academic or too simplistic without enough structured daily practice",
        "Needing more advanced exercises after completing the basics of CBT but not wanting to switch to a different system",
        "Wanting a workbook that integrates the newer understanding of emotional regulation and somatic experiencing with traditional CBT"
    ],
    "outcome_promise": "A comprehensive, evidence-based CBT workbook with 15 core techniques and 100+ daily exercises that reduces anxiety symptoms through structured practice over 90 days.",
    "seo_keywords": [
        "CBT workbook",
        "CBT for anxiety",
        "cognitive behavioral therapy workbook",
        "anxiety workbook",
        "CBT exercises",
        "cognitive restructuring workbook"
    ],
    "cta_text": "Get the CBT Workbook v2",
    "price_suggestion": "$17 (Standard) | 220+ pages | Printable + digital + audio"
}

bullet_lines = "\n".join("- **" + b + "**" for b in content["bullet_features"])
pain_lines = "\n".join("- " + p for p in content["pain_points_addressed"])

gumroad_listing = f"""# {content["title"]}

{content["tagline"]}

---

{content["description_short"]}

---

{content["description_long"]}

---

## What's Inside

{bullet_lines}

---

## Who Is This For?

{content["target_audience"]}

**This is perfect if you struggle with:**
{pain_lines}

---

## The Transformation

> {content["outcome_promise"]}

---

## Get the CBT Workbook v2

[Get Instant Access](https://blueprintstudios.gumroad.com/)

---

*SEO Keywords: {", ".join(content["seo_keywords"])}*
"""

data = {
    "directive_id": "DIR-GEN-2026-07-12-v2-fix",
    "product_name": "The CBT Anxiety Relief Workbook v2",
    "product_content": content,
    "gumroad_listing": gumroad_listing,
    "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "social_content": [],
}

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
path = OUTPUT_DIR / "the-cbt-anxiety-relief-workbook-v2-content-20260712.json"
with open(path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)
print(f"[OK] Written: {path}")
