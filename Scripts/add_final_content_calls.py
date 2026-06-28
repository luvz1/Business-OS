#!/usr/bin/env python3
"""Add final content calls for all expansion3 content."""
PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# 1. Add PART_ONE_DEEPER to part_one expansion
old_p1 = """    def add_part_one_expansion(self):
        self.expanded_section(exp.PART_ONE_EXTRA)
        self.expanded_section(exp2.PART_ONE_ADDITIONAL)"""

new_p1 = """    def add_part_one_expansion(self):
        self.expanded_section(exp.PART_ONE_EXTRA)
        self.expanded_section(exp2.PART_ONE_ADDITIONAL)
        self.expanded_section(exp3.PART_ONE_DEEPER)"""

content = content.replace(old_p1, new_p1)

# 2. Add everything between glossary and final page
old_ending = """    pdf.glossary_section(exp3.GLOSSARY)

    # -- FINAL PAGE --"""

new_ending = """    pdf.glossary_section(exp3.GLOSSARY)

    # -- EXTRA GLOSSARY --
    pdf.glossary_section(exp3.GLOSSARY_EXTRA)

    # -- TECHNIQUE SUMMARIES --
    pdf.technique_summaries_section(exp3.TECHNIQUE_SUMMARIES)

    # -- 21-DAY ACTION PLAN --
    pdf.action_plan_section("Week 1: Nervous System Regulation (Days 1-7)", exp3.ACTION_PLAN_WEEK1)
    pdf.action_plan_section("Week 2: Cognitive Restructuring (Days 8-14)", exp3.ACTION_PLAN_WEEK2)
    pdf.action_plan_section("Week 3: Integration and Prevention (Days 15-21)", exp3.ACTION_PLAN_WEEK3)

    # -- JOURNALING PROMPTS --
    pdf.journaling_prompts_section(exp3.JOURNALING_PROMPTS)

    # -- FINAL PAGE --"""

content = content.replace(old_ending, new_ending)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Added all content calls successfully")
