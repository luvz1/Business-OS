#!/usr/bin/env python3
"""Generate the 7-Day Calm Mind Starter lead magnet PDF from Offer/lead-magnet.md."""
import os
import re
from pathlib import Path
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
LEAD_MAGNET_MD = ROOT / "Offer" / "lead-magnet.md"
OUTPUT_DIR = ROOT / "Products" / "Lead-Magnets"
OUTPUT_FILE = OUTPUT_DIR / "7-Day-Calm-Mind-Starter.pdf"

COLOR_PRIMARY = (45, 115, 85)
COLOR_SECONDARY = (60, 65, 75)
COLOR_ACCENT = (230, 245, 235)
COLOR_TEXT = (35, 35, 38)
COLOR_SUBTLE = (120, 125, 130)
COLOR_WHITE = (255, 255, 255)


def clean(s):
    r = {chr(8212): '---', chr(8211): '--', chr(8216): "'", chr(8217): "'",
         chr(8220): '"', chr(8221): '"', chr(8230): '...', chr(8226): '-',
         chr(10003): 'v', chr(10004): 'v', chr(8594): '->', chr(8592): '<-',
         chr(8593): '^', chr(8595): 'v', chr(9679): '*', chr(9654): '>',
         chr(9664): '<', chr(8265): '?!', chr(174): '(R)', chr(8482): '(TM)'}
    for k, v in r.items():
        s = s.replace(k, v)
    return s


class LeadMagnetPDF(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(*COLOR_SUBTLE)
            self.cell(0, 8, "7-Day Calm Mind Starter", align="L")
            self.cell(0, 8, f"Page {self.page_no()}", align="R", new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(*COLOR_SUBTLE)
            self.line(10, 16, 200, 16)
            self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 7)
        self.set_text_color(*COLOR_SUBTLE)
        self.cell(0, 10, "The Calm Mind Blueprint | blueprintstudios.gumroad.com", align="C")

    def stitle(self, title):
        self.set_font("Helvetica", "B", 16)
        self.set_text_color(*COLOR_PRIMARY)
        self.ln(4)
        self.multi_cell(0, 8, clean(title))
        self.set_draw_color(*COLOR_PRIMARY)
        self.set_line_width(0.5)
        y = self.get_y()
        self.line(10, y, 100, y)
        self.ln(4)

    def sub(self, title):
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*COLOR_SECONDARY)
        self.ln(2)
        self.multi_cell(0, 7, clean(title))
        self.ln(1)

    def body(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*COLOR_TEXT)
        self.multi_cell(0, 5.5, clean(text))
        self.ln(1)

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*COLOR_TEXT)
        x0 = self.l_margin
        self.set_xy(x0 + 8, self.get_y())
        self.multi_cell(0, 5.5, "- " + clean(text), new_x="LMARGIN", new_y="NEXT")

    def step(self, number, text):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*COLOR_PRIMARY)
        x0 = self.l_margin
        self.set_xy(x0 + 8, self.get_y())
        self.cell(6, 5.5, f"{number}.", new_x="END")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*COLOR_TEXT)
        self.multi_cell(0, 5.5, clean(text), new_x="LMARGIN", new_y="NEXT")

    def infobar(self, label, value):
        self.set_fill_color(*COLOR_ACCENT)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*COLOR_PRIMARY)
        self.cell(22, 7, f" {label}:", fill=True, new_x="END")
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*COLOR_TEXT)
        self.multi_cell(0, 7, f" {clean(value)}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)


def make_pdf():
    md = LEAD_MAGNET_MD.read_text(encoding="utf-8")
    pdf = LeadMagnetPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    # -- COVER --
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(*COLOR_PRIMARY)
    pdf.multi_cell(0, 14, "7-Day Calm Mind\nStarter", align="C")
    pdf.ln(6)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(*COLOR_SECONDARY)
    pdf.multi_cell(0, 7, "Your First Week of Anxiety Relief", align="C")
    pdf.ln(4)
    pdf.multi_cell(0, 7, "7 Techniques from The Calm Mind Blueprint", align="C")
    pdf.ln(20)
    pdf.set_draw_color(*COLOR_PRIMARY)
    pdf.set_line_width(0.8)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*COLOR_SUBTLE)
    pdf.multi_cell(0, 6, "blueprintstudios.gumroad.com", align="C")
    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(0, 6, "The same tools used in therapy sessions that cost $150-$250 each", align="C")

    # -- WELCOME --
    pdf.add_page()
    pdf.stitle("Welcome")
    pdf.body("You're here because anxiety has been running the show. You're not alone - and this isn't another 'just breathe' platitude.")
    pdf.body("These 7 techniques come directly from The Calm Mind Blueprint ($19, 325+ pages, 21 techniques). They're the ones that work fastest when you're starting out. No theory. No fluff. Just what you can do, starting today.")
    pdf.ln(4)
    pdf.sub("What's Inside:")
    pdf.ln(2)
    days = [
        ("Day 1:", "Physiological Sighing", "The 30-second nervous system reset"),
        ("Day 2:", "Box Breathing", "The 4-count reset used by Navy SEALs"),
        ("Day 3:", "5-4-3-2-1 Grounding", "Stop panic in its tracks"),
        ("Day 4:", "STOP Technique", "The pause button for reactive moments"),
        ("Day 5:", "Progressive Muscle Relaxation", "Release tension you hold"),
        ("Day 6:", "RAIN Method", "Process emotions without overwhelm"),
        ("Day 7:", "21-Day Action Plan Preview", "Complete system for lasting change"),
    ]
    for d, tech, desc in days:
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*COLOR_PRIMARY)
        pdf.cell(12, 6, clean(d))
        pdf.set_font("Helvetica", "B", 9)
        pdf.set_text_color(*COLOR_SECONDARY)
        pdf.cell(52, 6, clean(tech))
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*COLOR_TEXT)
        pdf.multi_cell(0, 6, clean(desc), new_x="LMARGIN", new_y="NEXT")

    # -- Parse techniques from markdown --
    sections = md.split("\n## ")
    for section in sections:
        if section.startswith("# "):
            continue
        if section.startswith("Ready for"):
            break
        lines = section.strip().split("\n")
        if not lines:
            continue
        title = lines[0].strip()
        content_lines = lines[1:]

        pdf.add_page()
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(*COLOR_PRIMARY)
        pdf.multi_cell(0, 10, clean(title))
        pdf.ln(2)
        pdf.set_draw_color(*COLOR_PRIMARY)
        pdf.set_line_width(0.4)
        pdf.line(10, pdf.get_y(), 200, pdf.get_y())
        pdf.ln(4)

        for line in content_lines:
            line = line.strip()
            if not line or line.startswith("---") or line.startswith("| "):
                continue
            if line.startswith("**When:**"):
                pdf.infobar("WHEN", line.replace("**When:**", "").strip())
            elif line.startswith("**How:**"):
                pdf.sub("How to Do It")
            elif line.startswith("**Why it works:**"):
                pdf.infobar("WHY IT WORKS", line.replace("**Why it works:**", "").strip())
            elif line.startswith("**Your cue:**"):
                pdf.infobar("YOUR CUE", line.replace("**Your cue:**", "").strip())
            elif re.match(r'^\d+\.\s', line):
                num = line.split(".")[0]
                text = line[len(num)+1:].strip()
                pdf.step(num, text)
            elif line.startswith("- "):
                pdf.bullet(line[2:])
            else:
                pdf.body(line)

    # -- CTA PAGE --
    pdf.add_page()
    pdf.ln(30)
    pdf.set_font("Helvetica", "B", 22)
    pdf.set_text_color(*COLOR_PRIMARY)
    pdf.multi_cell(0, 12, "Ready for the\nComplete System?", align="C")
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*COLOR_SECONDARY)
    pdf.multi_cell(0, 7, "Get all 21 techniques, printable worksheets, and the complete 21-day action plan.", align="C")
    pdf.ln(12)
    pdf.set_fill_color(*COLOR_PRIMARY)
    pdf.set_text_color(*COLOR_WHITE)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_x(40)
    pdf.cell(130, 14, "  Get The Calm Mind Blueprint - $19  ", fill=True, align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(*COLOR_SUBTLE)
    pdf.multi_cell(0, 5, "blueprintstudios.gumroad.com/l/the-calm-mind-blueprint", align="C")
    pdf.ln(6)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(*COLOR_SUBTLE)
    pdf.multi_cell(0, 5, "325+ pages | 21 clinically-based techniques | Printable worksheets | 21-day action plan", align="C")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT_FILE))
    print(f"\n  LEAD MAGNET PDF GENERATED:")
    print(f"  File: {OUTPUT_FILE}")
    print(f"  Size: {os.path.getsize(OUTPUT_FILE) / 1024:.1f} KB")
    print(f"  Pages: {pdf.page_no()}")


if __name__ == "__main__":
    make_pdf()
