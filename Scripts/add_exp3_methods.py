#!/usr/bin/env python3
"""Add expansion3 rendering methods to generate_blueprint_pdf.py"""
PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

new_methods = '''

    def add_step_expansion3(self, step_num):
        tr = exp3.TROUBLESHOOTING_EXPANDED.get(step_num)
        if tr:
            self.expanded_troubleshooting(step_num, tr)
        cs = exp3.CASE_STUDIES_EXTRA.get(step_num)
        if cs:
            for study in cs:
                self.case_study(study)
        journal = exp3.DAILY_PRACTICE_JOURNAL.get(step_num)
        if journal:
            self.daily_journal_page(step_num, journal)

    def expanded_troubleshooting(self, step_num, items):
        self.add_page()
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*C1)
        self.cell(0, 7, "Frequently Asked Questions (Extended)", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        for q, a in items:
            self.set_x(self.l_margin)
            self.h2(q)
            self.set_x(self.l_margin)
            self.body(a)

    def daily_journal_page(self, step_num, prompts):
        self.add_page()
        self.set_fill_color(*C1)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*C6)
        self.cell(0, 7, "  DAILY PRACTICE LOG", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        for line in prompts:
            if line.startswith("---"):
                self.set_font("Helvetica", "B", 10)
                self.set_text_color(*C1)
                self.set_x(self.l_margin)
                self.multi_cell(0, 6, clean(line.strip("- ")))
                self.ln(1)
            elif line.endswith(":"):
                self.set_font("Helvetica", "B", 9)
                self.set_text_color(*C2)
                self.set_x(self.l_margin)
                self.multi_cell(0, 5, clean(line))
            elif not line.strip():
                self.ln(1)
            else:
                self.set_font("Helvetica", "", 8.5)
                self.set_text_color(*C4)
                self.set_x(self.l_margin)
                self.multi_cell(0, 4.5, clean(line))
        self.ln(4)

    def glossary_section(self, entries):
        self.add_page()
        self.set_fill_color(*C1)
        self.rect(0, 20, 210, 30, "F")
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*C6)
        self.set_xy(10, 26)
        self.cell(0, 10, "Glossary", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(10, 36)
        self.cell(0, 10, "Key Terms and Concepts")
        self.ln(18)
        for term, definition in entries:
            self.set_x(self.l_margin)
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(*C1)
            self.multi_cell(0, 5.5, clean(term))
            self.set_x(self.l_margin)
            self.set_font("Helvetica", "", 9)
            self.set_text_color(*C4)
            self.multi_cell(0, 5, clean(definition))
            self.ln(3)

    def add_part_five_extra(self):
        self.expanded_section(exp3.PART_FIVE_EXTRA_THEMES)

    def add_part_four_extra(self):
        self.expanded_section(exp3.PART_FOUR_MOTIVATION)
'''

# Insert before the PART ONE header
content = content.replace(
    "\n# ═══════════════════════════════════════════════════════════════════\n# PART ONE: UNDERSTANDING",
    new_methods + "\n\n# ═══════════════════════════════════════════════════════════════════\n# PART ONE: UNDERSTANDING"
)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Added expansion3 methods successfully")
