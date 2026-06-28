#!/usr/bin/env python3
"""Add all remaining rendering methods and calls in one batch."""
PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# ============================================================
# Add rendering methods
# ============================================================
new_methods = '''

    def discussion_questions_section(self, questions):
        self.add_page()
        self.set_fill_color(*C1)
        self.rect(0, 20, 210, 30, "F")
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*C6)
        self.set_xy(10, 26)
        self.cell(0, 10, "Discussion Questions", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(10, 36)
        self.cell(0, 10, "For Book Clubs and Study Groups")
        self.ln(18)
        for title, question in questions:
            if question == "" and title != "":
                self.set_x(self.l_margin)
                self.set_font("Helvetica", "B", 10)
                self.set_text_color(*C2)
                self.multi_cell(0, 5.5, clean(title))
                self.ln(2)
            elif question:
                self.set_x(self.l_margin)
                self.set_font("Helvetica", "", 9)
                self.set_text_color(*C4)
                self.multi_cell(0, 5, clean(question))
                self.ln(1)

    def action_plan_template_section(self, templates):
        for title, prompts in templates:
            self.add_page()
            self.set_fill_color(*C1)
            self.set_font("Helvetica", "B", 11)
            self.set_text_color(*C6)
            self.cell(0, 7, "  " + clean(title), fill=True, new_x="LMARGIN", new_y="NEXT")
            self.ln(4)
            for line in prompts:
                if line == "":
                    self.ln(2)
                elif line[-1:] == ":" or line[-1:] == "?":
                    self.set_font("Helvetica", "B", 9)
                    self.set_text_color(*C2)
                    self.set_x(self.l_margin)
                    self.multi_cell(0, 5, clean(line))
                elif line.startswith("___") or line.startswith("  "):
                    self.set_font("Helvetica", "", 9)
                    self.set_text_color(*C4)
                    self.set_x(self.l_margin + 5)
                    self.multi_cell(0, 4.5, clean(line))
                else:
                    self.set_font("Helvetica", "", 9)
                    self.set_text_color(*C4)
                    self.set_x(self.l_margin)
                    self.multi_cell(0, 4.5, clean(line))

    def crisis_plan_section(self, plan_items):
        self.add_page()
        self.set_fill_color(*C1)
        self.rect(0, 20, 210, 30, "F")
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*C6)
        self.set_xy(10, 26)
        self.cell(0, 10, "Crisis Plan", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(10, 36)
        self.cell(0, 10, "Personal Crisis Prevention and Response Plan")
        self.ln(18)
        for item in plan_items:
            section_title = item[0]
            content_items = item[1:]
            if section_title.startswith("Section "):
                self.set_x(self.l_margin)
                self.set_font("Helvetica", "B", 10)
                self.set_text_color(*C2)
                self.multi_cell(0, 5.5, clean(section_title))
                self.ln(1)
            elif section_title:
                self.set_x(self.l_margin)
                self.set_font("Helvetica", "B", 10)
                self.set_text_color(*C1)
                self.multi_cell(0, 5.5, clean(section_title))
                self.ln(1)
            for ci in content_items:
                if ci.strip():
                    self.set_x(self.l_margin)
                    self.set_font("Helvetica", "", 9)
                    self.set_text_color(*C4)
                    self.multi_cell(0, 5, clean(ci))
                    self.ln(1)
            self.ln(3)

    def weekly_checkin_section(self, checkins):
        for title, prompts in checkins:
            self.add_page()
            self.set_fill_color(*C1)
            self.set_font("Helvetica", "B", 11)
            self.set_text_color(*C6)
            self.cell(0, 7, "  " + clean(title), fill=True, new_x="LMARGIN", new_y="NEXT")
            self.ln(3)
            for line in prompts:
                if line == "":
                    self.ln(1)
                elif line[-1:] == ":":
                    self.set_font("Helvetica", "B", 9)
                    self.set_text_color(*C2)
                    self.set_x(self.l_margin)
                    self.multi_cell(0, 5, clean(line))
                else:
                    self.set_font("Helvetica", "", 9)
                    self.set_text_color(*C4)
                    self.set_x(self.l_margin)
                    self.multi_cell(0, 4.5, clean(line))
'''

# Find insertion point - after the add_more_expansion method
old = "    def add_more_expansion(self, step_num):\n        self.add_step_expansion(step_num)\n        self.add_step_expansion2(step_num)\n        self.add_step_expansion3(step_num)"

new = "    def add_more_expansion(self, step_num):\n        self.add_step_expansion(step_num)\n        self.add_step_expansion2(step_num)\n        self.add_step_expansion3(step_num)" + new_methods

content = content.replace(old, new)

# ============================================================
# Add rendering calls at the end (before FINAL PAGE)
# ============================================================
old_final = """    # -- JOURNALING PROMPTS --
    pdf.journaling_prompts_section(exp3.JOURNALING_PROMPTS)

    # -- FINAL PAGE --"""

new_final = """    # -- JOURNALING PROMPTS --
    pdf.journaling_prompts_section(exp3.JOURNALING_PROMPTS)

    # -- DISCUSSION QUESTIONS --
    pdf.discussion_questions_section(exp3.DISCUSSION_QUESTIONS)

    # -- ACTION PLAN TEMPLATES --
    pdf.action_plan_template_section(exp3.ACTION_PLAN_TEMPLATES)

    # -- WEEKLY CHECK-IN FORMS --
    pdf.weekly_checkin_section(exp3.WEEKLY_CHECKIN)

    # -- CRISIS PLAN --
    pdf.crisis_plan_section(exp3.CRISIS_PLAN)

    # -- FINAL PAGE --"""

content = content.replace(old_final, new_final)

# Also add PART_ONE_FOUNDATIONS to the part_one expansion
old_p1 = """    def add_part_one_expansion(self):
        self.expanded_section(exp.PART_ONE_EXTRA)
        self.expanded_section(exp2.PART_ONE_ADDITIONAL)
        self.expanded_section(exp3.PART_ONE_DEEPER)"""

new_p1 = """    def add_part_one_expansion(self):
        self.expanded_section(exp.PART_ONE_EXTRA)
        self.expanded_section(exp2.PART_ONE_ADDITIONAL)
        self.expanded_section(exp3.PART_ONE_DEEPER)
        self.expanded_section(exp3.PART_ONE_FOUNDATIONS)"""

content = content.replace(old_p1, new_p1)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Added all methods and calls successfully")
