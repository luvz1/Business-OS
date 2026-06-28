#!/usr/bin/env python3
"""Add quick reference, environment, obstacles, and cross-applications rendering methods and calls."""
import re

PATH = r"C:\Users\tnduk\Business-OS\Scripts\generate_blueprint_pdf.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# ============================================================
# 1) Add new rendering methods before the part_one function
# ============================================================
new_methods = """

    def quick_reference_appendix(self, cards):
        '''Render a quick reference appendix for all techniques.'''
        self.add_page()
        self.ch_title("Appendix", "Quick Reference Cards")
        for step_num in sorted(cards.keys()):
            name, desc = cards[step_num]
            self.set_font('Helvetica', 'B', 10)
            self.set_text_color(*C1)
            self.multi_cell(0, 5.5, 'Step %d: %s' % (step_num, clean(name)))
            self.set_font('Helvetica', '', 9)
            self.set_text_color(*C4)
            self.multi_cell(0, 4.5, clean(desc))
            self.ln(2)

    def environment_section(self, sections):
        '''Add a section about designing environment for calm.'''
        self.add_page()
        self.h1('Designing Your Environment for Calm')
        for title, desc in sections:
            self.h2(title)
            self.body(desc)

    def common_obstacles_section(self, obstacles):
        '''Add common obstacles and solutions.'''
        self.add_page()
        self.h1('Common Pitfalls and How to Overcome Them')
        for title, desc in obstacles:
            self.h2(title)
            self.body(desc)

    def cross_applications_section(self, apps):
        '''Add integrated practice section.'''
        self.add_page()
        self.h1('Using Techniques Together: Integrated Practice')
        for title, desc in apps:
            self.h2(title)
            self.body(desc)
"""

# Insert before "def part_one"
content = content.replace(
    "# ═══════════════════════════════════════════════════════════════════\n# PART ONE: UNDERSTANDING\n# ═══════════════════════════════════════════════════════════════════\n\ndef part_one",
    new_methods + "\n\n# ═══════════════════════════════════════════════════════════════════\n# PART ONE: UNDERSTANDING\n# ═══════════════════════════════════════════════════════════════════\n\ndef part_one"
)

# ============================================================
# 2) Add new expansion content calls at the end of part_six
# ============================================================

# Find the closing of part_six and add more expansion calls
old_part_six_end = """    pdf.h1("Section 6.3: Recommended Reading and Tools")
    pdf.body("BOOKS: 'The Anxiety and Phobia Workbook' by Edmund Bourne; 'The Happiness Trap' by Russ Harris (ACT); 'Dare' by Barry McDonagh; 'Feeling Good' by David Burns (CBT); 'My Age of Anxiety' by Scott Stossel")
    pdf.body("APPS: Insight Timer (free meditation); Woebot (CBT chatbot); Sanvello (CBT + mood tracking); Day One (journaling)")
    pdf.body("WEBSITES: ADAA (adaa.org), NAMI (nami.org), GetSelfHelp.co.uk (free CBT worksheets), PositivePsychology.com (free worksheets)")
    pdf.body("This book is the beginning, not the end. The journey of anxiety recovery is ongoing. Every day is an opportunity to practice, learn, and grow. You have everything you need inside you already - this book simply showed you where to look.")

    # -- Expanded content --
    pdf.add_part_six_expansion()"""

new_part_six_end = """    pdf.h1("Section 6.3: Recommended Reading and Tools")
    pdf.body("BOOKS: 'The Anxiety and Phobia Workbook' by Edmund Bourne; 'The Happiness Trap' by Russ Harris (ACT); 'Dare' by Barry McDonagh; 'Feeling Good' by David Burns (CBT); 'My Age of Anxiety' by Scott Stossel")
    pdf.body("APPS: Insight Timer (free meditation); Woebot (CBT chatbot); Sanvello (CBT + mood tracking); Day One (journaling)")
    pdf.body("WEBSITES: ADAA (adaa.org), NAMI (nami.org), GetSelfHelp.co.uk (free CBT worksheets), PositivePsychology.com (free worksheets)")
    pdf.body("This book is the beginning, not the end. The journey of anxiety recovery is ongoing. Every day is an opportunity to practice, learn, and grow. You have everything you need inside you already - this book simply showed you where to look.")

    # -- Expanded content --
    pdf.add_part_six_expansion()

    # -- Part Six additional content from expansion2 --
    pdf.expanded_section(exp2.PART_SIX_ADDITIONAL)

    # -- Environment for calm --
    pdf.environment_section(exp2.PART_FOUR_ENVIRONMENT)

    # -- Common obstacles --
    pdf.common_obstacles_section(exp2.COMMON_OBSTACLES)

    # -- Cross-applications matrix --
    pdf.cross_applications_section(exp2.CROSS_APPLICATIONS)"""

content = content.replace(old_part_six_end, new_part_six_end)

# ============================================================
# 3) Add quick reference appendix after part_six but before final page
# ============================================================

old_generate_end = """    part_six(pdf)

    # -- FINAL PAGE --"""

new_generate_end = """    part_six(pdf)

    # -- QUICK REFERENCE APPENDIX --
    pdf.quick_reference_appendix(exp2.QUICK_REFERENCE_CARDS)

    # -- FINAL PAGE --"""

content = content.replace(old_generate_end, new_generate_end)

# ============================================================
# 4) Add the PART_FOUR_ADDITIONAL call to part_four's expansion
# ============================================================

# Find the part_four expansion call area
old_part_four_expansion = """    pdf.h1("Section 5.3: Tracking Your Progress")
    pdf.body("Use the weekly tracking worksheet to monitor your progress. The goal is not perfection - it's direction. Are you moving toward your values? Are you practicing? Are you getting back up after setbacks? These are the measures that matter.")
    pdf.worksheet("Weekly Progress Review", ["""

new_part_four_expansion = """    pdf.h1("Section 5.3: Tracking Your Progress")
    pdf.body("Use the weekly tracking worksheet to monitor your progress. The goal is not perfection - it's direction. Are you moving toward your values? Are you practicing? Are you getting back up after setbacks? These are the measures that matter.")

    # -- Part Four additional content --
    pdf.expanded_section(exp2.PART_FOUR_ADDITIONAL)

    pdf.worksheet("Weekly Progress Review", ["""

content = content.replace(old_part_four_expansion, new_part_four_expansion)

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Updated {PATH}")
