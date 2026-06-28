#!/usr/bin/env python3
"""Add expansion3 call to all step expansions and add glossary/extra content."""
import re

PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# Replace paired expansion calls
for step in range(1, 22):
    old = f"    pdf.add_step_expansion({step})\n    pdf.add_step_expansion2({step})"
    new = f"    pdf.add_more_expansion({step})"
    content = content.replace(old, new)

# Add glossary call after quick_reference_appendix
old_ending = """    pdf.quick_reference_appendix(exp2.QUICK_REFERENCE_CARDS)

    # -- FINAL PAGE --"""

new_ending = """    pdf.quick_reference_appendix(exp2.QUICK_REFERENCE_CARDS)

    # -- GLOSSARY --
    pdf.glossary_section(exp3.GLOSSARY)

    # -- FINAL PAGE --"""

content = content.replace(old_ending, new_ending)

# Add part four extra call in the part_four section
old_p4 = """    # -- Part Four additional content --
    pdf.expanded_section(exp2.PART_FOUR_ADDITIONAL)"""

new_p4 = """    # -- Part Four additional content --
    pdf.expanded_section(exp2.PART_FOUR_ADDITIONAL)
    pdf.add_part_four_extra()"""

content = content.replace(old_p4, new_p4)

# Add part five extra call in the part_five section
old_p5 = """    # -- Expanded content --
    pdf.add_part_five_expansion()"""

new_p5 = """    # -- Expanded content --
    pdf.add_part_five_expansion()
    pdf.add_part_five_extra()"""

content = content.replace(old_p5, new_p5)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print("Updated all expansion calls successfully")

# Verify no old-style pairs remain
for step in range(1, 22):
    if f"add_step_expansion({step})\n    pdf.add_step_expansion2({step})" in content:
        print(f"WARNING: Step {step} still has old paired calls!")
