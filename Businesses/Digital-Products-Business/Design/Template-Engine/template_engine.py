#!/usr/bin/env python3
"""Template Engine — standalone branded templates and reusable layouts.

Generates professionally designed, brand-consistent standalone templates:
checklists, trackers, cheat sheets, worksheets, invoices, contracts,
SOPs, email/sales scripts, and action plans.

Usage:
    from template_engine import TemplateEngine

    engine = TemplateEngine()

    # Generate a cheat sheet
    result = engine.generate(
        template_type="cheatsheet",
        title="Anxiety Relief Techniques Cheat Sheet",
        content=CHEATSHEET_DATA,
    )

Each template type has its own content schema documented in
the type's generate method.
"""

from __future__ import annotations

import json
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
TEMPLATES_DIR = DESIGN_DIR / "output" / "templates"
TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

# ── Helpers ─────────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

def _slugify(text: str) -> str:
    return text.lower().replace(" ", "-").replace(":", "").replace("--", "-")[:80]

def _sanitize(text: str | None) -> str:
    """Replace Unicode chars that fpdf2 core fonts can't handle."""
    if text is None:
        return ""
    replacements = {
        "—": "---", "–": "-", "‑": "-",
        "‘": "'", "’": "'",
        "“": '"', "”": '"', "•": "-", "…": "...",
        " ": " ",
    }
    for char, rep in replacements.items():
        text = text.replace(char, rep)
    return text


# ═══════════════════════════════════════════════════════════════════════════════
# TEMPLATE ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class TemplateEngine:
    """Generate standalone branded templates."""

    def __init__(self):
        self.generated = []

    # ── Public API ──────────────────────────────────────────────────────────

    def generate(self, template_type: str, title: str, content: Any = None) -> dict:
        """Generate a template.

        Args:
            template_type: Type of template to generate.
            title: Template title.
            content: Data structure specific to the template type.

        Returns:
            Dict with paths to generated files and metadata.
        """
        slug = _slugify(title)

        generator = self._get_generator(template_type)
        if generator is None:
            return {
                "status": "error",
                "title": title,
                "template_type": template_type,
                "error": f"Unknown template type: {template_type}",
            }

        content_blocks = generator(title, content)
        pdf_path = self._render_pdf(template_type, title, content_blocks, slug)
        md_path = self._render_markdown(title, content_blocks, slug)

        result = {
            "status": "completed",
            "title": title,
            "template_type": template_type,
            "generated_at": _now_iso(),
            "formats": {
                "pdf": str(pdf_path),
                "markdown": str(md_path),
            },
        }
        self.generated.append(result)
        return result

    # ── Template Type Registry ──────────────────────────────────────────────

    def list_types(self) -> list[str]:
        return [
            "checklist", "tracker", "cheatsheet", "worksheet",
            "invoice", "contract", "email_script", "sales_script",
            "sop", "action_plan",
        ]

    def _get_generator(self, template_type: str):
        generators = {
            "checklist": self._build_checklist,
            "tracker": self._build_tracker,
            "cheatsheet": self._build_cheatsheet,
            "worksheet": self._build_worksheet,
            "invoice": self._build_invoice,
            "contract": self._build_contract,
            "email_script": self._build_email_script,
            "sales_script": self._build_sales_script,
            "sop": self._build_sop,
            "action_plan": self._build_action_plan,
        }
        return generators.get(template_type)

    # ── Template Content Builders ───────────────────────────────────────────

    def _build_checklist(self, title: str, content: Any) -> list[dict]:
        """Content format: {"categories": [{"title": "...", "items": [...]}]}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
            {"type": "heading2", "text": "How to Use"},
            {"type": "body", "text": "Check off each item as you complete it. Use the notes column for additional details."},
        ]
        categories = data.get("categories", [])
        if not categories:
            # Default structure
            categories = [
                {"title": "Tasks", "items": ["Task 1", "Task 2", "Task 3"]},
                {"title": "Follow-up", "items": ["Item 1", "Item 2"]},
            ]
        for cat in categories:
            blocks.append({"type": "page_break"})
            blocks.append({"type": "heading1", "text": cat.get("title", "")})
            blocks.append({
                "type": "checklist",
                "title": "",
                "items": cat.get("items", []),
            })
        return blocks

    def _build_tracker(self, title: str, content: Any) -> list[dict]:
        """Content format: {"headers": [...], "rows": [[...], ...]}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
            {"type": "heading2", "text": "Tracking Log"},
        ]
        headers = data.get("headers", ["Date", "Morning", "Afternoon", "Evening", "Notes"])
        rows = data.get("rows", [["" for _ in headers] for _ in range(7)])
        blocks.append({
            "type": "tracker_table",
            "headers": headers,
            "rows": rows,
        })
        blocks.append({"type": "page_break"})
        blocks.append({
            "type": "exercise",
            "prompt": "Weekly Summary: What patterns do you notice?",
            "lines": 5,
        })
        return blocks

    def _build_cheatsheet(self, title: str, content: Any) -> list[dict]:
        """Content format: {"sections": [{"heading": "...", "items": ["...", ...]}]}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
        ]
        sections = data.get("sections", [])
        if not sections:
            sections = [{
                "heading": "Key Points",
                "items": ["Point 1: Brief description", "Point 2: Brief description"],
            }]
        for sec in sections:
            blocks.append({"type": "heading2", "text": sec.get("heading", "")})
            for item in sec.get("items", []):
                blocks.append({"type": "bulleted_list", "items": [item]})
            blocks.append({"type": "spacer"})
        blocks.append({"type": "divider"})
        blocks.append({"type": "tip", "text": "Keep this reference handy. Bookmark it for quick access."})
        return blocks

    def _build_worksheet(self, title: str, content: Any) -> list[dict]:
        """Content format: {"sections": [{"prompt": "...", "instructions": "...", "lines": N}]}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
        ]
        sections = data.get("sections", [])
        if not sections:
            sections = [
                {"prompt": "Question 1", "instructions": "Write your response below.", "lines": 6},
                {"prompt": "Question 2", "lines": 4},
            ]
        for sec in sections:
            blocks.append({
                "type": "exercise",
                "prompt": sec.get("prompt", ""),
                "instructions": sec.get("instructions", ""),
                "lines": sec.get("lines", 4),
            })
        blocks.append({"type": "page_break"})
        blocks.append({"type": "heading2", "text": "Reflection"})
        blocks.append({"type": "reflection", "prompt": "What did you learn from this exercise?"})
        return blocks

    def _build_invoice(self, title: str, content: Any) -> list[dict]:
        """Content format: {"invoice_number": "...", "date": "...",
            "from": "...", "to": "...", "items": [{"description": "...", "rate": N, "qty": N}],
            "tax_rate": N, "notes": "..."}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "heading2", "text": f"Invoice #{data.get('invoice_number', '001')}"},
            {"type": "body", "text": f"Date: {data.get('date', _now_iso()[:10])}"},
            {"type": "body", "text": "---"},
            {"type": "heading3", "text": "From:"},
            {"type": "body", "text": data.get("from", "[Your Name / Company]")},
            {"type": "spacer"},
            {"type": "heading3", "text": "To:"},
            {"type": "body", "text": data.get("to", "[Client Name]")},
            {"type": "spacer", "height": 10},
        ]
        items = data.get("items", [{"description": "Service", "rate": 0, "qty": 1}])
        total = sum(item.get("rate", 0) * item.get("qty", 1) for item in items)
        table_headers = ["Description", "Rate", "Qty", "Amount"]
        table_rows = [
            [
                item.get("description", ""),
                f"${item.get('rate', 0):.2f}",
                str(item.get("qty", 1)),
                f"${item.get('rate', 0) * item.get('qty', 1):.2f}",
            ]
            for item in items
        ]
        tax_rate = data.get("tax_rate", 0)
        if tax_rate:
            tax = total * tax_rate
            table_headers.append("Tax")
            for i, _ in enumerate(table_rows):
                table_rows[i].append("")
            table_rows.append(["", "", f"Tax ({tax_rate*100:.0f}%)", f"${tax:.2f}"])
        table_rows.append(["", "", "TOTAL", f"${total + (tax if tax_rate else 0):.2f}"])
        blocks.append({"type": "table", "headers": table_headers, "rows": table_rows})
        notes = data.get("notes", "Thank you for your business!")
        if notes:
            blocks.append({"type": "spacer", "height": 10})
            blocks.append({"type": "body", "text": f"Notes: {notes}"})
        return blocks

    def _build_contract(self, title: str, content: Any) -> list[dict]:
        """Content format: {"parties": ["..."], "clauses": [{"title": "...", "body": "..."}],
            "effective_date": "...", "signatures": True}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
            {"type": "heading2", "text": "Agreement"},
            {"type": "body", "text": f"Effective Date: {data.get('effective_date', '[Date]')}"},
            {"type": "spacer"},
        ]
        parties = data.get("parties", ["Party A", "Party B"])
        blocks.append({"type": "heading3", "text": "Parties"})
        for p in parties:
            blocks.append({"type": "bulleted_list", "items": [p]})
        blocks.append({"type": "spacer"})
        clauses = data.get("clauses", [
            {"title": "1. Services", "body": "Party A agrees to provide services as described."},
            {"title": "2. Payment", "body": "Party B agrees to pay the agreed-upon fee."},
        ])
        for clause in clauses:
            blocks.append({"type": "heading3", "text": clause.get("title", "")})
            blocks.append({"type": "body", "text": clause.get("body", "")})
            blocks.append({"type": "spacer"})
        if data.get("signatures", True):
            blocks.append({"type": "page_break"})
            blocks.append({"type": "heading2", "text": "Signatures"})
            blocks.append({"type": "spacer", "height": 20})
            blocks.append({"type": "table", "headers": ["", "Signature", "Date"], "rows": [
                [p, "_______________", "_______________"] for p in parties
            ]})
        return blocks

    def _build_email_script(self, title: str, content: Any) -> list[dict]:
        """Content format: {"subject": "...", "salutation": "...", "body": "...",
            "call_to_action": "...", "sign_off": "..."}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
            {"type": "heading2", "text": "Subject Line"},
            {"type": "body", "text": data.get("subject", "[Subject Line]")},
            {"type": "spacer"},
            {"type": "heading2", "text": "Script"},
            {"type": "body", "text": data.get("salutation", "Hi [Name],")},
            {"type": "spacer"},
            {"type": "body", "text": data.get("body", "[Email body content]")},
            {"type": "spacer"},
            {"type": "body", "text": data.get("call_to_action", "[Call to Action]")},
            {"type": "spacer"},
            {"type": "body", "text": data.get("sign_off", "Best regards,\n[Your Name]")},
        ]
        return blocks

    def _build_sales_script(self, title: str, content: Any) -> list[dict]:
        """Content format: {"objective": "...", "opening": "...", "questions": ["..."],
            "objections": [{"objection": "...", "response": "..."}],
            "closing": "..."}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
            {"type": "heading2", "text": "Call Objective"},
            {"type": "body", "text": data.get("objective", "[Define the objective of this call.]")},
            {"type": "spacer"},
            {"type": "heading2", "text": "Opening"},
            {"type": "body", "text": data.get("opening", "[Opening statement]")},
            {"type": "spacer"},
        ]
        questions = data.get("questions", ["Question 1", "Question 2"])
        blocks.append({"type": "heading2", "text": "Discovery Questions"})
        for q in questions:
            blocks.append({"type": "numbered_list", "items": [q]})
        blocks.append({"type": "spacer"})
        objections = data.get("objections", [])
        if objections:
            blocks.append({"type": "heading2", "text": "Objection Handling"})
            for obj in objections:
                blocks.append({"type": "heading3", "text": f'If they say: "{obj.get("objection", "")}"'})
                blocks.append({"type": "body", "text": f'You say: {obj.get("response", "")}'})
                blocks.append({"type": "spacer"})
        blocks.append({"type": "divider"})
        blocks.append({"type": "heading2", "text": "Closing"})
        blocks.append({"type": "body", "text": data.get("closing", "[Closing statement]")})
        return blocks

    def _build_sop(self, title: str, content: Any) -> list[dict]:
        """Content format: {"purpose": "...", "scope": "...", "steps":
            [{"title": "...", "description": "...", "tips": "..."}],
            "definitions": {"...": "..."}}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
            {"type": "heading2", "text": "Purpose"},
            {"type": "body", "text": data.get("purpose", "[Purpose of this procedure]")},
            {"type": "spacer"},
            {"type": "heading2", "text": "Scope"},
            {"type": "body", "text": data.get("scope", "[Scope and applicability]")},
            {"type": "spacer"},
        ]
        definitions = data.get("definitions", {})
        if definitions:
            blocks.append({"type": "heading2", "text": "Definitions"})
            for term, definition in definitions.items():
                blocks.append({"type": "body", "text": f"**{term}**: {definition}"})
            blocks.append({"type": "spacer"})
        blocks.append({"type": "heading2", "text": "Procedure"})
        steps = data.get("steps", [
            {"title": "Step 1", "description": "Description of step 1."},
        ])
        for i, step in enumerate(steps, 1):
            blocks.append({"type": "page_break"})
            blocks.append({"type": "heading3", "text": f"Step {i}: {step.get('title', '')}"})
            blocks.append({"type": "body", "text": step.get("description", "")})
            tips = step.get("tips", "")
            if tips:
                blocks.append({"type": "tip", "text": tips, "attribution": ""})
        return blocks

    def _build_action_plan(self, title: str, content: Any) -> list[dict]:
        """Content format: {"goal": "...", "deadline": "...",
            "steps": [{"action": "...", "owner": "...", "deadline": "...", "status": "pending"}]}"""
        data = content or {}
        blocks = [
            {"type": "title_page", "title": title},
            {"type": "page_break"},
            {"type": "heading2", "text": "Goal"},
            {"type": "body", "text": data.get("goal", "[Define your goal]")},
            {"type": "body", "text": f"Deadline: {data.get('deadline', '[Target date]')}"},
            {"type": "spacer", "height": 10},
        ]
        steps = data.get("steps", [
            {"action": "Action item 1", "owner": "", "deadline": "", "status": "pending"},
        ])
        blocks.append({"type": "table", "headers": ["#", "Action", "Owner", "Deadline", "Status"], "rows": [
            [str(i), s.get("action", ""), s.get("owner", ""), s.get("deadline", ""), s.get("status", "")]
            for i, s in enumerate(steps, 1)
        ]})
        blocks.append({"type": "spacer", "height": 10})
        blocks.append({"type": "checklist", "title": "Review Points", "items": [
            "All actions assigned",
            "Deadlines confirmed",
            "Resources identified",
            "Next review scheduled",
        ]})
        return blocks

    # ══════════════════════════════════════════════════════════════════════════
    # PDF RENDERER (reuses interior layout engine patterns)
    # ══════════════════════════════════════════════════════════════════════════

    def _render_pdf(self, template_type: str, title: str, blocks: list[dict], slug: str) -> Path:
        """Render a branded template PDF."""
        from fpdf import FPDF

        pw, ph = 210, 297  # A4 mm
        m = {"top": 18, "bottom": 20, "left": 20, "right": 20}

        import sys
        sys.path.insert(0, str(DESIGN_DIR))
        from brand import brand_colors_rgb as _bcr
        _teal = _bcr()
        teal = _teal["TEAL"]
        charcoal = _teal["CHARCOAL"]
        gray = _teal["GRAY"]

        _san = _sanitize

        class TemplatePDF(FPDF):
            def header(self):
                if self.page_no() == 1:
                    return
                self.set_font("Helvetica", "", 7)
                self.set_text_color(*gray)
                self.cell(0, 4, _san(title[:60]), align="L")
                self.cell(0, 4, "", align="R", new_x="LMARGIN", new_y="NEXT")
            def footer(self):
                self.set_y(-15)
                self.set_font("Helvetica", "", 7)
                self.set_text_color(*gray)
                self.cell(0, 10, str(self.page_no()), align="C")

        pdf = TemplatePDF()
        pdf.set_auto_page_break(auto=True, margin=m["bottom"] + 10)

        for block in blocks:
            bt = block.get("type", "")

            if bt == "title_page":
                pdf.add_page()
                pdf.set_fill_color(*teal)
                pdf.rect(0, 0, pw, 6, "F")
                pdf.ln(50)
                pdf.set_font("Helvetica", "B", 26)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(0, 11, _san(title), align="C")
                pdf.ln(6)
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(*gray)
                pdf.cell(0, 6, _san(template_type.replace("_", " ").title()), align="C", new_x="LMARGIN", new_y="NEXT")
                pdf.ln(30)
                pdf.set_fill_color(*gray)
                pdf.rect(0, ph - 6, pw, 6, "F")

            elif bt == "page_break":
                pdf.add_page()

            elif bt == "heading1":
                pdf.ln(4)
                pdf.set_font("Helvetica", "B", 20)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 8, _san(block.get("text", "")))
                pdf.ln(2)

            elif bt == "heading2":
                pdf.ln(3)
                pdf.set_font("Helvetica", "B", 14)
                pdf.set_text_color(*teal)
                pdf.multi_cell(pw - m["left"] - m["right"], 7, _san(block.get("text", "")))
                pdf.ln(2)

            elif bt == "heading3":
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", 11)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 6, _san(block.get("text", "")))
                pdf.ln(1)

            elif bt == "body":
                pdf.set_font("Helvetica", "", 10.5)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 5.5, _san(block.get("text", "")))
                pdf.ln(1)

            elif bt == "spacer":
                pdf.ln(block.get("height", 5))

            elif bt == "divider":
                pdf.ln(3)
                pdf.set_draw_color(*gray)
                y = pdf.get_y()
                pdf.line(m["left"] + 30, y, pw - m["right"] - 30, y)
                pdf.ln(3)

            elif bt == "tip":
                pdf.ln(2)
                bg = (235, 245, 242)
                pdf.set_fill_color(*bg)
                pdf.set_font("Helvetica", "B", 9.5)
                pdf.set_text_color(*teal)
                pdf.cell(pw - m["left"] - m["right"], 5, " TIP", new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 5.5, _san(block.get("text", "")))
                pdf.ln(2)

            elif bt == "exercise":
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", 11)
                pdf.set_text_color(*teal)
                pdf.cell(0, 6, "Exercise", new_x="LMARGIN", new_y="NEXT")
                pdf.set_font("Helvetica", "", 10.5)
                pdf.set_text_color(*charcoal)
                pdf.multi_cell(pw - m["left"] - m["right"], 5.5, _san(block.get("prompt", "")))
                instructions = block.get("instructions", "")
                if instructions:
                    pdf.set_font("Helvetica", "I", 9.5)
                    pdf.set_text_color(*gray)
                    pdf.multi_cell(pw - m["left"] - m["right"], 5, _san(instructions))
                pdf.set_draw_color(*gray)
                for _ in range(block.get("lines", 3)):
                    pdf.ln(8)
                    y = pdf.get_y()
                    pdf.line(m["left"], y, pw - m["right"], y)
                pdf.ln(4)

            elif bt == "reflection":
                pdf.ln(2)
                pdf.set_font("Helvetica", "BI", 10.5)
                pdf.set_text_color(*teal)
                pdf.multi_cell(pw - m["left"] - m["right"], 6, _san(block.get("prompt", "")))
                pdf.set_draw_color(*gray)
                for _ in range(6):
                    pdf.ln(7)
                    y = pdf.get_y()
                    pdf.line(m["left"], y, pw - m["right"], y)

            elif bt == "checklist":
                pdf.ln(2)
                title_text = block.get("title", "")
                if title_text:
                    pdf.set_font("Helvetica", "B", 11)
                    pdf.set_text_color(*charcoal)
                    pdf.cell(0, 6, _san(title_text), new_x="LMARGIN", new_y="NEXT")
                    pdf.ln(2)
                pdf.set_font("Helvetica", "", 10.5)
                pdf.set_text_color(*charcoal)
                for item in block.get("items", []):
                    x0 = pdf.get_x()
                    pdf.set_draw_color(*teal)
                    pdf.set_line_width(0.3)
                    box_size = 4
                    y0 = pdf.get_y()
                    pdf.rect(x0, y0 + 1, box_size, box_size)
                    pdf.set_x(x0 + box_size + 4)
                    pdf.multi_cell(pw - m["left"] - m["right"] - box_size - 8, 5.5, _san(item))
                    pdf.ln(1)
                pdf.ln(2)

            elif bt == "bulleted_list":
                pdf.set_font("Helvetica", "", 10.5)
                pdf.set_text_color(*charcoal)
                for item in block.get("items", []):
                    pdf.set_x(pdf.get_x() + 5)
                    pdf.cell(5, 5.5, "-")
                    pdf.multi_cell(pw - m["left"] - m["right"] - 15, 5.5, _san(item))
                pdf.ln(2)

            elif bt == "numbered_list":
                pdf.set_font("Helvetica", "", 10.5)
                pdf.set_text_color(*charcoal)
                for i, item in enumerate(block.get("items", []), 1):
                    pdf.set_x(pdf.get_x() + 5)
                    pdf.cell(8, 5.5, f"{i}.")
                    pdf.multi_cell(pw - m["left"] - m["right"] - 18, 5.5, _san(item))
                pdf.ln(2)

            elif bt in ("table", "tracker_table"):
                pdf.ln(2)
                headers = block.get("headers", [])
                rows = block.get("rows", [])
                col_w = (pw - m["left"] - m["right"]) / max(len(headers), 1)
                if headers:
                    pdf.set_font("Helvetica", "B", 9)
                    pdf.set_fill_color(*teal)
                    pdf.set_text_color(255, 255, 255)
                    for h in headers:
                        pdf.cell(col_w, 7, _san(f" {h}"), border=1, fill=True)
                    pdf.ln()
                pdf.set_font("Helvetica", "", 9)
                pdf.set_text_color(*charcoal)
                for row in rows:
                    row_h = 6
                    for cell_text in row:
                        pdf.cell(col_w, row_h, _san(f" {str(cell_text)}"), border=1)
                    pdf.ln()
                pdf.ln(2)

        out_path = TEMPLATES_DIR / f"{slug}.pdf"
        pdf.output(str(out_path))
        return out_path

    # ══════════════════════════════════════════════════════════════════════════
    # MARKDOWN RENDERER
    # ══════════════════════════════════════════════════════════════════════════

    def _render_markdown(self, title: str, blocks: list[dict], slug: str) -> Path:
        """Render template as Markdown."""
        lines = [f"# {title}", "", "---", ""]
        for block in blocks:
            bt = block.get("type", "")
            if bt == "title_page":
                continue
            elif bt == "heading1":
                lines.extend([f"# {block.get('text', '')}", ""])
            elif bt == "heading2":
                lines.extend([f"## {block.get('text', '')}", ""])
            elif bt == "heading3":
                lines.extend([f"### {block.get('text', '')}", ""])
            elif bt == "body":
                lines.extend([block.get("text", ""), ""])
            elif bt == "spacer":
                lines.append("")
            elif bt == "divider":
                lines.extend(["", "---", ""])
            elif bt == "tip":
                lines.extend(["> **TIP:** " + block.get("text", ""), ""])
            elif bt == "exercise":
                lines.extend([f"**{block.get('prompt', '')}**", ""])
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
            elif bt in ("table", "tracker_table"):
                headers = block.get("headers", [])
                rows = block.get("rows", [])
                if headers:
                    lines.append("| " + " | ".join(headers) + " |")
                    lines.append("|" + "|".join([" --- "] * len(headers)) + "|")
                for row in rows:
                    lines.append("| " + " | ".join(str(c) for c in row) + " |")
                lines.append("")
            elif bt == "page_break":
                lines.extend(["", "---", ""])
        out_path = TEMPLATES_DIR / f"{slug}.md"
        out_path.write_text("\n".join(lines), encoding="utf-8")
        return out_path


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Template Engine")
    parser.add_argument("--template-type", choices=TemplateEngine().list_types(), required=True)
    parser.add_argument("--title", required=True, help="Template title")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    engine = TemplateEngine()
    result = engine.generate(
        template_type=args.template_type,
        title=args.title,
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        status = result.get("status", "unknown")
        print(f"\n[{'OK' if status == 'completed' else 'FAIL'}] Template Engine — {status.upper()}")
        if status == "error":
            print(f"  Error: {result.get('error', '')}")
            sys.exit(1)
        print(f"  Title:        {result['title']}")
        print(f"  Type:         {result['template_type']}")
        print(f"  Generated:    {result['generated_at']}")
        print(f"  Formats:")
        for fmt, path in result["formats"].items():
            print(f"    {fmt.upper():8s} → {path}")
        print()


if __name__ == "__main__":
    main()
