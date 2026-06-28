#!/usr/bin/env python3
"""Add rendering calls for TROUBLESHOOTING_MORE, PART_TWO_ADDITIONAL_SCIENCE, PART_FOUR_LIFESTYLE"""
PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# Add PART_TWO_ADDITIONAL_SCIENCE to the part_two expansion method
old_p2 = """    def add_part_two_expansion(self):
        self.expanded_section(exp.PART_TWO_EXTRA)
        self.expanded_section(exp2.PART_TWO_ADDITIONAL)"""

new_p2 = """    def add_part_two_expansion(self):
        self.expanded_section(exp.PART_TWO_EXTRA)
        self.expanded_section(exp2.PART_TWO_ADDITIONAL)
        self.expanded_section(exp3.PART_TWO_ADDITIONAL_SCIENCE)"""

content = content.replace(old_p2, new_p2)

# Add PART_FOUR_LIFESTYLE to the add_part_four_extra method
old_p4 = """    def add_part_four_extra(self):
        self.expanded_section(exp3.PART_FOUR_MOTIVATION)"""

new_p4 = """    def add_part_four_extra(self):
        self.expanded_section(exp3.PART_FOUR_MOTIVATION)
        self.expanded_section(exp3.PART_FOUR_LIFESTYLE)"""

content = content.replace(old_p4, new_p4)

# Add TROUBLESHOOTING_MORE calls to add_step_expansion3 method
old_exp3 = """    def add_step_expansion3(self, step_num):
        tr = exp3.TROUBLESHOOTING_EXPANDED.get(step_num)
        if tr:
            self.expanded_troubleshooting(step_num, tr)"""

new_exp3 = """    def add_step_expansion3(self, step_num):
        tr = exp3.TROUBLESHOOTING_EXPANDED.get(step_num)
        if tr:
            self.expanded_troubleshooting(step_num, tr)
        tr_more = exp3.TROUBLESHOOTING_MORE.get(step_num)
        if tr_more:
            self.expanded_troubleshooting(step_num, tr_more)"""

content = content.replace(old_exp3, new_exp3)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Added all expansion3 rendering calls successfully")
