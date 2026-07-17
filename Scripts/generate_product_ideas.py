"""Product Idea Generator — brainstorm digital products across categories.

Generates structured product ideas for the Digital-Products-Business and
outputs batch JSON files ready for Scripts/create_product.py --batch.

Usage:
    python Scripts/generate_product_ideas.py --category planners-journals --count 5
    python Scripts/generate_product_ideas.py --all-categories --count 3     # 3 per category
    python Scripts/generate_product_ideas.py --list-categories
    python Scripts/generate_product_ideas.py --sample                          # Show first idea per category
"""

import argparse
import json
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
TAXONOMY_FILE = ROOT_DIR / "Businesses" / "Digital-Products-Business" / "Knowledge-Base" / "product-taxonomy.json"

# ── Product Idea Templates per Category ──────────────────────────────────

PRODUCT_IDEAS = {
    "notion-templates": [
        {
            "name": "Ultimate Freelancer Dashboard",
            "type": "notion-template",
            "price": 19,
            "description": "All-in-one Notion workspace with client management, project tracking, invoice logs, and weekly planning. Designed for solo freelancers and creatives.",
            "tags": ["notion", "freelancer", "productivity", "dashboard", "beginner"],
        },
        {
            "name": "Content Calendar & Batch Manager",
            "type": "notion-template",
            "price": 15,
            "description": "Plan, batch, and schedule your content across platforms. Includes calendar view, idea bank, platform-specific checklists, and analytics tracker.",
            "tags": ["notion", "content", "social-media", "productivity", "intermediate"],
        },
        {
            "name": "Startup OS — Complete Company Hub",
            "type": "notion-template",
            "price": 29,
            "description": "Full company operating system: OKR tracking, meeting notes database, hiring pipeline, employee directory, and knowledge wiki.",
            "tags": ["notion", "business", "startup", "dashboard", "advanced"],
        },
        {
            "name": "Goal Crusher 2.0 — Yearly & Quarterly Planner",
            "type": "notion-template",
            "price": 12,
            "description": "Break down annual goals into quarterly, monthly, and weekly actions. Includes habit tracker, vision board, and reflection journal.",
            "tags": ["notion", "productivity", "goals", "tracker", "beginner"],
        },
        {
            "name": "Simple CRM for Creators",
            "type": "notion-template",
            "price": 14,
            "description": "Lightweight CRM built in Notion. Track leads, clients, email outreach, and deal stages without the complexity of Salesforce.",
            "tags": ["notion", "crm", "business", "sales", "intermediate"],
        },
    ],
    "business-templates": [
        {
            "name": "One-Page Business Plan Bundle",
            "type": "template",
            "price": 9,
            "description": "Five one-page business plan templates for different business types: service-based, product-based, SaaS, agency, and e-commerce.",
            "tags": ["business", "template", "planning", "beginner", "printable"],
        },
        {
            "name": "Standard Operating Procedure (SOP) Toolkit",
            "type": "template",
            "price": 12,
            "description": "Editable SOP templates for every department. Includes process maps, responsibility matrices, version control, and approval workflows.",
            "tags": ["business", "sop", "template", "intermediate", "printable"],
        },
        {
            "name": "Freelance Contract & Agreement Pack",
            "type": "contract",
            "price": 17,
            "description": "Seven legally-informed contract templates: freelance services, NDAs, collaboration agreements, work-for-hire, and consultant retainers.",
            "tags": ["business", "contract", "legal", "freelancer", "advanced"],
        },
        {
            "name": "ATS-Friendly Resume & Cover Letter Bundle",
            "type": "resume",
            "price": 11,
            "description": "Modern, ATS-optimised resume templates with matching cover letters. Includes keyword optimisation guide and achievement builder worksheet.",
            "tags": ["career", "resume", "cv", "template", "beginner"],
        },
        {
            "name": "Invoicing & Expense Tracker Spreadsheet",
            "type": "spreadsheet",
            "price": 8,
            "description": "Clean Google Sheets invoice system with auto-calculations, expense categorisation, profit tracking, and quarterly tax summaries.",
            "tags": ["google-sheets", "business", "finance", "invoice", "beginner"],
        },
    ],
    "design-assets": [
        {
            "name": "Instagram Story Templates — Aesthetic Pack",
            "type": "canva-template",
            "price": 10,
            "description": "50 editable Instagram Story templates in Canva. Covers quotes, polls, product showcases, testimonials, and behind-the-scenes.",
            "tags": ["canva", "social-media", "design", "beginner", "instagram"],
        },
        {
            "name": "Pitch Deck Presentation Template",
            "type": "presentation",
            "price": 14,
            "description": "Investor-ready pitch deck with 12 slides: problem, solution, market, traction, team, financials. Editable in Canva and Google Slides.",
            "tags": ["canva", "presentation", "business", "pitch", "intermediate"],
        },
        {
            "name": "Complete Brand Kit Starter",
            "type": "brand-kit",
            "price": 22,
            "description": "Brand identity package: logo variations, colour palette, typography guide, social media profile templates, and brand style guide PDF.",
            "tags": ["canva", "branding", "design", "beginner", "brand-kit"],
        },
        {
            "name": "Social Media Mega Bundle (Templates + Guide)",
            "type": "canva-template",
            "price": 18,
            "description": "200+ Canva templates for Instagram, TikTok, LinkedIn, and Pinterest. Includes post, story, carousel, and cover templates per platform.",
            "tags": ["canva", "social-media", "design", "template", "beginner"],
        },
        {
            "name": "Ebook Layout Template Pack",
            "type": "template",
            "price": 12,
            "description": "Beautifully formatted ebook layouts for Canva and PowerPoint. Includes chapter headers, callout boxes, image placements, and table of contents.",
            "tags": ["canva", "ebook", "design", "layout", "intermediate"],
        },
    ],
    "educational-pdfs": [
        {
            "name": "The Ultimate Guide to Notion for Beginners",
            "type": "guide",
            "price": 7,
            "description": "Step-by-step guide covering Notion basics: databases, views, relations, rollups, templates, and automation. Perfect for absolute beginners.",
            "tags": ["notion", "guide", "educational", "beginner", "digital"],
        },
        {
            "name": "ChatGPT Prompt Engineering Cheat Sheet",
            "type": "cheat-sheet",
            "price": 5,
            "description": "One-page cheat sheet with 50+ prompt patterns for writing, coding, research, and creative tasks. Includes system prompt templates.",
            "tags": ["ai", "chatgpt", "prompt", "cheat-sheet", "beginner"],
        },
        {
            "name": "Digital Marketing 101 Workbook",
            "type": "workbook",
            "price": 9,
            "description": "Interactive workbook covering SEO, email marketing, social media strategy, paid ads, and analytics. Exercises for each module.",
            "tags": ["marketing", "educational", "workbook", "beginner", "digital"],
        },
        {
            "name": "Freelance Pricing & Packaging Guide",
            "type": "guide",
            "price": 8,
            "description": "Learn how to price your services, build packages, handle negotiations, and raise rates. Includes pricing worksheets and email scripts.",
            "tags": ["freelancer", "pricing", "business", "guide", "intermediate"],
        },
        {
            "name": "Python Automation for Non-Developers",
            "type": "manual",
            "price": 12,
            "description": "Practical guide to automating repetitive tasks with Python: file management, web scraping, email automation, and data processing.",
            "tags": ["python", "automation", "educational", "manual", "intermediate"],
        },
    ],
    "software-tools": [
        {
            "name": "Social Media Scheduling Spreadsheet",
            "type": "spreadsheet",
            "price": 6,
            "description": "Google Sheets-based content scheduler with drag-and-drop calendar, platform columns, content bank, and performance tracking dashboard.",
            "tags": ["google-sheets", "social-media", "content", "template", "beginner"],
        },
        {
            "name": "YouTube Keyword Research Tool",
            "type": "spreadsheet",
            "price": 8,
            "description": "Automated keyword research spreadsheet for YouTube. Calculates search volume scores, competition analysis, and tag optimisation.",
            "tags": ["google-sheets", "youtube", "seo", "tool", "intermediate"],
        },
        {
            "name": "Invoice Generator Script",
            "type": "script",
            "price": 10,
            "description": "Python script that generates professional PDF invoices from a CSV of line items. Supports custom branding and automatic tax calculation.",
            "tags": ["python", "invoice", "script", "automation", "tool"],
        },
        {
            "name": "Affiliate Link Cloaker & Tracker",
            "type": "tool",
            "price": 7,
            "description": "Lightweight PHP/JavaScript tool to cloak and track affiliate links. Includes click analytics, device detection, and export reports.",
            "tags": ["tool", "affiliate", "tracking", "software", "intermediate"],
        },
        {
            "name": "Profit Margin Calculator Spreadsheet",
            "type": "calculator",
            "price": 4,
            "description": "Google Sheets calculator for product pricing. Input costs, fees, and desired margin — get recommended retail price and break-even analysis.",
            "tags": ["google-sheets", "calculator", "business", "finance", "beginner"],
        },
    ],
    "planners-journals": [
        {
            "name": "90-Day Life Reset Planner",
            "type": "planner",
            "price": 9,
            "description": "Comprehensive 90-day planner covering morning routines, weekly reviews, goal tracking, habit building, and evening reflections.",
            "tags": ["planner", "productivity", "self-care", "printable", "beginner"],
        },
        {
            "name": "Gratitude & Mindfulness Journal",
            "type": "journal",
            "price": 7,
            "description": "60-day guided journal with daily prompts, gratitude exercises, mindfulness reflections, and weekly check-ins for emotional wellness.",
            "tags": ["journal", "wellness", "mental-health", "printable", "beginner"],
        },
        {
            "name": "Fitness Habit Tracker Bundle",
            "type": "tracker",
            "price": 8,
            "description": "Track workouts, water intake, sleep, steps, and nutrition. Includes monthly calendars, progress photos, and measurement logs.",
            "tags": ["fitness", "tracker", "wellness", "printable", "beginner"],
        },
        {
            "name": "Law of Attraction Manifestation Workbook",
            "type": "workbook",
            "price": 10,
            "description": "Deep-dive workbook covering manifestation techniques: visualisation scripts, affirmation builders, vision board planner, and gratitude log.",
            "tags": ["manifestation", "wellness", "workbook", "printable", "intermediate"],
        },
        {
            "name": "Weekly Reflection Prompt Journal",
            "type": "prompt-journal",
            "price": 6,
            "description": "52 weeks of guided reflection prompts covering career, relationships, personal growth, health, and creativity. One page per week.",
            "tags": ["journal", "self-care", "prompt", "printable", "beginner"],
        },
    ],
    "marketing-assets": [
        {
            "name": "Email Marketing Swipe File",
            "type": "swipe-file",
            "price": 12,
            "description": "100+ proven email templates: welcome sequences, promotional campaigns, cart abandonment, re-engagement, launch sequences, and newsletters.",
            "tags": ["email", "marketing", "copy", "swipe-file", "intermediate"],
        },
        {
            "name": "Social Media Copy Template Bundle",
            "type": "copy-template",
            "price": 9,
            "description": "50+ social media copy templates for Instagram, LinkedIn, TikTok, and Twitter. Covers hooks, CTAs, storytelling formulas, and engagement posts.",
            "tags": ["copy", "social-media", "marketing", "template", "beginner"],
        },
        {
            "name": "Product Launch Email Sequence",
            "type": "email-sequence",
            "price": 14,
            "description": "Complete 7-email launch sequence: teaser, problem awareness, solution reveal, social proof, scarcity, last call, and post-launch follow-up.",
            "tags": ["email", "launch", "marketing", "copy", "intermediate"],
        },
        {
            "name": "High-Converting Landing Page Copy Kit",
            "type": "copy-template",
            "price": 11,
            "description": "Structured copy framework for landing pages: hero section, feature bullets, objection handling, social proof, guarantee, and CTA optimisation.",
            "tags": ["copy", "landing-page", "conversion", "template", "intermediate"],
        },
        {
            "name": "Instagram Caption Generator Spreadsheet",
            "type": "template",
            "price": 7,
            "description": "Google Sheets-based caption builder with proven formats: educational, entertaining, inspirational, promotional, and community-building styles.",
            "tags": ["social-media", "instagram", "copy", "template", "beginner"],
        },
    ],
    "ai-prompts": [
        {
            "name": "ChatGPT Business Toolkit — 500 Prompts",
            "type": "prompt-pack",
            "price": 15,
            "description": "500 curated ChatGPT prompts across marketing, sales, operations, product development, customer support, and strategy. Organised by department.",
            "tags": ["ai", "chatgpt", "prompt", "business", "intermediate"],
        },
        {
            "name": "SEO Content Writer Prompt Pack",
            "type": "prompt-pack",
            "price": 12,
            "description": "Advanced prompts for SEO-optimised blog posts, product descriptions, meta tags, and content clusters. Includes SERP analysis templates.",
            "tags": ["ai", "seo", "content", "prompt", "advanced"],
        },
        {
            "name": "AI Workflow Automation Blueprint",
            "type": "workflow-template",
            "price": 18,
            "description": "Step-by-step blueprints for automating workflows with AI: content repurposing, research synthesis, email drafting, and data extraction pipelines.",
            "tags": ["ai", "automation", "workflow", "template", "advanced"],
        },
        {
            "name": "Copywriting AI Prompt Masterclass",
            "type": "guide",
            "price": 10,
            "description": "Learn to write killer AI prompts for copywriting: AIDA frameworks, PAS structures, emotional triggers, brand voice cloning, and storytelling.",
            "tags": ["ai", "copywriting", "prompt", "guide", "intermediate"],
        },
        {
            "name": "Midjourney Prompt Reference Guide",
            "type": "guide",
            "price": 7,
            "description": "Quick reference guide for Midjourney: style parameters, lighting keywords, composition techniques, and 100+ tested prompt examples with results.",
            "tags": ["ai", "design", "midjourney", "prompt", "beginner"],
        },
    ],
    "ebooks": [
        {
            "name": "The Freelancer's Guide to Financial Freedom",
            "type": "ebook",
            "price": 14,
            "description": "Complete guide to managing freelance finances: budgeting, tax strategies, retirement planning, pricing psychology, and scaling income.",
            "tags": ["freelancer", "finance", "ebook", "business", "intermediate"],
        },
        {
            "name": "Minimalist Living — A Practical Handbook",
            "type": "ebook",
            "price": 10,
            "description": "Practical guide to minimalist living: decluttering, intentional purchasing, digital minimalism, habit design, and sustainable lifestyle changes.",
            "tags": ["minimalism", "lifestyle", "ebook", "self-care", "beginner"],
        },
        {
            "name": "The Content Repurposing Playbook",
            "type": "ebook",
            "price": 12,
            "description": "Systematic guide to repurposing one piece of content into 20+ formats across all platforms. Includes checklists and scheduling frameworks.",
            "tags": ["content", "marketing", "ebook", "social-media", "intermediate"],
        },
        {
            "name": "Side Hustle Sprint — Launch in 30 Days",
            "type": "ebook",
            "price": 11,
            "description": "Day-by-day guide to launching a side hustle in 30 days. Covers idea validation, minimum offer, landing page, first customers, and iteration.",
            "tags": ["business", "side-hustle", "ebook", "beginner", "guide"],
        },
        {
            "name": "Digital Product Design Handbook",
            "type": "ebook",
            "price": 16,
            "description": "End-to-end guide to designing digital products: market research, UX principles, prototyping tools, pricing strategy, and launch checklists.",
            "tags": ["design", "digital-products", "ebook", "business", "advanced"],
        },
    ],
    "toolkits": [
        {
            "name": "New Freelancer Starter Kit",
            "type": "toolkit",
            "price": 25,
            "description": "Everything a new freelancer needs: contract templates, invoice system, client onboarding checklist, pricing guide, portfolio builder, and pitch email templates.",
            "tags": ["freelancer", "starter", "toolkit", "business", "beginner"],
        },
        {
            "name": "Social Media Manager's Toolkit",
            "type": "toolkit",
            "price": 22,
            "description": "Complete toolkit: content calendar, caption templates, hashtag research sheets, analytics dashboard, client report template, and onboarding system.",
            "tags": ["social-media", "marketing", "toolkit", "template", "intermediate"],
        },
        {
            "name": "Launch Day Bundle — Templates + Checklist",
            "type": "bundle",
            "price": 20,
            "description": "All-in-one product launch bundle: landing page copy, email sequence, social media teasers, launch day checklist, post-launch survey, and analytics tracker.",
            "tags": ["launch", "marketing", "bundle", "template", "intermediate"],
        },
        {
            "name": "Productivity Power Pack",
            "type": "pack",
            "price": 15,
            "description": "Five productivity tools in one: Notion dashboard template, daily planner PDF, Pomodoro tracker spreadsheet, habit tracker, and weekly review journal.",
            "tags": ["productivity", "pack", "planner", "notion", "beginner"],
        },
        {
            "name": "Wellness Creator Resource Bundle",
            "type": "toolkit",
            "price": 19,
            "description": "For wellness content creators: guided journal templates, meditation script guide, Canva quote templates, email welcome sequence, and content pillars planner.",
            "tags": ["wellness", "content-creator", "toolkit", "canva", "intermediate"],
        },
    ],
}


def load_taxonomy() -> dict:
    """Load the product taxonomy for category validation."""
    return json.loads(TAXONOMY_FILE.read_text(encoding="utf-8"))


def get_product_ideas(category: str, count: int = 3) -> list[dict]:
    """Return product ideas for a given category."""
    ideas = PRODUCT_IDEAS.get(category, [])
    return ideas[:count]


def all_categories() -> list[str]:
    """Return all available category keys."""
    taxonomy = load_taxonomy()
    return sorted(taxonomy["categories"].keys())


def list_categories():
    """Print all valid categories with available idea counts."""
    taxonomy = load_taxonomy()
    print(f"\n  {'Category':<30} {'Ideas':<8} {'Product Types'}")
    print(f"  {'-'*70}")
    for cat_key in sorted(taxonomy["categories"].keys()):
        cat_data = taxonomy["categories"].get(cat_key, {})
        label = cat_data.get("label", cat_key)
        ideas = PRODUCT_IDEAS.get(cat_key, [])
        types = ", ".join(cat_data.get("types", [])[:3])
        print(f"  {cat_key:<30} {len(ideas):<8} {label}")
        print(f"  {'':<30} {'':<8} types: {types}")
        print()


def generate_batch_json(categories: list[str], count: int) -> list[dict]:
    """Generate a batch list of product ideas across categories."""
    batch = []
    for cat in categories:
        ideas = get_product_ideas(cat, count)
        for idea in ideas:
            entry = dict(idea)
            entry["category"] = cat
            entry["status"] = "draft"
            batch.append(entry)
    return batch


def main():
    parser = argparse.ArgumentParser(
        description="Generate structured product ideas for Digital-Products-Business"
    )
    parser.add_argument("--category", type=str, default="", help="Single category to generate ideas for")
    parser.add_argument("--all-categories", action="store_true", help="Generate ideas for all categories")
    parser.add_argument("--count", type=int, default=3, help="Number of ideas per category (default: 3)")
    parser.add_argument("--list-categories", action="store_true", help="List categories with idea counts")
    parser.add_argument("--sample", action="store_true", help="Show first idea text per category (preview)")
    parser.add_argument("--output", type=str, default="", help="Output file path for batch JSON (otherwise prints)")

    args = parser.parse_args()

    if args.list_categories:
        list_categories()
        return

    if args.sample:
        print("\n  Idea Preview — First Product Per Category\n")
        for cat in all_categories():
            ideas = PRODUCT_IDEAS.get(cat, [])
            if ideas:
                first = ideas[0]
                print(f"  [{cat}] {first['name']} — ${first['price']}")
                print(f"          {first['description'][:80]}...")
                print()
        return

    if args.category:
        cat = args.category
        valid_cats = all_categories()
        if cat not in valid_cats:
            print(f"[!] Unknown category '{cat}'. Use --list-categories to see valid options.")
            sys.exit(1)
        categories = [cat]
        label = cat
    elif args.all_categories:
        categories = all_categories()
        label = "all categories"
    else:
        parser.print_help()
        return

    batch = generate_batch_json(categories, args.count)

    if not batch:
        print(f"[!] No ideas generated for {label}")
        return

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(batch, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[OK] {len(batch)} product ideas saved to {args.output}")
    else:
        print(json.dumps(batch, indent=2, ensure_ascii=False))

    print(f"\n    To create these products, run:")
    print(f"    python Scripts/create_product.py --batch \"{args.output or '<paste-to-file>'}\" --rebuild-graph")


if __name__ == "__main__":
    main()
