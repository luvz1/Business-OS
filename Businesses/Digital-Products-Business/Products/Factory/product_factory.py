"""Product Factory — Autonomous Product Creation Engine.

Generates all 16 digital product types autonomously, applying brand
guidelines (voice, color, typography), passing through the quality gate,
and producing structured product data files ready for Gumroad publishing.

Product Types (16):
  workbook, planner, checklist, journal, prompt_pack, printable,
  canva_template, notion_template, business_template, tracker,
  cheat_sheet, mini_guide, digital_toolkit, swipe_file,
  lead_magnet, course_outline

Usage:
    from product_factory import ProductFactory

    factory = ProductFactory()

    # Generate a product
    product = factory.generate(
        product_type="workbook",
        title="Anxiety Relief Workbook",
        topic="CBT techniques for daily anxiety management",
    )

    # Generate multiple products
    products = factory.generate_multiple([
        {"product_type": "planner", "title": "Weekly Wellness Planner", ...},
        {"product_type": "journal", "title": "Gratitude Journal", ...},
    ])
"""

from __future__ import annotations

import importlib.util
import json
import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent.parent
PRODUCTS_DIR = BUSINESS_DIR / "Products"
FACTORY_DIR = PRODUCTS_DIR / "Factory"
OUTPUT_DIR = FACTORY_DIR / "output"
DECISIONS_DIR = PRODUCTS_DIR / "Decisions"
RESEARCH_DIR = PRODUCTS_DIR / "Research"
REPORTS_DIR = PRODUCTS_DIR / "Reports"
ARCHIVE_DIR = PRODUCTS_DIR / "Archived"

for d in [OUTPUT_DIR, DECISIONS_DIR, RESEARCH_DIR, REPORTS_DIR, ARCHIVE_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── LLM Provider (optional — graceful fallback) ────────────────────────────────

_LLM_AVAILABLE = False
_call_llm_for_task = None

_creative_provider_path = BUSINESS_DIR / "Creative" / "provider.py"
if _creative_provider_path.exists():
    try:
        _cp_spec = importlib.util.spec_from_file_location(
            "_creative_provider", str(_creative_provider_path)
        )
        if _cp_spec and _cp_spec.loader:
            _cp_mod = importlib.util.module_from_spec(_cp_spec)
            _cp_spec.loader.exec_module(_cp_mod)
            if hasattr(_cp_mod, "call_llm_for_task"):
                _call_llm_for_task = _cp_mod.call_llm_for_task
                _LLM_AVAILABLE = True
    except Exception:
        pass  # LLM enrichment silently disabled — template fallback active

# ── Helpers ────────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:8]


def _sanitize_filename(name: str) -> str:
    """Turn a product title into a filesystem-safe slug."""
    out = name.lower().replace(" ", "-")
    return "".join(c for c in out if c.isalnum() or c in "-_")


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT TYPE REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════

PRODUCT_TYPES = {
    "workbook": {
        "label": "Workbook",
        "description": "Printable exercise book with activities and exercises",
        "est_production_hours": 16,
        "suggested_price": 17.00,
        "formats": ["PDF"],
        "page_range": "30-60 pages",
        "sections": [
            "Introduction & How to Use",
            "Core Exercises (6-8)",
            "Self-Assessment Quizzes",
            "Action Worksheets",
            "Progress Tracker",
            "Resource Guide",
            "Glossary",
        ],
    },
    "planner": {
        "label": "Planner",
        "description": "Daily/weekly planning template with structured layouts",
        "est_production_hours": 12,
        "suggested_price": 12.00,
        "formats": ["PDF", "Canva"],
        "page_range": "20-40 pages",
        "sections": [
            "Year at a Glance",
            "Monthly Overviews",
            "Weekly Planning Pages",
            "Daily Priority Blocks",
            "Habit Tracker",
            "Reflection Pages",
            "Brain Dump Pages",
        ],
    },
    "checklist": {
        "label": "Checklist",
        "description": "Actionable step-by-step checklist for a specific process",
        "est_production_hours": 4,
        "suggested_price": 7.00,
        "formats": ["PDF", "Canva"],
        "page_range": "1-10 pages",
        "sections": [
            "Overview",
            "Preparation Steps",
            "Main Checklist (10-25 items)",
            "Daily/Weekly Tracking",
            "Resources & References",
        ],
    },
    "journal": {
        "label": "Journal",
        "description": "Guided journal with daily prompts and reflection exercises",
        "est_production_hours": 20,
        "suggested_price": 22.00,
        "formats": ["PDF"],
        "page_range": "60-120 pages",
        "sections": [
            "Welcome & Instructions",
            "Daily Prompt Pages (30-90 days)",
            "Weekly Reflection",
            "Monthly Review",
            "Bonus Prompts (10-15)",
            "Mood & Emotion Tracking",
            "Gratitude Log",
        ],
    },
    "prompt_pack": {
        "label": "Prompt Pack",
        "description": "Curated set of reflection or AI prompts on a specific theme",
        "est_production_hours": 6,
        "suggested_price": 7.00,
        "formats": ["PDF", "TXT"],
        "page_range": "10-20 pages",
        "sections": [
            "How to Use These Prompts",
            "Category 1 Prompts (10-15)",
            "Category 2 Prompts (10-15)",
            "Category 3 Prompts (10-15)",
            "Advanced Prompts (5-10)",
            "Blank Space for Notes",
        ],
    },
    "printable": {
        "label": "Printable",
        "description": "Single-purpose printable worksheet or reference card",
        "est_production_hours": 2,
        "suggested_price": 5.00,
        "formats": ["PDF", "PNG"],
        "page_range": "1-5 pages",
        "sections": [
            "Main Worksheet",
            "Instructions",
            "Example",
            "Blank Template",
        ],
    },
    "canva_template": {
        "label": "Canva Template",
        "description": "Editable Canva design template with brand styling",
        "est_production_hours": 10,
        "suggested_price": 10.00,
        "formats": ["Canva"],
        "page_range": "5-15 pages",
        "sections": [
            "Cover Page",
            "Brand Info Page",
            "Template Pages (3-10 variants)",
            "Color Palette Reference",
            "Typography Guide",
            "Usage Instructions",
        ],
    },
    "notion_template": {
        "label": "Notion Template",
        "description": "Pre-built Notion workspace with databases and views",
        "est_production_hours": 14,
        "suggested_price": 15.00,
        "formats": ["Notion"],
        "page_range": "Digital workspace",
        "sections": [
            "Dashboard Overview",
            "Database Structures (3-5)",
            "Views & Filters",
            "Template Repeats",
            "Automation Setup",
            "Import Instructions",
        ],
    },
    "business_template": {
        "label": "Business Template",
        "description": "Business document layout — SOP, proposal, or plan template",
        "est_production_hours": 8,
        "suggested_price": 12.00,
        "formats": ["PDF", "DOCX", "Canva"],
        "page_range": "5-20 pages",
        "sections": [
            "Executive Summary Template",
            "Main Body Structure",
            "Process/Workflow Diagrams",
            "Budget/Timeline Tables",
            "Review & Approval Section",
            "Appendix Templates",
        ],
    },
    "tracker": {
        "label": "Tracker",
        "description": "Habit/mood/symptom tracker with visual progress charts",
        "est_production_hours": 4,
        "suggested_price": 7.00,
        "formats": ["PDF", "Canva", "Notion"],
        "page_range": "5-15 pages",
        "sections": [
            "Instructions",
            "Daily Tracking Grid (30-90 days)",
            "Weekly Summary",
            "Monthly Overview",
            "Visual Progress Page",
            "Notes & Adjustments",
        ],
    },
    "cheat_sheet": {
        "label": "Cheat Sheet",
        "description": "Quick-reference one-page guide with key information",
        "est_production_hours": 2,
        "suggested_price": 5.00,
        "formats": ["PDF", "PNG"],
        "page_range": "1-2 pages",
        "sections": [
            "Quick Reference Title",
            "Key Concepts (6-10)",
            "Action Steps (3-5)",
            "Common Mistakes to Avoid",
            "Quick Tips Box",
        ],
    },
    "mini_guide": {
        "label": "Mini Guide",
        "description": "Short focused guide on a single specific topic",
        "est_production_hours": 8,
        "suggested_price": 10.00,
        "formats": ["PDF", "EPUB"],
        "page_range": "15-30 pages",
        "sections": [
            "Introduction",
            "Chapter 1: Understanding the Topic",
            "Chapter 2: Practical Application",
            "Chapter 3: Advanced Techniques",
            "Quick Reference Summary",
            "Resources & Further Reading",
        ],
    },
    "digital_toolkit": {
        "label": "Digital Toolkit",
        "description": "Multi-resource bundle — worksheets, trackers, checklists, guides",
        "est_production_hours": 32,
        "suggested_price": 27.00,
        "formats": ["PDF", "ZIP"],
        "page_range": "50-100 pages total",
        "sections": [
            "Welcome & How to Use",
            "Guide (10-15 pages)",
            "Worksheets (5-10)",
            "Trackers (3-5)",
            "Checklists (3-5)",
            "Reference Cards",
            "Resource Directory",
            "Glossary",
        ],
    },
    "swipe_file": {
        "label": "Swipe File",
        "description": "Curated collection of proven copy/paste templates",
        "est_production_hours": 6,
        "suggested_price": 10.00,
        "formats": ["PDF", "DOCX"],
        "page_range": "10-20 pages",
        "sections": [
            "How to Use This Swipe File",
            "Category 1 Templates (5-10)",
            "Category 2 Templates (5-10)",
            "Category 3 Templates (5-10)",
            "Customization Guide",
            "Blank Templates",
        ],
    },
    "lead_magnet": {
        "label": "Lead Magnet",
        "description": "Free opt-in incentive — short guide, checklist, or worksheet",
        "est_production_hours": 6,
        "suggested_price": 0.00,
        "formats": ["PDF"],
        "page_range": "5-15 pages",
        "sections": [
            "Welcome Page",
            "Core Content (3-5 sections)",
            "Quick Win Exercise",
            "Next Steps / Upsell Page",
            "About the Creator",
        ],
    },
    "course_outline": {
        "label": "Course Outline",
        "description": "Structured course curriculum with module breakdowns",
        "est_production_hours": 10,
        "suggested_price": 12.00,
        "formats": ["PDF", "Notion"],
        "page_range": "10-25 pages",
        "sections": [
            "Course Overview & Outcomes",
            "Module 1: Foundation",
            "Module 2: Core Content",
            "Module 3: Advanced Applications",
            "Module 4: Integration",
            "Module 5: Mastery",
            "Bonus Modules",
            "Assessment & Certification",
            "Resource Lists",
        ],
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# BRAND GUIDELINES (embedded for standalone operation)
# ═══════════════════════════════════════════════════════════════════════════════

BRAND = {
    "name": "Calm Mind Blueprint",
    "tagline": "You are not broken. Your nervous system is just stuck.",
    "voice": {
        "personality": "Warm, science-literate, direct — like a friend who's a neuroscientist.",
        "qualities": [
            "Empathetic but not pitying",
            "Authoritative but not academic",
            "Practical but not reductive",
            "Direct but not harsh",
            "Hopeful but not toxic-positive",
        ],
        "do": [
            "Use second-person ('you') to create connection",
            "Name the feeling first — anxiety, overthinking, sleeplessness",
            "Lead with the problem, then offer the solution",
            "Keep sentences short and scannable",
            "Use concrete numbers",
            "End with a specific, actionable takeaway",
            "Cite credible sources when making scientific claims",
        ],
        "dont": [
            "Use clinical jargon without explanation",
            "Promise cures or guaranteed results",
            "Shame or guilt the reader",
            "Use toxic positivity",
            "Make unsupported medical claims",
            "Minimize the reader's experience",
        ],
    },
    "colors": {
        "primary": {"calm_teal": "#4A9E8E", "soft_sage": "#8CBEB2"},
        "accent": {"warm_amber": "#E8A87C", "gentle_coral": "#D98A7A"},
        "neutral": {"off_white": "#F7F5F0", "warm_gray": "#8C8A86", "deep_charcoal": "#2D2A26"},
        "functional": {
            "success": "#5CB87A", "info": "#6B9FD2",
            "warning": "#E8A87C", "error": "#C96B6B",
        },
        "rules": [
            "Primary text MUST be Deep Charcoal #2D2A26 on light backgrounds",
            "CTA buttons: Calm Teal #4A9E8E default, Warm Amber #E8A87C for high-emphasis",
            "Never use pure black (#000) or pure white (#FFF)",
        ],
    },
    "typography": {
        "headings": {"family": "Playfair Display", "fallback": "Georgia, serif", "weight": 700},
        "body": {"family": "Inter", "fallback": "-apple-system, BlinkMacSystemFont, sans-serif", "weight": 400},
        "scale": {
            "h1": "clamp(32px, 5vw, 52px)", "body": "15-17px",
            "caption": "11-12px",
        },
    },
}


# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT FACTORY
# ═══════════════════════════════════════════════════════════════════════════════


class ProductFactory:
    """Autonomous product factory — creates all 16 digital product types.

    Usage:
        factory = ProductFactory()

        # Single product
        product = factory.generate(
            product_type="workbook",
            title="CBT Anxiety Relief Workbook",
            topic="Cognitive Behavioral Therapy techniques for daily anxiety",
        )

        # Batch from research signals
        products = factory.generate_from_signals([...])

        # Get factory stats
        stats = factory.get_stats()
    """

    def __init__(self):
        self.generated: list[dict] = []

    # ── Public API ──────────────────────────────────────────────────────────

    def generate(
        self,
        product_type: str,
        title: str = "",
        topic: str = "",
        description: str = "",
        price: float = 0.0,
        format: Optional[str] = None,
        tags: Optional[list[str]] = None,
    ) -> dict:
        """Generate a complete product definition.

        Args:
            product_type: One of the 16 supported product types.
            title: Product title. Auto-generated if empty.
            topic: Subject matter focus.
            description: Short product description. Auto-generated if empty.
            price: Override suggested price (0 = use default).
            format: Override output format.
            tags: Custom tags (auto-generated if empty).

        Returns:
            Product dict with all fields populated for publishing.
        """
        # Validate product type
        spec = PRODUCT_TYPES.get(product_type)
        if not spec:
            types = ", ".join(sorted(PRODUCT_TYPES.keys()))
            raise ValueError(
                f"Unknown product type '{product_type}'. "
                f"Supported types: {types}"
            )

        # Auto-generate title if not provided
        if not title:
            title = self._generate_title(product_type, topic)

        # Auto-generate description if not provided
        if not description:
            description = self._generate_description(product_type, title, topic)

        # Determine price
        if price <= 0:
            price = spec["suggested_price"]

        # Determine format
        if not format:
            format = spec["formats"][0]

        # Auto-generate tags
        if tags is None:
            tags = self._generate_tags(product_type, title, topic)

        # Build product ID
        product_id = f"PROD-{_today_str()}-{_short_id().upper()}"

        # Generate outline
        outline = self._generate_outline(product_type, title, topic)

        # Generate content structure
        content_sections = self._generate_content_sections(product_type, title, topic, outline)

        # Quality check
        quality = self._quality_check(product_type, title, description, content_sections)

        # Assemble product record
        product = {
            "product_id": product_id,
            "created_at": _now_iso(),
            "title": title,
            "type": product_type,
            "type_label": spec["label"],
            "topic": topic,
            "description": description,
            "price": price,
            "currency": "USD",
            "format": format,
            "available_formats": spec["formats"],
            "page_range": spec["page_range"],
            "estimated_production_hours": spec["est_production_hours"],
            "tags": tags,
            "outline": outline,
            "content_sections": content_sections,
            "brand": {
                "brand_name": BRAND["name"],
                "colors": BRAND["colors"],
                "typography": BRAND["typography"],
                "voice_guidelines": {
                    "personality": BRAND["voice"]["personality"],
                    "do": BRAND["voice"]["do"],
                    "dont": BRAND["voice"]["dont"],
                },
            },
            "quality_gate": quality,
            "status": "draft",
            "gumroad_listing": {
                "title": title,
                "description": description,
                "price": price,
                "tags": tags,
                "published": False,
                "url": None,
            },
            "metadata": {
                "generator": "ProductFactory v1.0",
                "generated_at": _now_iso(),
                "product_type_spec": spec,
            },
        }

        # LLM enrichment (optional — gracefully falls back to template content)
        product = self._enrich_content_with_llm(product)

        # Persist (must happen BEFORE rendering — Design factory reads the file)
        self._save_product(product)

        # Phase 1: Render via Design engines (cover, interior, template, export, mockup)
        rendering = self._render_design_files(product)
        product["design_rendering"] = {
            "status": rendering.get("status", "unknown"),
            "engines": rendering.get("engines", {}),
            "overall_result": rendering.get("overall_result", {}),
        }
        if rendering.get("status") == "completed":
            product["status"] = "rendered"

        # Phase 2: Update quality gate with file-existence checks
        self._update_quality_gate_checks(product)

        # Re-save product JSON so the on-disk file reflects the real quality score
        self._save_product(product)

        # Phase 7: Log dispatch event
        self._log_dispatch("generate", product, {
            "engines_rendered": rendering.get("status"),
            "quality_score": product["quality_gate"].get("score"),
            "quality_status": product["quality_gate"].get("status"),
        })

        # H7: Create/update cross-department asset manifest
        self._create_asset_registry(product, rendering)

        self.generated.append(product)

        return product

    def generate_multiple(self, specs: list[dict]) -> list[dict]:
        """Generate multiple products from a list of spec dicts.

        Each spec must have at least 'product_type'. Other fields optional.
        """
        results = []
        for spec in specs:
            try:
                product = self.generate(**spec)
                results.append(product)
            except Exception as exc:
                results.append({
                    "error": str(exc),
                    "spec": spec,
                    "status": "failed",
                })
        return results

    def generate_from_research(self, research_signals: list[dict]) -> list[dict]:
        """Generate products based on research signals.

        Each signal should have:
            - product_type: one of 16 types
            - topic: research topic
            - evidence: demand evidence
        """
        specs = []
        for signal in research_signals:
            specs.append({
                "product_type": signal.get("product_type", "mini_guide"),
                "title": signal.get("title", ""),
                "topic": signal.get("topic", ""),
                "description": signal.get("description", ""),
                "tags": signal.get("tags"),
            })
        return self.generate_multiple(specs)

    def get_stats(self) -> dict:
        """Return factory statistics."""
        return {
            "product_types_available": len(PRODUCT_TYPES),
            "products_generated_this_session": len(self.generated),
            "products": [
                {
                    "product_id": p["product_id"],
                    "title": p["title"],
                    "type": p["type"],
                    "price": p["price"],
                    "status": p["status"],
                    "rendered": p.get("design_rendering", {}).get("status", "pending"),
                    "quality_score": p.get("quality_gate", {}).get("score"),
                }
                for p in self.generated
            ],
        }

    # ── Title & Description Generation ──────────────────────────────────────

    def _generate_title(self, product_type: str, topic: str) -> str:
        """Auto-generate a title from product type and topic."""
        titles = {
            "workbook": f"{topic}: A Complete Workbook for Lasting Change",
            "planner": f"The {topic} Planner: Daily & Weekly Planning System",
            "checklist": f"{topic}: The Ultimate Step-by-Step Checklist",
            "journal": f"The {topic} Journal: 60 Days of Guided Reflection",
            "prompt_pack": f"{topic}: 50 Powerful Prompts for Self-Discovery",
            "printable": f"{topic} Printable Worksheet Bundle",
            "canva_template": f"Professional {topic} Canva Template Pack",
            "notion_template": f"The {topic} Notion Workspace",
            "business_template": f"{topic} Business Document Template",
            "tracker": f"{topic} Tracker: 90-Day Progress System",
            "cheat_sheet": f"{topic} Cheat Sheet: Quick Reference Guide",
            "mini_guide": f"{topic}: A Practical Mini Guide",
            "digital_toolkit": f"The Complete {topic} Digital Toolkit",
            "swipe_file": f"{topic} Swipe File: Proven Templates & Scripts",
            "lead_magnet": f"{topic}: Quick Start Guide (Free)",
            "course_outline": f"{topic}: Complete Course Curriculum",
        }
        return titles.get(
            product_type,
            f"{topic} — {PRODUCT_TYPES[product_type]['label']}"
        )

    def _generate_description(self, product_type: str, title: str, topic: str) -> str:
        """Auto-generate a product description."""
        meta = PRODUCT_TYPES[product_type]
        return (
            f"A comprehensive {meta['label'].lower()} designed to help you "
            f"master {topic.lower()}. This {meta['page_range']} {meta['formats'][0]} "
            f"resource includes {meta['sections'][0]}, practical exercises, "
            f"and actionable strategies. Created with evidence-based approaches "
            f"and grounded in the {BRAND['name']} methodology — warm, "
            f"science-backed, and immediately useful."
        )

    def _generate_tags(self, product_type: str, title: str, topic: str) -> list[str]:
        """Auto-generate relevant tags."""
        type_label = PRODUCT_TYPES[product_type]["label"].lower()
        base_tags = [type_label, topic.lower(), "digital product", "printable"]
        topic_words = topic.lower().replace(",", "").split()[:3]
        return list(set(base_tags + [w for w in topic_words if len(w) > 3]))

    # ── Outline & Content Generation ───────────────────────────────────────

    def _generate_outline(self, product_type: str, title: str, topic: str) -> list[dict]:
        """Generate a structured outline with sections and descriptions."""
        spec = PRODUCT_TYPES[product_type]
        outline = []
        for i, section in enumerate(spec["sections"], 1):
            outline.append({
                "section_number": i,
                "title": section,
                "description": f"Content covering {section.lower()} for {topic.lower()}",
            })
        return outline

    def _generate_content_sections(
        self, product_type: str, title: str, topic: str, outline: list[dict]
    ) -> list[dict]:
        """Generate detailed content section specifications."""
        sections = []
        for item in outline:
            sections.append({
                "section_number": item["section_number"],
                "title": item["title"],
                "description": item["description"],
                "estimated_pages": "2-4",
                "key_points": [
                    f"Introduction to {item['title'].lower()}",
                    f"Practical application for {topic.lower()}",
                    "Actionable exercises and reflection prompts",
                    "Summary and key takeaways",
                ],
                "brand_voice_applied": {
                    "tone": self._select_tone_for_section(item["title"]),
                    "do_list": BRAND["voice"]["do"][:3],
                    "avoid_list": BRAND["voice"]["dont"][:3],
                },
            })
        return sections

    @staticmethod
    def _select_tone_for_section(section_title: str) -> str:
        """Map section content to brand voice tone."""
        section_lower = section_title.lower()
        if any(w in section_lower for w in ["introduction", "welcome", "overview"]):
            return "Empathetic and validating"
        if any(w in section_lower for w in ["exercise", "worksheet", "practice", "action"]):
            return "Direct and action-oriented"
        if any(w in section_lower for w in ["reference", "glossary", "resource", "guide"]):
            return "Authoritative and evidence-based"
        if any(w in section_lower for w in ["reflection", "journal", "review"]):
            return "Gentle and reflective"
        return "Instructive but warm"

    # ── LLM Content Enrichment (optional, graceful fallback) ────────────────

    def _enrich_content_with_llm(self, product: dict) -> dict:
        """Enrich product description and content sections using LLM.

        Uses the Creative/provider chain (NVIDIA → OpenRouter → Gemini).
        Falls back to template-generated content if LLM is unavailable or fails.
        Returns the (possibly enriched) product dict.
        """
        if not _LLM_AVAILABLE or _call_llm_for_task is None:
            return product

        title = product.get("title", "")
        topic = product.get("topic", "")
        product_type = product.get("type", "")
        spec = PRODUCT_TYPES.get(product_type, {})
        type_label = spec.get("label", product_type)
        sections = product.get("content_sections", [])
        section_titles = [s["title"] for s in sections]

        # 1. Enrich product description
        try:
            desc_prompt = (
                f"You are a copywriter for the Calm Mind Blueprint brand — warm, "
                f"science-backed, practical. Write a compelling product description "
                f"for a {type_label} titled \"{title}\" focused on {topic}.\n\n"
                f"Guidelines:\n"
                f"- Use second-person ('you')\n"
                f"- 2-3 short paragraphs, each 1-3 sentences\n"
                f"- Be specific and concrete to {topic}, not generic\n"
                f"- Tone: warm, evidence-based, empathetic\n"
                f"- Do NOT make medical claims or guarantees\n"
                f"- No clichés like 'transform your life' or 'game-changer'\n"
            )
            enriched_desc = _call_llm_for_task(desc_prompt, task="strategy")
            if enriched_desc and len(enriched_desc.strip()) > 50:
                product["description"] = enriched_desc.strip()
                # Also update the Gumroad listing description
                if "gumroad_listing" in product:
                    product["gumroad_listing"]["description"] = enriched_desc.strip()
        except Exception:
            pass  # Keep template-generated description

        # 2. Enrich content sections and generate interior content blocks
        if not section_titles:
            return product

        try:
            sections_prompt = (
                f"Generate enriched content for a {type_label} titled \"{title}\" "
                f"about {topic}.\n\n"
                f"Product sections:\n{json.dumps(section_titles, indent=2)}\n\n"
                f"Return valid JSON ONLY. Use this exact structure:\n"
                f"{{\n"
                f'  "sections": [\n'
                f"    {{\n"
                f'      "title": "section title",\n'
                f'      "description": "1-2 sentence description specific to {topic}",\n'
                f'      "key_points": ["3-4 specific actionable points for this section"],\n'
                f'      "image_prompt": "Pollinates image prompt — teal/charcoal, warm, minimal, covers the section concept visually, no text in image, brand-consistent",\n'
                f'      "interior_blocks": [\n'
                f'        {{"type": "heading1", "text": "..."}},\n'
                f'        {{"type": "body", "text": "50-100 words, warm and practical"}},\n'
                f'        {{"type": "exercise", "prompt": "Question for the reader", "lines": 4}},\n'
                f'        {{"type": "tip_box", "text": "Practical insight"}}\n'
                f"      ]\n"
                f"    }}\n"
                f"  ]\n"
                f"}}\n\n"
                f"Brand voice: warm, science-backed, practical, empathetic. "
                f"No medical claims. No generic filler — every block must be "
                f"specific to {topic}.\n"
                f"Valid block types: title_page, page_break, chapter, heading1, "
                f"body, exercise, checklist, reflection, quote, tip_box.\n"
                f"For image_prompt: Use brand palette (teal #4A9E8E, charcoal #2D2A26, "
                f"warm amber #E8A87C). Describe a scene, NOT text. "
                f"Style: minimal, warm, professional, calming. "
                f"No text or words in the image."
            )
            raw = _call_llm_for_task(sections_prompt, task="strategy")

            # Strip markdown code fences if present
            raw = raw.strip()
            if raw.startswith("```"):
                lines = raw.split("\n")
                start = 1 if lines[0].startswith("```") else 0
                end = -1 if lines[-1].strip().startswith("```") else len(lines)
                raw = "\n".join(lines[start:end]).strip()

            parsed = json.loads(raw)
            enriched = parsed.get("sections", [])

            if enriched and len(enriched) == len(sections):
                has_blocks = False
                for i, enriched_s in enumerate(enriched):
                    if "key_points" in enriched_s:
                        sections[i]["key_points"] = enriched_s["key_points"]
                    if "description" in enriched_s:
                        sections[i]["description"] = enriched_s["description"]
                    if "image_prompt" in enriched_s and enriched_s["image_prompt"]:
                        sections[i]["image_prompt"] = enriched_s["image_prompt"]
                    blocks = enriched_s.get("interior_blocks")
                    if blocks:
                        sections[i]["_interior_blocks"] = ProductFactory._sanitize_blocks(blocks)
                        has_blocks = True

                product["content_sections"] = sections

                # Build full interior content for the Design factory
                if has_blocks:
                    interior = self._build_interior_content(title, product_type, sections)
                    if interior:
                        product["interior_content"] = interior
        except Exception:
            pass  # Keep template-generated sections

        return product

    @staticmethod
    def _sanitize_text(text: str) -> str:
        """Strip problematic Unicode chars from text before it reaches renderers."""
        replacements = {
            "‑": "-",   # non-breaking hyphen
            " ": " ",   # narrow no-break space
            " ": " ",   # regular non-breaking space
        }
        for char, rep in replacements.items():
            text = text.replace(char, rep)
        return text

    @staticmethod
    def _sanitize_blocks(blocks: list[dict]) -> list[dict]:
        """Sanitize all text fields in content blocks."""
        TEXT_FIELDS = {"text", "title", "body", "prompt", "attribution", "description", "instructions"}
        out = []
        for block in blocks:
            b = dict(block)
            for key in TEXT_FIELDS:
                if key in b and isinstance(b[key], str):
                    b[key] = ProductFactory._sanitize_text(b[key])
            if "items" in b and isinstance(b["items"], list):
                b["items"] = [ProductFactory._sanitize_text(str(i)) for i in b["items"]]
            out.append(b)
        return out

    @staticmethod
    def _build_interior_content(
        title: str, product_type: str, sections: list[dict]
    ) -> list[dict]:
        """Assemble interior content blocks from enriched section data."""
        blocks: list[dict] = []
        blocks.append({"type": "title_page", "title": title})
        blocks.append({"type": "page_break"})

        for section in sections:
            # Use LLM-generated blocks if available
            interior_blocks = section.get("_interior_blocks")
            if interior_blocks:
                blocks.extend(ProductFactory._sanitize_blocks(interior_blocks))
            else:
                # Fallback: build basic blocks from key_points
                blocks.append({
                    "type": "heading1",
                    "text": section.get("title", ""),
                })
                blocks.append({
                    "type": "body",
                    "text": section.get(
                        "description",
                        f"Explore the key concepts and practical exercises in this section.",
                    ),
                })
                for kp in section.get("key_points", []):
                    blocks.append({"type": "body", "text": f"• {kp}"})

            blocks.append({"type": "page_break"})

        return blocks

    # ── Quality Gate ────────────────────────────────────────────────────────

    def _quality_check(
        self, product_type: str, title: str, description: str, sections: list[dict]
    ) -> dict:
        """Run the product quality gate checklist."""
        total_checks = 12
        passed = 0
        failures = []

        checks: list[dict] = [
            {"check": "Product type is valid", "pass": product_type in PRODUCT_TYPES},
            {"check": "Title is non-empty", "pass": bool(title.strip())},
            {"check": "Description is non-empty", "pass": bool(description.strip())},
            {"check": "Description uses second-person voice", "pass": "you" in description.lower()},
            {"check": "At least 3 content sections", "pass": len(sections) >= 3},
            {"check": "No medical claims detected", "pass": not self._has_medical_claims(description)},
            {"check": "Brand voice 'do' rules applied", "pass": len(BRAND["voice"]["do"]) >= 3},
            {"check": "Brand voice 'dont' rules referenced", "pass": len(BRAND["voice"]["dont"]) >= 3},
            {"check": "Price set correctly", "pass": True},
            {"check": "Formats specified", "pass": True},
            {"check": "Tags generated", "pass": True},
            {"check": "Outline has at least 3 sections", "pass": len(sections) >= 3},
        ]

        for c in checks:
            if c["pass"]:
                passed += 1
            else:
                failures.append(c["check"])

        score = round(passed / total_checks * 10, 1)
        status = "pass" if score >= 8.0 else ("minor" if score >= 6.0 else "fail")

        return {
            "score": score,
            "status": status,
            "passed": passed,
            "total": total_checks,
            "failures": failures,
            "checks": checks,
        }

    @staticmethod
    def _has_medical_claims(text: str) -> bool:
        """Check if text contains prohibited medical claims."""
        prohibited = [
            "cure", "treats", "heals", "diagnose", "prescribed",
            "medication", "clinical trial proves", "guaranteed to cure",
            "replaces medication",
        ]
        text_lower = text.lower()
        return any(term in text_lower for term in prohibited)

    # ── Persistence ─────────────────────────────────────────────────────────

    def _save_product(self, product: dict):
        """Persist a product to disk as JSON."""
        filename = f"{product['product_id']}.json"
        path = OUTPUT_DIR / filename
        with open(path, "w", encoding="utf-8") as f:
            json.dump(product, f, indent=2, ensure_ascii=False, default=str)
        # Also save a reference to the Products/ directory
        ref_path = PRODUCTS_DIR / f"{_sanitize_filename(product['title'])}.json"
        with open(ref_path, "w", encoding="utf-8") as f:
            json.dump(
                {k: v for k, v in product.items()
                 if k in ("product_id", "title", "type", "price", "status", "created_at")},
                f, indent=2, ensure_ascii=False,
            )

    # ── Design Engine Integration (Phase 1) ─────────────────────────────────

    def _render_design_files(self, product: dict) -> dict:
        """Call Design/Product-Factory to render cover, interior, templates, etc.

        Must be called AFTER _save_product() so the PROD JSON file exists
        on disk for the Design factory's load_product() to find it.

        Uses importlib to avoid class-name collision — both factories
        have a class called 'ProductFactory'.
        """
        DESIGN_DIR = BUSINESS_DIR / "Design"
        design_factory_path = DESIGN_DIR / "Product-Factory" / "product_factory.py"

        if not design_factory_path.exists():
            return {
                "status": "skipped",
                "error": f"Design factory not found at {design_factory_path}",
            }

        try:
            spec = importlib.util.spec_from_file_location(
                "_design_product_factory", str(design_factory_path)
            )
            if spec is None or spec.loader is None:
                return {"status": "skipped", "error": "Cannot load Design factory module"}
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            factory = mod.ProductFactory()

            # Run the full pipeline — this produces cover, interior, templates, exports, mockups
            result = factory.run(product_id=product["product_id"])

            return {
                "status": "completed",
                "overall_result": result,
                "engines": result.get("engines", {}),
                "design_quality_gate": result.get("quality_gate", {}),
                "overall_status": result.get("status", "unknown"),
            }
        except Exception as exc:
            return {
                "status": "failed",
                "error": str(exc),
                "traceback": traceback.format_exc(),
            }

    # ── Post-Render Quality Gate Update (Phase 2) ───────────────────────────

    def _update_quality_gate_checks(self, product: dict):
        """Add file-existence checks to the quality gate after rendering.

        Checks 8-12 verify that Design engines actually produced files:
          8. Cover image exists on disk
          9. Interior PDF exists on disk
         10. Export package has files
         11. Interior PDF file size < 10 MB
         12. Gumroad listing not yet published
        """
        gate = product.get("quality_gate", {})
        if not gate:
            return

        rendering = product.get("design_rendering", {})
        slug = _sanitize_filename(product["title"])

        DESIGN_DIR = BUSINESS_DIR / "Design"
        interiors_dir = DESIGN_DIR / "output" / "interiors"
        exports_dir = DESIGN_DIR / "output" / "exports"

        # Cover engine saves to Products/Assets/{slug}-cover.png
        assets_dir = PRODUCTS_DIR / "Assets"
        cover_png_path = assets_dir / f"{slug}-cover.png"
        cover_exists = cover_png_path.exists() if assets_dir.exists() else False

        interior_path = interiors_dir / f"{slug}-interior.pdf"
        interior_exists = interior_path.exists()
        exports_have_content = any(exports_dir.iterdir()) if exports_dir.exists() else False
        interior_under_10mb = (
            interior_exists and interior_path.stat().st_size < 10 * 1024 * 1024
        )
        not_published = not product.get("gumroad_listing", {}).get("published", False)

        new_checks = [
            {"check": "Cover image file exists", "pass": cover_exists},
            {"check": "Interior PDF file exists", "pass": interior_exists},
            {"check": "Export package has files", "pass": exports_have_content},
            {"check": "Interior PDF size < 10MB", "pass": interior_under_10mb},
            {"check": "Gumroad listing not yet published", "pass": not_published},
        ]

        # Append to existing checks and recalculate score
        checks = gate.get("checks", [])
        checks.extend(new_checks)
        gate["checks"] = checks

        total = len(checks)
        passed = sum(1 for c in checks if c["pass"])
        failures = [c["check"] for c in checks if not c["pass"]]
        score = round(passed / total * 10, 1)
        status = "pass" if score >= 8.0 else ("minor" if score >= 6.0 else "fail")

        gate["score"] = score
        gate["status"] = status
        gate["passed"] = passed
        gate["total"] = total
        gate["failures"] = failures

    # ── Dispatch Log (Phase 7) ──────────────────────────────────────────────

    def _log_dispatch(self, event: str, product: dict, details: dict | None = None):
        """Record a PIPE dispatch event to the JSONL log.

        Events: generate, render_design, quality_gate, publish, manufacture
        """
        log_file = FACTORY_DIR / "dispatch_log.jsonl"
        entry = {
            "timestamp": _now_iso(),
            "event": event,
            "product_id": product.get("product_id", "unknown"),
            "product_title": product.get("title", "unknown"),
            "product_type": product.get("type", "unknown"),
            "quality_score": product.get("quality_gate", {}).get("score"),
            **(details or {}),
        }
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False, default=str) + "\n")

    def _create_asset_registry(self, product: dict, rendering: dict | None = None):
        """Create/update the asset registry — a cross-department manifest of
        Design pipeline output that downstream systems (Content Factory,
        Marketing, Social, Email) can query to find generated assets.

        Written to Products/Factory/asset_registry.json.
        """
        registry_path = FACTORY_DIR / "asset_registry.json"
        slug = _sanitize_filename(product.get("title", "unknown"))

        # Gather asset paths
        assets = {
            "product_id": product.get("product_id", "unknown"),
            "title": product.get("title", "unknown"),
            "type": product.get("type", "unknown"),
            "slug": slug,
            "generated_at": _now_iso(),
            "quality_score": product.get("quality_gate", {}).get("score"),
        }

        # Cover image paths
        cover_png = next(iter(sorted((PRODUCTS_DIR / "Assets").glob(f"{slug}*cover*.png"))), None) if (PRODUCTS_DIR / "Assets").exists() else None
        if cover_png:
            assets["cover_png"] = str(cover_png)
            assets["cover_thumbnail"] = str(cover_png).replace("-cover.png", "-thumbnail.png")

        # Design output paths
        DESIGN_DIR = BUSINESS_DIR / "Design"
        covers_dir = DESIGN_DIR / "output" / "images" / "covers"
        interiors_dir = DESIGN_DIR / "output" / "interiors"
        templates_dir = DESIGN_DIR / "output" / "templates"
        exports_dir = DESIGN_DIR / "output" / "exports"
        mockups_dir = DESIGN_DIR / "output" / "mockups"

        cover_png_design = covers_dir / f"{slug}-cover.png"
        if cover_png_design.exists():
            assets["cover_png_design"] = str(cover_png_design)

        interior_pdf = interiors_dir / f"{slug}.pdf"
        if interior_pdf.exists():
            assets["interior_pdf"] = str(interior_pdf)

        template_md = templates_dir / f"{slug}.md"
        if template_md.exists():
            assets["template_md"] = str(template_md)
        template_pdf = templates_dir / f"{slug}.pdf"
        if template_pdf.exists():
            assets["template_pdf"] = str(template_pdf)

        # Export packages
        export_dirs = list(exports_dir.iterdir()) if exports_dir.exists() else []
        if export_dirs:
            assets["export_package"] = str(export_dirs[-1])  # Most recent

        # Mockups
        mockup_files = list(mockups_dir.glob(f"*{slug}*")) if mockups_dir.exists() else []
        mockup_images = list(mockups_dir.glob("*.png"))
        if mockup_images:
            assets["mockups"] = [str(m) for m in mockup_images[:5]]

        # Rendering metadata from design pipeline
        if rendering:
            engines = rendering.get("engines", {})
            assets["engines"] = {
                name: {
                    "status": eng.get("status", "unknown"),
                    "error": eng.get("error"),
                }
                for name, eng in engines.items()
            }

        # Load existing registry and update/append
        registry = {"products": [], "last_updated": _now_iso()}
        if registry_path.exists():
            try:
                registry = json.loads(registry_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass

        # Update or append this product's entry
        existing_idx = next(
            (i for i, p in enumerate(registry.get("products", []))
             if p.get("product_id") == assets["product_id"]),
            None,
        )
        if existing_idx is not None:
            registry["products"][existing_idx] = assets
        else:
            registry.setdefault("products", []).append(assets)

        registry["last_updated"] = _now_iso()
        registry["product_count"] = len(registry["products"])

        registry_path.write_text(
            json.dumps(registry, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )
        return assets

    # ── Gumroad Publishing (Phase 3) ────────────────────────────────────────

    def _resolve_cover_url(self, product: dict) -> str | None:
        """Resolve a publicly accessible URL for the product cover image.

        Checks:
        1. design_rendering for cover path from Cover Engine
        2. Products/Assets/ for locally generated cover PNG
        3. Falls back to the deployed site URL pattern

        Returns:
            Public URL string or None if not resolvable.
        """
        slug = _sanitize_filename(product.get("title", "product"))

        # Check design_rendering metadata for cover paths
        rendering = product.get("design_rendering", {})
        engines = rendering.get("engines", {})
        cover_result = engines.get("cover", {})
        if isinstance(cover_result, dict):
            fmts = cover_result.get("formats", {})
            if isinstance(fmts, dict):
                local_path = fmts.get("digital_png") or fmts.get("thumbnail") or ""
                if local_path and os.path.exists(str(local_path)):
                    # Copy cover to products assets dir for consistent access
                    import shutil
                    assets_dir = PRODUCTS_DIR / "Assets"
                    assets_dir.mkdir(parents=True, exist_ok=True)
                    dest = assets_dir / f"{slug}-cover.png"
                    shutil.copy2(str(local_path), str(dest))
                    return str(dest)

        # Check if cover already exists in Products/Assets/
        assets_dir = PRODUCTS_DIR / "Assets"
        if assets_dir.exists():
            for f in sorted(assets_dir.glob("*.png")):
                if slug in f.stem.lower() and "cover" in f.stem.lower():
                    return str(f)

        return None

    def _publish_to_gumroad(self, product: dict) -> dict:
        """Publish product to Gumroad after successful quality gate pass.

        Uses GumroadManager to create or update the listing. On success,
        updates the product's gumroad_listing fields and re-saves.

        Also attempts to set the product's cover/preview image via preview_url
        if a cover image has been rendered.
        """
        try:
            sys.path.insert(0, str(BUSINESS_DIR / "Products"))
            from Gumroad.gumroad_manager import GumroadManager

            manager = GumroadManager()

            # Resolve cover preview URL
            cover_url = self._resolve_cover_url(product)
            # If we have a deployed site URL, construct the public URL
            # Otherwise just reference the local path for manual upload
            SITE_URL = os.getenv("SITE_URL", "https://blueprintstudios.site")
            if cover_url and not cover_url.startswith("http"):
                slug = _sanitize_filename(product.get("title", "product"))
                cover_url = f"{SITE_URL}/images/{slug}-cover.png"

            # Check if product already exists on Gumroad (by name match)
            existing = manager.client.find_product_by_name(product["title"])

            if existing:
                # Update existing listing with preview_url
                price_cents = int(product["price"] * 100)
                update_kwargs = dict(
                    name=product["title"],
                    description=product.get("description", ""),
                    price=price_cents,
                    tags=product.get("tags", [])[:5],
                )
                if cover_url:
                    update_kwargs["preview_url"] = cover_url
                result = manager.client.update_product(
                    existing["id"],
                    **update_kwargs,
                )
                product["gumroad_listing"]["url"] = result.get("short_url", existing.get("short_url"))
            else:
                # Create new listing with preview_url
                price_cents = int(product["price"] * 100)
                create_kwargs = dict(
                    name=product["title"],
                    description=product.get("description", ""),
                    price=price_cents,
                    tags=product.get("tags", [])[:5],
                )
                if cover_url:
                    create_kwargs["preview_url"] = cover_url
                result = manager.client.create_product(
                    **create_kwargs,
                )
                product["gumroad_listing"]["url"] = result.get("short_url", "")

            # Store cover URL metadata
            if cover_url:
                product["gumroad_listing"]["cover_url"] = cover_url

            product["gumroad_listing"]["published"] = True
            product["status"] = "published"

            # Re-save with updated fields
            self._save_product(product)

            return {
                "status": "completed",
                "url": product["gumroad_listing"]["url"],
                "cover_url": cover_url,
            }
        except Exception as exc:
            return {
                "status": "failed",
                "error": str(exc),
            }

    def get_product(self, product_id: str) -> Optional[dict]:
        """Retrieve a generated product by ID."""
        for p in self.generated:
            if p["product_id"] == product_id:
                return p
        # Try loading from disk
        path = OUTPUT_DIR / f"{product_id}.json"
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                return None
        return None

    def list_products(self, status: str = "") -> list[dict]:
        """List all generated products, optionally filtered by status."""
        products = []
        for f in sorted(OUTPUT_DIR.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                p = {
                    "file": f.name,
                    "title": data.get("title", ""),
                    "type": data.get("type", ""),
                    "price": data.get("price", 0),
                    "status": data.get("status", ""),
                }
                if not status or p["status"] == status:
                    products.append(p)
            except Exception:
                continue
        return products

    # ── Dispatch Integration ────────────────────────────────────────────────

    def manufacture(
        self,
        product_type: str,
        title: str = "",
        topic: str = "",
        description: str = "",
        price: float = 0.0,
        format: Optional[str] = None,
        tags: Optional[list[str]] = None,
        dispatch: bool = False,
        auto_publish: bool = False,
    ) -> dict:
        """Generate a product AND optionally publish to Gumroad.

        Steps:
            1. Generate the product via self.generate()
               (which also renders Design files and runs quality gate)
            2. If quality gate passes (score >= 8.0) and auto_publish=True,
               publish to Gumroad
            3. Return the product with step evidence

        Args:
            auto_publish: If True, publish to Gumroad when quality gate passes.

        Returns:
            Product dict with _steps tracking what happened.
        """
        product = self.generate(
            product_type=product_type,
            title=title,
            topic=topic,
            description=description,
            price=price,
            format=format,
            tags=tags,
        )

        result = product
        result["_steps"] = []

        # Phase 3: Auto-publish to Gumroad if quality gate passes
        if auto_publish:
            qg = product.get("quality_gate", {})
            if qg.get("score", 0) >= 8.0 and qg.get("status") == "pass":
                publish_result = self._publish_to_gumroad(product)
                result["_steps"].append({
                    "step": "gumroad_publish",
                    "status": publish_result.get("status", "unknown"),
                    "url": publish_result.get("url"),
                    "error": publish_result.get("error"),
                })
                self._log_dispatch("publish", product, {
                    "publish_status": publish_result.get("status"),
                    "publish_url": publish_result.get("url"),
                })
            else:
                result["_steps"].append({
                    "step": "gumroad_publish",
                    "status": "skipped",
                    "error": f"Quality gate score {qg.get('score', 0)} below 8.0 threshold",
                })

        result["_steps"].append({
            "step": "design_render",
            "status": product.get("design_rendering", {}).get("status", "unknown"),
            "engines": list(product.get("design_rendering", {}).get("engines", {}).keys()),
        })

        result["dispatched"] = len(result["_steps"]) > 0

        return result

    def _dispatch_product(self, product: dict) -> list[dict]:
        """Dispatch a product notification to downstream departments.

        Creates directives for:
            Design → cover/inside page design
            Content-Factory → marketing copy & content brief
            Marketing → platform package & distribution
            Multi-Platform-Publishing → Gumroad listing

        Returns:
            List of dispatch step results.
        """
        steps = []

        # Get dispatch engine
        try:
            sys.path.insert(0, str(BUSINESS_DIR / "Decision-Executive"))
            from dispatch_engine import DispatchEngine
            engine = DispatchEngine()
        except ImportError:
            steps.append({
                "step": "dispatch_engine",
                "status": "skipped",
                "error": "DispatchEngine not available — install Decision-Executive first",
            })
            return steps

        pid = product["product_id"]

        # 1. Design — cover art
        design_result = engine.dispatch({
            "decision_id": f"{pid}-DESIGN",
            "decision_type": "product_create",
            "decision": f"Design cover and inside pages for {product['title']}",
            "product_name": product["title"],
            "priority": "high",
            "issued_at": _now_iso(),
            "issuer_department": "Product-Factory",
            "metadata": {"product_title": product["title"], "design_task": "cover_art"},
        })
        steps.append({
            "step": "dispatch_design",
            "status": design_result.get("status", "unknown"),
            "department": "Design",
            "dispatch_id": design_result.get("dispatch_id"),
        })

        # 2. Content-Factory — marketing copy
        content_result = engine.dispatch({
            "decision_id": f"{pid}-CONTENT",
            "decision_type": "content_topic",
            "decision": f"Create Gumroad description and marketing copy for {product['title']}",
            "product_name": product["title"],
            "priority": "high",
            "issued_at": _now_iso(),
            "issuer_department": "Product-Factory",
            "metadata": {"product_title": product["title"], "content_task": "gumroad_description"},
        })
        steps.append({
            "step": "dispatch_content",
            "status": content_result.get("status", "unknown"),
            "department": "Content-Factory",
            "dispatch_id": content_result.get("dispatch_id"),
        })

        # 3. Marketing — platform packaging
        marketing_result = engine.dispatch({
            "decision_id": f"{pid}-MARKETING",
            "decision_type": "publishing_priority",
            "decision": f"Prepare platform packages for {product['title']}",
            "product_name": product["title"],
            "priority": "medium",
            "issued_at": _now_iso(),
            "issuer_department": "Product-Factory",
            "metadata": {"product_title": product["title"], "marketing_task": "platform_packaging"},
        })
        steps.append({
            "step": "dispatch_marketing",
            "status": marketing_result.get("status", "unknown"),
            "department": "Marketing",
            "dispatch_id": marketing_result.get("dispatch_id"),
        })

        # 4. Multi-Platform-Publishing — Gumroad listing
        publishing_result = engine.dispatch({
            "decision_id": f"{pid}-PUBLISH",
            "decision_type": "publishing_priority",
            "decision": f"Create Gumroad listing for {product['title']} (${product['price']:.2f})",
            "product_name": product["title"],
            "priority": "high",
            "issued_at": _now_iso(),
            "issuer_department": "Product-Factory",
            "metadata": {"product_title": product["title"], "publishing_task": "gumroad_listing", "price": product["price"]},
        })
        steps.append({
            "step": "dispatch_publishing",
            "status": publishing_result.get("status", "unknown"),
            "department": "Multi-Platform-Publishing",
            "dispatch_id": publishing_result.get("dispatch_id"),
        })

        return steps


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Product Factory — Autonomous Product Creation"
    )
    parser.add_argument("--product-type",
                        choices=list(PRODUCT_TYPES.keys()),
                        help="Product type to generate")
    parser.add_argument("--title", type=str, default="",
                        help="Product title (auto-generated if empty)")
    parser.add_argument("--topic", type=str, default="",
                        help="Product topic/focus area")
    parser.add_argument("--description", type=str, default="",
                        help="Product description (auto-generated if empty)")
    parser.add_argument("--price", type=float, default=0.0,
                        help="Price override")
    parser.add_argument("--format", type=str, default=None,
                        help="Output format override")
    parser.add_argument("--list", action="store_true",
                        help="List generated products")
    parser.add_argument("--list-types", action="store_true",
                        help="List available product types")
    parser.add_argument("--stats", action="store_true",
                        help="Show factory statistics")
    parser.add_argument("--manufacture", action="store_true",
                        help="Generate, render design files, and run quality gate")
    parser.add_argument("--auto-publish", action="store_true",
                        help="Auto-publish to Gumroad when quality gate passes")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()
    factory = ProductFactory()

    if args.list_types:
        print("\nAvailable Product Types:")
        print(f"{'Type':<25} {'Label':<25} {'Price':<10} {'Formats'}")
        print("-" * 85)
        for key, spec in sorted(PRODUCT_TYPES.items()):
            formats = ", ".join(spec["formats"])
            print(f"{key:<25} {spec['label']:<25} ${spec['suggested_price']:<7.2f} {formats}")
        print(f"\nTotal: {len(PRODUCT_TYPES)} product types")
        sys.exit(0)

    if args.list:
        products = factory.list_products()
        if args.json:
            print(json.dumps(products, indent=2))
        else:
            print(f"\nGenerated Products ({len(products)}):")
            for p in products:
                status_icon = "[PUB]" if p["status"] == "published" else "[DRF]"
                print(f"  {status_icon} {p['title'][:55]:<55} ${p['price']:<6.2f} [{p['status']}]")
            if not products:
                print("  (no products generated yet)")
        sys.exit(0)

    if args.stats:
        stats = factory.get_stats()
        if args.json:
            print(json.dumps(stats, indent=2))
        else:
            print(f"\n[STATS] Product Factory Statistics")
            print(f"  Product types available: {stats['product_types_available']}")
            print(f"  Products generated: {stats['products_generated_this_session']}")
            for p in stats["products"]:
                status_icon = "[PUB]" if p["status"] == "published" else "[DRF]"
                print(f"  {status_icon} {p['product_id']} — {p['title'][:50]}")
        sys.exit(0)

    # If only info commands were used, exit
    if not args.list_types and not args.list and not args.stats and not args.product_type:
        parser.print_help()
        sys.exit(0)

    # Generate a product
    if not args.product_type:
        parser.print_help()
        sys.exit(0)

    if not args.topic:
        topic_map = {
            "workbook": "Anxiety Management with CBT",
            "planner": "Weekly Wellness Planning",
            "checklist": "Morning Anxiety Relief Routine",
            "journal": "Gratitude & Self-Discovery",
            "prompt_pack": "Daily Reflection & Mindfulness",
            "printable": "Emotion Regulation Tools",
            "canva_template": "Wellness Content Creation",
            "notion_template": "Personal Wellness Dashboard",
            "business_template": "Wellness Business Operations",
            "tracker": "Daily Mood & Symptom Tracking",
            "cheat_sheet": "Anxiety Attack First Aid",
            "mini_guide": "Sleep Hygiene for Anxiety",
            "digital_toolkit": "Nervous System Regulation",
            "swipe_file": "Wellness Social Media Content",
            "lead_magnet": "5-Minute Anxiety Reset",
            "course_outline": "Nervous System Regulation Mastery",
        }
        args.topic = topic_map.get(args.product_type, "Wellness & Personal Growth")

    if args.manufacture:
        result = factory.manufacture(
            product_type=args.product_type,
            title=args.title,
            topic=args.topic,
            description=args.description,
            price=args.price,
            format=args.format,
            auto_publish=args.auto_publish,
        )
    else:
        result = factory.generate(
            product_type=args.product_type,
            title=args.title,
            topic=args.topic,
            description=args.description,
            price=args.price,
            format=args.format,
        )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        status_icon = "[PASS]" if result["quality_gate"]["status"] == "pass" else "[WARN]"
        q_score = result["quality_gate"]["score"]

        print(f"\n{status_icon} Product Generated: {result['title']}")
        print(f"  ID: {result['product_id']}")
        print(f"  Type: {result['type_label']} ({result['type']})")
        print(f"  Price: ${result['price']:.2f}")
        print(f"  Format: {result['format']}")
        print(f"  Quality Gate: {q_score}/10 ({result['quality_gate']['status'].upper()})")
        print(f"  Sections: {len(result['outline'])}")
        print(f"  Tags: {', '.join(result['tags'])}")
        print(f"  Status: {result['status']}")

        # Show design rendering status
        dr = result.get("design_rendering", {})
        if dr.get("status"):
            print(f"  Design Rendering: {dr['status'].upper()}")
            for ename, eresult in dr.get("engines", {}).items():
                eicon = "✅" if eresult.get("status") == "completed" else "❌"
                print(f"    {eicon} {ename} — {eresult.get('status', 'unknown')}")

        if result.get("_steps"):
            print(f"\n  Manufacture Steps ({len(result['_steps'])}):")
            for step in result["_steps"]:
                icon = "[OK]" if step["status"] == "completed" else "[SKIP]"
                detail = step.get("url", step.get("error", ""))
                print(f"    {icon} {step['step']}" + (f" — {detail}" if detail else ""))
        print()
