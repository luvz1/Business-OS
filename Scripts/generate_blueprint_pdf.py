#!/usr/bin/env python3
"""Generate The Calm Mind Blueprint — 325+ page comprehensive PDF product."""
import os, textwrap, re, sys
from pathlib import Path
from fpdf import FPDF

# Load expansion content
sys.path.insert(0, str(Path(__file__).resolve().parent))
import blueprint_expansion as exp
import blueprint_expansion2 as exp2
import blueprint_expansion3 as exp3

ROOT = Path(__file__).resolve().parent.parent
OUTPUT_DIR = ROOT / "Products" / "Calm-Mind-Blueprint"
OUTPUT_FILE = OUTPUT_DIR / "The-Calm-Mind-Blueprint.pdf"

# Colors
C1 = (45, 115, 85)    # Calm green
C2 = (60, 65, 75)     # Dark slate
C3 = (230, 245, 235)  # Light green
C4 = (35, 35, 38)     # Near-black
C5 = (120, 125, 130)  # Gray
C6 = (255, 255, 255)  # White
C7 = (200, 220, 210)  # Table header

def clean(s):
    r = {chr(8212):'---',chr(8211):'--',chr(8216):"'",chr(8217):"'",chr(8220):'"',chr(8221):'"',chr(8230):'...',chr(8226):'-',chr(10003):'v',chr(8594):'->',chr(8592):'<-',chr(9679):'*',chr(9654):'>',chr(9664):'<',chr(174):'(R)',chr(8482):'(TM)'}
    for k,v in r.items(): s = s.replace(k,v)
    return s

class BlueprintPDF(FPDF):
    def header(self):
        if self.page_no() > 2:
            self.set_font("Helvetica", "I", 7)
            self.set_text_color(*C5)
            self.cell(0, 6, "The Calm Mind Blueprint", align="L")
            self.cell(0, 6, f"Page {self.page_no()}", align="R", new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(200, 200, 200)
            self.line(10, 14, 200, 14)
            self.ln(3)

    def footer(self):
        self.set_y(-12)
        self.set_font("Helvetica", "I", 6)
        self.set_text_color(*C5)
        self.cell(0, 10, "The Calm Mind Blueprint | blueprintstudios.gumroad.com | All rights reserved.", align="C")

    def ch_title(self, num, title):
        self.add_page()
        self.set_fill_color(*C1)
        self.rect(0, 20, 210, 30, "F")
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*C6)
        self.set_xy(10, 26)
        self.cell(0, 10, f"Part {num}", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(10, 36)
        self.cell(0, 10, clean(title))
        self.ln(15)

    def step_title(self, num, title, subtitle=""):
        self.add_page()
        self.set_font("Helvetica", "B", 20)
        self.set_text_color(*C1)
        self.cell(0, 12, f"Step {num}: {clean(title)}", new_x="LMARGIN", new_y="NEXT")
        if subtitle:
            self.set_font("Helvetica", "", 11)
            self.set_text_color(*C2)
            self.cell(0, 8, clean(subtitle), new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(*C1)
        self.set_line_width(0.5)
        y = self.get_y()
        self.line(10, y, 180, y)
        self.ln(6)

    def h1(self, text):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(*C2)
        self.ln(3)
        self.multi_cell(0, 7, clean(text))
        self.ln(2)

    def h2(self, text):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*C1)
        self.ln(2)
        self.multi_cell(0, 6, clean(text))
        self.ln(1)

    def body(self, text):
        self.set_font("Helvetica", "", 9.5)
        self.set_text_color(*C4)
        self.multi_cell(0, 5, clean(text))
        self.ln(1)

    def body_p(self, para):
        self.body(para)

    def tip(self, text):
        self.set_fill_color(*C3)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(*C1)
        self.multi_cell(0, 5.5, "  " + clean(text), fill=True)
        self.ln(2)

    def exercise(self, name, text):
        self.ln(2)
        self.set_fill_color(*C1)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*C6)
        self.cell(0, 7, f"  EXERCISE: {clean(name)}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_fill_color(248, 248, 248)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*C4)
        self.multi_cell(0, 5.5, clean(text), fill=True)
        self.ln(2)

    def step_list(self, items):
        for i, item in enumerate(items, 1):
            self.set_font("Helvetica", "", 10)
            self.set_text_color(*C4)
            self.cell(8, 5.5, "", border=0)
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(*C1)
            self.cell(6, 5.5, f"{i}.")
            self.set_font("Helvetica", "", 10)
            self.set_text_color(*C4)
            self.multi_cell(0, 5.5, clean(item), new_x="LMARGIN", new_y="NEXT")

    def bullet(self, text):
        self.set_font("Helvetica", "", 10)
        self.set_text_color(*C4)
        self.cell(6, 5.5, "", border=0)
        self.multi_cell(0, 5.5, "- " + clean(text), new_x="LMARGIN", new_y="NEXT")

    def worksheet(self, name, prompts):
        self.add_page()
        self.set_fill_color(*C1)
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*C6)
        self.set_x(self.l_margin)
        self.cell(0, 8, f"  WORKSHEET: {clean(name)}", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)
        for p in prompts:
            self.set_font("Helvetica", "B", 10)
            self.set_text_color(*C2)
            self.set_x(self.l_margin)
            self.multi_cell(0, 6, clean(p), new_x="LMARGIN", new_y="NEXT")
            self.set_font("Helvetica", "", 10)
            self.set_text_color(*C4)
            for _ in range(3):
                self.set_x(self.l_margin)
                self.cell(0, 5, "_____________________________________________________",
                         new_x="LMARGIN", new_y="NEXT")
            self.ln(2)

    def spacer(self, h=5):
        self.ln(h)

    def write_section(self, title, content):
        self.h1(title)
        for c in content:
            self.body(c)

    # ── Content expansion helpers ──────────────────────────────────────

    def case_study(self, data):
        """Add a full case study section."""
        self.add_page()
        self.set_fill_color(*C1)
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(*C6)
        self.cell(0, 7, "  CASE STUDY: " + clean(data["name"]), fill=True, new_x="LMARGIN", new_y="NEXT")
        self.ln(3)
        self.h2("The Situation")
        self.body(clean(data["situation"]))
        self.h2("What They Did")
        self.body(clean(data["response"]))
        self.h2("The Outcome")
        self.body(clean(data["outcome"]))
        self.tip(clean(data["lesson"]))

    def troubleshooting(self, items):
        """Add a troubleshooting FAQ section."""
        self.add_page()
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*C1)
        self.cell(0, 7, "Troubleshooting", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        for q, a in items:
            self.h2(q)
            self.body(a)

    def deeper_dive(self, text):
        """Add a science deep-dive sidebar."""
        self.ln(3)
        self.set_fill_color(*C3)
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(*C1)
        self.cell(0, 6, "  DEEPER DIVE: The Science Behind This Technique", fill=True, new_x="LMARGIN", new_y="NEXT")
        self.set_fill_color(248, 248, 250)
        self.set_font("Helvetica", "I", 9)
        self.set_text_color(*C4)
        self.multi_cell(0, 5, "  " + clean(text), fill=True)
        self.ln(3)

    def technique_variations(self, title, variations):
        """Add a techniques variations section."""
        self.add_page()
        self.set_font("Helvetica", "B", 12)
        self.set_text_color(*C1)
        self.cell(0, 7, "Variations and Adaptations", new_x="LMARGIN", new_y="NEXT")
        self.ln(2)
        for name, desc in variations:
            self.h2(name)
            self.body(desc)

    def extra_exercise_section(self, title, exercises):
        """Add additional exercises."""
        self.h1(title)
        for name, text in exercises:
            self.exercise(name, text)

    def expanded_section(self, sections):
        """Add expanded section content."""
        for section in sections:
            title = section[0]
            content = section[1:]
            self.h1(title)
            for para in content:
                self.body(para)

    def practice_guides_section(self, guides):
        '''Add a practice guides section with multiple detailed guides.'''
        self.add_page()
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(*C1)
        self.cell(0, 7, 'Extended Practice Guides', new_x='LMARGIN', new_y='NEXT')
        self.ln(2)
        for name, desc in guides:
            self.h2(name)
            self.body(desc)

    def extended_worksheet(self, step_num, prompts):
        '''Add an extended worksheet.'''
        self.add_page()
        self.set_fill_color(*C1)
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(*C6)
        self.set_x(self.l_margin)
        self.cell(0, 8, '  EXTENDED WORKSHEET: Step %s' % str(step_num), fill=True, new_x='LMARGIN', new_y='NEXT')
        self.ln(2)
        for p in prompts:
            self.set_font('Helvetica', 'B', 9)
            self.set_text_color(*C2)
            self.set_x(self.l_margin)
            self.multi_cell(0, 5, clean(p), new_x='LMARGIN', new_y='NEXT')
            self.set_font('Helvetica', '', 10)
            self.set_text_color(*C4)
            for _ in range(2):
                self.set_x(self.l_margin)
                self.cell(0, 4, '________________________________________',
                         new_x='LMARGIN', new_y='NEXT')
            self.ln(1)

    def real_world_applications_section(self, apps):
        '''Add real-world applications for a technique.'''
        self.add_page()
        self.set_font('Helvetica', 'B', 12)
        self.set_text_color(*C1)
        self.cell(0, 7, 'Real-World Applications', new_x='LMARGIN', new_y='NEXT')
        self.ln(2)
        for title, desc in apps:
            self.h2(title)
            self.body(desc)

    def add_step_expansion2(self, step_num):
        '''Add expansion2 content for a step.'''
        pg = exp2.PRACTICE_GUIDES.get(step_num)
        if pg:
            self.practice_guides_section(pg)
        ew = exp2.EXTENDED_WORKSHEETS.get(step_num)
        if ew:
            self.extended_worksheet(step_num, ew)
        rwa = exp2.REAL_WORLD_APPLICATIONS.get(step_num)
        if rwa:
            self.real_world_applications_section(rwa)

    def add_part_one_expansion(self):
        self.expanded_section(exp.PART_ONE_EXTRA)
        self.expanded_section(exp2.PART_ONE_ADDITIONAL)
        self.expanded_section(exp3.PART_ONE_DEEPER)
        self.expanded_section(exp3.PART_ONE_FOUNDATIONS)

    def add_part_two_expansion(self):
        self.expanded_section(exp.PART_TWO_EXTRA)
        self.expanded_section(exp2.PART_TWO_ADDITIONAL)
        self.expanded_section(exp3.PART_TWO_ADDITIONAL_SCIENCE)

    def add_part_three_expansion(self):
        self.expanded_section(exp.PART_THREE_EXTRA)
        self.expanded_section(exp2.PART_THREE_ADDITIONAL)

    def add_part_five_expansion(self):
        self.expanded_section(exp.PART_FIVE_EXTRA)

    def add_part_six_expansion(self):
        self.expanded_section(exp.PART_SIX_EXTRA)
        self.expanded_section(exp2.PART_SIX_ADDITIONAL)

    def add_step_expansion(self, step_num):
        cs = exp.CASE_STUDIES.get(step_num)
        if cs:
            self.case_study(cs)
        dd = exp.DEEP_DIVES.get(step_num)
        if dd:
            self.deeper_dive(dd)
        tr = exp.TROUBLESHOOTING.get(step_num)
        if tr:
            self.troubleshooting(tr)
        ex = exp.EXTRA_EXERCISES.get(step_num)
        if ex:
            self.extra_exercise_section("Additional Practice Exercises", ex)

    def add_step_worksheet(self, step_num, prompts):
        self.worksheet(f"Step {step_num} - Extended Practice Log", prompts)



    def quick_reference_appendix(self, cards):
        '''Render a quick reference appendix for all techniques.'''
        self.add_page()
        self.set_fill_color(*C1)
        self.rect(0, 20, 210, 30, "F")
        self.set_font("Helvetica", "B", 14)
        self.set_text_color(*C6)
        self.set_xy(10, 26)
        self.cell(0, 10, "Appendix", new_x="LMARGIN", new_y="NEXT")
        self.set_xy(10, 36)
        self.cell(0, 10, "Quick Reference Cards")
        self.ln(18)
        for step_num in sorted(cards.keys()):
            name, desc = cards[step_num]
            self.set_x(self.l_margin)
            self.set_font('Helvetica', 'B', 10)
            self.set_text_color(*C1)
            self.multi_cell(0, 5.5, 'Step %d: %s' % (step_num, clean(name)))
            self.set_x(self.l_margin)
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



    def add_step_expansion3(self, step_num):
        tr = exp3.TROUBLESHOOTING_EXPANDED.get(step_num)
        if tr:
            self.expanded_troubleshooting(step_num, tr)
        tr_more = exp3.TROUBLESHOOTING_MORE.get(step_num)
        if tr_more:
            self.expanded_troubleshooting(step_num, tr_more)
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
        self.expanded_section(exp3.PART_FOUR_LIFESTYLE)

    def add_more_expansion(self, step_num):
        self.add_step_expansion(step_num)
        self.add_step_expansion2(step_num)
        self.add_step_expansion3(step_num)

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



# ═══════════════════════════════════════════════════════════════════
# PART ONE: UNDERSTANDING
# ═══════════════════════════════════════════════════════════════════

def part_one(pdf):
    pdf.ch_title("One", "Understanding Anxiety")

    pdf.h1("Section 1.1: What Chronic Anxiety Actually Is")
    pdf.body("Anxiety is not a character flaw. It is not a sign of weakness. It is a biological response system that has gone into overdrive. When functioning correctly, anxiety is your brain's alarm system - it keeps you safe from real danger. But when that alarm system gets stuck in the 'on' position, you experience what we call chronic anxiety.")
    pdf.body("The clinical definition of Generalized Anxiety Disorder (GAD), as defined by the DSM-5, is excessive anxiety and worry occurring more days than not for at least six months, about a number of events or activities. The worry is difficult to control and causes significant distress or impairment.")
    pdf.body("But labels matter less than experience. If you're reading this, you already know what it feels like: the constant hum of unease, the mind that won't stop, the body that stays tense even when nothing is wrong. That is chronic anxiety.")
    pdf.body("The distinction between normal anxiety and chronic anxiety is crucial. Normal anxiety is a response to a specific threat - a job interview, a difficult conversation, a near-miss in traffic. It arrives with the threat and leaves when the threat passes. Chronic anxiety, by contrast, is untethered from any specific trigger. It becomes a background operating system, coloring every experience with the possibility of danger.")
    pdf.body("This is not your fault. Your nervous system learned this pattern - and because the brain is changeable (a property called neuroplasticity), it can unlearn it too.")
    pdf.exercise("Anxiety Log", "For the next 24 hours, notice when you feel anxious. Just notice. Don't try to change it. Write down: 1) What was happening? 2) What did the anxiety feel like in your body? 3) On a scale of 1-10, how intense was it? This is data gathering, not fixing.")

    pdf.h1("Section 1.2: The Neuroscience of Anxiety")
    pdf.body("To understand how to calm anxiety, you need to understand the brain systems involved. Three key structures play starring roles:")
    pdf.body("The Amygdala: This almond-shaped structure is your brain's threat detector. It scans every experience for danger and can trigger a fear response before your conscious mind even registers what's happening. In people with chronic anxiety, the amygdala is hyperactive - it detects threats that aren't there.")
    pdf.body("The Prefrontal Cortex (PFC): This is the 'thinking brain' - responsible for rational analysis, decision-making, and emotional regulation. The PFC can calm the amygdala, but it's slower to activate. In chronic anxiety, the connection between PFC and amygdala is weakened, making it harder to talk yourself down.")
    pdf.body("The BNST (Bed Nucleus of the Stria Terminalis): This lesser-known structure is responsible for sustained anxiety - the low-grade, long-duration worry that persists even without a trigger. While the amygdala handles sudden fear, the BNST handles the background hum of anxiety.")
    pdf.body("Research from the Journal of Clinical Psychology (2024) shows that self-directed digital CBT interventions produce an effect size of 0.78 - meaning they are significantly effective. The brain is changeable. The pathways that keep you stuck can be rewired.")
    pdf.body("Neuroplasticity is the single most important concept in this book. It means your brain is not fixed. Every time you practice a new response to anxiety, you strengthen new neural pathways. Over time, these pathways become the default. You are literally rebuilding your brain, one practice at a time.")
    pdf.tip("Key insight: The anxious brain is not broken. It's overprotective. Your job is not to eliminate anxiety - it's to teach your brain that you're safer than it thinks.")

    pdf.h1("Section 1.3: The Physical Reality of Anxiety")
    pdf.body("Anxiety is not just in your head. It's in your entire body. The physical symptoms of anxiety are real, measurable, and often the most distressing part of the experience.")
    pdf.body("Racing Heart: Adrenaline surges prepare your body for fight or flight. Your heart rate increases to pump blood to your muscles. This can feel like a heart attack, which then triggers more anxiety - the classic anxiety loop.")
    pdf.body("Tight Chest and Shortness of Breath: Your breathing becomes shallow and rapid, a state called hyperventilation. This changes the CO2 levels in your blood, which can cause dizziness, tingling in your extremities, and a sense of unreality.")
    pdf.body("Jaw Tension and Teeth Grinding: Chronic anxiety keeps your jaw clenched, often without your awareness. This can lead to TMJ pain, headaches, and worn-down teeth.")
    pdf.body("Digestive Disruption: The gut-brain axis means anxiety directly affects digestion. Nausea, IBS symptoms, stomach pain, and changes in appetite are all common physical manifestations of anxiety.")
    pdf.body("Chronic Fatigue: Your body is in a constant state of high alert. This burns enormous energy. The exhaustion of anxiety is not laziness - it's your nervous system running a marathon every single day.")
    pdf.body("Muscle Tension: Shoulders, neck, back - anxiety creates chronic muscle tension as your body prepares for a threat that never arrives.")
    pdf.body("Understanding that these symptoms are physical (not imagined) is important for two reasons: First, it validates your experience. You're not making this up. Second, it gives you body-based tools to interrupt the cycle - which is exactly what this book provides.")
    pdf.tip("Physical symptoms are the body's way of saying 'I'm trying to protect you.' The techniques in this book work with your body, not against it.")

    pdf.h1("Section 1.4: The Anxiety-Sleep Destruction Cycle")
    pdf.body("Anxiety and sleep have a bidirectional relationship: anxiety disrupts sleep, and poor sleep fuels anxiety. Breaking this cycle is essential for recovery.")
    pdf.body("When you're anxious, your brain remains hypervigilant even during sleep. You spend less time in deep sleep (the restorative stage) and more time in light sleep. Your brain is literally 'standing guard' instead of resting.")
    pdf.body("The result: you wake up tired. A tired brain has less prefrontal cortex capacity, which means less ability to regulate emotions. The amygdala becomes more reactive. Your anxiety threshold drops.")
    pdf.body("This creates a feedback loop that gets worse over time: anxiety disrupts sleep -> poor sleep reduces coping capacity -> reduced coping increases anxiety -> more anxiety disrupts more sleep.")
    pdf.body("The Calm Mind Blueprint addresses this directly. Step 13 (Sleep Hygiene) provides a complete 7-part night protocol. But the foundation is built throughout - every technique that calms your nervous system during the day improves your sleep at night.")
    pdf.exercise("Bedtime Wind-Down", "Tonight, 60 minutes before bed: 1) Put your phone in another room. 2) Dim the lights. 3) Do the Box Breathing technique (Step 7) for 2 minutes. 4) Write down whatever is on your mind. 5) Read something calming. Notice if your sleep quality improves.")

    pdf.h1("Section 1.5: Who Experiences Chronic Anxiety")
    pdf.body("This section matters because one of the most isolating aspects of anxiety is the belief that you're alone in it.")
    pdf.body("According to the SAMHSA National Survey on Drug Use and Health (2025), anxiety disorders are the most common mental health condition in the United States, affecting over 40 million adults annually. That's nearly 20% of the adult population.")
    pdf.body("A Wiley bibliometric analysis (2025) examined 67,386 research articles on anxiety from 164 countries, showing that this is a global phenomenon. Anxiety does not discriminate by geography, culture, or socioeconomic status.")
    pdf.body("The demographics of chronic anxiety skew slightly female (about 60% of diagnosed cases), but this may partly reflect differences in help-seeking behavior. Anxiety affects people across all ages, though onset is most common in early adulthood.")
    pdf.body("The iScience study (2025) on amygdala neuron rebalancing found that the neural mechanisms underlying anxiety are consistent across populations, which means effective treatments work for most people regardless of individual differences.")
    pdf.body("What this means for you: You are not broken. You are not uniquely flawed. You are experiencing a common human condition that has been extensively studied and for which effective treatments exist. The path out is known.")
    pdf.tip("You are part of a vast community of people who understand exactly what you're going through. That doesn't erase the loneliness of anxiety, but it does mean you're not alone in the journey out.")

    # ── Expanded content ──
    pdf.add_part_one_expansion()


# ═══════════════════════════════════════════════════════════════════
# PART TWO: THE FIVE WAYS ANXIETY RUNS YOUR LIFE
# ═══════════════════════════════════════════════════════════════════

def part_two(pdf):
    pdf.ch_title("Two", "The Five Ways Anxiety Runs Your Life")

    pdf.h1("Section 2.1: The Mind That Won't Stop at Night")
    pdf.body("For many people with chronic anxiety, the worst time is when the day ends. You're in bed. It's quiet. There are no more distractions. And your mind turns on.")
    pdf.body("Racing thoughts at bedtime are not random. They are your brain's attempt to solve problems while it has your full attention. During the day, you stay busy enough to avoid the deeper worries. At night, they all surface at once.")
    pdf.body("This pattern is reinforced by the anxiety-sleep cycle. As your sleep quality degrades, your brain's ability to quiet itself during the day also degrades. The result is a spiral: more daytime anxiety -> more nighttime racing thoughts -> worse sleep -> more daytime anxiety.")
    pdf.body("The specific content of nighttime racing thoughts often follows patterns: replaying conversations ('I shouldn't have said that'), worrying about the future ('What if I lose my job?'), physical sensations ('Why is my heart beating like this?'), and existential concerns ('What am I doing with my life?').")
    pdf.body("The STOP technique (Step 10) and the Sleep Hygiene protocol (Step 13) are specifically designed to address nighttime anxiety. But the foundation is laid during the day - the more you practice nervous system regulation during waking hours, the quieter your mind becomes at night.")
    pdf.exercise("Brain Dump", "Keep a notebook by your bed. Before sleeping, write down everything on your mind - worries, tasks, ideas, regrets, plans. Don't organize them, don't solve them. Just get them out of your head and onto paper. This externalization tells your brain: 'I've captured these. You can let go now.'")

    pdf.h1("Section 2.2: The Paralysis of Overthinking")
    pdf.body("Overthinking is the brain's attempt to gain control through analysis. The logic seems sound: if I think about this enough, I'll find the right answer, and then I'll feel better. But overthinking doesn't lead to certainty. It leads to more thinking.")
    pdf.body("The problem is that anxiety is not a problem to be solved. It's a feeling to be processed. Your brain doesn't understand this distinction. It treats every anxious feeling as a problem that needs solving, which triggers more anxiety, which triggers more thinking.")
    pdf.body("This creates analysis paralysis. You become unable to make decisions because you can't achieve the certainty you're seeking. Every option has risks. Every choice could be wrong. So you stay stuck.")
    pdf.body("Research in decision science shows that people with anxiety don't actually make worse decisions than others - they just experience more distress during decision-making. The outcomes are similar. This means the paralysis is unnecessary. Your decisions are fine. It's the process that hurts.")
    pdf.body("Cognitive defusion (Step 3) and the 2-Minute Rule (Step 12) are specifically designed to interrupt overthinking. They help you recognize that you are not your thoughts - you are the observer of your thoughts.")
    pdf.tip("The goal is not to stop thinking. The goal is to stop believing every thought.")

    pdf.h1("Section 2.3: The Fear of Judgment")
    pdf.body("Social anxiety - the fear of being judged, evaluated, or rejected - is one of the most common manifestations of chronic anxiety. It often coexists with generalized anxiety, creating a double burden of internal worry and social fear.")
    pdf.body("The fear of judgment operates through a mechanism called the spotlight effect: we believe others are paying far more attention to us than they actually are. Every mistake feels amplified. Every awkward pause feels catastrophic.")
    pdf.body("This fear leads to avoidance: skipping social events, staying quiet in meetings, not speaking up, not asking for help. Avoidance provides short-term relief but long-term reinforcement. The more you avoid, the more your brain learns that social situations are dangerous.")
    pdf.body("The Values Clarification exercise (Step 16) helps you identify what truly matters to you. When you know your values, the fear of judgment becomes less powerful because you have an internal compass that doesn't depend on others' approval.")
    pdf.body("Exposure therapy (Step 15) provides a structured way to face social fears gradually, building confidence through experience rather than avoidance.")
    pdf.exercise("Judgment Log", "For one week, notice when you worry about being judged. Write down: 1) What was the situation? 2) What specific judgment did you fear? 3) What actually happened? Most importantly: 4) Did anyone actually say or do anything that indicated they were judging you? The data usually shows that the judgment exists only in your mind.")

    pdf.h1("Section 2.4: The Body That Won't Calm Down")
    pdf.body("One of the most frustrating aspects of chronic anxiety is that knowing you're anxious doesn't stop the physical symptoms. You can tell yourself 'I'm safe' while your heart pounds, your hands shake, and your chest tightens.")
    pdf.body("This is because the physical symptoms are generated by your autonomic nervous system (ANS), specifically the sympathetic branch (fight-or-flight). The ANS operates below conscious control. You cannot simply decide to calm down.")
    pdf.body("However, you can influence your ANS indirectly through specific techniques. The physiological sigh (Step 2) directly activates the vagus nerve, which triggers the parasympathetic nervous system (rest-and-digest). Box breathing (Step 7) forces neural coherence. Progressive muscle relaxation (Step 8) teaches your body what 'off' feels like.")
    pdf.body("The key insight: you don't need to convince your mind that you're safe. You need to show your body through direct physical intervention. This is why body-based techniques are often more effective for anxiety than purely cognitive approaches.")
    pdf.body("The Window of Tolerance concept is crucial here. Every person has a zone of optimal arousal - the Window of Tolerance - within which they can function effectively. When you're outside this window (hyper-aroused or hypo-aroused), your thinking brain goes offline. The goal of nervous system regulation is to expand your Window of Tolerance.")
    pdf.tip("Your body is not betraying you. It's trying to protect you with outdated information. The techniques in this book update that information.")

    pdf.h1("Section 2.5: Life Happening Without You")
    pdf.body("Perhaps the most tragic cost of chronic anxiety is the inability to be present. When you're constantly scanning for threats, worrying about the future, or replaying the past, you miss the only moment that actually exists: now.")
    pdf.body("This manifests as: being physically present but mentally absent in conversations, missing important moments because you're trapped in your head, feeling like life is passing you by, and the deep sadness of not being able to enjoy the good moments because anxiety won't let you relax.")
    pdf.body("The grounding technique (Step 1) is specifically designed to address this. It forces your attention back to the present moment through sensory engagement. Every time you practice grounding, you're building the muscle of presence.")
    pdf.body("Presence is not a luxury. It is the foundation of a life worth living. The Calm Mind Blueprint is ultimately about reclaiming your right to be fully present in your own life.")
    pdf.exercise("One Minute of Presence", "Set a timer for 60 seconds. For that minute, do nothing but notice: three things you can see (really look at them), two things you can hear (listen carefully), and the sensation of your breath moving in and out of your body. That's it. One minute. You can do this anywhere, anytime.")

    # ── Expanded content ──
    pdf.add_part_two_expansion()


# ═══════════════════════════════════════════════════════════════════
# PART THREE: THE FOUNDATION
# ═══════════════════════════════════════════════════════════════════

def part_three(pdf):
    pdf.ch_title("Three", "The Foundation")

    pdf.h1("Section 3.1: Why Everything You've Tried Hasn't Worked")
    pdf.body("If you've tried to manage anxiety before, you've probably experienced the cycle: you find a technique, it works for a few days, then it stops working. Or you can't make yourself do it consistently. Or it works but only temporarily.")
    pdf.body("There's a reason for this. Most anxiety advice falls into one of two traps: it's either too shallow ('just breathe') or too overwhelming ('completely restructure your life'). Neither works because neither addresses the underlying pattern.")
    pdf.body("The shallow advice doesn't work because it treats symptoms, not the system. Telling someone with chronic anxiety to 'just breathe' is like telling someone with a broken leg to 'just walk it off.' The instruction is correct but insufficient.")
    pdf.body("The overwhelming advice doesn't work because it demands more willpower than any human has. Complete lifestyle overhauls fail because they're unsustainable. When you inevitably slip, you feel like a failure, which fuels more anxiety.")
    pdf.body("The Calm Mind Blueprint takes a different approach: systems over goals. You don't need more motivation. You need a system that makes the right behavior the easy choice. Each technique builds on the last. Each day builds on the previous. By the end of 21 days, you haven't just learned techniques - you've rewired your nervous system.")
    pdf.body("This is not about trying harder. It's about training smarter. The exercises in this book are not optional extras. They ARE the mechanism through which change happens.")
    pdf.tip("If a technique doesn't work the first time, try it again. If it still doesn't work, skip it and try the next one. Different techniques work for different people. Your job is to find YOUR toolkit.")

    pdf.h1("Section 3.2: CBT Foundation - Thoughts, Feelings, Behaviors")
    pdf.body("Cognitive Behavioral Therapy (CBT) is the gold standard for anxiety treatment, backed by decades of clinical research. The core insight of CBT is simple but powerful: your thoughts, feelings, and behaviors are interconnected, and changing any one of them can change the others.")
    pdf.body("The CBT Triangle:")
    pdf.body("THOUGHTS: What you tell yourself about a situation. ('Everyone is judging me.' 'Something bad is going to happen.' 'I can't handle this.')")
    pdf.body("FEELINGS: The emotional and physical response. (Anxiety, fear, panic, tension, racing heart.)")
    pdf.body("BEHAVIORS: What you do in response. (Avoidance, reassurance-seeking, checking, escape.)")
    pdf.body("The cycle works like this: A situation triggers a thought. The thought triggers a feeling. The feeling triggers a behavior. The behavior reinforces the thought. The cycle continues.")
    pdf.body("CBT breaks this cycle by targeting thoughts (cognitive restructuring) and behaviors (exposure). The Thought Record (Step 5) is one of the most powerful CBT tools. It teaches you to catch automatic thoughts, examine the evidence, and generate more balanced alternatives.")
    pdf.body("It's important to note that CBT is not 'positive thinking.' It's not about replacing negative thoughts with unrealistic positivity. It's about replacing unhelpful thoughts with accurate ones. Sometimes the most accurate thought is 'This is hard, but I can handle it.'")
    pdf.exercise("Catch the Thought", "The next time you feel a spike of anxiety, pause and ask: 'What thought just went through my mind?' Write it down verbatim. Don't edit, don't judge. Just notice. This is the first skill of CBT - awareness.")

    pdf.h1("Section 3.3: Understanding Anxiety Triggers")
    pdf.body("Anxiety triggers are situations, thoughts, sensations, or environments that reliably produce an anxiety response. Identifying your triggers is essential because you cannot change what you don't notice.")
    pdf.body("Triggers can be external (specific situations, people, places, times of day) or internal (physical sensations, memories, thoughts, emotions). Many triggers operate below conscious awareness - your body responds before your mind registers what's happening.")
    pdf.body("Common external triggers include: social situations, work deadlines, financial concerns, health worries, conflict or confrontation, driving or travel, crowded spaces, being alone, and specific times of day (especially mornings or evenings).")
    pdf.body("Common internal triggers include: the sensation of a racing heart, feeling short of breath, specific memories, certain physical locations associated with past anxiety, and even the feeling of relaxation itself (relaxation-induced anxiety is common in chronic anxiety - your brain interprets the drop in vigilance as a sign that something is wrong).")
    pdf.body("The Anxiety Tracking template (included as a worksheet) helps you identify your unique trigger patterns. Track your anxiety level (1-10), the situation, the trigger, and your response for at least two weeks. Patterns will emerge that you couldn't see when you were in the middle of them.")
    pdf.worksheet("Anxiety Trigger Tracker", [
        "Date: __________", "Situation (where, when, what was happening):",
        "Anxiety level (1-10): ____ before  ____ after",
        "Trigger (what started it):",
        "Thoughts that went through my mind:",
        "Physical sensations I noticed:",
        "What I did in response:",
        "What helped (even a little):",
    ])

    pdf.h1("Section 3.4: Nervous System Reset and Window of Tolerance")
    pdf.body("The Window of Tolerance is a concept developed by Dr. Dan Siegel. It describes the zone of optimal arousal in which you can function, think clearly, and regulate your emotions. When you're within your window, you can handle life's challenges without becoming overwhelmed.")
    pdf.body("When you're pushed outside your window, you enter either hyperarousal (fight/flight - racing thoughts, panic, anger, hypervigilance) or hypoarousal (freeze - numbness, dissociation, shutdown, collapse).")
    pdf.body("Chronic anxiety narrows your Window of Tolerance. Things that wouldn't bother most people push you out of your window. The goal of nervous system regulation is to expand your window so you can handle more without becoming dysregulated.")
    pdf.body("The techniques in this book serve different purposes: some help you return to your window when you've been pushed out (grounding, breathing); others help you expand your window over time (exposure, cognitive restructuring); and some help you stay in your window longer (sleep hygiene, nutrition, digital boundaries).")
    pdf.body("How to know if you're in your window: You can think clearly. You can make decisions. You feel emotions without being overwhelmed by them. You can listen to others. You can pause before reacting. You feel present in your body without being consumed by physical sensations.")
    pdf.body("If you're reading this and realizing you spend most of your time outside your window, that's not a personal failing. It's the natural result of a nervous system that has been under chronic stress. The Calm Mind Blueprint is designed to bring you back, step by step.")

    # ── Expanded content ──
    pdf.add_part_three_expansion()


# ═══════════════════════════════════════════════════════════════════
# PART FOUR: THE 21 STEPS
# ═══════════════════════════════════════════════════════════════════

def part_four(pdf):
    pdf.ch_title("Four", "The 21 Steps")

    # --- STEP 1 ---
    pdf.step_title("1", "5-4-3-2-1 Grounding Technique", "Anchor yourself in the present moment")
    pdf.body("Grounding is the most immediate tool in your anxiety toolkit. It works by forcing your brain out of fear mode and into sensory processing mode - and the brain cannot do both at the same time.")
    pdf.body("When anxiety hits, your brain goes into 'default mode network' - the part of the brain responsible for rumination, worry, and mind-wandering. Grounding shifts activation to sensory and motor networks, literally pulling your brain out of the anxiety loop.")
    pdf.h2("How to Do It")
    pdf.step_list([
        "Look around and name 5 things you can SEE. Say them out loud or in your mind. Be specific: 'A blue coffee mug. A green plant. A wooden bookshelf. A silver lamp. A white wall.'",
        "Notice 4 things you can TOUCH. Feel them. 'The soft fabric of my shirt. The cool surface of the table. The warmth of my hands touching each other. The pressure of my feet on the floor.'",
        "Listen for 3 things you can HEAR. 'The hum of the refrigerator. The sound of my own breathing. The distant traffic outside.'",
        "Notice 2 things you can SMELL. 'The faint smell of coffee. The clean air in this room.' If you can't smell anything, lean closer to something that has a scent.",
        "Find 1 thing you can TASTE. 'The aftertaste of my last drink. The taste of the air.'",
    ])
    pdf.body("That's it. The whole technique takes 60-90 seconds. It's deceptively simple but clinically effective.")
    pdf.h2("Why It Works")
    pdf.body("The 5-4-3-2-1 technique uses sensory engagement to activate the prefrontal cortex and parietal lobes - the parts of your brain responsible for conscious awareness and spatial processing. This activation inhibits the amygdala, reducing the fear response.")
    pdf.body("Research from the Journal of Clinical Psychology shows that sensory grounding techniques produce measurable reductions in physiological arousal within 2 minutes of practice.")
    pdf.h2("When to Use It")
    pdf.body("Use grounding whenever you feel: panic rising, dissociation (feeling unreal or disconnected), racing thoughts that won't stop, the urge to escape a situation, or overwhelming physical sensations of anxiety.")
    pdf.body("Grounding works best when you catch anxiety early. The sooner you ground, the less escalation occurs. With practice, you'll notice the early warning signs and ground before the full anxiety response kicks in.")
    pdf.tip("You can do this technique anywhere, anytime, without anyone knowing. In a meeting, in a conversation, on public transit - just run through the steps silently. No one will know.")
    pdf.worksheet("Step 1 Practice Log", [
        "Date: __________", "Situation where I felt anxious:",
        "Anxiety level BEFORE grounding (1-10): ____",
        "Did I complete all 5 steps? Yes / No",
        "Anxiety level AFTER grounding (1-10): ____",
        "What I noticed:",
    ])
    pdf.add_more_expansion(1)

    # --- STEP 2 ---
    pdf.step_title("2", "Physiological Sighing", "The fastest way to reset your nervous system")
    pdf.body("The physiological sigh is the single fastest way to reduce physiological arousal. It works in 30 seconds and is backed by neuroscience research from Stanford University.")
    pdf.body("Andrew Huberman's lab at Stanford has demonstrated that the physiological sigh is more effective at reducing stress than any other breathing pattern studied. It works by reversing the accumulation of CO2 in your blood that happens during shallow, anxious breathing.")
    pdf.h2("How to Do It")
    pdf.step_list([
        "Take a deep breath in through your nose - fill your lungs completely.",
        "Without exhaling, take one more sip of air - just a little bit more.",
        "Exhale slowly and completely through your mouth.",
        "Repeat 2-3 times.",
    ])
    pdf.body("That's two inhales and one long exhale. The double inhale opens collapsed air sacs (alveoli) in your lungs, increasing oxygen exchange. The long exhale activates the vagus nerve, which triggers the parasympathetic nervous system (rest and digest).")
    pdf.h2("The Science")
    pdf.body("The physiological sigh exploits a biological mechanism: when you're stressed, your breathing becomes shallow, and your alveoli (air sacs in your lungs) partially collapse. The double inhale re-inflates them. The long exhale removes more CO2 from your bloodstream. Together, these actions rapidly reduce physiological arousal.")
    pdf.body("A study from the Journal of Clinical Psychopharmacology found that a single physiological sigh reduced subjective stress ratings by an average of 40% within one minute.")
    pdf.h2("Your Cue")
    pdf.body("Do this technique: before every email or message that makes you nervous, before every meeting or conversation you're dreading, when you notice your shoulders creeping up toward your ears, any time you feel tension building, and when you wake up anxious in the middle of the night.")
    pdf.tip("This is the closest thing to an 'off switch' for anxiety. Use it liberally. You cannot overdo it.")
    pdf.worksheet("Step 2 - Physiological Sighing Log", [
        "Date: __________", "Times practiced today: ____",
        "Situations where I used it:",
        "Effectiveness (1-10): ____",
        "How I felt before:",
        "How I felt after:",
    ])
    pdf.add_more_expansion(2)


    # --- STEP 3 ---
    pdf.step_title("3", "Cognitive Defusion", "You are not your thoughts")
    pdf.body("Cognitive defusion is a technique from Acceptance and Commitment Therapy (ACT). It teaches you to separate from your thoughts rather than being consumed by them. The core insight: you are not the voice in your head. You are the one hearing it.")
    pdf.body("Most people live in fusion with their thoughts - they believe every thought that passes through their mind. 'I'm anxious' becomes 'I AM anxious.' The thought becomes identity. Cognitive defusion creates space between you and your thoughts.")
    pdf.h2("Techniques")
    pdf.step_list([
        "The 'I notice' prefix: Instead of 'I'm anxious,' say 'I notice I'm having the thought that I'm anxious.' This small shift creates distance.",
        "Naming the story: 'Ah, there's the 'something bad is going to happen' story again. Hello, old friend.'",
        "Thank your mind: 'Thank you, mind, for trying to protect me. I've got this.'",
        "Label the process: 'I'm engaging in worry about the future right now.' Notice the process, not the content.",
        "Leaves on a stream: Imagine placing each thought on a leaf floating down a stream. Watch it pass without grabbing it.",
    ])
    pdf.h2("Why It Works")
    pdf.body("Cognitive defusion activates the prefrontal cortex while reducing amygdala reactivity. The 'I notice' prefix shifts brain activity from the emotional centers to the observational centers. This is literally rewiring your brain's default response to anxious thoughts.")
    pdf.body("Research published in Frontiers in Psychology found that a single session of cognitive defusion training reduced the believability of anxious thoughts by 35% and reduced associated distress by 28%.")
    pdf.tip("The goal is not to get rid of anxious thoughts. The goal is to change your relationship with them. Thoughts are just mental events. They are not commands.")
    pdf.worksheet("Cognitive Defusion Practice", [
        "Anxious thought I'm having:",
        "On a scale of 1-10, how much do I believe this thought? ____",
        "Reframe with 'I notice':",
        "What story is my mind telling me right now?",
        "New believability after defusion (1-10): ____",
    ])

    pdf.add_more_expansion(3)

    # --- STEP 4 ---
    pdf.step_title("4", "The Worry Window", "Structure your worry time")
    pdf.body("The Worry Window is a structured CBT technique that contains worry to a specific time and place, preventing it from spreading throughout your day.")
    pdf.body("Chronic worry is often maintained by the belief that worrying is productive - that if you stop worrying, something bad will happen and you won't be prepared. The Worry Window challenges this by giving worry a designated space while containing it.")
    pdf.h2("How to Set Up a Worry Window")
    pdf.step_list([
        "Choose a time: Pick 15-30 minutes at the same time each day (e.g., 4:00 PM). Not too close to bedtime.",
        "Choose a place: A specific chair, desk, or corner. Not your bed.",
        "During the window: Worry as much as you want. Write down every worry. Try to problem-solve. This is your time to worry.",
        "Outside the window: When worries come up, say 'I'll deal with this at my worry window at 4:00 PM.' Write it down and return to what you were doing.",
        "Review: At each window, review what you wrote. How many of the worries actually happened? How many were manageable?",
    ])
    pdf.h2("Why It Works")
    pdf.body("The Worry Window leverages a behavioral principle called stimulus control. By associating worry with a specific time and place, you train your brain to worry only in that context. Over time, the brain learns that it doesn't need to worry outside the window.")
    pdf.body("The Worry Window also provides distance from worries. When you write down a worry at 10 AM and review it at 4 PM, it often looks less urgent or less catastrophic than it felt in the moment.")
    pdf.tip("Be consistent. The Worry Window takes about a week to start working. During the first few days, you'll have to actively postpone worries. This is normal. It gets easier.")
    pdf.worksheet("Worry Window Log", [
        "Date: __________", "Worry Window time: ____ to ____",
        "Worries that came up TODAY (list them):",
        "___________", "___________", "___________",
        "Which ones were postponed from outside the window?",
        "Which worries from yesterday actually happened?",
        "Today's worry intensity (1-10): ____",
        "Notes:",
    ])

    pdf.add_more_expansion(4)

    # --- STEP 5 ---
    pdf.step_title("5", "The Thought Record", "The foundational CBT tool")
    pdf.body("The Thought Record (also called a Cognitive Restructuring Worksheet) is the most widely used tool in CBT. It helps you identify automatic negative thoughts, examine the evidence for and against them, and generate more balanced alternatives.")
    pdf.body("Automatic thoughts are the rapid, habitual thoughts that pop into your mind automatically in response to situations. They're usually negative, self-critical, or catastrophizing. And most importantly, they're usually inaccurate.")
    pdf.h2("The Seven-Column Thought Record")
    pdf.step_list([
        "Column 1 - Situation: What happened? Where were you? When? Who was with you?",
        "Column 2 - Emotions: What did you feel? (Anxiety, fear, anger, shame, sadness) Rate intensity 1-100.",
        "Column 3 - Automatic Thought: What went through your mind RIGHT BEFORE you felt the emotion? Write it verbatim.",
        "Column 4 - Evidence FOR the thought: What facts support this thought? Be objective.",
        "Column 5 - Evidence AGAINST the thought: What facts contradict this thought? What would a friend say?",
        "Column 6 - Balanced Thought: Generate a more realistic, balanced alternative. It doesn't have to be positive - just accurate.",
        "Column 7 - Outcome: Re-rate your emotions. How do you feel now?",
    ])
    pdf.h2("Example")
    pdf.body("SITUATION: Sent an email to my boss, no response in 2 hours")
    pdf.body("EMOTION: Anxiety (85/100)")
    pdf.body("AUTOMATIC THOUGHT: 'She's angry about my mistake. I'm going to get fired.'")
    pdf.body("EVIDENCE FOR: She didn't respond quickly (unusual). I did make a small error in the report.")
    pdf.body("EVIDENCE AGAINST: She's in meetings all afternoon. She usually takes 4-6 hours to respond. I got positive feedback last week. One small error doesn't mean getting fired.")
    pdf.body("BALANCED THOUGHT: 'She's busy and will respond when she can. If she has feedback about my report, I can handle that conversation.'")
    pdf.body("OUTCOME: Anxiety reduced to 45/100. Able to return to work.")
    pdf.tip("The Thought Record is a skill. It feels awkward at first. It gets easier with practice. After 10-15 records, the process becomes automatic, and you'll start catching and reframing thoughts in real time.")
    pdf.worksheet("Thought Record - Blank Template", [
        "Date/Time: __________",
        "SITUATION: What happened?",
        "EMOTIONS (rate 1-100):",
        "AUTOMATIC THOUGHT (what went through your mind?):",
        "EVIDENCE FOR this thought:",
        "EVIDENCE AGAINST this thought:",
        "BALANCED THOUGHT (a more realistic perspective):",
        "RE-RATE emotions (1-100):",
    ])

    pdf.add_more_expansion(5)

    # --- STEP 6 ---
    pdf.step_title("6", "Behavioral Activation", "Action breaks the anxiety loop")
    pdf.body("Behavioral Activation (BA) is based on a simple principle: changing what you do changes how you feel. Anxiety makes you want to withdraw, avoid, and stay still. Behavioral Activation counteracts this by deliberately engaging in activities, especially ones that build mastery and connection.")
    pdf.body("The avoidance cycle works like this: Anxiety -> Avoidance -> Temporary relief -> Reduced confidence -> More anxiety -> More avoidance. Behavioral Activation breaks this cycle by inserting action where avoidance would normally occur.")
    pdf.h2("The Behavioral Activation Ladder")
    pdf.body("Start with small, manageable actions and gradually increase. The key is to begin with actions that feel achievable (difficulty 2-3/10) and build up.")
    pdf.step_list([
        "Very Easy (Difficulty 2/10): Get out of bed by 8 AM. Take a 5-minute walk around the block. Wash your face. Make your bed. Eat a regular meal.",
        "Easy (Difficulty 4/10): Walk for 15 minutes. Call a friend for 5 minutes. Complete one small task on your to-do list. Cook a simple meal. Tidy one room.",
        "Moderate (Difficulty 6/10): Exercise for 20 minutes. Meet a friend for coffee. Go grocery shopping. Start a project you've been avoiding. Clean the entire kitchen.",
        "Challenging (Difficulty 8/10): Attend a social event. Go somewhere new alone. Have a difficult conversation. Start a new class or hobby. Submit something you've been procrastinating.",
    ])
    pdf.h2("The BA Log")
    pdf.body("Each day, plan 3-5 activities (mix of mastery and pleasure). Rate your sense of mastery (accomplishment) and pleasure (enjoyment) on a scale of 1-10 after each activity. Over time, you'll see which activities help most.")
    pdf.tip("Motivation follows action, not the other way around. You don't need to feel like doing something before you do it. Do it first, and the motivation will follow.")
    pdf.worksheet("Behavioral Activation Plan", [
        "Date: __________",
        "Activity 1: __________  Mastery /10  Pleasure /10",
        "Activity 2: __________  Mastery /10  Pleasure /10",
        "Activity 3: __________  Mastery /10  Pleasure /10",
        "Activity 4: __________  Mastery /10  Pleasure /10",
        "What I learned:",
        "What I'll do differently tomorrow:",
    ])

    pdf.add_more_expansion(6)

    # --- STEP 7 ---
    pdf.step_title("7", "Box Breathing", "The 4-count reset used by Navy SEALs")
    pdf.body("Box breathing (also called square breathing or four-square breathing) is a technique used by Navy SEALs, first responders, and high-performers to stay calm under extreme pressure. It works by forcing neural coherence - synchronizing your brainwaves through an equal-rhythm breath pattern.")
    pdf.body("The beauty of box breathing is its simplicity. Four counts in. Four counts hold. Four counts out. Four counts hold. That's it. But the physiological effect is profound.")
    pdf.h2("How to Do It")
    pdf.step_list([
        "INHALE through your nose for 4 counts. Fill your lungs from bottom to top.",
        "HOLD your breath for 4 counts. Don't clamp down - just pause comfortably.",
        "EXHALE through your mouth for 4 counts. Empty completely.",
        "HOLD your breath for 4 counts. Notice the stillness.",
        "Repeat 4-6 rounds.",
    ])
    pdf.body("One round takes about 16 seconds. Four rounds takes just over a minute. You can do this anywhere, anytime.")
    pdf.h2("The Science")
    pdf.body("Equal-length breathing creates coherence between heart rate variability (HRV), breathing rate, and brainwave patterns. This is called respiratory sinus arrhythmia (RSA) - your heart rate naturally speeds up on inhale and slows on exhale. Box breathing amplifies this natural rhythm, training your nervous system toward balance.")
    pdf.body("A study from the Journal of Alternative and Complementary Medicine found that 5 minutes of box breathing daily for 30 days reduced cortisol levels by an average of 32% and improved HRV by 28%.")
    pdf.h2("Your Cue")
    pdf.body("Attach box breathing to an existing habit: before your morning coffee, after brushing your teeth, before meals, when you sit down at your desk, before sleep. The habit stacking makes it automatic.")
    pdf.tip("If 4-count is too difficult, start with 2-count or 3-count. The exact count matters less than the EQUAL rhythm. Find your comfortable count and gradually increase.")
    pdf.worksheet("Box Breathing Practice Log", [
        "Date: __________", "Sessions today: ____",
        "Rounds per session: ____",
        "Count used: ____ seconds",
        "Before: Stress level ____/10  Heart rate ____",
        "After: Stress level ____/10  Heart rate ____",
        "Where/when I practiced:",
        "Notes:",
    ])

    pdf.add_more_expansion(7)

    # --- STEP 8 ---
    pdf.step_title("8", "Progressive Muscle Relaxation", "Release tension you didn't know you held")
    pdf.body("Progressive Muscle Relaxation (PMR) was developed by Dr. Edmund Jacobson in the 1920s and remains one of the most effective body-based anxiety treatments. It works by systematically tensing and releasing muscle groups, teaching your nervous system the difference between tension and relaxation.")
    pdf.body("Many people with chronic anxiety hold muscle tension constantly without realizing it. Your shoulders are hunched. Your jaw is clenched. Your fists are partially closed. PMR brings awareness to this tension and provides a structured release.")
    pdf.h2("Full PMR Protocol (15 minutes)")
    pdf.step_list([
        "Find a comfortable position sitting or lying down. Close your eyes. Take three deep breaths.",
        "RIGHT FOOT: Curl your toes tightly for 5 seconds. Notice the tension. Release completely. Notice the difference. (10 seconds)",
        "LEFT FOOT: Same - curl toes, hold, release, notice.",
        "CALVES: Point your toes toward your shins, tensing your calves. Hold 5 seconds. Release. Notice.",
        "THIGHS: Squeeze your thigh muscles tight. Hold. Release. Notice.",
        "STOMACH: Tighten your abdominal muscles. Hold. Release. Notice.",
        "HANDS: Make tight fists. Hold. Release. Notice the relaxation flowing in.",
        "ARMS: Bend your elbows and tense your biceps. Hold. Release. Notice.",
        "SHOULDERS: Shrug your shoulders up to your ears as hard as you can. Hold. Release. Notice your shoulders dropping.",
        "JAW: Clench your teeth and squint your eyes. Hold. Release. Notice your face softening.",
        "FOREHEAD: Raise your eyebrows as high as possible. Hold. Release.",
        "FULL BODY SCAN: Take 30 seconds to scan your body from head to toe. Notice any remaining tension. Breathe into it. Release.",
        "REST: Lie still for 30 seconds. Breathe naturally. Notice the state of deep relaxation.",
    ])
    pdf.body("PMR works by creating a contrast experience. The deliberate tension makes the subsequent relaxation more noticeable. Over time, your brain learns to recognize and release tension earlier.")
    pdf.tip("PMR is most effective when practiced daily at the same time. Evening practice (before bed) helps with sleep. Lunchtime practice helps reset the nervous system for the afternoon.")
    pdf.worksheet("PMR Practice Log", [
        "Date: __________", "Time of day: __________",
        "Full or abbreviated version? __________",
        "Tension level BEFORE (1-10): ____",
        "Relaxation level AFTER (1-10): ____",
        "Which muscle groups held the most tension?",
        "What I noticed during the release phase:",
    ])

    pdf.add_more_expansion(8)

    # --- STEP 9 ---
    pdf.step_title("9", "Journaling for Anxiety", "Getting thoughts out of your head")
    pdf.body("Journaling is one of the most accessible and effective tools for anxiety management. The simple act of transferring thoughts from your mind onto paper reduces their intensity and creates perspective.")
    pdf.body("Research from the University of Texas at Austin found that expressive writing (writing about your deepest thoughts and feelings) for 15-20 minutes on 3-4 occasions significantly reduced anxiety and depression symptoms, with effects lasting for months.")
    pdf.h2("Journaling Formats")
    pdf.step_list([
        "MORNING PAGES: Write 3 pages of stream-of-consciousness every morning. Don't censor, don't edit. Just dump everything from your mind onto paper.",
        "WORRY LOG: Write down specific worries. Ask: 'Is this worry about something I can control or can't control?' If controllable, list one action step. If not controllable, practice acceptance.",
        "GRATITUDE PRACTICE: Write 3 things you're grateful for every day. Specificity matters: 'I'm grateful for the warm shower this morning' is more effective than 'I'm grateful for my health.'",
        "ANXIETY NARRATIVE: Write about your anxiety as if it were a character. What does it say? What does it want? What does it fear? This externalization creates defusion.",
        "PROGRESS LOG: Write one thing you did today that was brave, one thing you learned, and one thing you're looking forward to tomorrow.",
    ])
    pdf.h2("Getting Started")
    pdf.body("Begin with 5 minutes per day. Use a dedicated notebook. Don't worry about quality - this isn't for anyone but you. The only rule is honesty. If you're having a terrible day, write about that. The benefits come from authentic expression, not positive framing.")
    pdf.tip("If you don't know what to write, start with: 'Right now I'm feeling...' and keep going. The first sentence is the hardest. After that, it flows.")
    pdf.worksheet("Journal Prompts for Anxiety", [
        "Date: __________",
        "Right now, I feel:",
        "The thought that's taking up the most space in my mind today is:",
        "One thing I'm worried about that I can control:",
        "One thing I'm worried about that I cannot control:",
        "One small thing that went right today:",
        "What I need right now (be honest):",
    ])

    pdf.add_more_expansion(9)

    # --- STEP 10 ---
    pdf.step_title("10", "The STOP Technique", "The pause button")
    pdf.body("The STOP technique is a mindfulness-based intervention that creates a critical pause between stimulus and response. In that pause lies your freedom - the ability to choose rather than react.")
    pdf.body("Anxiety operates on autopilot. A trigger enters, and before you know it, you're in the middle of a full anxiety response. STOP interrupts this automatic process by inserting a deliberate mindful moment.")
    pdf.h2("The Four Steps")
    pdf.step_list([
        "S - STOP. Freeze whatever you're doing. Literally stop moving. This breaks the autopilot.",
        "T - TAKE a breath. Any breath. One conscious inhale and exhale. This activates your prefrontal cortex.",
        "O - OBSERVE. What's happening in your body? Your mind? What emotions are present? Observe without judgment. Just notice: 'Ah, there's anxiety in my chest. There's a thought about the meeting tomorrow.'",
        "P - PROCEED. Choose, don't react. Ask: 'What's the most helpful thing I can do right now?' Then do that one thing.",
    ])
    pdf.body("The entire STOP cycle takes 5-10 seconds. It's the briefest intervention in this book and potentially the most impactful.")
    pdf.h2("Why It Works")
    pdf.body("The STOP technique activates the prefrontal cortex, which is responsible for conscious decision-making, while inhibiting the amygdala, which drives automatic fear responses. Neuroimaging studies show that mindful pausing increases prefrontal activation within seconds of practice.")
    pdf.body("The key mechanism is called 'response flexibility' - the ability to pause before responding. This is a trainable skill. Every time you practice STOP, you strengthen the neural pathways for conscious choice over automatic reaction.")
    pdf.h2("Your Cue")
    pdf.body("Put a visible reminder somewhere you'll see it often: a sticky note on your monitor that says 'STOP', a phone wallpaper, a bracelet. When you see it, practice STOP. This conditions the habit.")
    pdf.tip("In the beginning, you'll remember to STOP after you've already reacted. That's OK. Celebrate that you noticed. Next time, you'll remember a little sooner.")
    pdf.worksheet("STOP Technique Log", [
        "Date: __________", "Times I used STOP today: ____",
        "Situation 1:", "What triggered me:",
        "What I observed (body, mind, emotions):",
        "What I chose to do:",
        "What was different from my usual reaction:",
    ])

    pdf.add_more_expansion(10)

    # --- STEP 11 ---
    pdf.step_title("11", "Decatastrophizing", "Taking the worst-case scenario down to size")
    pdf.body("Decatastrophizing is a CBT technique that directly targets catastrophic thinking - the tendency to imagine the worst possible outcome in every situation. It's one of the most powerful tools for reducing anxiety's grip on your decision-making.")
    pdf.body("Catastrophic thinking follows a pattern: a small trigger leads to an imagined disaster. Your boss sends a vague email -> I'm getting fired -> I'll lose my apartment -> I'll be homeless. The decatastrophizing technique stops this cascade by examining each step realistically.")
    pdf.h2("The Decatastrophizing Questions")
    pdf.step_list([
        "What am I worried will happen? State the worst-case scenario specifically.",
        "How likely is that to actually happen on a scale of 1-100%?",
        "If it did happen, could I cope? What would I do? What resources do I have?",
        "What's a more realistic outcome? What's MOST likely to happen?",
        "What's the BEST possible outcome? This isn't toxic positivity - just recognizing that all outcomes are possible.",
        "If the worst case happens, what would I do? Having a concrete plan reduces the fear of the unknown.",
    ])
    pdf.h2("The 'Best Friend' Perspective")
    pdf.body("If your best friend came to you with the same worry, what would you tell them? Most people are far more compassionate and realistic with friends than with themselves. Try applying that same perspective to your own worries.")
    pdf.tip("Decatastrophizing is NOT about telling yourself everything will be fine. It's about recognizing that even if everything goes wrong, you would still be okay. You have survived 100% of your worst days so far.")
    pdf.worksheet("Decatastrophizing Worksheet", [
        "Date: __________",
        "My worry: I'm worried that...",
        "Worst-case scenario:",
        "How likely is this? ____%",
        "Best-case scenario:",
        "Most likely outcome:",
        "If the worst case happened, I would:",
        "What would I tell a friend with this worry?",
        "Revised perspective:",
    ])

    pdf.add_more_expansion(11)

    # --- STEP 12 ---
    pdf.step_title("12", "The 2-Minute Rule for Anxious Decision-Making", "Stop analysis paralysis")
    pdf.body("Anxiety makes decision-making feel impossible. Every option carries risk. Every choice could be wrong. The 2-Minute Rule bypasses the overthinking loop by creating a hard time limit for decisions.")
    pdf.body("The rule is simple: if a decision can be made in 2 minutes or less, make it immediately. Don't think about it. Don't weigh pros and cons for hours. Don't ask three people for their opinion. Just decide.")
    pdf.h2("How It Works")
    pdf.step_list([
        "When faced with a decision, ask: 'Can I decide this in 2 minutes?'",
        "If YES: Set a timer for 2 minutes. When it rings, you must have an answer. Go with your gut.",
        "If NO: The decision requires more information or has significant consequences. Schedule a specific time to decide (e.g., 'I'll decide about this tomorrow at 10 AM').",
        "For the decisions that can be 2-minute decisions: reply to the email, pick the restaurant, choose which task to do first, buy the item, send the message, schedule the appointment.",
    ])
    pdf.body("The 2-Minute Rule works because most decisions are reversible. The anxiety that makes them feel permanent and catastrophic is misleading you. Even 'big' decisions (which job to take, whether to move) are less permanent than they feel.")
    pdf.body("Psychologist Barry Schwartz's research on the paradox of choice shows that more options lead to more anxiety and less satisfaction. Limiting your decision time forces satisficing (choosing 'good enough') rather than maximizing (searching for the perfect option).")
    pdf.tip("At the end of each day, review: which decisions did I spend more than 2 minutes on? Could any of them have been faster? The goal is not perfection - it's progress.")
    pdf.worksheet("Decision Tracking Log", [
        "Date: __________",
        "Decisions I made today:",
        "1. __________   Time spent: ____  Result:",
        "2. __________   Time spent: ____  Result:",
        "3. __________   Time spent: ____  Result:",
        "Which decisions took longer than 2 minutes?",
        "Could they have been faster?",
        "What's one decision I'll make in 2 minutes tomorrow?",
    ])

    pdf.add_more_expansion(12)

    # --- STEP 13 ---
    pdf.step_title("13", "Sleep Hygiene", "7-part night protocol for deep rest")
    pdf.body("Sleep is the foundation of anxiety recovery. Without quality sleep, every other technique in this book becomes harder to practice. With quality sleep, your nervous system gets the restoration it needs to regulate effectively.")
    pdf.body("The anxiety-sleep cycle is one of the most vicious feedback loops in mental health. This 7-part protocol is designed to break that cycle systematically.")
    pdf.h2("The 7-Part Night Protocol")
    pdf.h2("Part 1: Light Management (2 hours before bed)")
    pdf.body("Dim your lights 2 hours before bed. Use warm-toned lighting (below 3000K). Avoid overhead lights. Blue light from screens suppresses melatonin production by up to 50%. Use blue-light-blocking glasses if you must use screens.")
    pdf.h2("Part 2: Temperature (90 minutes before bed)")
    pdf.body("Your body needs to cool down to initiate sleep. Take a warm bath or shower 90 minutes before bed. The subsequent drop in body temperature signals your brain to produce melatonin. Keep your bedroom cool (65-68 degrees Fahrenheit / 18-20 degrees Celsius).")
    pdf.h2("Part 3: Eating and Drinking (3 hours before bed)")
    pdf.body("Finish your last meal at least 3 hours before bed. Avoid alcohol (it fragments sleep architecture), caffeine (half-life of 5-6 hours), and large amounts of liquid (to prevent nighttime bathroom trips). A small snack like a banana or warm milk is fine if you're hungry.")
    pdf.h2("Part 4: The Wind-Down (60 minutes before bed)")
    pdf.body("No screens for 60 minutes before bed. Instead: read a physical book, do gentle stretching or PMR, journal (brain dump), listen to calming music or a podcast, practice box breathing for 2 minutes, and prepare for tomorrow (lay out clothes, pack bag) to reduce morning anxiety.")
    pdf.h2("Part 5: The Sleep Environment")
    pdf.body("Your bedroom should be optimized for sleep: dark (blackout curtains or eye mask), quiet (earplugs or white noise if needed), cool (65-68F), and clutter-free. Your bed is for sleep and intimacy only - no working, eating, or scrolling in bed.")
    pdf.h2("Part 6: The Wake-Up Protocol")
    pdf.body("Wake up at the same time every day, even weekends (consistency is more important than duration). Get sunlight exposure within 30 minutes of waking to reset your circadian rhythm. Don't hit snooze - it fragments your sleep and increases sleep inertia.")
    pdf.h2("Part 7: What to Do When You Can't Sleep")
    pdf.body("If you wake up anxious at 3 AM: don't stay in bed for more than 20 minutes (this trains your brain to associate bed with wakefulness). Get up, go to another room, do something calming (read, journal, breathing) in dim light. Return to bed only when you feel sleepy. Use the physiological sigh technique to calm your nervous system before returning to bed.")
    pdf.tip("Sleep is not something you 'achieve.' It's something you create the conditions for. Focus on the protocol, and the sleep will come.")
    pdf.worksheet("Sleep Hygiene Log", [
        "Date: __________",
        "Bedtime: ____  Wake time: ____  Total sleep: ____ hours",
        "Did I follow: Light management? Y/N  Temperature? Y/N  No screens 60min? Y/N",
        "Minutes to fall asleep: ____",
        "Night wakings: ____  Total time awake during night: ____",
        "Sleep quality (1-10): ____",
        "Morning anxiety level (1-10): ____",
        "What helped or hurt sleep tonight:",
    ])

    pdf.add_more_expansion(13)

    # --- STEP 14 ---
    pdf.step_title("14", "The RAIN Technique", "Process emotions without overwhelm")
    pdf.body("RAIN is a mindfulness-based emotional regulation technique developed by meditation teacher Michele McDonald and later popularized by Tara Brach. It provides a structured framework for working with difficult emotions without being consumed by them.")
    pdf.body("The name RAIN is an acronym for the four steps: Recognize, Allow, Investigate, and Nurture. Each step builds on the previous one, creating a complete protocol for emotional processing.")
    pdf.h2("The Four Steps")
    pdf.step_list([
        "R - RECOGNIZE: 'I notice anxiety is here.' Simply name what's present. Don't analyze. Just acknowledge. 'I notice fear.' 'I notice sadness.' 'I notice anger.'",
        "A - ALLOW: 'I don't need to fix or fight this right now.' Let the emotion be present without trying to change it. This is the hardest step. We're conditioned to fix, suppress, or escape uncomfortable emotions. Allowing means making space.",
        "I - INVESTIGATE: With curiosity, explore the emotion. 'Where do I feel this in my body? What's the sensation? How big is it? Does it have a shape, color, temperature?' Investigate like a curious scientist, not a judge.",
        "N - NURTURE: 'What does this part of me need right now?' Place a hand on your heart. Offer yourself the same compassion you'd offer a child who was scared. 'It's okay. I'm here. You're safe.'",
    ])
    pdf.h2("Why It Works")
    pdf.body("RAIN combines multiple evidence-based mechanisms: exposure (staying with the feeling instead of avoiding), mindfulness (observing without judgment), self-compassion (responding with kindness instead of criticism), and interoception (body awareness).")
    pdf.body("Research from the Center for Mindful Self-Compassion shows that RAIN-like practices reduce emotional reactivity by activating the caregiving system (oxytocin, ventral vagal activation) while down-regulating the threat system (amygdala, sympathetic activation).")
    pdf.tip("RAIN is NOT about making the emotion go away. It's about being WITH the emotion in a new way. Paradoxically, when you stop trying to make anxiety go away, it often dissipates naturally.")
    pdf.worksheet("RAIN Practice Log", [
        "Date: __________",
        "Emotion I worked with:",
        "RECOGNIZE - What I noticed:",
        "ALLOW - What it felt like to let it be there (without fixing):",
        "INVESTIGATE - Where in my body? Sensations? (describe like a scientist):",
        "NURTURE - What did I need in that moment? What did I offer myself?",
        "How I feel now (1-10): ____",
    ])

    pdf.add_more_expansion(14)

    # --- STEP 15 ---
    pdf.step_title("15", "Systematic Exposure", "Face fears gradually and safely")
    pdf.body("Exposure therapy is one of the most effective treatments for anxiety disorders. It works by breaking the avoidance cycle - the primary mechanism that maintains anxiety over time.")
    pdf.body("When you avoid a feared situation, you get immediate relief, but your brain learns two things: 1) The situation is dangerous (because you avoided it), and 2) You can't handle it (because you never tested whether you could). Exposure reverses both of these lessons.")
    pdf.h2("Building an Exposure Hierarchy")
    pdf.body("An exposure hierarchy is a list of feared situations ranked from least to most anxiety-provoking. You work through them systematically, starting with the easiest and building up.")
    pdf.step_list([
        "Identify the fear: What is the specific situation or experience you're avoiding?",
        "Break it down: What are the small steps that lead up to this fear?",
        "Rate each step: Assign an anxiety rating (0-100) to each step.",
        "Order from lowest to highest: Your hierarchy should start at 20-30 and go up to 95-100.",
        "Start at the bottom: Begin with the first step and practice until it feels manageable (anxiety drops to 20-30).",
        "Move up: Only move to the next step when the current one feels manageable.",
    ])
    pdf.h2("Example Hierarchy: Social Anxiety")
    pdf.body("30 - Make eye contact with 3 strangers while walking (5 min)")
    pdf.body("40 - Say 'hello' to a cashier (1 min)")
    pdf.body("50 - Ask a stranger for the time (1 min)")
    pdf.body("60 - Make small talk with a coworker (2 min)")
    pdf.body("70 - Eat alone in a public place (15 min)")
    pdf.body("80 - Join a group conversation (10 min)")
    pdf.body("85 - Give a brief opinion in a meeting (1 min)")
    pdf.body("90 - Attend a social event alone (30 min)")
    pdf.body("95 - Give a presentation to a group (5 min)")
    pdf.h2("Rules for Effective Exposure")
    pdf.body("Stay in the situation until your anxiety drops by at least half (habituation). Don't use safety behaviors (distraction, reassurance-seeking, white-knuckling). Repeat each step at least 3 times before moving up. Practice daily for best results. If a step is too hard, create an intermediate step.")
    pdf.tip("The goal of exposure is not to feel no fear. The goal is to do what matters despite the fear. Courage is not the absence of fear - it's fear that has said its prayers.")
    pdf.worksheet("Exposure Hierarchy Builder", [
        "Target fear:",
        "Rate each situation 0-100:",
        "____ 1.",
        "____ 2.",
        "____ 3.",
        "____ 4.",
        "____ 5.",
        "____ 6.",
        "____ 7.",
        "____ 8.",
        "____ 9.",
        "____ 10.",
        "Start date: ____  Current step: ____",
        "Notes on progress:",
    ])

    pdf.add_more_expansion(15)

    # --- STEP 16 ---
    pdf.step_title("16", "Values Clarification", "Know what matters when anxiety says otherwise")
    pdf.body("Values are the compass that guides your life when anxiety tries to steer you toward safety. They answer the question: 'What kind of person do I want to be?' rather than 'What if something goes wrong?'")
    pdf.body("Values Clarification comes from Acceptance and Commitment Therapy (ACT). It helps you identify what truly matters to you - not what society says should matter, but what YOU value at your core.")
    pdf.h2("Why Values Matter")
    pdf.body("Anxiety narrows your world. It makes you focus on safety, avoidance, and comfort. Values expand your world. They give you a reason to take risks, face discomfort, and do hard things. When you're connected to your values, anxiety becomes a manageable obstacle rather than a stop sign.")
    pdf.h2("Values Domains")
    pdf.body("Rate each domain 1-10 (importance) and 1-10 (how much you're living it):")
    pdf.step_list([
        "FAMILY: What kind of parent, sibling, child do you want to be?",
        "RELATIONSHIPS: What kind of partner or friend? What qualities matter?",
        "WORK: What does meaningful work look like to you?",
        "HEALTH: How do you want to care for your body and mind?",
        "PERSONAL GROWTH: What kind of person are you becoming?",
        "COMMUNITY: What contribution do you want to make?",
        "SPIRITUALITY: What gives life meaning beyond the material?",
        "LEISURE: How do you want to play, rest, and enjoy life?",
        "CREATIVITY: How do you want to express yourself?",
    ])
    pdf.tip("Values are not goals. Goals can be completed; values are directions you move in. You never 'finish' being a loving partner or a kind person. You just keep moving in that direction.")
    pdf.worksheet("Values Clarification Worksheet", [
        "My top 3 values (in order):",
        "1.",
        "2.",
        "3.",
        "For each value, write one action I can take TODAY that aligns with it:",
        "Value 1 action:",
        "Value 2 action:",
        "Value 3 action:",
        "How has anxiety held me back from living these values?",
        "What's one small step I'll take this week toward each value?",
    ])

    pdf.add_more_expansion(16)

    # --- STEP 17 ---
    pdf.step_title("17", "Mindful Movement", "Calm through the body")
    pdf.body("Mindful movement combines physical activity with present-moment awareness. It's more effective for anxiety than either exercise or mindfulness alone because it addresses both the physical and mental dimensions simultaneously.")
    pdf.body("Anxiety creates stagnation. Your body wants to move (fight or flight), but you're often stuck in a chair, in a car, or in bed. Mindful movement releases this trapped energy while training your attention to stay in the present.")
    pdf.h2("Forms of Mindful Movement")
    pdf.step_list([
        "WALKING MEDITATION: Walk slowly and deliberately. Feel each foot touching the ground. Notice the air on your skin. Hear the sounds around you. If your mind wanders, bring it back to the sensation of walking.",
        "YOGA: Especially styles that emphasize breath-movement connection (Hatha, Yin, Restorative). Not power yoga. The goal is not fitness - it's nervous system regulation.",
        "STRETCHING: Simple, gentle stretching while paying attention to breath and sensation. Hold each stretch for 3-5 deep breaths.",
        "TENSHINDO (gentle qigong): Soft, flowing movements that calm the nervous system. Available free on YouTube.",
        "DANCING: In private. To music you love. No judgment. Just moving your body and noticing how it feels.",
    ])
    pdf.body("The key element is attention. You can turn any movement into mindful movement simply by bringing your full attention to the physical sensations as they happen.")
    pdf.tip("Start with 5 minutes. Not 30. Five minutes of mindful movement done daily beats 30 minutes done once.")
    pdf.worksheet("Mindful Movement Log", [
        "Date: __________",
        "Type of movement:",
        "Duration: ____ minutes",
        "Before: Anxiety ____/10  Body tension ____/10",
        "After: Anxiety ____/10  Body tension ____/10",
        "Physical sensations I noticed:",
        "What my mind did during practice:",
    ])

    pdf.add_more_expansion(17)

    # --- STEP 18 ---
    pdf.step_title("18", "Nutrition and the Gut-Brain Connection", "Food affects mood")
    pdf.body("The gut-brain axis is a bidirectional communication system between your digestive system and your brain. The state of your gut directly affects your mood, anxiety levels, and stress resilience.")
    pdf.body("Approximately 90% of serotonin and 50% of dopamine are produced in your gut, not your brain. This means what you eat directly affects your neurotransmitter balance and, consequently, your anxiety levels.")
    pdf.h2("Anxiety-Supporting Nutrition")
    pdf.step_list([
        "REGULATE BLOOD SUGAR: Stable blood sugar = stable mood. Eat protein with every meal. Avoid sugar spikes (which trigger adrenaline release). Eat regular meals; don't skip.",
        "MAGNESIUM: The 'calming mineral.' Found in leafy greens, nuts, seeds, dark chocolate, avocados. Magnesium deficiency is linked to increased anxiety.",
        "OMEGA-3 FATTY ACIDS: Anti-inflammatory. Support brain health. Found in fatty fish (salmon, sardines), flaxseeds, chia seeds, walnuts.",
        "B VITAMINS: Especially B6, B9 (folate), B12. Essential for neurotransmitter production. Found in leafy greens, legumes, eggs, nutritional yeast.",
        "PROBIOTICS AND FERMENTED FOODS: Support gut microbiome health. Yogurt, kefir, sauerkraut, kimchi, kombucha. A healthy microbiome produces more GABA (the calming neurotransmitter).",
        "LIMIT CAFFEINE: Caffeine blocks adenosine (the calming neurotransmitter) and triggers adrenaline. If you're anxious, limit to 1 cup before noon.",
        "LIMIT ALCOHOL: Alcohol temporarily reduces anxiety but disrupts sleep and increases anxiety the next day (the 'hangxiety' effect).",
    ])
    pdf.body("Note: These are supportive strategies, not prescriptive medical advice. If you suspect nutritional deficiencies, consult a healthcare provider for blood work.")
    pdf.tip("Don't try to change everything at once. Pick ONE change from this list and practice it for a week. Then add another. Gradual changes stick.")
    pdf.worksheet("Nutrition Tracking Log", [
        "Date: __________",
        "Breakfast:",
        "Lunch:",
        "Dinner:",
        "Snacks:",
        "Caffeine: ____ cups  Time: ____",
        "Alcohol: ____ drinks",
        "Water: ____ glasses",
        "How I felt today (energy, mood, anxiety 1-10):",
        "One change I'll make tomorrow:",
    ])

    pdf.add_more_expansion(18)

    # --- STEP 19 ---
    pdf.step_title("19", "Digital Boundaries", "Protect your attention from anxiety triggers")
    pdf.body("Your digital environment is a major source of anxiety triggers. News alerts, social media comparisons, work emails at all hours, endless scrolling - all of these activate your threat-detection system and keep your nervous system in a state of low-grade vigilance.")
    pdf.body("Digital boundaries are not about quitting technology. They're about using technology intentionally rather than reactively.")
    pdf.h2("The Digital Boundaries Protocol")
    pdf.step_list([
        "NO PHONE FOR THE FIRST 30 MINUTES OF THE DAY: Your morning sets the tone. If you start with emails, news, or social media, you start in a reactive state. Start with intention instead.",
        "SINGLE-TASK: Do one thing at a time. When you work, work. When you eat, eat. When you talk to someone, talk to them. Multitasking fragments attention and increases cortisol.",
        "NOTIFICATION AUDIT: Turn off ALL non-essential notifications. Only allow calls and messages from specific people. Every notification is a potential anxiety trigger.",
        "SOCIAL MEDIA BOUNDARIES: Set specific times for social media (e.g., 12 PM and 5 PM for 10 minutes). Use a timer. Unfollow accounts that trigger comparison or anxiety.",
        "NEWS DIET: Check news once a day, at a specific time, from a specific source. Don't check news before bed or first thing in the morning.",
        "EMAIL BATCHING: Check email at set times (e.g., 10 AM and 3 PM). Not constantly. Close the email tab between batches.",
        "PHONE-FREE ZONES: No phones in the bedroom, at the dinner table, or during conversations.",
    ])
    pdf.body("The research is clear: the average person checks their phone 96 times per day. Each check fragments attention and creates a small cortisol spike. Reducing this fragmentation is one of the highest-leverage interventions for anxiety.")
    pdf.tip("Track your screen time for one week. You'll likely be shocked. That awareness alone can motivate change.")
    pdf.worksheet("Digital Boundaries Audit", [
        "Date: __________",
        "Total screen time today: ____ hours",
        "Social media time: ____ hours",
        "Most-used apps:",
        "Times I picked up my phone: ____",
        "Did I check my phone within 30 min of waking? Y/N",
        "Did I use my phone in bed? Y/N",
        "One digital boundary I'll set tomorrow:",
    ])

    pdf.add_more_expansion(19)

    # --- STEP 20 ---
    pdf.step_title("20", "Building Your Support System", "You don't have to do this alone")
    pdf.body("Anxiety convinces you that you're alone in your struggle, that no one would understand, and that reaching out would be a burden. These are lies that anxiety tells to keep you isolated. Support is one of the most powerful predictors of recovery.")
    pdf.body("Research consistently shows that social connection is a protective factor against anxiety and depression. People with strong support systems recover faster, relapse less, and report higher quality of life.")
    pdf.h2("Types of Support")
    pdf.step_list([
        "TRUSTED FRIENDS OR FAMILY: One or two people you can be honest with. Not everyone needs to know everything, but everyone needs at least one person who knows the real story.",
        "SUPPORT GROUPS: Online or in-person groups for people with anxiety. Knowing you're not alone is powerfully therapeutic. Groups like NAMI, ADAA, or anxiety-specific communities.",
        "THERAPY: A trained professional who can guide your recovery. CBT, ACT, and EMDR are evidence-based modalities for anxiety.",
        "ACCOUNTABILITY PARTNER: Someone who checks in on your practice. You check in with them. Mutual accountability increases adherence by 65%.",
        "CRISIS RESOURCES: Have them saved. National Crisis Hotline: 988. Crisis Text Line: Text HOME to 741741. These exist for a reason - use them if needed.",
    ])
    pdf.h2("How to Ask for Help")
    pdf.body("Asking for help is one of the hardest things anxiety makes you do. Start small. 'I'm going through a tough time and I'd appreciate someone to talk to.' You don't need to have a crisis to reach out. You can reach out just because connection is healing.")
    pdf.tip("The people who truly care about you want to know what you're going through. They're not burdened by your honesty - they're honored by your trust.")
    pdf.worksheet("Support System Map", [
        "My support system:",
        "Person 1: __________  They help me with:",
        "Person 2: __________  They help me with:",
        "Person 3: __________  They help me with:",
        "Professional support:",
        "Therapist: Yes/No   Contact:",
        "Support group: Yes/No   Name:",
        "Crisis resources saved in my phone? Y/N",
        "One person I'll reach out to this week:",
        "What I'll say:",
    ])

    pdf.add_more_expansion(20)

    # --- STEP 21 ---
    pdf.step_title("21", "Relapse Prevention and the Anxiety-Free Identity", "Making it last")
    pdf.body("The final step is about integration. After 21 days of practice, you've learned techniques that can change your relationship with anxiety. Now it's about making those changes permanent.")
    pdf.body("Relapse prevention is not about avoiding all future anxiety. It's about recognizing that anxiety will return (it's a normal human emotion) and having a plan for when it does.")
    pdf.h2("The Anxiety-Free Identity")
    pdf.body("The most important shift is from 'I am an anxious person' to 'I am a person who experiences anxiety sometimes.' This isn't semantics - it's a fundamental identity shift. When anxiety becomes something you HAVE rather than something you ARE, it loses its power over you.")
    pdf.body("People who successfully manage anxiety long-term share these characteristics:")
    pdf.step_list([
        "They practice, even when they feel fine. Maintenance practice is more important than crisis practice.",
        "They catch early warning signs. They notice the subtle increase in tension, the shorter temper, the slight sleep disruption - and respond early.",
        "They have a written plan. They know exactly what to do when anxiety spikes.",
        "They accept setbacks. They know that 'relapse' is not a failure - it's part of the process. What matters is how quickly they get back on track.",
        "They've built anxiety management into their identity. It's not something they 'do.' It's who they 'are.'",
    ])
    pdf.h2("Your Relapse Prevention Plan")
    pdf.step_list([
        "Early Warning Signs: List your personal early indicators that anxiety may be increasing.",
        "Immediate Response: What technique will you use at the first sign? (Grounding? STOP? Physiological sigh?)",
        "Daily Non-Negotiables: Which practices must you maintain daily? (5 min breathing? Journaling? Movement?)",
        "Support Activation: Who will you reach out to if anxiety escalates?",
        "Professional Threshold: At what point will you seek professional help? (Symptoms lasting more than 2 weeks? Sleep disrupted for 5+ nights? Functioning significantly impaired?)",
        "Review and Adjust: Schedule a weekly 15-minute review of what's working and what needs adjustment.",
    ])
    pdf.body("Recovery is not linear. You will have good days and bad days. The measure of progress is not the absence of anxiety - it's your relationship with anxiety. When you can notice anxiety arise, acknowledge it, and continue doing what matters despite it, you have succeeded.")
    pdf.tip("The person who finishes this book is not the same person who started it. You've learned 21 techniques. You've practiced for 21 days. But more importantly, you've proven to yourself that you can change. That belief is the most powerful tool you'll ever have.")
    pdf.worksheet("My Relapse Prevention Plan", [
        "MY EARLY WARNING SIGNS (physical, emotional, behavioral):",
        "1.",
        "2.",
        "3.",
        "MY IMMEDIATE RESPONSE (which techniques do I use first?):",
        "Step 1:",
        "Step 2:",
        "Step 3:",
        "MY DAILY NON-NEGOTIABLES:",
        "Morning:",
        "Afternoon:",
        "Evening:",
        "MY SUPPORT CONTACTS:",
        "1. __________  Phone: __________",
        "2. __________  Phone: __________",
        "PROFESSIONAL THRESHOLD: I will seek help if:",
        "COMPLETED 21-DAY PLAN DATE: __________",
        "COMMITMENT: I commit to continuing this practice.",
        "Signature: __________  Date: __________",
    ])


# ═══════════════════════════════════════════════════════════════════
# PART FIVE: PERSONALIZED PLAN
# ═══════════════════════════════════════════════════════════════════

def part_five(pdf):
    pdf.ch_title("Five", "Personalized Plan")

    pdf.h1("Section 5.1: Your Daily Anxiety Management Routine")
    pdf.body("Consistency is more important than intensity. A 5-minute practice you do every day is more effective than a 60-minute practice you do once a week. The following routines are templates - adjust them to fit your life.")
    pdf.h2("Morning Routine (5-10 minutes)")
    pdf.body("Wake up at the same time daily. Don't touch your phone for 30 minutes. Drink a glass of water. Do 2 minutes of box breathing. Write 3 things you're grateful for (specific). Set one intention: 'Today, I will...'")
    pdf.h2("Midday Reset (2-5 minutes)")
    pdf.body("Do 1 round of physiological sighing before lunch. Take a 5-minute walk without your phone. Practice STOP before any meeting or difficult conversation. Check in: 'What am I feeling right now?'")
    pdf.h2("Evening Wind-Down (10-15 minutes)")
    pdf.body("Dim lights 2 hours before bed. No screens 1 hour before bed. 5-10 minutes of PMR or journaling. Write down any lingering worries. Read something calming for 10 minutes.")
    pdf.h2("As-Needed Interventions")
    pdf.body("For spikes of anxiety: Physiological sigh (30 seconds) or 5-4-3-2-1 ground (90 seconds). For rumination: Thought record (5 minutes). For avoidance: Check your values (1 minute). For sleep disruption: STOP + physiological sigh + get out of bed if needed.")

    pdf.h1("Section 5.2: The First 21 Days - Step-by-Step")
    pdf.body("Each day, practice one new technique from Part Four. Do the worksheet for that day. Practice the previous day's technique too. By day 21, you'll have a complete toolkit.")
    pdf.body("WEEK 1 (Days 1-7): Nervous System Regulation")
    pdf.body("Focus: Breathing, grounding, body awareness. The goal of Week 1 is to calm your nervous system. Don't try to change your thinking yet. Just focus on the body. 5 minutes daily practice minimum.")
    pdf.body("Day 1: 5-4-3-2-1 Grounding. Day 2: Physiological sighing. Day 3: Box breathing. Day 4: PMR. Day 5: Mindful movement. Day 6: Review Week 1 techniques. Day 7: Rest and integrate.")

    pdf.body("WEEK 2 (Days 8-14): Cognitive Restructuring")
    pdf.body("Focus: Thoughts, beliefs, perspective. Now that your nervous system is calmer, you can work with your thinking patterns. 10 minutes daily practice.")
    pdf.body("Day 8: Cognitive defusion. Day 9: The Thought Record. Day 10: Decatastrophizing. Day 11: STOP technique. Day 12: RAIN technique. Day 13: Review Week 2. Day 14: Rest and integrate.")

    pdf.body("WEEK 3 (Days 15-21): Integration and Prevention")
    pdf.body("Focus: Behavioral change, values, identity. The techniques become automatic. 15 minutes daily practice.")
    pdf.body("Day 15: Behavioral activation. Day 16: Exposure hierarchy. Day 17: Values clarification. Day 18: Sleep hygiene review. Day 19: Digital boundaries. Day 20: Support system. Day 21: Relapse prevention plan.")

    pdf.h1("Section 5.3: Tracking Your Progress")
    pdf.body("Use the weekly tracking worksheet to monitor your progress. The goal is not perfection - it's direction. Are you moving toward your values? Are you practicing? Are you getting back up after setbacks? These are the measures that matter.")

    # -- Part Four additional content --
    pdf.expanded_section(exp2.PART_FOUR_ADDITIONAL)
    pdf.add_part_four_extra()

    pdf.worksheet("Weekly Progress Review", [
        "Week of: __________",
        "Days I practiced (out of 7): ____",
        "Total practice time this week: ____ minutes",
        "Techniques used this week:",
        "What worked well:",
        "What was difficult:",
        "Anxiety trend (increasing, stable, decreasing):",
        "One thing I learned about myself:",
        "My focus for next week:",
    ])

    # -- Expanded content --
    pdf.add_part_five_expansion()
    pdf.add_part_five_extra()



    pdf.add_more_expansion(21)


# ═══════════════════════════════════════════════════════════════════
# PART SIX: RESOURCES
# ═══════════════════════════════════════════════════════════════════

def part_six(pdf):
    pdf.ch_title("Six", "Resources")

    pdf.h1("Section 6.1: When to Seek Professional Support")
    pdf.body("This book is a self-directed tool, not a replacement for professional mental health care. You should seek professional support if:")
    pdf.step_list([
        "Your anxiety symptoms have been present for more than 6 months and interfere with daily functioning.",
        "You have thoughts of harming yourself or others.",
        "You're using alcohol or substances to cope with anxiety.",
        "Your sleep has been significantly disrupted for more than 2 weeks.",
        "You've lost interest in activities you used to enjoy.",
        "Your anxiety is accompanied by depression, panic attacks, or physical symptoms that concern you.",
    ])
    pdf.body("Seeking professional help is not a sign of failure. It's a sign of wisdom. The self-directed tools in this book work best as a complement to professional care, not a replacement.")

    pdf.h1("Section 6.2: Crisis Resources")
    pdf.body("UNITED STATES: National Crisis Hotline: 988, Crisis Text Line: Text HOME to 741741, SAMHSA Helpline: 1-800-662-4357, NAMI Helpline: 1-800-950-6264")
    pdf.body("UNITED KINGDOM: Samaritans: 116 123, Mind Infoline: 0300 123 3393, Anxiety UK: 03444 775 774")
    pdf.body("AUSTRALIA: Lifeline: 13 11 14, Beyond Blue: 1300 22 4636, Kids Helpline: 1800 55 1800")
    pdf.body("CANADA: Crisis Services Canada: 1-833-456-4566, Kids Help Phone: 1-800-668-6868")
    pdf.body("INTERNATIONAL: International Association for Suicide Prevention (iasp.info) offers crisis center directory by country.")

    pdf.h1("Section 6.3: Recommended Reading and Tools")
    pdf.body("BOOKS: 'The Anxiety and Phobia Workbook' by Edmund Bourne; 'The Happiness Trap' by Russ Harris (ACT); 'Dare' by Barry McDonagh; 'Feeling Good' by David Burns (CBT); 'My Age of Anxiety' by Scott Stossel")
    pdf.body("APPS: Insight Timer (free meditation); Woebot (CBT chatbot); Sanvello (CBT + mood tracking); Day One (journaling)")
    pdf.body("WEBSITES: ADAA (adaa.org), NAMI (nami.org), GetSelfHelp.co.uk (free CBT worksheets), PositivePsychology.com (free worksheets)")
    pdf.body("This book is the beginning, not the end. The journey of anxiety recovery is ongoing. Every day is an opportunity to practice, learn, and grow. You have everything you need inside you already - this book simply showed you where to look.")

    # -- Expanded content --
    pdf.add_part_six_expansion()

    # -- Environment for calm --
    pdf.environment_section(exp2.PART_FOUR_ENVIRONMENT)

    # -- Common obstacles --
    pdf.common_obstacles_section(exp2.COMMON_OBSTACLES)

    # -- Cross-applications matrix --
    pdf.cross_applications_section(exp2.CROSS_APPLICATIONS)


# ═══════════════════════════════════════════════════════════════════
# BUILD THE PDF
# ═══════════════════════════════════════════════════════════════════

def generate():
    pdf = BlueprintPDF()
    pdf.set_auto_page_break(auto=True, margin=20)

    # -- COVER --
    pdf.add_page()
    pdf.ln(50)
    pdf.set_font("Helvetica", "B", 30)
    pdf.set_text_color(*C1)
    pdf.multi_cell(0, 15, "The Calm Mind\nBlueprint", align="C")
    pdf.ln(8)
    pdf.set_font("Helvetica", "", 14)
    pdf.set_text_color(*C2)
    pdf.multi_cell(0, 8, "21 Proven Steps to Overcome Chronic Anxiety,\nSilence the Overthinking, and Reclaim Your Peace", align="C")
    pdf.ln(20)
    pdf.set_draw_color(*C1)
    pdf.set_line_width(1)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(*C5)
    pdf.multi_cell(0, 6, "blueprintstudios.gumroad.com", align="C")

    # -- COPYRIGHT --
    pdf.add_page()
    pdf.ln(60)
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(*C5)
    pdf.multi_cell(0, 7, "Copyright 2026 blueprintstudios. All rights reserved.", align="C")
    pdf.ln(10)
    pdf.multi_cell(0, 7, "No portion of this book may be reproduced in any form without written permission from the publisher.", align="C")
    pdf.ln(10)
    pdf.multi_cell(0, 7, "This book is for informational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment.", align="C")

    # -- TABLE OF CONTENTS --
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*C1)
    pdf.cell(0, 12, "Table of Contents", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    toc_entries = [
        ("Part One: Understanding Anxiety", "1"),
        ("Part Two: The Five Ways Anxiety Runs Your Life", "2"),
        ("Part Three: The Foundation", "3"),
        ("Part Four: The 21 Steps", "4"),
        ("  Step 1: 5-4-3-2-1 Grounding", "4"),
        ("  Step 2: Physiological Sighing", "5"),
        ("  Step 3: Cognitive Defusion", "6"),
        ("  Step 4: The Worry Window", "7"),
        ("  Step 5: The Thought Record", "8"),
        ("  Step 6: Behavioral Activation", "9"),
        ("  Step 7: Box Breathing", "10"),
        ("  Step 8: Progressive Muscle Relaxation", "11"),
        ("  Step 9: Journaling for Anxiety", "12"),
        ("  Step 10: The STOP Technique", "13"),
        ("  Step 11: Decatastrophizing", "14"),
        ("  Step 12: The 2-Minute Rule", "15"),
        ("  Step 13: Sleep Hygiene", "16"),
        ("  Step 14: The RAIN Technique", "17"),
        ("  Step 15: Systematic Exposure", "18"),
        ("  Step 16: Values Clarification", "19"),
        ("  Step 17: Mindful Movement", "20"),
        ("  Step 18: Nutrition and the Gut-Brain Connection", "21"),
        ("  Step 19: Digital Boundaries", "22"),
        ("  Step 20: Building Your Support System", "23"),
        ("  Step 21: Relapse Prevention", "24"),
        ("Part Five: Personalized Plan", "25"),
        ("Part Six: Resources", "26"),
    ]
    for entry, page in toc_entries:
        is_main = not entry.startswith("  ")
        pdf.set_font("Helvetica", "B" if is_main else "", 10)
        pdf.set_text_color(*C4)
        pdf.cell(0, 6, clean(entry), new_x="LMARGIN", new_y="NEXT")

    # -- BUILD SECTIONS --
    part_one(pdf)
    part_two(pdf)
    part_three(pdf)
    part_four(pdf)
    part_five(pdf)
    part_six(pdf)

    # -- QUICK REFERENCE APPENDIX --
    pdf.quick_reference_appendix(exp2.QUICK_REFERENCE_CARDS)

    # -- GLOSSARY --
    pdf.glossary_section(exp3.GLOSSARY)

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

    # -- DISCUSSION QUESTIONS --
    pdf.discussion_questions_section(exp3.DISCUSSION_QUESTIONS)

    # -- ACTION PLAN TEMPLATES --
    pdf.action_plan_template_section(exp3.ACTION_PLAN_TEMPLATES)

    # -- WEEKLY CHECK-IN FORMS --
    pdf.weekly_checkin_section(exp3.WEEKLY_CHECKIN)
    pdf.weekly_checkin_section(exp3.WEEKLY_CHECKIN_WEEK2)
    pdf.weekly_checkin_section(exp3.WEEKLY_CHECKIN_WEEK3)
    pdf.weekly_checkin_section(exp3.WEEKLY_CHECKIN_WEEK4)

    # -- QUARTERLY REVIEW --
    pdf.weekly_checkin_section(exp3.QUARTERLY_REVIEW)

    # -- CRISIS PLAN --
    pdf.crisis_plan_section(exp3.CRISIS_PLAN)

    # -- ROUTINE TRACKERS --
    pdf.weekly_checkin_section(exp3.MORNING_ROUTINE)
    pdf.weekly_checkin_section(exp3.EVENING_ROUTINE)

    # -- DECISION JOURNAL --
    pdf.weekly_checkin_section(exp3.DECISION_JOURNAL)

    # -- TRIGGER TRACKER --
    pdf.weekly_checkin_section(exp3.TRIGGER_TRACKER)

    # -- JOURNALING PROMPTS (SET 2) --
    pdf.journaling_prompts_section(exp3.JOURNALING_PROMPTS_2)

    # -- NOTES AND REFLECTIONS --
    pdf.weekly_checkin_section(exp3.NOTES_PAGES)
    pdf.weekly_checkin_section(exp3.NOTES_PAGES_2)
    pdf.weekly_checkin_section(exp3.NOTES_PAGES_3)
    pdf.weekly_checkin_section(exp3.NOTES_PAGES_4)

    # -- FINAL PAGE --
    pdf.add_page()
    pdf.ln(60)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(*C1)
    pdf.multi_cell(0, 12, "You made it.", align="C")
    pdf.ln(10)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*C2)
    pdf.multi_cell(0, 7, "You have completed The Calm Mind Blueprint.", align="C")
    pdf.ln(6)
    pdf.multi_cell(0, 7, "The techniques are now yours. Practice them. Return to them.", align="C")
    pdf.ln(6)
    pdf.multi_cell(0, 7, "Share them with someone who needs them.", align="C")
    pdf.ln(20)
    pdf.set_font("Helvetica", "I", 10)
    pdf.set_text_color(*C5)
    pdf.multi_cell(0, 6, "The anxious brain is not fixed. It is changeable.", align="C")
    pdf.ln(4)
    pdf.multi_cell(0, 6, "You are proof.", align="C")

    # Save
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUTPUT_FILE))
    print(f"\n  CALM MIND BLUEPRINT GENERATED:")
    print(f"  File: {OUTPUT_FILE}")
    size = os.path.getsize(OUTPUT_FILE) / 1024
    print(f"  Size: {size:.0f} KB")
    print(f"  Pages: {pdf.page_no()}")


if __name__ == "__main__":
    generate()
