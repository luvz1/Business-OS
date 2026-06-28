#!/usr/bin/env python3
"""Add add_more_expansion composite method to the PDF generator class."""
PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# Insert the composite method
old = """    def add_part_four_extra(self):
        self.expanded_section(exp3.PART_FOUR_MOTIVATION)


# ═══════════════════════════════════════════════════════════════════
# PART ONE: UNDERSTANDING"""

new = """    def add_part_four_extra(self):
        self.expanded_section(exp3.PART_FOUR_MOTIVATION)

    def add_more_expansion(self, step_num):
        self.add_step_expansion(step_num)
        self.add_step_expansion2(step_num)
        self.add_step_expansion3(step_num)


# ═══════════════════════════════════════════════════════════════════
# PART ONE: UNDERSTANDING"""

content = content.replace(old, new)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Added add_more_expansion method")
