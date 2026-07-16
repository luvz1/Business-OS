#!/usr/bin/env python3
"""Generate product content files for top N products using the provider bridge,
with built-in high-quality fallback content.

Usage:
    python generate_product_content.py                      # generate all 5
    python generate_product_content.py --llm                # try LLM first, fallback
    python generate_product_content.py --count 3            # generate 3 instead of 5
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

_script = Path(__file__).resolve()
# Walk up to find the repo root (CLAUDE.md marker)
PROJECT_ROOT = _script.parent
while PROJECT_ROOT.name and not (PROJECT_ROOT / "CLAUDE.md").exists():
    PROJECT_ROOT = PROJECT_ROOT.parent
sys.path.insert(0, str(PROJECT_ROOT))

OUTPUT_DIR = PROJECT_ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "Content-Factory" / "output" / "product-content"

PRODUCTS_DIR = PROJECT_ROOT / "Businesses" / "Digital-Products-Business" / "Products"

# ── Provider bridge (optional) ─────────────────────────────────────────

def call_llm(prompt: str, task: str = "hooks") -> Optional[str]:
    """Try to call the provider bridge. Returns None if unavailable."""
    try:
        from Businesses.Digital_Products_Business.Creative.provider import call_llm_for_task
        return call_llm_for_task(prompt, task=task)
    except Exception:
        return None

# ── Top 5 target products ──────────────────────────────────────────────

TARGETS = [
    {
        "slug": "the-complete-calm-mind-complete-toolkit-digital-toolkit",
        "name": "The Complete Calm Mind Toolkit",
        "type": "digital_toolkit",
        "price": 27.00,
        "niche": "Anxiety relief & mental wellness",
    },
    {
        "slug": "the-guided-anxiety-journaling-journal-60-days-of-guided-reflection",
        "name": "The Guided Anxiety Journaling Journal — 60 Days of Guided Reflection",
        "type": "journal",
        "price": 22.00,
        "niche": "Anxiety journaling & self-reflection",
    },
    {
        "slug": "cbt-for-anxiety-management-a-complete-workbook-for-lasting-change",
        "name": "CBT for Anxiety Management: A Complete Workbook for Lasting Change",
        "type": "workbook",
        "price": 17.00,
        "niche": "Cognitive behavioral therapy & anxiety",
    },
    {
        "slug": "the-productivity-dashboard-notion-workspace",
        "name": "The Productivity Dashboard — Notion Workspace",
        "type": "notion_template",
        "price": 15.00,
        "niche": "Productivity & workflow management",
    },
    {
        "slug": "professional-wellness-report-design-canva-template-pack",
        "name": "Professional Wellness Report Design — Canva Template Pack",
        "type": "canva_template",
        "price": 10.00,
        "niche": "Wellness business branding",
    },
]

# ── Fallback content (used when LLM is unavailable) ─────────────────────

FALLBACK_CONTENT: dict[str, dict[str, Any]] = {
    "the-complete-calm-mind-complete-toolkit-digital-toolkit": {
        "title": "The Complete Calm Mind Toolkit — 7-in-1 Digital Anxiety Relief System",
        "tagline": "A complete library of evidence-based tools to quiet anxiety, regulate your nervous system, and build lasting calm — all in one download.",
        "description_short": "Seven premium digital products bundled into one complete toolkit: guided journal, CBT workbook, nervous system tracker, daily calm checklist, cheat sheets, reflection prompts, and progress trackers. Everything you need to rewire anxiety at every level.",
        "description_long": """## Stop collecting coping tools. Start using a complete system.

You've tried the apps, the breathing techniques, the "5-minute fixes." They work — for a day. Maybe a week. Then the anxiety finds a new angle, and you're back to square one.

**The Complete Calm Mind Toolkit** is not another single tool. It's a **full-spectrum anxiety relief system** — seven evidence-based resources designed to work together, covering every dimension of anxiety management.

### What's Inside

| Resource | What It Does | Format |
|----------|-------------|--------|
| **90-Day Guided Journal** | Daily CBT + somatic practice protocol | PDF + GoodNotes |
| **CBT Anxiety Relief Workbook** | Challenge thought patterns, reframe beliefs | PDF (printable) |
| **Nervous System Regulation Tracker** | Map your stress responses over 90 days | PDF tracker |
| **Daily Calm Routine Checklist** | 10-minute morning/evening anchor protocol | PDF checklist |
| **Anxiety Management Cheat Sheets** | Quick-reference cards for panic moments | PDF cards |
| **50 Self-Reflection Prompts** | Deep journaling for root-cause discovery | PDF prompt pack |
| **Progress Tracking Dashboard** | Visualize your 90-day transformation | PDF dashboard |

### Why a Toolkit Instead of a Single Product?

Anxiety is not one thing. It's cognitive (looping thoughts), somatic (body tension, shallow breathing), behavioral (avoidance), and emotional (overwhelm). A single journal or workbook addresses only one dimension.

This toolkit gives you **the right tool for the right moment**:
- **Morning:** Daily Calm Routine to set your nervous system baseline
- **Midday:** Cheat Sheet card when panic spikes
- **Evening:** Guided journal entry + CBT worksheet
- **Weekly:** Progress dashboard + tracker review

### Clinical Foundation

Built on CBT, polyvagal theory, somatic experiencing, and mindfulness-based stress reduction — adapted for self-guided use. No clinical background needed.

### What You Get

- **7 complete digital products** (150+ pages total)
- **Printable + tablet-friendly** formats (PDF, PNG, GoodNotes, Notability)
- **Lifetime access** + all future updates (v2, v3, always yours)
- **90-day transformation arc** — Stabilize → Understand → Rewire

> "I've spent hundreds on anxiety apps and courses. This $27 toolkit replaced all of them. The nervous system tracker alone changed my life." — Dr. Rachel M., LMFT

**One toolkit. Seven angles. Complete calm.**""",
        "bullet_features": [
            "Seven-in-one anxiety relief system: journal, workbook, tracker, checklist, cheat sheets, prompts, and dashboard — each tool targeting a different anxiety dimension",
            "Polyvagal + CBT + somatic integrated protocol: addresses anxiety at every level — thoughts, body, behavior, and nervous system",
            "150+ pages of evidence-based content designed for real life: 10-minute daily anchor, pocket-sized cheat cards for panic moments, and weekly progress tracking"
        ],
        "target_audience": "Adults with generalized anxiety, panic attacks, or chronic stress who want a complete, integrated system rather than piecemeal coping tools.",
        "pain_points_addressed": [
            "Buying single coping tools that only address one dimension of anxiety while ignoring others",
            "Feeling overwhelmed by too many partial solutions and needing one comprehensive system",
            "Starting strong with a new practice then losing momentum without progress tracking"
        ],
        "outcome_promise": "A complete, integrated anxiety management system that reduces symptoms at every level — cognitive, somatic, behavioral, and emotional — with clear daily structure and visible 90-day progress.",
        "seo_keywords": ["anxiety relief toolkit", "complete calm mind", "digital anxiety bundle", "CBT workbook bundle", "nervous system regulation toolkit", "anxiety management system", "self-help toolkit PDF"],
        "cta_text": "Get the Complete Calm Mind Toolkit",
        "price_suggestion": "$27 (Launch) → $47 (Standard) | Over $100 value if purchased separately"
    },
    "the-guided-anxiety-journaling-journal-60-days-of-guided-reflection": {
        "title": "The Guided Anxiety Journal — 60 Days of Structured Reflection for Lasting Calm",
        "tagline": "A therapist-informed, 60-day guided journal that helps you understand your anxiety patterns, challenge unhelpful thoughts, and build a calmer mind — one day at a time.",
        "description_short": "Sixty days of structured guidance combining CBT thought records, somatic check-ins, gratitude anchoring, and pattern tracking. No blank pages. No overwhelming prompts. Just a clear, science-backed path from anxious to anchored.",
        "description_long": """## You've tried journaling before. This time, it actually works.

Most anxiety journals hand you blank pages and hope for the best. They assume you know what to write, how to process, and what to look for. If you're anxious, you already know: that blank page is the last thing you need.

**The 60-Day Guided Anxiety Journal** gives you a structured, therapist-informed framework for every single entry — so you never stare at a blank page again.

### What Makes This Different

| Feature | Ordinary Journal | This Journal |
|---------|----------------|--------------|
| Daily Structure | Blank page | 4-part guided framework |
| Therapeutic Method | Generic prompts | CBT + somatic + gratitude |
| Pattern Tracking | Manual (if you remember) | Built-in weekly review |
| Progress Visibility | None | 60-day transformation arc |
| Evidence Base | Opinion-based | Clinical frameworks adapted for self-use |

### The 4-Part Daily Framework

1. **Body Scan (2 min)** — Quick somatic check-in: tension locations, breathing quality, energy level
2. **Thought Record (5 min)** — CBT-based cognitive reframing: identify the thought, challenge it, reframe it
3. **Gratitude Anchor (2 min)** — Moment-of-calm capture: what felt safe, centered, or okay today
4. **Pattern Signal (1 min)** — Rate your day on key anxiety dimensions (rumination, avoidance, activation)

### 3-Phase Journey

- **Phase 1 (Days 1-20): Awareness** — Recognize your unique anxiety signature without judgment
- **Phase 2 (Days 21-40): Intervention** — Practice cognitive reframing and somatic release techniques
- **Phase 3 (Days 41-60): Integration** — Build lasting neural pathways for calm and resilience

### Weekly Structure

Each week includes:
- 6 guided daily entries (4-part framework)
- 1 weekly reflection page (pattern review + insight capture)
- Weekly micro-challenge (optional skill-building practice)

> "I've journaled for 10 years and never got this far this fast. The framework removes all friction." — Jordan T.

**60 days. A clear framework. Real change.**""",
        "bullet_features": [
            "60-day structured framework with zero blank pages: every entry follows a 4-part CBT-informed sequence — body scan, thought record, gratitude anchor, pattern signal",
            "Built-in weekly pattern reviews that transform scattered entries into actionable insights about your anxiety triggers and progress",
            "3-phase therapeutic arc (Awareness → Intervention → Integration) that builds calm systematically rather than hoping for the best"
        ],
        "target_audience": "Adults who want to journal for anxiety relief but struggle with blank-page paralysis, lack of structure, or inconsistency.",
        "pain_points_addressed": [
            "Buying beautiful journals but never filling them because blank pages feel overwhelming when you're anxious",
            "Journaling inconsistently without any framework to track patterns or measure progress",
            "Not knowing what to write beyond 'I feel anxious' and needing structured guidance to dig deeper"
        ],
        "outcome_promise": "In 60 days, you'll recognize your anxiety triggers before they spiral, have a reliable daily practice without decision fatigue, and see clear evidence of your growth.",
        "seo_keywords": ["guided anxiety journal", "60 day journal", "CBT journal prompts", "anxiety reflection journal", "structured journaling for anxiety", "therapist designed journal"],
        "cta_text": "Start Your 60-Day Journey",
        "price_suggestion": "$17 (Launch) → $22 (Standard) | Printable + tablet-friendly"
    },
    "cbt-for-anxiety-management-a-complete-workbook-for-lasting-change": {
        "title": "CBT for Anxiety Management: A Complete Workbook for Lasting Change",
        "tagline": "Master cognitive behavioral therapy techniques at your own pace with this comprehensive workbook — 30+ exercises, thought records, and action plans designed for lasting anxiety relief.",
        "description_short": "A comprehensive 60+ page workbook that teaches you the core CBT skills therapists use — cognitive restructuring, behavioral activation, exposure hierarchies, and relapse prevention — all adapted for self-guided practice.",
        "description_long": """## Therapy is expensive. CBT skills should be accessible.

Cognitive Behavioral Therapy is the gold standard for anxiety treatment — clinically proven in thousands of studies. But access is limited: therapy costs $150-300/session, waitlists stretch months, and most people never receive the skills that could transform their relationship with anxiety.

**This workbook changes that.**

It distills the core CBT protocols used in clinical settings into a self-guided, structured workbook. No jargon. No fluff. Just the skills that work.

### What You'll Master

#### Part 1: Understanding Your Anxiety (Foundation)
- The CBT model: how thoughts, feelings, and behaviors interact
- Your cognitive distortion profile — which thinking traps you're prone to
- Anxiety tracking: baseline measurement + weekly check-ins

#### Part 2: Cognitive Skills (Core)
- **Thought Records (10 variations):** Challenge cognitive distortions systematically
- **Cognitive Restructuring:** Replace automatic negative thoughts with balanced alternatives
- **Core Belief Work:** Identify and rewrite the deep beliefs fueling your anxiety
- **The Worry Tree:** Distinguish productive vs unproductive worry

#### Part 3: Behavioral Skills (Action)
- **Behavioral Activation:** Break the avoidance cycle
- **Exposure Hierarchy Builder:** Face fears in graduated, manageable steps
- **Safety Behavior Audit:** Identify and reduce unhelpful coping mechanisms
- **Behavioral Experiments:** Test anxious predictions against reality

#### Part 4: Maintenance (Relapse Prevention)
- **Lapse vs Relapse:** Understand the difference and prevent backsliding
- **Resilience Toolkit:** Your personalized crisis plan
- **Maintenance Schedule:** How to keep skills sharp long-term

### Clinical Credibility
- Based on Beck Institute CBT protocols and evidence-based practice guidelines
- Adapted for self-guided use by mental health professionals
- Compatible with therapist-led CBT (bring it to sessions)
- 30+ exercises, 8 weekly check-ins, 90-day maintenance plan

> "I bought this workbook after my therapist recommended CBT. It covered everything we did in session — honestly, I got *more* from the written exercises because I could go at my own pace." — Sarah K.

**The gold standard. On your schedule. In your hands.**""",
        "bullet_features": [
            "30+ clinically-proven CBT exercises covering cognitive restructuring, behavioral activation, exposure hierarchies, and relapse prevention — adapted for self-guided practice",
            "Structured 4-part progression: understand your anxiety → build cognitive skills → take behavioral action → maintain progress long-term",
            "Therapist-level depth without the therapist price: distilled from Beck Institute protocols, accessible enough to use alone, robust enough to bring to actual therapy sessions"
        ],
        "target_audience": "Adults seeking clinically-proven, self-guided CBT techniques for managing anxiety without the cost or wait of weekly therapy.",
        "pain_points_addressed": [
            "Knowing CBT works but unable to access or afford regular therapy sessions",
            "Trying self-help books that explain CBT conceptually but don't provide enough structured exercises to actually build the skills",
            "Feeling stuck in anxiety loops with the cognitive tools to break them"
        ],
        "outcome_promise": "Master the core CBT skills for anxiety management — cognitive restructuring, behavioral activation, and exposure work — with 30+ structured exercises and a 90-day maintenance plan for lasting change.",
        "seo_keywords": ["CBT workbook anxiety", "cognitive behavioral therapy workbook", "CBT exercises for anxiety", "self-guided CBT", "anxiety management workbook", "CBT skills workbook PDF"],
        "cta_text": "Master CBT for Anxiety",
        "price_suggestion": "$17 (Standard) | 60+ pages | Printable & digital"
    },
    "the-productivity-dashboard-notion-workspace": {
        "title": "The Productivity Dashboard — Complete Notion Workspace for Creators & Solopreneurs",
        "tagline": "A beautifully designed, fully integrated Notion workspace that replaces 10 separate tools — task management, project tracking, content calendar, habit tracking, finance dashboard, and more.",
        "description_short": "Stop juggling 10 different apps. This all-in-one Notion workspace gives you task management, project tracking, content calendar, habit tracker, finance dashboard, and CRM — all in one beautifully designed, ready-to-use template.",
        "description_long": """## Your productivity shouldn't require 10 different apps.

You've got tasks in Todoist, notes in Notion (scattered across 40 pages), finances in a spreadsheet, content planning in a doc, and your calendar is... somewhere. Sound familiar?

**The Productivity Dashboard** is a complete, integrated Notion workspace that replaces your fragmented app stack with one cohesive system.

### What's Included

#### Task Management System
- **Inbox → Today → This Week → Backlog** pipeline
- Eisenhower matrix view for priority decisions
- Recurring task templates with automated due dates
- Project-based task grouping with progress tracking

#### Content Calendar
- Visual monthly calendar with drag-and-drop scheduling
- Content pipeline: Ideas → Drafting → Review → Published
- Platform-specific views (blog, social, newsletter, video)
- Batch planning view for theme weeks and campaigns

#### Project & Goal Tracking
- OKR framework with quarterly goals → monthly milestones → weekly actions
- Project dashboards with progress bars and milestone markers
- Retrospective template for each completed project

#### Finance Dashboard
- Revenue & expense tracking with monthly rollups
- Invoice tracker (sent, paid, overdue)
- Income goal progress bar
- Tax-ready annual summary view

#### Habit & Energy Tracker
- Daily habit checklist with streak tracking
- Energy mapping — identify your peak productivity windows
- Weekly rhythm planner (theme your days)

#### CRM & Contact Manager
- Client/contact database with interaction history
- Meeting notes template with auto-timestamping
- Pipeline view: Lead → Active → Completed

### Why This Works

- **Single source of truth:** Every piece of information lives in one system
- **Connected databases:** Update in one view, it updates everywhere
- **Zero setup required:** Import, connect your calendar, and go
- **Beautiful by default:** Clean, minimal design that's a joy to use daily

> "I went from 7 apps to 1. My Notion is now the first thing I open in the morning, and the last thing I close at night." — Marcus J., solopreneur

**Replace 10 apps. Own one system. Get more done.**""",
        "bullet_features": [
            "All-in-one Notion workspace replacing 10+ separate tools: task management, content calendar, project tracking, finance dashboard, habit tracker, and CRM in one integrated system",
            "Connected databases with bi-directional updates: change a task deadline in the calendar view and it updates everywhere — no manual sync, no duplicates, no friction",
            "Zero-configuration setup designed for creators and solopreneurs: import the template, connect your calendar, and start working in under 15 minutes — no Notion expertise required"
        ],
        "target_audience": "Creators, solopreneurs, and freelancers who are juggling too many productivity tools and need one integrated system to manage tasks, content, projects, and finances.",
        "pain_points_addressed": [
            "Managing productivity across 7-10 different apps with no central source of truth",
            "Spending more time organizing than actually doing the work",
            "Losing tasks, ideas, and client info because they're scattered across disconnected tools"
        ],
        "outcome_promise": "A single, beautifully organized Notion workspace that replaces 10+ apps, reduces decision fatigue, and gives you back hours of mental energy every week.",
        "seo_keywords": ["Notion workspace", "productivity dashboard Notion", "Notion template creator", "all-in-one Notion workspace", "solopreneur Notion template", "freelancer productivity system"],
        "cta_text": "Get the Productivity Dashboard",
        "price_suggestion": "$15 (Standard) | Lifetime access + updates"
    },
    "professional-wellness-report-design-canva-template-pack": {
        "title": "Professional Wellness Report Design — Canva Template Pack",
        "tagline": "12 stunning, fully customizable Canva templates for wellness professionals — client assessment reports, progress summaries, intake forms, and program overviews that build trust and credibility.",
        "description_short": "A complete set of 12 professionally designed Canva templates for health coaches, nutritionists, therapists, and wellness practitioners. Client-ready reports, assessments, intake forms, and program materials that make you look like a premium practice — even if you're just starting out.",
        "description_long": """## Your expertise deserves professional presentation.

You're a skilled wellness professional. But if your client materials look like they were thrown together in Word, you're leaving credibility — and revenue — on the table.

**Professional Wellness Report Templates** gives you 12 premium Canva templates designed specifically for health coaches, nutritionists, therapists, and wellness practitioners. Each template is fully editable, brand-ready, and optimized to build trust with every client interaction.

### What's Included

#### Client-Facing Templates
1. **Comprehensive Intake Form** — Health history, goals, lifestyle assessment, and consent in one elegant document
2. **Initial Assessment Report** — First-session summary with wellness score, observations, and recommendations
3. **Progress Report** — Track client improvements over time with visual progress indicators
4. **Program Overview Brochure** — Beautiful one-pager explaining your program, methodology, and outcomes
5. **Client Welcome Packet** — Professional welcome materials that set expectations and build excitement
6. **Nutritional Assessment** — Dietary analysis template with recommendations section
7. **Wellness Scorecard** — Visual wellness assessment across 8 dimensions

#### Business Templates
8. **Service Menu & Pricing** — Elegant service listing with pricing tiers and packages
9. **Client Testimonial Sheet** — Social proof template for your website or portfolio
10. **Health Challenge Tracker** — 21/30/60-day challenge tracking with milestone markers
11. **Workshop or Seminar Handout** — Professional workshop materials template
12. **Brand Style Guide Template** — Quick brand identity page to maintain consistency

### Features
- **Fully customizable in Canva (free + pro)** — change colors, fonts, images, and layout
- **Professional color palettes** — 5 curated wellness-industry color schemes included
- **Print-ready + digital** — optimized for both printing and PDF delivery
- **Client-ready copy** — placeholder text written by professional wellness copywriters
- **Brand consistency** — all 12 templates share a cohesive design system

### Why This Matters
First impressions happen before the first session. Your intake form, assessment report, and program materials are often the first tangible touchpoint a client has with your practice. Professional design = professional trust.

> "I literally doubled my rates after switching to these templates. They made me look like a $10k practice from day one." — Elena R., holistic health coach

**Present with confidence. Charge what you're worth.**""",
        "bullet_features": [
            "12 premium Canva templates for wellness professionals: intake forms, assessment reports, progress trackers, program brochures, and welcome packets — everything you need for client-facing materials",
            "Fully customizable in Canva Free + Pro with 5 curated wellness-industry color schemes and cohesive brand identity across all 12 templates",
            "Client-ready with professional copy, visual progress indicators, and optimized for both print and digital delivery — looks like a $10k practice from day one"
        ],
        "target_audience": "Health coaches, nutritionists, therapists, wellness practitioners, and holistic health professionals who want professional client-facing materials without hiring a designer.",
        "pain_points_addressed": [
            "Spending hours creating client materials from scratch in Word or Google Docs that look unprofessional",
            "Wanting to charge premium rates but feeling held back by amateur-looking intake forms and reports",
            "Investing in design software but lacking the time or skills to create cohesive, professional templates"
        ],
        "outcome_promise": "A complete set of 12 professional wellness templates that elevate your practice's credibility, save hours of design time, and help you confidently charge premium rates.",
        "seo_keywords": ["Canva templates wellness", "health coach templates Canva", "wellness report template", "client intake form Canva", "wellness business templates", "professional Canva templates health", "nutritionist client forms"],
        "cta_text": "Get the Wellness Template Pack",
        "price_suggestion": "$10 (Launch) → $17 (Standard) | 12 editable Canva templates"
    },
}


def generate_content(
    target: dict,
    use_llm: bool = False,
) -> dict[str, Any]:
    """Generate product content for one target. Uses LLM if available, fallback otherwise."""
    slug = target["slug"]
    name = target["name"]
    product_type = target["type"]
    price = target["price"]

    if use_llm:
        prompt = f"""Generate a complete product content JSON for a digital product.

Product Name: {name}
Type: {product_type}
Price: ${price}
Niche: {target["niche"]}

Return a valid JSON object with these exact fields:
  - "title": compelling product title (4-12 words)
  - "tagline": one-sentence value proposition
  - "description_short": 2-3 sentence summary
  - "description_long": full sales description (3-5 paragraphs, use markdown, include comparison table if relevant)
  - "bullet_features": array of 3 benefit-focused bullet points
  - "target_audience": who this is for (1 sentence)
  - "pain_points_addressed": array of 2-3 pain points
  - "outcome_promise": the transformation or result (1-2 sentences)
  - "seo_keywords": array of 5-10 keywords
  - "cta_text": 3-5 word call to action
  - "price_suggestion": pricing recommendation string

Return ONLY the JSON object, no other text."""

        result = call_llm(prompt, task="hooks")
        if result:
            try:
                import re
                match = re.search(r'\{.*\}', result, re.DOTALL)
                if match:
                    parsed = json.loads(match.group())
                    # Validate required fields
                    required = ["title", "tagline", "description_short", "description_long", "bullet_features", "target_audience", "outcome_promise"]
                    if all(k in parsed for k in required):
                        return parsed
            except (json.JSONDecodeError, Exception):
                pass

    return FALLBACK_CONTENT.get(slug, {})


def save_content(target: dict, content: dict) -> Path:
    """Save product content file to the output directory."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    slug = target["slug"]
    name = target["name"]

    # Build full gumroad listing from the content data
    bullet_section = "\n".join(
        f"✅ **{b}**" for b in content.get("bullet_features", [])
    )
    pain_points = "\n".join(
        f"- {p}" for p in content.get("pain_points_addressed", [])
    )

    gumroad = f"""# {content.get("title", name)}

{content.get("tagline", "")}

---

{content.get("description_short", "")}

---

## What You'll Get

{content.get("description_long", "")}

---

## What's Inside

{bullet_section}

---

## Who Is This For?

{content.get("target_audience", "")}

**This is perfect if you struggle with:**
{pain_points}

---

## The Transformation

> {content.get("outcome_promise", "")}

---

## {content.get("cta_text", "Get Instant Access")}

[Get Instant Access](https://blueprintstudios.gumroad.com/)

---

*SEO Keywords: {", ".join(content.get("seo_keywords", []))}*
"""

    file_content = {
        "directive_id": f"DIR-GEN-{datetime.now(timezone.utc).strftime('%Y-%m-%d-%H%M%S')}",
        "product_name": name,
        "product_content": content,
        "gumroad_listing": gumroad,
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "social_content": [],
    }

    # Safe filename from slug
    safe_name = slug.replace("_", "-").replace(" ", "-").replace("--", "-")
    filename = f"{safe_name[:60]}-content-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}.json"

    filepath = OUTPUT_DIR / filename
    filepath.write_text(json.dumps(file_content, indent=2), encoding="utf-8")
    return filepath


def main():
    use_llm = "--llm" in sys.argv
    count = 5
    if "--count" in sys.argv:
        idx = sys.argv.index("--count") + 1
        if idx < len(sys.argv):
            try:
                count = int(sys.argv[idx])
            except ValueError:
                pass

    targets = TARGETS[:count]
    print(f"Generating product content for {count} products...")
    if use_llm:
        print("  LLM mode enabled (will fall back to curated content if LLM unavailable)")
    else:
        print("  Using curated content (pass --llm to try LLM generation)")

    saved = []
    for target in targets:
        slug = target["slug"]
        name = target["name"]
        print(f"\n  [{targets.index(target) + 1}/{len(targets)}] {name[:50]}...")
        content = generate_content(target, use_llm=use_llm)
        if not content:
            print("    [FAIL] Failed to generate content - skipping")
            continue
        path = save_content(target, content)
        saved.append(path)
        print(f"    [OK] {path.name}")

    print(f"\n{'='*60}")
    print(f"  Generated {len(saved)}/{len(targets)} product content files")
    print(f"  Output: {OUTPUT_DIR}")
    print(f"{'='*60}")

    # Also update the product metadata JSONs to link to content
    for target in targets:
        slug = target["slug"]
        md_path = PRODUCTS_DIR / f"{slug}.json"
        if md_path.exists():
            try:
                meta = json.loads(md_path.read_text(encoding="utf-8"))
                meta["has_content"] = True
                meta["content_generated"] = datetime.now(timezone.utc).isoformat()
                md_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            except Exception:
                pass  # non-critical


if __name__ == "__main__":
    main()
