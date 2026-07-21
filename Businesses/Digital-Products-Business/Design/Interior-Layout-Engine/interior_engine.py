#!/usr/bin/env python3
"""Interior Layout Engine — multi-page product interior generator.

Converts structured content blocks into professionally designed,
brand-consistent multi-page interiors. Supports ebooks, workbooks,
guides, journals, planners, checklists, and more.

Usage:
    from interior_engine import InteriorLayoutEngine

    engine = InteriorLayoutEngine()

    # Generate a workbook interior
    result = engine.generate(
        product_type="workbook",
        title="The CBT Anxiety Relief Workbook",
        subtitle="Evidence-based techniques for daily calm",
        author="Calm Mind Blueprint",
        content=CONTENT_BLOCKS,  # list of dicts
    )

    # Engine saves PDF + DOCX automatically
    # Returns paths to generated files
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# ── Paths ──────────────────────────────────────────────────────────────────────

DESIGN_DIR = Path(__file__).resolve().parent.parent
BUSINESS_DIR = DESIGN_DIR.parent
BRAND_STYLE_PATH = DESIGN_DIR / "brand_style.json"
INTERIORS_DIR = DESIGN_DIR / "output" / "interiors"
EXPORTS_DIR = DESIGN_DIR / "output" / "exports"

for d in [INTERIORS_DIR, EXPORTS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Helpers ─────────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def _slugify(text: str) -> str:
    return text.lower().replace(" ", "-").replace(":", "").replace("--", "-")[:80]

def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:8]


def load_brand_style() -> dict:
    """Load brand_style.json and return colors + typography."""
    if not BRAND_STYLE_PATH.exists():
        return _default_brand()
    try:
        data = json.loads(BRAND_STYLE_PATH.read_text(encoding="utf-8"))
        vi = data.get("visual_identity", {})
        return {
            "colors": vi.get("color_palette", {}),
            "typography": vi.get("typography", {}),
        }
    except Exception:
        return _default_brand()


def _default_brand() -> dict:
    """Fallback brand if brand_style.json can't be loaded."""
    return {
        "colors": {
            "primary": {"calm_teal": "#4A9E8E", "soft_sage": "#8CBEB2"},
            "accent": {"warm_amber": "#E8A87C", "gentle_coral": "#D98A7A"},
            "neutral": {"off_white": "#F7F5F0", "warm_gray": "#8C8A86", "deep_charcoal": "#2D2A26"},
        },
        "typography": {
            "headings": {"family": "Playfair Display", "weight": "700"},
            "body": {"family": "Inter", "weight": "400"},
        },
    }


# ═══════════════════════════════════════════════════════════════════════════════
# CONTENT BLOCK VALIDATION
# ═══════════════════════════════════════════════════════════════════════════════

VALID_BLOCK_TYPES = {
    "title_page", "chapter", "heading1", "heading2", "heading3",
    "body", "body_indent", "quote", "tip", "tip_box", "note", "warning",
    "exercise", "worksheet", "reflection",
    "checklist", "tracker_table",
    "table", "bulleted_list", "numbered_list",
    "divider", "page_break", "spacer",
    "toc_entry", "image_placeholder",
}

REQUIRED_FIELDS = {
    "title_page": ["title"],
    "chapter": ["title", "body"],
    "heading1": ["text"], "heading2": ["text"], "heading3": ["text"],
    "body": ["text"], "body_indent": ["text"],
    "quote": ["text", "attribution"],
    "exercise": ["prompt"],
    "worksheet": ["prompt", "lines"],
    "reflection": ["prompt"],
    "checklist": ["items"],
    "tracker_table": ["headers", "rows"],
    "table": ["headers", "rows"],
    "bulleted_list": ["items"],
    "numbered_list": ["items"],
    "toc_entry": ["label", "level"],
}


def validate_content(content: list[dict]) -> list[str]:
    """Validate content blocks. Returns list of error messages (empty = valid)."""
    errors = []
    for i, block in enumerate(content):
        bt = block.get("type", "")
        if bt not in VALID_BLOCK_TYPES:
            errors.append(f"Block {i}: unknown type '{bt}'")
            continue
        required = REQUIRED_FIELDS.get(bt, [])
        for field in required:
            if field not in block:
                errors.append(f"Block {i} ({bt}): missing required field '{field}'")
    return errors


# ═══════════════════════════════════════════════════════════════════════════════
# LAYOUT PRESETS PER PRODUCT TYPE
# ═══════════════════════════════════════════════════════════════════════════════

LAYOUT_PRESETS = {
    "ebook": {
        "page_size": "A4",
        "margins_mm": {"top": 20, "bottom": 20, "left": 22, "right": 22},
        "body_font_size": 11,
        "heading1_size": 24,
        "heading2_size": 16,
        "heading3_size": 13,
        "line_spacing": 1.35,
        "page_numbers": True,
        "chapter_start_odd": False,
        "features": ["toc", "headers", "footers"],
    },
    "workbook": {
        "page_size": "A4",
        "margins_mm": {"top": 18, "bottom": 20, "left": 20, "right": 20},
        "body_font_size": 10.5,
        "heading1_size": 22,
        "heading2_size": 15,
        "heading3_size": 12.5,
        "line_spacing": 1.3,
        "page_numbers": True,
        "chapter_start_odd": False,
        "features": ["toc", "headers", "footers", "exercise_spaces", "worksheet_rules"],
    },
    "guide": {
        "page_size": "A4",
        "margins_mm": {"top": 18, "bottom": 18, "left": 20, "right": 20},
        "body_font_size": 10.5,
        "heading1_size": 22,
        "heading2_size": 15,
        "heading3_size": 12.5,
        "line_spacing": 1.3,
        "page_numbers": True,
        "chapter_start_odd": False,
        "features": ["toc", "headers", "footers", "tip_boxes", "numbered_steps"],
    },
    "planner": {
        "page_size": "A4",
        "margins_mm": {"top": 15, "bottom": 15, "left": 15, "right": 15},
        "body_font_size": 10,
        "heading1_size": 20,
        "heading2_size": 14,
        "heading3_size": 12,
        "line_spacing": 1.2,
        "page_numbers": True,
        "chapter_start_odd": False,
        "features": ["grid_layouts", "tables", "headers", "footers"],
    },
    "journal": {
        "page_size": "A4",
        "margins_mm": {"top": 20, "bottom": 20, "left": 22, "right": 22},
        "body_font_size": 11,
        "heading1_size": 22,
        "heading2_size": 15,
        "heading3_size": 12.5,
        "line_spacing": 1.3,
        "page_numbers": True,
        "chapter_start_odd": False,
        "features": ["headers", "footers", "date_entries", "prompt_spaces"],
    },
    "checklist": {
        "page_size": "A4",
        "margins_mm": {"top": 15, "bottom": 15, "left": 18, "right": 18},
        "body_font_size": 10,
        "heading1_size": 20,
        "heading2_size": 14,
        "heading3_size": 12,
        "line_spacing": 1.15,
        "page_numbers": False,
        "chapter_start_odd": False,
        "features": ["checkboxes", "categories"],
    },
    "tracker": {
        "page_size": "A4",
        "margins_mm": {"top": 15, "bottom": 15, "left": 15, "right": 15},
        "body_font_size": 9.5,
        "heading1_size": 18,
        "heading2_size": 13,
        "heading3_size": 11,
        "line_spacing": 1.1,
        "page_numbers": True,
        "chapter_start_odd": False,
        "features": ["tables", "grids", "tracker_cells"],
    },
}

# Default for any unlisted product type
DEFAULT_LAYOUT = LAYOUT_PRESETS["ebook"]


# ═══════════════════════════════════════════════════════════════════════════════
# INTERIOR LAYOUT ENGINE
# ═══════════════════════════════════════════════════════════════════════════════


class InteriorLayoutEngine:
    """Generates professionally designed multi-page product interiors.

    Produces PDF (digital), DOCX (editable), and Markdown (source)
    versions of the same content, all styled consistently with the
    brand identity.
    """

    def __init__(self):
        self.brand = load_brand_style()
        self.generated = []

    # ── Public API ──────────────────────────────────────────────────────────

    def generate(
        self,
        product_type: str,
        title: str,
        subtitle: str = "",
        author: str = "Calm Mind Blueprint",
        content: Optional[list[dict]] = None,
        auto_validate: bool = True,
    ) -> dict:
        """Generate a full multi-page product interior.

        Args:
            product_type: Type of product (ebook, workbook, guide, planner, etc.)
            title: Product title.
            subtitle: Optional subtitle.
            author: Author name.
            content: List of content blocks. If None, generates a template structure.
            auto_validate: Validate content blocks before generation.

        Returns:
            Dict with paths to generated files and metadata.
        """
        slug = _slugify(title)

        # Load layout preset
        preset = LAYOUT_PRESETS.get(product_type, DEFAULT_LAYOUT)

        # Generate content structure if not provided
        if content is None:
            content = self._generate_template_content(product_type, title)

        # Validate
        if auto_validate:
            errors = validate_content(content)
            if errors:
                return {
                    "status": "validation_error",
                    "errors": errors,
                    "title": title,
                    "product_type": product_type,
                }

        # Generate each format
        pdf_path = self._render_pdf(product_type, title, subtitle, author, content, preset, slug)
        docx_path = self._render_docx(product_type, title, subtitle, author, content, slug)
        md_path = self._render_markdown(title, subtitle, author, content, slug)

        result = {
            "status": "completed",
            "title": title,
            "product_type": product_type,
            "generated_at": _now_iso(),
            "formats": {
                "pdf": str(pdf_path),
                "docx": str(docx_path),
                "markdown": str(md_path),
            },
            "page_count": self._last_page_count,
        }
        self.generated.append(result)
        return result

    # ── Template Content Generator ─────────────────────────────────────────

    def _generate_template_content(self, product_type: str, title: str) -> list[dict]:
        """Generate placeholder content structure for a product type."""
        templates = {
            "ebook": [
                {"type": "title_page", "title": title},
                {"type": "page_break"},
                {"type": "chapter", "title": "Introduction", "body": "Welcome to this guide. In the following pages, you will discover practical strategies and actionable steps to transform your approach and achieve lasting results."},
                {"type": "page_break"},
                {"type": "heading1", "text": "Chapter 1: Understanding the Fundamentals"},
                {"type": "body", "text": "Every journey begins with a solid foundation. This chapter covers the core principles that will serve as your roadmap throughout this guide."},
                {"type": "body", "text": "Take time to absorb each concept before moving forward. The most effective learning happens when you engage actively with the material."},
                {"type": "page_break"},
                {"type": "heading1", "text": "Chapter 2: Practical Application"},
                {"type": "body", "text": "Now that you understand the fundamentals, it's time to put them into practice. This chapter provides step-by-step exercises designed to build your skills incrementally."},
                {"type": "body", "text": "Remember: consistency matters more than intensity. Small daily actions compound into remarkable transformation over time."},
            ],
            "workbook": [
                {"type": "title_page", "title": title},
                {"type": "page_break"},
                {"type": "heading1", "text": "How to Use This Workbook"},
                {"type": "body", "text": "This workbook is designed to be written in. Each section builds on the previous one, so work through them in order. Take your time with each exercise."},
                {"type": "page_break"},
                {"type": "heading1", "text": "Section 1: Self-Assessment"},
                {"type": "body", "text": "Before we begin, let's establish your baseline. Answer the following questions honestly."},
                {"type": "exercise", "prompt": "What is your primary goal for using this workbook?", "instructions": "Write freely. There are no wrong answers.", "lines": 4},
                {"type": "exercise", "prompt": "Rate your current knowledge of this subject (1-10):", "lines": 1},
                {"type": "page_break"},
                {"type": "heading1", "text": "Section 2: Core Exercises"},
                {"type": "body", "text": "Work through each exercise below. The space provided is intentional — write enough to capture your thinking, but not so much that it becomes overwhelming."},
                {"type": "exercise", "prompt": "What patterns do you notice in your current approach?", "lines": 6},
                {"type": "exercise", "prompt": "List three changes you can make starting today:", "lines": 3},
                {"type": "checklist", "title": "Daily Action Items", "items": ["Review today's notes", "Complete one exercise", "Track your progress", "Share insights with a friend"]},
                {"type": "page_break"},
                {"type": "heading1", "text": "Section 3: Reflection"},
                {"type": "body", "text": "At the end of each week, return to this section and reflect on your progress."},
                {"type": "reflection", "prompt": "What worked well this week?"},
                {"type": "reflection", "prompt": "What challenged you?"},
                {"type": "reflection", "prompt": "What will you do differently next week?"},
            ],
            "guide": [
                {"type": "title_page", "title": title},
                {"type": "page_break"},
                {"type": "heading2", "text": "Quick Start"},
                {"type": "body", "text": "Follow these steps in order. Each step builds on the previous one, so don't skip ahead."},
                {"type": "numbered_list", "items": [
                    "Assess your current situation",
                    "Set clear, measurable goals",
                    "Create your action plan",
                    "Implement step by step",
                    "Review and adjust regularly",
                ]},
                {"type": "page_break"},
                {"type": "heading1", "text": "Step-by-Step Guide"},
                {"type": "heading2", "text": "Step 1: Assessment"},
                {"type": "body", "text": "Begin by understanding where you are right now. An honest assessment is the foundation of meaningful progress."},
                {"type": "tip", "text": "Be honest with yourself during assessment. The goal is accuracy, not optimism.", "attribution": ""},
                {"type": "heading2", "text": "Step 2: Planning"},
                {"type": "body", "text": "With a clear picture of your starting point, create a plan that bridges the gap between where you are and where you want to be."},
                {"type": "checklist", "title": "Planning Checklist", "items": [
                    "Define your desired outcome",
                    "Break it into manageable milestones",
                    "Set a timeline for each milestone",
                    "Identify resources you'll need",
                    "Plan for obstacles",
                ]},
            ],
            "planner": [
                {"type": "title_page", "title": title},
                {"type": "page_break"},
                {"type": "heading1", "text": "Year at a Glance"},
                {"type": "body", "text": "Use this overview to mark your key milestones and major events for the year."},
                {"type": "tracker_table", "headers": ["Month", "Goals", "Key Dates", "Notes"], "rows": [
                    ["January", "", "", ""],
                    ["February", "", "", ""],
                    ["March", "", "", ""],
                    ["April", "", "", ""],
                    ["May", "", "", ""],
                    ["June", "", "", ""],
                ]},
                {"type": "page_break"},
                {"type": "heading1", "text": "Weekly Planner"},
                {"type": "body", "text": "Plan each week with intention. List your priorities, schedule, and daily focus."},
                {"type": "tracker_table", "headers": ["Day", "Priority Task", "Schedule", "Notes"], "rows": [
                    ["Monday", "", "", ""],
                    ["Tuesday", "", "", ""],
                    ["Wednesday", "", "", ""],
                    ["Thursday", "", "", ""],
                    ["Friday", "", "", ""],
                    ["Saturday", "", "", ""],
                    ["Sunday", "", "", ""],
                ]},
                {"type": "exercise", "prompt": "Weekly Reflection: What was your biggest win this week?", "lines": 3},
                {"type": "exercise", "prompt": "What will you focus on next week?", "lines": 3},
            ],
            "journal": [
                {"type": "title_page", "title": title},
                {"type": "page_break"},
                {"type": "heading2", "text": "How to Use This Journal"},
                {"type": "body", "text": "Write freely. There are no rules except honesty. This is your space to reflect, process, and grow."},
                {"type": "page_break"},
                {"type": "heading1", "text": "Day 1"},
                {"type": "body", "text": "Date: _____"},
                {"type": "reflection", "prompt": "How are you feeling right now?"},
                {"type": "reflection", "prompt": "What is one thing you're grateful for today?"},
                {"type": "reflection", "prompt": "What is your intention for today?"},
                {"type": "exercise", "prompt": "Free write:", "lines": 8},
                {"type": "checklist", "title": "Today's Self-Care", "items": [
                    "Moved my body",
                    "Ate a nourishing meal",
                    "Connected with someone",
                    "Did something for myself",
                    "Practiced gratitude",
                ]},
            ],
            "checklist": [
                {"type": "title_page", "title": title},
                {"type": "page_break"},
                {"type": "heading2", "text": "How to Use"},
                {"type": "body", "text": "Check off each item as you complete it. Use the notes column for additional details."},
                {"type": "page_break"},
                {"type": "heading1", "text": "Master Checklist"},
                {"type": "checklist", "title": "Getting Started", "items": [
                    "Set up your workspace",
                    "Gather necessary materials",
                    "Review the instructions",
                    "Set a timeline",
                    "Begin step one",
                ]},
                {"type": "checklist", "title": "Daily Tasks", "items": [
                    "Morning review",
                    "Complete priority task",
                    "Track progress",
                    "Evening reflection",
                ]},
                {"type": "checklist", "title": "Weekly Review", "items": [
                    "Review completed items",
                    "Update goals",
                    "Plan next week",
                    "Celebrate progress",
                ]},
            ],
            "tracker": [
                {"type": "title_page", "title": title},
                {"type": "page_break"},
                {"type": "heading2", "text": "How to Use This Tracker"},
                {"type": "body", "text": "Track daily to build awareness. Consistency is more important than perfection."},
                {"type": "tracker_table", "headers": ["Date", "Morning", "Afternoon", "Evening", "Notes"], "rows": [
                    ["Day 1", "", "", "", ""],
                    ["Day 2", "", "", "", ""],
                    ["Day 3", "", "", "", ""],
                    ["Day 4", "", "", "", ""],
                    ["Day 5", "", "", "", ""],
                    ["Day 6", "", "", "", ""],
                    ["Day 7", "", "", "", ""],
                ]},
                {"type": "exercise", "prompt": "Weekly Summary: What trends do you notice?", "lines": 4},
            ],
        }
        return templates.get(product_type, templates["ebook"])

    # ══════════════════════════════════════════════════════════════════════════
    # PDF RENDERER (fpdf2)
    # ══════════════════════════════════════════════════════════════════════════

    def _render_pdf(
        self,
        product_type: str,
        title: str,
        subtitle: str,
        author: str,
        content: list[dict],
        preset: dict,
        slug: str,
    ) -> Path:
        """Render full product interior to PDF using fpdf2."""
        from fpdf import FPDF

        colors = self._get_colors()
        preset = LAYOUT_PRESETS.get(product_type, DEFAULT_LAYOUT)
        m = preset["margins_mm"]
        pw = 210  # A4 width in mm
        ph = 297  # A4 height in mm

        teal = self._hex_to_rgb(colors.get("primary_calm_teal", "#4A9E8E"))
        charcoal = self._hex_to_rgb(colors.get("neutral_deep_charcoal", "#2D2A26"))
        gray = self._hex_to_rgb(colors.get("neutral_warm_gray", "#8C8A86"))
        off_white_rgb = self._hex_to_rgb(colors.get("neutral_off_white", "#F7F5F0"))

        _san = self._sanitize

        class InteriorPDF(FPDF):
            def header(self):
                if self.page_no() == 1:
                    return
                self.set_font("Helvetica", "", 7)
                self.set_text_color(*gray)
                self.cell(0, 4, _san(title[:60]), align="L")
                self.cell(0, 4, _san(author), align="R", new_x="LMARGIN", new_y="NEXT")

            def footer(self):
                if preset.get("page_numbers", True):
                    self.set_y(-15)
                    self.set_font("Helvetica", "", 7)
                    self.set_text_color(*gray)
                    self.cell(0, 10, str(self.page_no()), align="C")

        pdf = InteriorPDF()
        pdf.set_auto_page_break(auto=True, margin=m["bottom"] + 10)
        page_count = 0

        for block in content:
            bt = block.get("type", "")

            if bt == "title_page":
                pdf.add_page()
                page_count += 1
                # Decorative top bar
                pdf.set_fill_color(*teal)
                pdf.rect(0, 0, pw, 6, "F")
                # Vertical spacing
                pdf.ln(50)
                # Title
                pdf.set_font("Helvetica", "B", 28)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(0, 12, _san(title), align="C")
                pdf.ln(6)
                # Subtitle
                if _san(subtitle):
                    pdf.set_font("Helvetica", "", 13)
                    pdf.set_text_color(*gray)
                    pdf.multi_cell(0, 7, _san(subtitle), align="C")
                    pdf.ln(10)
                # Author
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(*gray)
                pdf.cell(0, 6, _san(f"By {author}"), align="C", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(15)
                # Decorative bottom bar
                pdf.set_fill_color(*gray)
                pdf.rect(0, ph - 6, pw, 6, "F")

            elif bt == "page_break":
                pdf.add_page()
                page_count += 1

            elif bt == "chapter":
                pdf.add_page()
                page_count += 1
                # Chapter decorative bar
                pdf.set_fill_color(*teal)
                pdf.rect(m["left"], pdf.get_y(), 40, 2, "F")
                pdf.ln(6)
                # Chapter title
                pdf.set_font("Helvetica", "B", preset["heading1_size"])
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 10, _san(block.get("title", "")), align="L")
                pdf.ln(4)
                # Chapter body
                pdf.set_font("Helvetica", "", preset["body_font_size"])
                pdf.set_text_color(*charcoal)
                body = block.get("body", "")
                if body:
                    pdf.multi_cell(pw - m["left"] - m["right"], preset["body_font_size"] * preset["line_spacing"], _san(body))

            elif bt == "heading1":
                pdf.ln(4)
                pdf.set_font("Helvetica", "B", preset["heading1_size"])
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 8, _san(block.get("text", "")))
                pdf.ln(2)

            elif bt == "heading2":
                pdf.ln(3)
                pdf.set_font("Helvetica", "B", preset["heading2_size"])
                pdf.set_text_color(*teal)
                pdf.multi_cell(pw - m["left"] - m["right"], 7, _san(block.get("text", "")))
                pdf.ln(2)

            elif bt == "heading3":
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", preset["heading3_size"])
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 6, _san(block.get("text", "")))
                pdf.ln(1)

            elif bt in ("body", "body_indent"):
                pdf.set_font("Helvetica", "", preset["body_font_size"])
                pdf.set_text_color(*charcoal)
                indent = preset["body_font_size"] * 2 if bt == "body_indent" else 0
                x0 = pdf.get_x()
                if indent:
                    pdf.set_x(x0 + indent)
                pdf.multi_cell(
                    pw - m["left"] - m["right"] - indent,
                    preset["body_font_size"] * preset["line_spacing"],
                    _san(block.get("text", "")),
                )
                pdf.ln(1)

            elif bt == "quote":
                pdf.ln(2)
                pdf.set_fill_color(*[c - 10 if c > 20 else c for c in off_white_rgb])
                x0 = pdf.get_x()
                pdf.set_x(x0 + 5)
                pdf.set_font("Helvetica", "I", preset["body_font_size"] + 1)
                pdf.set_text_color(*gray)
                pdf.multi_cell(pw - m["left"] - m["right"] - 10, preset["body_font_size"] * preset["line_spacing"], _san(f'"{block.get("text", "")}"'))
                attribution = block.get("attribution", "")
                if attribution:
                    pdf.ln(1)
                    pdf.set_font("Helvetica", "", preset["body_font_size"] - 1)
                    pdf.set_text_color(*gray)
                    pdf.cell(pw - m["left"] - m["right"] - 10, 5, _san(f"-- {attribution}"), align="R", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(2)

            elif bt in ("tip", "tip_box", "note", "warning"):
                pdf.ln(2)
                raw_label = "tip" if bt == "tip_box" else bt
                label = raw_label.upper()
                if raw_label == "tip":
                    bg = [235, 245, 242]
                    label_color = teal
                elif bt == "warning":
                    bg = [250, 235, 230]
                    label_color = [217, 138, 122]
                else:
                    bg = [240, 242, 248]
                    label_color = [107, 159, 210]
                pdf.set_fill_color(*bg)
                pdf.set_font("Helvetica", "B", preset["body_font_size"] - 1)
                pdf.set_text_color(*label_color)
                pdf.cell(pw - m["left"] - m["right"], 5, _san(f" {label}"), new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("Helvetica", "", preset["body_font_size"] - 0.5)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], preset["body_font_size"] * preset["line_spacing"], _san(block.get("text", "")))
                pdf.ln(2)

            elif bt == "exercise":
                pdf.ln(2)
                # Exercise label
                pdf.set_font("Helvetica", "B", preset["body_font_size"] + 1)
                pdf.set_text_color(*teal)
                pdf.cell(0, 6, "Exercise", new_x="LMARGIN", new_y="NEXT")
                # Prompt
                pdf.set_font("Helvetica", "", preset["body_font_size"])
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], preset["body_font_size"] * preset["line_spacing"], _san(block.get("prompt", "")))
                instructions = block.get("instructions", "")
                if instructions:
                    pdf.set_font("Helvetica", "I", preset["body_font_size"] - 1)
                    pdf.set_text_color(*gray)
                    pdf.multi_cell(pw - m["left"] - m["right"], 5, _san(instructions))
                    pdf.ln(2)
                # Lines for writing
                pdf.set_draw_color(*gray)
                for _ in range(block.get("lines", 3)):
                    pdf.ln(8)
                    y = pdf.get_y()
                    pdf.line(m["left"], y, pw - m["right"], y)
                pdf.ln(4)

            elif bt == "reflection":
                pdf.ln(2)
                pdf.set_font("Helvetica", "BI", preset["body_font_size"])
                pdf.set_text_color(*teal)
                pdf.multi_cell(pw - m["left"] - m["right"], 6, _san(block.get("prompt", "")))
                pdf.ln(2)
                # Lines
                pdf.set_draw_color(*gray)
                for _ in range(6):
                    pdf.ln(7)
                    y = pdf.get_y()
                    pdf.line(m["left"], y, pw - m["right"], y)
                pdf.ln(2)

            elif bt == "checklist":
                pdf.ln(2)
                title_text = block.get("title", "")
                if title_text:
                    pdf.set_font("Helvetica", "B", preset["body_font_size"] + 1)
                    pdf.set_text_color(*charcoal)
                    pdf.cell(0, 6, _san(title_text), new_x="LMARGIN", new_y="NEXT")
                    pdf.ln(2)
                items = block.get("items", [])
                pdf.set_font("Helvetica", "", preset["body_font_size"])
                pdf.set_text_color(*charcoal)
                for item in items:
                    # Checkbox
                    x0 = pdf.get_x()
                    pdf.set_draw_color(*teal)
                    pdf.set_line_width(0.3)
                    box_size = 4
                    y0 = pdf.get_y()
                    pdf.rect(x0, y0 + 1, box_size, box_size)
                    pdf.set_x(x0 + box_size + 4)
                    # Item text
                    pdf.set_font("Helvetica", "", preset["body_font_size"])
                    pdf.multi_cell(pw - m["left"] - m["right"] - box_size - 8, preset["body_font_size"] * 1.3, _san(item))
                    pdf.ln(1)
                pdf.ln(2)

            elif bt == "bulleted_list":
                pdf.ln(1)
                pdf.set_font("Helvetica", "", preset["body_font_size"])
                pdf.set_text_color(*charcoal)
                for item in block.get("items", []):
                    x0 = pdf.get_x()
                    pdf.set_x(x0 + 5)
                    pdf.set_font("Helvetica", "", preset["body_font_size"])
                    pdf.cell(5, preset["body_font_size"] * 1.3, "-")
                    pdf.multi_cell(pw - m["left"] - m["right"] - 15, preset["body_font_size"] * 1.3, _san(item))
                pdf.ln(2)

            elif bt == "numbered_list":
                pdf.ln(1)
                pdf.set_font("Helvetica", "", preset["body_font_size"])
                pdf.set_text_color(*charcoal)
                for i, item in enumerate(block.get("items", []), 1):
                    x0 = pdf.get_x()
                    pdf.set_x(x0 + 5)
                    pdf.cell(8, preset["body_font_size"] * 1.3, f"{i}.")
                    pdf.multi_cell(pw - m["left"] - m["right"] - 18, preset["body_font_size"] * 1.3, _san(item))
                pdf.ln(2)

            elif bt in ("table", "tracker_table"):
                pdf.ln(2)
                headers = block.get("headers", [])
                rows = block.get("rows", [])
                if headers:
                    col_w = (pw - m["left"] - m["right"]) / max(len(headers), 1)
                    pdf.set_font("Helvetica", "B", preset["body_font_size"] - 1)
                    pdf.set_fill_color(*teal)
                    pdf.set_text_color(255, 255, 255)
                    for h in headers:
                        pdf.cell(col_w, 7, _san(f" {h}"), border=1, fill=True)
                    pdf.ln()
                pdf.set_font("Helvetica", "", preset["body_font_size"] - 1)
                pdf.set_text_color(*charcoal)
                for row in rows:
                    row_h = 6
                    for i, cell_text in enumerate(row):
                        pdf.cell(col_w if headers else (pw - m["left"] - m["right"]) / max(len(row), 1), row_h, _san(f" {str(cell_text)}"), border=1)
                    pdf.ln()
                pdf.ln(2)

            elif bt == "spacer":
                pdf.ln(block.get("height", 5))

            elif bt == "divider":
                pdf.ln(3)
                pdf.set_draw_color(*gray)
                y = pdf.get_y()
                pdf.line(m["left"] + 30, y, pw - m["right"] - 30, y)
                pdf.ln(3)

        # Save
        out_path = INTERIORS_DIR / f"{slug}-interior.pdf"
        pdf.output(str(out_path))
        self._last_page_count = page_count
        return out_path

    # ══════════════════════════════════════════════════════════════════════════
    # DOCX RENDERER
    # ══════════════════════════════════════════════════════════════════════════

    def _render_docx(
        self,
        product_type: str,
        title: str,
        subtitle: str,
        author: str,
        content: list[dict],
        slug: str,
    ) -> Path:
        """Render product interior to editable DOCX."""
        try:
            from docx import Document
            from docx.shared import Pt, Inches, RGBColor, Cm
            from docx.enum.text import WD_ALIGN_PARAGRAPH
        except ImportError:
            # Fallback: write a simple markdown file
            md_path = INTERIORS_DIR / f"{slug}-interior.md"
            lines = [f"# {title}", "", f"*By {author}*", ""]
            for block in content:
                bt = block.get("type", "")
                if bt == "title_page":
                    pass
                elif bt == "chapter":
                    lines.extend([f"# {block.get('title', '')}", "", block.get("body", ""), ""])
                elif bt == "heading1":
                    lines.extend([f"# {block.get('text', '')}", ""])
                elif bt == "heading2":
                    lines.extend([f"## {block.get('text', '')}", ""])
                elif bt == "heading3":
                    lines.extend([f"### {block.get('text', '')}", ""])
                elif bt in ("body", "body_indent"):
                    lines.extend([block.get("text", ""), ""])
                elif bt == "quote":
                    lines.extend([f"> {block.get('text', '')}", ""])
                elif bt == "exercise":
                    lines.extend([f"**Exercise:** {block.get('prompt', '')}", ""])
                    lines.extend(["_______________" for _ in range(block.get("lines", 3))])
                elif bt == "checklist":
                    if block.get("title"):
                        lines.append(f"**{block['title']}**")
                    for item in block.get("items", []):
                        lines.append(f"- [ ] {item}")
                    lines.append("")
                elif bt in ("bulleted_list",):
                    for item in block.get("items", []):
                        lines.append(f"- {item}")
                    lines.append("")
                elif bt == "numbered_list":
                    for i, item in enumerate(block.get("items", []), 1):
                        lines.append(f"{i}. {item}")
                    lines.append("")
                elif bt == "page_break":
                    lines.extend(["", "---", ""])
                elif bt in ("table", "tracker_table"):
                    headers = block.get("headers", [])
                    rows = block.get("rows", [])
                    if headers:
                        lines.append("| " + " | ".join(headers) + " |")
                        lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
                    for row in rows:
                        lines.append("| " + " | ".join(str(c) for c in row) + " |")
                    lines.append("")

            md_path.write_text("\n".join(lines), encoding="utf-8")
            return md_path

        doc = Document()

        # Page setup
        section = doc.sections[0]
        section.page_width = Cm(21)
        section.page_height = Cm(29.7)
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.2)
        section.right_margin = Cm(2.2)

        # Brand colors
        teal_rgb = RGBColor(0x4A, 0x9E, 0x8E)
        charcoal_rgb = RGBColor(0x2D, 0x2A, 0x26)
        gray_rgb = RGBColor(0x8C, 0x8A, 0x86)

        # Styles
        style = doc.styles["Normal"]
        style.font.name = "Calibri"
        style.font.size = Pt(10.5)
        style.font.color.rgb = charcoal_rgb
        style.paragraph_format.line_spacing = 1.3
        style.paragraph_format.space_after = Pt(6)

        for block in content:
            bt = block.get("type", "")

            if bt == "title_page":
                doc.add_paragraph()
                doc.add_paragraph()
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(title)
                run.font.size = Pt(28)
                run.font.bold = True
                run.font.color.rgb = charcoal_rgb

                if subtitle:
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    run = p.add_run(subtitle)
                    run.font.size = Pt(13)
                    run.font.color.rgb = gray_rgb

                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(f"By {author}")
                run.font.size = Pt(10)
                run.font.color.rgb = gray_rgb

                doc.add_page_break()

            elif bt == "chapter":
                doc.add_page_break()
                p = doc.add_paragraph()
                run = p.add_run(block.get("title", ""))
                run.font.size = Pt(22)
                run.font.bold = True
                run.font.color.rgb = charcoal_rgb
                p.paragraph_format.space_after = Pt(12)
                body = block.get("body", "")
                if body:
                    p = doc.add_paragraph(body)
                    p.style = doc.styles["Normal"]

            elif bt == "heading1":
                p = doc.add_paragraph()
                run = p.add_run(block.get("text", ""))
                run.font.size = Pt(18)
                run.font.bold = True
                run.font.color.rgb = charcoal_rgb
                p.paragraph_format.space_before = Pt(12)
                p.paragraph_format.space_after = Pt(6)

            elif bt == "heading2":
                p = doc.add_paragraph()
                run = p.add_run(block.get("text", ""))
                run.font.size = Pt(14)
                run.font.bold = True
                run.font.color.rgb = teal_rgb
                p.paragraph_format.space_before = Pt(8)
                p.paragraph_format.space_after = Pt(4)

            elif bt in ("body", "body_indent"):
                p = doc.add_paragraph(block.get("text", ""))
                if bt == "body_indent":
                    p.paragraph_format.left_indent = Cm(1)

            elif bt == "quote":
                p = doc.add_paragraph()
                run = p.add_run(f'"{block.get("text", "")}"')
                run.font.italic = True
                run.font.color.rgb = gray_rgb
                if block.get("attribution"):
                    run2 = p.add_run(f"\n— {block['attribution']}")
                    run2.font.size = Pt(9)
                    run2.font.color.rgb = gray_rgb

            elif bt == "exercise":
                p = doc.add_paragraph()
                run = p.add_run(f"Exercise: {block.get('prompt', '')}")
                run.font.bold = True
                run.font.color.rgb = teal_rgb
                for _ in range(block.get("lines", 3)):
                    p = doc.add_paragraph("_" * 70)
                    p.paragraph_format.space_before = Pt(4)

            elif bt == "reflection":
                p = doc.add_paragraph()
                run = p.add_run(block.get("prompt", ""))
                run.font.bold = True
                run.font.italic = True
                run.font.color.rgb = teal_rgb
                for _ in range(6):
                    p = doc.add_paragraph("_" * 70)
                    p.paragraph_format.space_before = Pt(4)

            elif bt == "checklist":
                title_text = block.get("title", "")
                if title_text:
                    p = doc.add_paragraph()
                    run = p.add_run(title_text)
                    run.font.bold = True
                    run.font.size = Pt(11)
                for item in block.get("items", []):
                    p = doc.add_paragraph(f"[ ] {item}")
                    p.paragraph_format.left_indent = Cm(1)

            elif bt == "bulleted_list":
                for item in block.get("items", []):
                    p = doc.add_paragraph(item, style="List Bullet")

            elif bt == "numbered_list":
                for i, item in enumerate(block.get("items", []), 1):
                    p = doc.add_paragraph(item, style="List Number")

            elif bt == "table" or bt == "tracker_table":
                headers = block.get("headers", [])
                rows = block.get("rows", [])
                if headers and rows:
                    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
                    table.style = "Table Grid"
                    # Header row
                    for i, h in enumerate(headers):
                        cell = table.rows[0].cells[i]
                        cell.text = h
                        for paragraph in cell.paragraphs:
                            for run in paragraph.runs:
                                run.font.bold = True
                                run.font.color.rgb = teal_rgb
                    # Data rows
                    for r_idx, row in enumerate(rows):
                        for c_idx, val in enumerate(row):
                            table.rows[r_idx + 1].cells[c_idx].text = str(val)
                    doc.add_paragraph()

            elif bt == "spacer":
                doc.add_paragraph()

            elif bt == "divider":
                p = doc.add_paragraph()
                run = p.add_run("─" * 50)
                run.font.color.rgb = gray_rgb
                run.font.size = Pt(8)

        out_path = INTERIORS_DIR / f"{slug}-interior.docx"
        doc.save(str(out_path))
        return out_path

    # ══════════════════════════════════════════════════════════════════════════
    # MARKDOWN RENDERER
    # ══════════════════════════════════════════════════════════════════════════

    def _render_markdown(
        self,
        title: str,
        subtitle: str,
        author: str,
        content: list[dict],
        slug: str,
    ) -> Path:
        """Render product interior to Markdown (source format)."""
        lines = [
            f"# {title}",
            "",
            f"**By {author}**",
            "",
            f"*{subtitle}*" if subtitle else "",
            "",
            "---",
            "",
        ]
        for block in content:
            bt = block.get("type", "")
            if bt == "title_page":
                continue  # Skip title page in markdown (already added above)
            elif bt == "chapter":
                lines.extend([f"# {block.get('title', '')}", "", block.get("body", ""), ""])
            elif bt == "heading1":
                lines.extend([f"# {block.get('text', '')}", ""])
            elif bt == "heading2":
                lines.extend([f"## {block.get('text', '')}", ""])
            elif bt == "heading3":
                lines.extend([f"### {block.get('text', '')}", ""])
            elif bt in ("body", "body_indent"):
                lines.extend([block.get("text", ""), ""])
            elif bt == "quote":
                lines.extend([f"> {block.get('text', '')}", ""])
            elif bt == "exercise":
                lines.extend([f"**Exercise:** {block.get('prompt', '')}", ""])
                instructions = block.get("instructions", "")
                if instructions:
                    lines.extend([f"*{instructions}*", ""])
                lines.extend(["    " + "_" * 60 for _ in range(block.get("lines", 3))])
                lines.append("")
            elif bt == "reflection":
                lines.extend([f"**{block.get('prompt', '')}**", ""])
                lines.extend(["    " + "_" * 60 for _ in range(6)])
                lines.append("")
            elif bt == "checklist":
                if block.get("title"):
                    lines.append(f"### {block['title']}")
                for item in block.get("items", []):
                    lines.append(f"- [ ] {item}")
                lines.append("")
            elif bt == "bulleted_list":
                for item in block.get("items", []):
                    lines.append(f"- {item}")
                lines.append("")
            elif bt == "numbered_list":
                for i, item in enumerate(block.get("items", []), 1):
                    lines.append(f"{i}. {item}")
                lines.append("")
            elif bt == "divider":
                lines.extend(["", "---", ""])
            elif bt == "page_break":
                lines.extend(["", "---", ""])
            elif bt == "spacer":
                lines.append("")
            elif bt in ("table", "tracker_table"):
                headers = block.get("headers", [])
                rows = block.get("rows", [])
                if headers:
                    lines.append("| " + " | ".join(headers) + " |")
                    lines.append("|" + "|".join([" --- "] * len(headers)) + "|")
                for row in rows:
                    lines.append("| " + " | ".join(str(c) for c in row) + " |")
                lines.append("")
            elif bt in ("tip", "tip_box"):
                lines.extend(["> **TIP:** " + block.get("text", ""), ""])
            elif bt == "note":
                lines.extend(["> **NOTE:** " + block.get("text", ""), ""])
            elif bt == "warning":
                lines.extend(["> **WARNING:** " + block.get("text", ""), ""])

        out_path = INTERIORS_DIR / f"{slug}-interior.md"
        out_path.write_text("\n".join(lines), encoding="utf-8")
        return out_path

    # ══════════════════════════════════════════════════════════════════════════
    # HELPERS
    # ══════════════════════════════════════════════════════════════════════════

    def _get_colors(self) -> dict:
        """Extract flat color map from brand data."""
        colors = {}
        cp = self.brand.get("colors", {})
        for category, shades in cp.items():
            if isinstance(shades, dict):
                for name, val in shades.items():
                    if name == "description":
                        continue
                    if isinstance(val, dict):
                        hex_val = val.get("hex", val.get("value", ""))
                    elif isinstance(val, str) and val.startswith("#"):
                        hex_val = val
                    else:
                        continue
                    if hex_val:
                        colors[f"{category}_{name}"] = hex_val
        return colors

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple:
        """Convert hex color to (R, G, B) tuple."""
        h = hex_color.lstrip("#").strip()
        if len(h) != 6:
            return (100, 100, 100)
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))

    @staticmethod
    def _sanitize(text: str) -> str:
        """Replace Unicode chars that fpdf2 core fonts can't handle."""
        replacements = {
            "—": "---",  # em dash
            "–": "-",    # en dash
            "‑": "-",    # non-breaking hyphen (U+2011)
            "‘": "'",    # left single quote
            "’": "'",    # right single quote
            "“": '"',    # left double quote
            "”": '"',    # right double quote
            "•": "-",    # bullet
            "…": "...",  # ellipsis
            " ": " ",    # narrow no-break space (U+202F)
        }
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
        return text


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Interior Layout Engine")
    parser.add_argument("--product-type", choices=list(LAYOUT_PRESETS.keys()), default="ebook",
                        help="Type of product layout")
    parser.add_argument("--title", required=True, help="Product title")
    parser.add_argument("--subtitle", default="", help="Product subtitle")
    parser.add_argument("--author", default="Calm Mind Blueprint", help="Author name")
    parser.add_argument("--validate", action="store_true", help="Validate content structure without generating")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    engine = InteriorLayoutEngine()
    result = engine.generate(
        product_type=args.product_type,
        title=args.title,
        subtitle=args.subtitle,
        author=args.author,
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        status = result.get("status", "unknown")
        print(f"\n[{'OK' if status == 'completed' else 'FAIL'}] Interior Layout Engine — {status.upper()}")
        if status == "validation_error":
            for err in result.get("errors", []):
                print(f"  [ERR] {err}")
            sys.exit(1)
        print(f"  Title:        {result['title']}")
        print(f"  Type:         {result['product_type']}")
        print(f"  Page count:   {result.get('page_count', '?')}")
        print(f"  Generated:    {result['generated_at']}")
        print(f"  Formats:")
        for fmt, path in result["formats"].items():
            print(f"    {fmt.upper():8s} → {path}")
        print()


if __name__ == "__main__":
    main()
