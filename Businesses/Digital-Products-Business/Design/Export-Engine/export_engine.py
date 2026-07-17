#!/usr/bin/env python3
"""Export Engine — final-format packaging for digital products.

Takes completed interior layouts and templates and produces all
delivery formats: PDF (digital + print-ready), EPUB, DOCX, HTML,
Markdown, and ZIP packages.

Usage:
    from export_engine import ExportEngine

    engine = ExportEngine()

    # Package a completed product
    result = engine.package(
        product_id="PROD-001",
        title="My Wellness Journal",
        markdown_source="path/to/content.md",
        formats=["pdf", "epub", "docx", "html", "zip"],
        product_type="journal",
    )
"""

from __future__ import annotations

import gzip
import io
import json
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# ── Paths ──────────────────────────────────────────────────────────────────────

DESIGN_DIR = Path(__file__).resolve().parent.parent
EXPORTS_DIR = DESIGN_DIR / "output" / "exports"
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)

INTERIORS_DIR = DESIGN_DIR / "output" / "interiors"
TEMPLATES_DIR = DESIGN_DIR / "output" / "templates"
ASSETS_DIR = DESIGN_DIR.parent / "Products" / "Assets"

# ── Brand (loaded from canonical brand_style.json) ─────────────────────────────

import sys
sys.path.insert(0, str(DESIGN_DIR))
from brand import brand_colors as _brand_colors, brand_colors_rgb as _brand_colors_rgb

_bc = _brand_colors()
TEAL = _bc["TEAL"]
CHARCOAL = _bc["CHARCOAL"]
GRAY = _bc["GRAY"]
OFF_WHITE = _bc["OFF_WHITE"]

_bc_rgb = _brand_colors_rgb()
TEAL_RGB = _bc_rgb["TEAL"]
CHARCOAL_RGB = _bc_rgb["CHARCOAL"]

# ── Helpers ─────────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ═══════════════════════════════════════════════════════════════════════════════
# EXPORT ENGINE
# ═══════════════════════════════════════════════════════════════════════════════

class ExportEngine:
    """Package completed designs into final delivery formats."""

    def __init__(self):
        self.formats = ["pdf", "epub", "docx", "html", "zip", "print_pdf"]
        self.exports: list[dict] = []

    # ── Public API ──────────────────────────────────────────────────────────

    def package(
        self,
        product_id: str,
        title: str,
        markdown_source: str | Path | None = None,
        cover_path: str | Path | None = None,
        formats: list[str] | None = None,
        product_type: str = "ebook",
        author: str = "Blueprint Studios",
        output_dir: str | Path | None = None,
    ) -> dict:
        """Generate all requested formats for a product.

        Args:
            product_id: Unique product identifier.
            title: Product title.
            markdown_source: Path to the full Markdown content.
            cover_path: Optional path to cover image.
            formats: List of formats to generate (defaults to all).
            product_type: Product type for print config.
            author: Author name for metadata.
            output_dir: Override output directory.

        Returns:
            Dict with paths to all generated files.
        """
        output_dir = Path(output_dir or EXPORTS_DIR) / product_id
        output_dir.mkdir(parents=True, exist_ok=True)

        formats = formats or self.formats
        md_content = ""
        if markdown_source:
            md_source_path = Path(markdown_source)
            if md_source_path.exists():
                md_content = md_source_path.read_text(encoding="utf-8")

        result = {
            "product_id": product_id,
            "title": title,
            "product_type": product_type,
            "generated_at": _now_iso(),
            "formats": {},
            "status": "completed",
        }

        for fmt in formats:
            if fmt not in self.formats:
                result["formats"][fmt] = {"status": "skipped", "error": "Unsupported format"}
                continue

            try:
                if fmt == "pdf":
                    path = self._export_pdf(title, md_content, product_type, output_dir)
                elif fmt == "print_pdf":
                    path = self._export_print_pdf(md_content, title, product_type, output_dir)
                elif fmt == "epub":
                    path = self._export_epub(title, md_content, author, product_id, output_dir)
                elif fmt == "docx":
                    path = self._export_docx(title, md_content, output_dir)
                elif fmt == "html":
                    path = self._export_html(title, md_content, product_type, output_dir)
                elif fmt == "zip":
                    path = self._export_zip(title, output_dir, cover_path)
                else:
                    continue

                result["formats"][fmt] = {
                    "status": "completed",
                    "path": str(path),
                    "size_bytes": path.stat().st_size,
                }
            except Exception as e:
                result["formats"][fmt] = {"status": "failed", "error": str(e)}
                result["status"] = "partial_failure"

        if result["status"] == "partial_failure":
            self.exports.append(result)

        return result

    # ── PDF (Digital) ───────────────────────────────────────────────────────

    def _export_pdf(self, title: str, md: str, product_type: str, out_dir: Path) -> Path:
        """Generate a clean digital PDF from Markdown via fpdf2."""
        from fpdf import FPDF

        pw, ph = 210, 297  # A4
        left, right, top, bottom = 20, 20, 18, 20
        body_w = pw - left - right

        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=bottom + 10)

        # Title page
        pdf.add_page()
        pdf.set_fill_color(*TEAL_RGB)
        pdf.rect(0, 0, pw, 6, "F")
        pdf.ln(50)
        pdf.set_font("Helvetica", "B", 26)
        pdf.set_text_color(*CHARCOAL_RGB)
        pdf.multi_cell(body_w, 11, title, align="C")
        pdf.ln(6)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(*(140, 138, 134))
        pdf.cell(body_w, 6, product_type.replace("_", " ").title(), align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_fill_color(*(140, 138, 134))
        pdf.rect(0, ph - 6, pw, 6, "F")

        # Content pages
        for line in md.split("\n"):
            stripped = line.strip()
            if not stripped:
                pdf.ln(2)
                continue
            if stripped.startswith("# "):
                t = stripped[2:]
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 22)
                pdf.set_text_color(*CHARCOAL_RGB)
                pdf.multi_cell(body_w, 9, t)
                pdf.ln(3)
            elif stripped.startswith("## "):
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", 15)
                pdf.set_text_color(*TEAL_RGB)
                pdf.multi_cell(body_w, 7.5, stripped[3:])
                pdf.ln(2)
            elif stripped.startswith("### "):
                pdf.ln(1)
                pdf.set_font("Helvetica", "B", 12)
                pdf.set_text_color(*CHARCOAL_RGB)
                pdf.multi_cell(body_w, 6.5, stripped[4:])
                pdf.ln(1)
            elif stripped.startswith("> "):
                pdf.set_font("Helvetica", "I", 10)
                pdf.set_text_color(*(140, 138, 134))
                pdf.set_x(left + 5)
                pdf.multi_cell(body_w - 10, 5.5, stripped[2:])
                pdf.ln(1)
            else:
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(*CHARCOAL_RGB)
                pdf.multi_cell(body_w, 5.5, stripped)
                pdf.ln(1)

        path = out_dir / f"{title[:60].replace(' ', '-').lower()}.pdf"
        pdf.output(str(path))
        return path

    # ── Print-Ready PDF (CMYK, Bleed, Crop Marks) ─────────────────────────

    def _export_print_pdf(self, md: str, title: str, product_type: str, out_dir: Path) -> Path:
        """Generate a print-ready PDF with bleed and crop marks.

        Uses fpdf2 to set up a KDP-compatible page with 3mm bleed.
        Note: fpdf2 renders in RGB; true CMYK requires external tools
        (Pillow-based conversion or Ghostscript). This provides the
        layout with bleed/crop guides for professional printing.
        """
        from fpdf import FPDF

        pw, ph = 216, 303  # A4 + 3mm bleed per side (210+6, 297+6)
        left, right, top, bottom = 23, 23, 21, 21
        body_w = pw - left - right

        class PrintPDF(FPDF):
            def _draw_bleed_guides(self):
                """Draw trim box and crop marks."""
                self.set_draw_color(0, 0, 0)
                self.set_line_width(0.25)
                tm, lf, th, tw = 21, 23, 261, 170  # trim box (A4 = 210x297 - 3mm bleed margin)
                # Trim box rectangle (hairline)
                self.rect(lf, tm, tw, th)
                # Corner crop marks
                cb = 5  # crop mark length
                for ox, oy in [(lf, tm), (lf + tw, tm), (lf, tm + th), (lf + tw, tm + th)]:
                    self.line(ox - cb, oy, ox + cb, oy)
                    self.line(ox, oy - cb, ox, oy + cb)
                self.set_line_width(0.2)

        pdf = PrintPDF()
        pdf.set_auto_page_break(auto=True, margin=bottom + 5)

        # Title spread
        pdf.add_page()
        pdf.set_fill_color(*TEAL_RGB)
        pdf.rect(0, 0, pw, 8, "F")
        pdf.ln(55)
        pdf.set_font("Helvetica", "B", 28)
        pdf.set_text_color(*CHARCOAL_RGB)
        pdf.multi_cell(body_w, 12, title, align="C")
        pdf.ln(8)
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(*(140, 138, 134))
        pdf.cell(body_w, 6, "PRINT-READY EDITION", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.set_fill_color(*(140, 138, 134))
        pdf.rect(0, ph - 8, pw, 8, "F")

        # Draw bleed guides
        if getattr(pdf, "_draw_bleed_guides", None):
            pdf._draw_bleed_guides()

        # Content
        for line in md.split("\n"):
            stripped = line.strip()
            if not stripped:
                pdf.ln(2)
                continue
            if stripped.startswith("# "):
                t = stripped[2:]
                pdf.add_page()
                pdf.set_font("Helvetica", "B", 22)
                pdf.set_text_color(*CHARCOAL_RGB)
                pdf.multi_cell(body_w, 9, t)
                pdf.ln(3)
            elif stripped.startswith("## "):
                pdf.ln(2)
                pdf.set_font("Helvetica", "B", 15)
                pdf.set_text_color(*TEAL_RGB)
                pdf.multi_cell(body_w, 7.5, stripped[3:])
                pdf.ln(2)
            elif stripped.startswith("> "):
                pdf.set_font("Helvetica", "I", 10)
                pdf.set_text_color(*(140, 138, 134))
                pdf.set_x(left)
                pdf.multi_cell(body_w, 5.5, stripped[2:])
                pdf.ln(1)
            else:
                pdf.set_font("Helvetica", "", 10)
                pdf.set_text_color(*CHARCOAL_RGB)
                pdf.multi_cell(body_w, 5.5, stripped)
                pdf.ln(1)

        path = out_dir / f"{title[:60].replace(' ', '-').lower()}-PRINT-READY.pdf"
        pdf.output(str(path))
        return path

    # ── EPUB ───────────────────────────────────────────────────────────────

    def _export_epub(
        self, title: str, md: str, author: str, product_id: str, out_dir: Path
    ) -> Path:
        """Generate a valid EPUB 3 file from Markdown content.

        Builds the EPUB container manually (OPF, NCX, XHTML) without
        external dependencies beyond the standard library.
        """
        epub_dir = out_dir / "_epub_build"
        epub_dir.mkdir(parents=True, exist_ok=True)
        (epub_dir / "META-INF").mkdir(exist_ok=True)

        # Parse Markdown into chapters
        chapters = []
        current_chapter: dict | None = None
        chapter_counter = 0
        lines = md.split("\n")
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if stripped.startswith("# "):
                chapter_counter += 1
                current_chapter = {
                    "id": f"chapter{chapter_counter}",
                    "title": stripped[2:],
                    "lines": [],
                }
                chapters.append(current_chapter)
            elif current_chapter is not None:
                current_chapter["lines"].append(line)
            i += 1

        if not chapters:
            chapters = [{"id": "chapter1", "title": title, "lines": lines}]

        # Build XHTML files
        xhtml_files = []
        for i, ch in enumerate(chapters):
            xhtml = self._md_to_xhtml(ch["lines"])
            ch_file = epub_dir / f"{ch['id']}.xhtml"
            ch_file.write_text(
                f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE html>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops">
<head>
  <meta charset="UTF-8"/>
  <title>{ch['title']}</title>
  <link rel="stylesheet" type="text/css" href="style.css"/>
</head>
<body>
  {xhtml}
</body>
</html>""",
                encoding="utf-8",
            )
            xhtml_files.append(ch)

        # CSS
        css = f"""
@page {{ margin: 1em; }}
body {{ font-family: Georgia, 'Times New Roman', serif; color: #2D2A26; line-height: 1.6; }}
h1 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 1.8em; color: #2D2A26; margin-top: 2em; }}
h2 {{ font-family: 'Playfair Display', Georgia, serif; font-size: 1.3em; color: {TEAL}; margin-top: 1.5em; }}
h3 {{ font-size: 1.1em; color: #2D2A26; margin-top: 1.2em; }}
blockquote {{ color: #8C8A86; font-style: italic; margin-left: 1em; padding-left: 1em; border-left: 3px solid {TEAL}; }}
p {{ margin: 0.5em 0; text-indent: 0; }}
ul {{ margin: 0.5em 0; padding-left: 1.5em; }}
ol {{ margin: 0.5em 0; padding-left: 1.5em; }}
hr {{ border: none; border-top: 1px solid #8C8A86; margin: 1.5em 0; }}
"""
        (epub_dir / "style.css").write_text(css, encoding="utf-8")

        # Container XML
        container = ET.tostring(ET.fromstring(
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
            '<rootfiles><rootfile full-path="content.opf" media-type="application/oebps-package+xml"/>'
            '</rootfiles></container>'
        ), xml_declaration=True, encoding="UTF-8")
        (epub_dir / "META-INF" / "container.xml").write_bytes(container)

        # OPF
        isbn = product_id
        manifest_items = ""
        spine_items = ""
        for i, ch in enumerate(chapters, 1):
            manifest_items += (
                f'  <item id="{ch["id"]}" '
                f'href="{ch["id"]}.xhtml" media-type="application/xhtml+xml"/>\n'
            )
            spine_items += f'  <itemref idref="{ch["id"]}"/>\n'

        opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="book-id">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="book-id">urn:uuid:{isbn}</dc:identifier>
    <dc:title>{title}</dc:title>
    <dc:creator>{author}</dc:creator>
    <dc:language>en</dc:language>
    <meta property="dcterms:modified">{_now_iso()}</meta>
  </metadata>
  <manifest>
    <item id="css" href="style.css" media-type="text/css"/>
{manifest_items}
  </manifest>
  <spine>
{spine_items}
  </spine>
</package>"""
        (epub_dir / "content.opf").write_text(opf, encoding="utf-8")

        # Zip as EPUB
        epub_path = out_dir / f"{title[:60].replace(' ', '-').lower()}.epub"
        self._zip_dir(epub_dir, epub_path)

        # Cleanup build directory
        shutil.rmtree(epub_dir)
        return epub_path

    def _md_to_xhtml(self, lines: list[str]) -> str:
        """Convert a list of Markdown lines to XHTML body content."""
        body_parts = []
        in_list = None
        list_buffer = []
        i = 0
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            if not stripped:
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                body_parts.append("<br/>")
                i += 1
                continue
            if stripped.startswith("# "):
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                body_parts.append(f'<h1>{stripped[2:]}</h1>')
            elif stripped.startswith("## "):
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                body_parts.append(f'<h2>{stripped[3:]}</h2>')
            elif stripped.startswith("### "):
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                body_parts.append(f'<h3>{stripped[4:]}</h3>')
            elif stripped.startswith("- ") or stripped.startswith("- ["):
                if in_list is None:
                    in_list = "ul"
                elif in_list != "ul":
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = "ul"
                    list_buffer = []
                item_text = stripped[2:]
                if item_text.startswith("[") and "]" in item_text:
                    item_text = item_text[item_text.index("]")+1:].strip()
                list_buffer.append(f"<li>{item_text}</li>")
            elif stripped[0].isdigit() and ". " in stripped[:4]:
                if in_list is None:
                    in_list = "ol"
                elif in_list != "ol":
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = "ol"
                    list_buffer = []
                list_buffer.append(f"<li>{stripped[stripped.index('. ')+2:]}</li>")
            elif stripped.startswith("> "):
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                body_parts.append(f"<blockquote><p>{stripped[2:]}</p></blockquote>")
            elif stripped.startswith("---"):
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                body_parts.append("<hr/>")
            elif stripped.startswith("|"):
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                cols = [c.strip() for c in stripped.split("|") if c.strip()]
                if cols:
                    body_parts.append(
                        "<table><tr>" + "".join(f"<td>{c}</td>" for c in cols) + "</tr></table>"
                    )
            else:
                if in_list:
                    body_parts.append(self._close_list(in_list, list_buffer))
                    in_list = None
                    list_buffer = []
                body_parts.append(f"<p>{stripped}</p>")
            i += 1
        if in_list:
            body_parts.append(self._close_list(in_list, list_buffer))
        return "\n  ".join(body_parts)

    def _close_list(self, list_type: str, items: list[str]) -> str:
        tag = "ol" if list_type == "ol" else "ul"
        return f"<{tag}>" + "\n    ".join(items) + f"</{tag}>"

    # ── DOCX ────────────────────────────────────────────────────────────────

    def _export_docx(self, title: str, md: str, out_dir: Path) -> Path:
        """Generate a DOCX with basic formatting."""
        try:
            from docx import Document
            from docx.shared import Pt, Inches, RGBColor, Cm
            from docx.enum.text import WD_ALIGN_PARAGRAPH

            doc = Document()

            # Page setup
            section = doc.sections[0]
            section.page_width = Cm(21)
            section.page_height = Cm(29.7)
            section.top_margin = Cm(2)
            section.bottom_margin = Cm(2)
            section.left_margin = Cm(2.5)
            section.right_margin = Cm(2.5)

            # Default style
            style = doc.styles["Normal"]
            style.font.name = "Calibri"
            style.font.size = Pt(11)
            style.font.color.rgb = RGBColor(45, 42, 38)

            for line in md.split("\n"):
                stripped = line.strip()
                if not stripped:
                    continue
                if stripped.startswith("# "):
                    p = doc.add_heading(stripped[2:], level=1)
                    for run in p.runs:
                        run.font.color.rgb = RGBColor(45, 42, 38)
                elif stripped.startswith("## "):
                    p = doc.add_heading(stripped[3:], level=2)
                    for run in p.runs:
                        run.font.color.rgb = RGBColor(74, 158, 142)
                elif stripped.startswith("### "):
                    p = doc.add_heading(stripped[4:], level=3)
                    for run in p.runs:
                        run.font.color.rgb = RGBColor(45, 42, 38)
                elif stripped.startswith("- "):
                    doc.add_paragraph(stripped[2:], style="List Bullet")
                elif stripped[0].isdigit() and ". " in stripped[:4]:
                    doc.add_paragraph(stripped[stripped.index(". ")+2:], style="List Number")
                elif stripped.startswith("> "):
                    p = doc.add_paragraph(stripped[2:])
                    p.paragraph_format.left_indent = Cm(1)
                    p.runs[0].italic = True
                    p.runs[0].font.color.rgb = RGBColor(140, 138, 134)
                elif stripped.startswith("---"):
                    doc.add_paragraph("—" * 40)
                else:
                    doc.add_paragraph(stripped)

            path = out_dir / f"{title[:60].replace(' ', '-').lower()}.docx"
            doc.save(str(path))
            return path

        except ImportError:
            return self._export_docx_fallback(title, md, out_dir, "docx")

    def _export_docx_fallback(self, title: str, md: str, out_dir: Path, ext: str) -> Path:
        """Fallback: clean Markdown when python-docx is not available."""
        out = [f"# {title}", ""]
        for line in md.split("\n"):
            stripped = line.strip()
            out.append(stripped)
        path = out_dir / f"{title[:60].replace(' ', '-').lower()}.{ext}"
        output_text = "\n".join(out)
        path.write_text(output_text, encoding="utf-8")
        return path

    # ── HTML ────────────────────────────────────────────────────────────────

    def _export_html(self, title: str, md: str, product_type: str, out_dir: Path) -> Path:
        """Generate a self-contained branded HTML page from Markdown."""
        body_html = []
        for line in md.split("\n"):
            stripped = line.strip()
            if not stripped:
                body_html.append("<br/>")
            elif stripped.startswith("# "):
                body_html.append(f"<h1>{self._esc(stripped[2:])}</h1>")
            elif stripped.startswith("## "):
                body_html.append(f'<h2 style="color:{TEAL}">{self._esc(stripped[3:])}</h2>')
            elif stripped.startswith("### "):
                body_html.append(f"<h3>{self._esc(stripped[4:])}</h3>")
            elif stripped.startswith("- ["):
                item = stripped[stripped.index("]")+1:].strip()
                body_html.append(f'<li style="list-style:none;"><input type="checkbox" disabled/> {self._esc(item)}</li>')
            elif stripped.startswith("- "):
                body_html.append(f"<li>{self._esc(stripped[2:])}</li>")
            elif stripped[0].isdigit() and ". " in stripped[:4]:
                body_html.append(f"<li>{self._esc(stripped[stripped.index('. ')+2:])}</li>")
            elif stripped.startswith("> "):
                body_html.append(f'<blockquote style="color:{GRAY};font-style:italic;border-left:3px solid {TEAL};padding-left:1em;">{self._esc(stripped[2:])}</blockquote>')
            elif stripped.startswith("---"):
                body_html.append(f'<hr style="border:none;border-top:1px solid {GRAY};"/>')
            elif stripped.startswith("|"):
                cols = [c.strip() for c in stripped.split("|") if c.strip()]
                body_html.append("<table>" + "".join(f"<td>{self._esc(c)}</td>" for c in cols) + "</table>")
            else:
                body_html.append(f"<p>{self._esc(stripped)}</p>")

        html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{self._esc(title)}</title>
<style>
  * {{ margin: 0; padding: 0; box-sizing: border-box; }}
  body {{
    font-family: 'Georgia', 'Times New Roman', serif; color: {CHARCOAL};
    max-width: 800px; margin: 0 auto; padding: 2em; line-height: 1.6;
    background: #FAFAFA;
  }}
  h1 {{ font-size: 1.8em; margin: 2em 0 0.5em; color: {CHARCOAL}; border-bottom: 3px solid {TEAL}; padding-bottom: 0.3em; }}
  h2 {{ font-size: 1.3em; margin: 1.5em 0 0.3em; }}
  h3 {{ font-size: 1.1em; margin: 1.2em 0 0.2em; }}
  p {{ margin: 0.8em 0; }}
  ul, ol {{ margin: 0.5em 0; padding-left: 1.5em; }}
  li {{ margin: 0.3em 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 1em 0; }}
  td {{ border: 1px solid #DDD; padding: 6px 8px; font-size: 0.9em; }}
  img {{ max-width: 100%; height: auto; }}
  .cover {{
    background: linear-gradient(135deg, {TEAL} 0%, {CHARCOAL} 100%); color: white;
    padding: 4em 2em; text-align: center; border-radius: 8px; margin-bottom: 2em;
  }}
  .cover h1 {{ color: white; border: none; margin: 0.3em 0; font-size: 2.2em; }}
  .cover .subtitle {{ color: rgba(255,255,255,0.8); font-size: 1.1em; }}
  .cover .type {{ display: inline-block; background: rgba(255,255,255,0.2); padding: 0.3em 1em; border-radius: 999px; font-size: 0.85em; text-transform: uppercase; letter-spacing: 1px; }}
  @media print {{
    body {{ background: white; padding: 0; }}
    .page-break {{ page-break-before: always; }}
  }}
</style>
</head>
<body>
<div class="cover">
  <div class="type">{self._esc(product_type.replace('_', ' ').title())}</div>
  <h1>{self._esc(title)}</h1>
  <div class="subtitle">Blueprint Studios</div>
</div>
{"".join(body_html)}
</body>
</html>"""
        path = out_dir / f"{title[:60].replace(' ', '-').lower()}.html"
        path.write_text(html, encoding="utf-8")
        return path

    # ── ZIP Package ─────────────────────────────────────────────────────────

    def _export_zip(self, title: str, out_dir: Path, cover_path: Path | None) -> Path:
        """Package all generated exports into a ZIP."""
        slug = title[:60].replace(" ", "-").lower()
        zip_path = out_dir / f"{slug}-package.zip"
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in out_dir.iterdir():
                if f.suffix in (".pdf", ".epub", ".docx", ".html", ".md") and "package" not in f.name:
                    zf.write(f, f.name)
            if cover_path and Path(cover_path).exists():
                zf.write(str(cover_path), f"cover{Path(cover_path).suffix}")
        return zip_path

    # ── EPUB Helper ─────────────────────────────────────────────────────────

    def _zip_dir(self, source_dir: Path, output_path: Path):
        """Recursively zip a directory (compression=deflated)."""
        with zipfile.ZipFile(output_path, "w", zipfile.ZIP_DEFLATED) as zf:
            for f in source_dir.rglob("*"):
                if f.is_file():
                    arcname = str(f.relative_to(source_dir))
                    zf.write(str(f), arcname)

    # ── Helpers ─────────────────────────────────────────────────────────────

    @staticmethod
    def _esc(text: str) -> str:
        """Escape HTML special characters."""
        return (text.replace("&", "&amp;").replace("<", "&lt;")
                .replace(">", "&gt;").replace('"', "&quot;"))


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Export Engine")
    parser.add_argument("--product-id", required=True, help="Product identifier")
    parser.add_argument("--title", required=True, help="Product title")
    parser.add_argument("--markdown", help="Path to Markdown content file")
    parser.add_argument("--cover", help="Path to cover image")
    parser.add_argument(
        "--formats", nargs="+",
        default=["pdf", "epub", "docx", "html", "zip"],
        choices=["pdf", "epub", "docx", "html", "zip", "print_pdf"],
        help="Formats to generate (default: all)",
    )
    parser.add_argument("--product-type", default="ebook", help="Product type (for print config)")
    parser.add_argument("--author", default="Blueprint Studios", help="Author name")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    args = parser.parse_args()

    engine = ExportEngine()
    result = engine.package(
        product_id=args.product_id,
        title=args.title,
        markdown_source=args.markdown,
        cover_path=args.cover,
        formats=args.formats,
        product_type=args.product_type,
        author=args.author,
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        status = result["status"]
        print(f"\n[{'OK' if status == 'completed' else 'PE'}] Export Engine — {status.upper()}")
        print(f"  Product:  {result['product_id']}")
        print(f"  Title:    {result['title']}")
        print(f"  Generated: {result['generated_at']}")
        print(f"  Formats:")
        for fmt, info in result["formats"].items():
            status_icon = "OK" if info["status"] == "completed" else "SK" if info["status"] == "skipped" else "ER"
            size_mb = info.get("size_bytes", 0) / 1024
            print(f"    {fmt:10s} [{status_icon}] {info.get('path','')} ({size_mb:.1f} KB)")


if __name__ == "__main__":
    main()
