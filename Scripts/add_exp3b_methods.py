#!/usr/bin/env python3
"""Add more rendering methods for expansion3 content to the PDF generator."""
PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

new_methods = '''

    def technique_summaries_section(self, summaries):
        self.add_page()
        self.set_fill_color(*C1)
        self.rect(0, 20, 210, 30, "F")
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*C6)
        self.set_xy(10, 26)
        self.cell(0, 10, "Technique Summaries", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(10, 36)
        self.cell(0, 10, "When and How to Use Each Technique")
        self.ln(18)
        for title, summary in summaries:
            self.set_x(self.l_margin)
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(*C1)
            self.multi_cell(0, 5.5, clean(title))
            self.set_x(self.l_margin)
            self.set_font("Helvetica", "", 9.5)
            self.set_text_color(*C4)
            self.multi_cell(0, 5, clean(summary))
            self.ln(2)

    def journaling_prompts_section(self, prompts):
        self.add_page()
        self.set_fill_color(*C1)
        self.rect(0, 20, 210, 30, "F")
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*C6)
        self.set_xy(10, 26)
        self.cell(0, 10, "Journaling Prompts", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(10, 36)
        self.cell(0, 10, "40 Structured Prompts for Self-Exploration")
        self.ln(18)
        for title, desc in prompts:
            if title.startswith("Section "):
                self.set_x(self.l_margin)
                self.set_font("Helvetica", "B", 11)
                self.set_text_color(*C2)
                self.multi_cell(0, 6, clean(desc if desc else title))
                self.ln(2)
            elif title == "":
                self.ln(4)
            else:
                self.set_x(self.l_margin)
                self.set_font("Helvetica", "B", 9)
                self.set_text_color(*C1)
                self.multi_cell(0, 5, clean(title))
                self.set_x(self.l_margin)
                self.set_font("Helvetica", "", 8.5)
                self.set_text_color(*C4)
                self.multi_cell(0, 4.5, clean(desc))
                self.ln(2)

    def action_plan_section(self, week_title, daily_plans):
        self.add_page()
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*C1)
        self.cell(0, 7, clean(week_title), new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        self.set_draw_color(*C1)
        self.set_line_width(0.4)
        y = self.get_y()
        self.line(10, y, 200, y)
        self.ln(4)
        for title, desc in daily_plans:
            self.set_x(self.l_margin)
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(*C2)
            self.multi_cell(0, 5.5, clean(title))
            self.set_x(self.l_margin)
            self.set_font("Helvetica", "", 9)
            self.set_text_color(*C4)
            self.multi_cell(0, 4.5, clean(desc))
            self.ln(2)
'''

# Insert before the PART ONE header (find the line after add_more_expansion)
old = "    def add_more_expansion(self, step_num):\n        self.add_step_expansion(step_num)\n        self.add_step_expansion2(step_num)\n        self.add_step_expansion3(step_num)"

new = "    def add_more_expansion(self, step_num):\n        self.add_step_expansion(step_num)\n        self.add_step_expansion2(step_num)\n        self.add_step_expansion3(step_num)" + new_methods

content = content.replace(old, new)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Added new rendering methods successfully")
