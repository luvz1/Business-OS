"""Generate the 7-Day Anxiety Relief Quick-Start Guide lead magnet PDF."""
from fpdf import FPDF
import os

OUTPUT = r"C:\Users\tnduk\Business-OS\Assets\Lead-Magnets\7-Day-Anxiety-Relief-Guide.pdf"

class LeadMagnet(FPDF):
    def header(self):
        if self.page_no() > 1:
            self.set_font("Helvetica", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 8, "7-Day Anxiety Relief Quick-Start Guide", align="R", new_x="LMARGIN", new_y="NEXT")

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")

    def chapter_title(self, title):
        self.set_font("Helvetica", "B", 18)
        self.set_text_color(16, 185, 129)
        self.cell(0, 12, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(4)

    def sub_heading(self, text):
        self.set_font("Helvetica", "B", 13)
        self.set_text_color(30, 40, 60)
        self.cell(0, 10, text, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def body_text(self, text):
        self.set_font("Helvetica", "", 11)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 6, text)
        self.ln(2)

    def bullet(self, text):
        self.set_font("Helvetica", "", 11)
        self.set_text_color(50, 50, 50)
        x = self.get_x()
        self.cell(8, 6, "", new_x="END")
        self.set_font("Helvetica", "", 11)
        self.cell(4, 6, "-")
        self.multi_cell(0, 6, text)
        self.ln(1)

    def info_box(self, title, text):
        self.set_fill_color(240, 249, 244)
        self.set_text_color(16, 100, 70)
        self.set_font("Helvetica", "B", 10)
        self.cell(0, 8, f"  {title}", new_x="LMARGIN", new_y="NEXT", fill=True)
        self.set_font("Helvetica", "", 10)
        self.set_text_color(30, 60, 50)
        self.multi_cell(0, 6, f"  {text}", fill=True)
        self.ln(4)

    def section_line(self):
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)


pdf = LeadMagnet()
pdf.set_auto_page_break(auto=True, margin=20)

# ---- COVER PAGE ----
pdf.add_page()
pdf.ln(50)
pdf.set_font("Helvetica", "B", 28)
pdf.set_text_color(16, 185, 129)
pdf.cell(0, 15, "7-Day Anxiety Relief", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.set_font("Helvetica", "", 18)
pdf.set_text_color(100, 110, 120)
pdf.cell(0, 12, "Quick-Start Guide", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(8)
pdf.set_font("Helvetica", "I", 13)
pdf.set_text_color(140, 150, 160)
pdf.cell(0, 10, "21 proven techniques condensed into your first week", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(30)
pdf.set_draw_color(16, 185, 129)
pdf.set_line_width(0.5)
pdf.line(60, pdf.get_y(), 150, pdf.get_y())
pdf.ln(10)
pdf.set_font("Helvetica", "", 11)
pdf.set_text_color(120, 130, 140)
pdf.cell(0, 8, "Brought to you by The Calm Mind Blueprint", align="C", new_x="LMARGIN", new_y="NEXT")

# ---- PAGE: Introduction ----
pdf.add_page()
pdf.chapter_title("Welcome")
pdf.body_text(
    "Thank you for downloading the 7-Day Anxiety Relief Quick-Start Guide. "
    "This guide contains 7 evidence-based techniques, one for each day of your first week. "
    "Each technique takes between 10 seconds and 15 minutes, making them easy to fit into even the busiest day."
)
pdf.body_text(
    "Anxiety is not a sign that something is wrong with you. It's a sign that your nervous system "
    "has been protecting you for too long. These techniques will help you retrain that response."
)
pdf.body_text(
    "Here is what you will learn this week:")
pdf.bullet("Day 1: The 5-4-3-2-1 Grounding Technique - 2 minutes")
pdf.bullet("Day 2: Physiological Sighing - 10 seconds")
pdf.bullet("Day 3: The Thought Record (CBT) - 5-10 minutes")
pdf.bullet("Day 4: Box Breathing - 2 minutes")
pdf.bullet("Day 5: The Worry Window - 15 minutes setup")
pdf.bullet("Day 6: Sleep Hygiene Protocol - 30-60 minutes")
pdf.bullet("Day 7: Review & Next Steps")

# ---- DAY 1 ----
pdf.add_page()
pdf.chapter_title("Day 1: The 5-4-3-2-1 Grounding Technique")
pdf.info_box("Time required: 2 minutes", "Best for: Panic attacks, acute anxiety, feeling overwhelmed")
pdf.sub_heading("What It Is")
pdf.body_text(
    "The 5-4-3-2-1 technique is a sensory grounding exercise that forces your brain "
    "out of fight-or-flight mode and back to the present moment."
)
pdf.sub_heading("Why It Works")
pdf.body_text(
    "Anxiety is future-focused - your brain is trying to solve a problem that hasn't happened yet. "
    "This technique forces your brain to process current sensory input, which interrupts "
    "the anxiety loop at a neurological level."
)
pdf.sub_heading("How To Do It")
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(16, 100, 70)
pdf.cell(0, 7, "SEE - Look around and name 5 things you can see.", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("A lamp, a crack in the wall, your phone, a water bottle, a plant")
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(16, 100, 70)
pdf.cell(0, 7, "TOUCH - Notice 4 things you can physically feel.", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Your feet on the floor, the fabric of your chair, the air on your skin, your hands together")
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(16, 100, 70)
pdf.cell(0, 7, "HEAR - Listen for 3 things you can hear.", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("A fan humming, traffic outside, your own breathing")
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(16, 100, 70)
pdf.cell(0, 7, "SMELL - Identify 2 things you can smell.", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Coffee brewing, the scent of rain, your own skin")
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(16, 100, 70)
pdf.cell(0, 7, "TASTE - Notice 1 thing you can taste.", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("The last sip of water, mint from toothpaste, or just notice the absence")
pdf.info_box("Pro Tip", "Do this the MOMENT you feel anxiety rising. The sooner you catch it, the faster it works.")

# ---- DAY 2 ----
pdf.add_page()
pdf.chapter_title("Day 2: Physiological Sighing")
pdf.info_box("Time required: 10 seconds", "Best for: Instant nervous system reset, any time")
pdf.sub_heading("What It Is")
pdf.body_text(
    "A breathing pattern that naturally reinflates tiny air sacs in your lungs (alveoli) "
    "that collapse under stress, sending a reset signal to your nervous system."
)
pdf.sub_heading("Why It Works")
pdf.body_text(
    "Research from Stanford University found that this specific breathing pattern - the "
    "physiological sigh - is the fastest known way to reduce physiological arousal. "
    "It activates the parasympathetic nervous system more effectively than any other "
    "breathing technique studied."
)
pdf.sub_heading("How To Do It")
pdf.body_text("1. Breathe in through your nose as deeply as comfortable")
pdf.body_text("2. At the top of that inhale, take ONE MORE SIP of air")
pdf.body_text("3. Slowly exhale through your mouth (pursed lips, like blowing through a straw)")
pdf.body_text("4. Repeat 3 times")
pdf.info_box("Key Detail", "The double inhale is what makes this work. That extra sip reinflates the collapsed air sacs and triggers your vagus nerve.")
pdf.sub_heading("When to Use")
pdf.bullet("Before a stressful meeting")
pdf.bullet("When you can't fall asleep")
pdf.bullet("After an anxiety spike")
pdf.bullet("Any time you need a quick reset")

# ---- DAY 3 ----
pdf.add_page()
pdf.chapter_title("Day 3: The Thought Record (CBT)")
pdf.info_box("Time required: 5-10 minutes", "Best for: Racing thoughts, overthinking, cognitive distortions")
pdf.sub_heading("What It Is")
pdf.body_text(
    "A Cognitive Behavioral Therapy (CBT) tool that helps you identify, challenge, "
    "and reframe anxious thoughts."
)
pdf.sub_heading("Why It Works")
pdf.body_text(
    "Anxiety distorts your thinking. The Thought Record creates distance between you "
    "and your thoughts, allowing you to see them objectively rather than as absolute truth."
)
pdf.sub_heading("The Worksheet")
pdf.set_font("Courier", "", 9)
pdf.set_text_color(40, 40, 40)
worksheet = """Column                Question                      Example
------                ------                        -------
Situation             What triggered this?          Boss sent 'call me when you can'
Automatic Thought     What went through mind?       'I'm getting fired'
Emotion               What did you feel? (1-10)     Fear (9/10), dread (8/10)
Evidence For          What supports this thought?   I made a mistake on the report
Evidence Against      What contradicts it?          Good reviews, one mistake isn't fireable
Alternative Thought   A more balanced thought       Boss wants to discuss and fix it
New Emotion           How do you feel now? (1-10)   Concern (4/10)"""
pdf.multi_cell(0, 5, worksheet)
pdf.ln(4)
pdf.sub_heading("Common Cognitive Distortions")
pdf.set_font("Courier", "", 9)
pdf.set_text_color(40, 40, 40)
pdf.multi_cell(0, 5, """Catastrophizing    Assuming worst case            'My career is over'
Mind Reading        Assuming you know others'      'They think I'm incompetent'
                    thoughts
All-or-Nothing      Black and white thinking       'If not perfect, I'm a failure'
Should Statements   Rigid rules for yourself       'I should handle this better'""")
pdf.info_box("Pro Tip", "Keep a Notes app version of this worksheet. Fill it out whenever you catch yourself spiraling.")

# ---- DAY 4 ----
pdf.add_page()
pdf.chapter_title("Day 4: Box Breathing")
pdf.info_box("Time required: 2 minutes", "Best for: High-stress situations, panic, anxiety spikes")
pdf.sub_heading("What It Is")
pdf.body_text(
    "A structured breathing pattern used by Navy SEALs, first responders, and elite "
    "performers to stay calm under pressure."
)
pdf.sub_heading("Why It Works")
pdf.body_text(
    "Box breathing forces your heart rate variability (HRV) into a coherent pattern, "
    "activating your parasympathetic nervous system."
)
pdf.sub_heading("How To Do It (4-4-4-4 Pattern)")
pdf.set_font("Courier", "", 12)
pdf.set_text_color(16, 100, 70)
steps = """
    INHALE (nose) ............... 4 seconds
    HOLD (at the top) ........... 4 seconds
    EXHALE (mouth) .............. 4 seconds
    HOLD (empty) ................ 4 seconds
"""
pdf.multi_cell(0, 8, steps)
pdf.ln(4)
pdf.body_text("Repeat for 2 minutes (about 7-8 cycles).")
pdf.body_text("Visual aid: Imagine tracing a square with your breath.")
pdf.sub_heading("When to Use")
pdf.bullet("Before a presentation or interview")
pdf.bullet("During a panic attack")
pdf.bullet("When you can't sleep")
pdf.bullet("During difficult conversations")

# ---- DAY 5 ----
pdf.add_page()
pdf.chapter_title("Day 5: The Worry Window")
pdf.info_box("Time required: 15 minutes setup, ongoing", "Best for: Chronic worrying, anxiety that follows you through the day")
pdf.sub_heading("What It Is")
pdf.body_text(
    "Designated 'worry time' - a specific 15-minute window each day where you allow "
    "yourself to worry as much as you want. Outside this window, you defer worries."
)
pdf.sub_heading("Why It Works")
pdf.body_text(
    "The brain is trainable. By creating a structured time for worrying, you teach "
    "your brain that it doesn't need to be in threat-detection mode all day."
)
pdf.sub_heading("How To Set It Up")
pdf.body_text("1. Choose a time: Pick 15 minutes at the same time every day (not before bed)")
pdf.body_text("2. Choose a place: A specific chair, spot, or room")
pdf.body_text("3. During your window: Worry freely. Write down every worry.")
pdf.body_text("4. Outside your window: Write it down and say: 'I'll deal with you at [time]'")
pdf.sub_heading("The Deferral Script")
pdf.set_font("Helvetica", "I", 11)
pdf.set_text_color(16, 100, 70)
pdf.cell(0, 8, '"I see you, worry. You\'re important. I\'ll give you my full attention at", new_x="LMARGIN', new_y='NEXT')
pdf.cell(0, 8, "4:00 PM. Right now, I'm focusing on [current task].", new_x="LMARGIN", new_y="NEXT")
pdf.info_box("Pro Tip", "Most worries feel much less urgent when you come back to them later. The emotional charge fades, leaving perspective.")

# ---- DAY 6 ----
pdf.add_page()
pdf.chapter_title("Day 6: Sleep Hygiene - 7-Part Night Protocol")
pdf.info_box("Time required: 30-60 minutes before bed", "Best for: Sleep anxiety, racing thoughts at night, insomnia")
pdf.sub_heading("Why It Works")
pdf.body_text(
    "Sleep anxiety creates a vicious cycle: you're anxious about not sleeping, which "
    "keeps you awake. This protocol breaks that cycle by systematically reducing arousal before bed."
)
pdf.sub_heading("The 7-Part Protocol")
pdf.set_font("Helvetica", "B", 11)
pdf.set_text_color(16, 100, 70)
pdf.cell(0, 7, "Part 1: Digital Sunset (60 min before bed)", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("No screens for at least 30 minutes. Blue light suppresses melatonin. Put phone in another room.")
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 7, "Part 2: Temperature Drop (45 min before bed)", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Lower room temp to 65-68F (18-20C). Take a warm shower - the temperature drop after signals sleep.")
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 7, "Part 3: Brain Dump (30 min before bed)", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Write down everything on your mind. Tomorrow's to-do list. Worries, concerns. Close the notebook.")
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 7, "Part 4: Relaxation Practice (20 min before bed)", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Physiological Sigh (3 rounds) OR Box Breathing (2 minutes) OR Progressive Muscle Relaxation.")
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 7, "Part 5: Sensory Shift (15 min before bed)", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Dim lights, relaxing music or brown noise, weighted blanket, lavender scent.")
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 7, "Part 6: 3 Good Things (5 min before bed)", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Write 3 good things from today. Any size. Trains your brain to scan for positive experiences.")
pdf.set_font("Helvetica", "B", 11)
pdf.cell(0, 7, "Part 7: Permission to Sleep", new_x="LMARGIN", new_y="NEXT")
pdf.body_text("Say: 'My only job right now is to rest. Whether I sleep or not, I am giving my body what it needs.'")

# ---- DAY 7 ----
pdf.add_page()
pdf.chapter_title("Day 7: Review & Next Steps")
pdf.body_text("Congratulations - you've completed 7 days of active anxiety management!")
pdf.sub_heading("Take Stock")
pdf.bullet("Which techniques worked best for you?")
pdf.bullet("Which ones didn't resonate? (That's normal)")
pdf.bullet("What patterns did you notice in your anxiety?")
pdf.sub_heading("Your Toolkit So Far")
pdf.set_font("Courier", "", 9)
pdf.set_text_color(40, 40, 40)
toolkit = """Day 1: 5-4-3-2-1 Grounding ........... 2 min
Day 2: Physiological Sigh ........... 10 sec
Day 3: Thought Record ............... 5-10 min
Day 4: Box Breathing ............... 2 min
Day 5: Worry Window ................ 15 min
Day 6: Sleep Protocol .............. 30-60 min
Day 7: Review & Next Steps ......... 10 min"""
pdf.multi_cell(0, 5, toolkit)
pdf.ln(6)
pdf.set_font("Helvetica", "B", 13)
pdf.set_text_color(16, 185, 129)
pdf.cell(0, 10, "What's Next?", new_x="LMARGIN", new_y="NEXT")
pdf.body_text(
    "These 7 techniques are powerful - but they're just the beginning. "
    "The Calm Mind Blueprint contains 21 evidence-based techniques across 6 comprehensive parts:"
)
pdf.bullet("All 7 techniques you just learned (in full depth)")
pdf.bullet("14 more techniques: Cognitive Defusion, RAIN, Exposure, Values Clarification, and more")
pdf.bullet("The 21-Day Launch Plan - a complete schedule for your first 3 weeks")
pdf.bullet("Printable worksheets, anxiety trackers, and infographics")
pdf.bullet("Personalized plan based on your anxiety type")

# ---- BACK COVER ----
pdf.add_page()
pdf.ln(40)
pdf.set_draw_color(16, 185, 129)
pdf.set_line_width(0.5)
pdf.line(60, pdf.get_y(), 150, pdf.get_y())
pdf.ln(10)
pdf.set_font("Helvetica", "B", 22)
pdf.set_text_color(16, 185, 129)
pdf.cell(0, 14, "The Calm Mind Blueprint", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(5)
pdf.set_font("Helvetica", "", 13)
pdf.set_text_color(80, 90, 100)
pdf.cell(0, 10, "21 Proven Steps to Overcome Chronic Anxiety,", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 10, "Silence the Overthinking,", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.cell(0, 10, "and Reclaim Your Peace", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(10)
pdf.set_font("Helvetica", "B", 16)
pdf.set_text_color(30, 40, 50)
pdf.cell(0, 12, "$19.00 - One-time purchase, lifetime access", align="C", new_x="LMARGIN", new_y="NEXT")
pdf.ln(20)
pdf.set_font("Helvetica", "I", 10)
pdf.set_text_color(150, 150, 150)
pdf.cell(0, 8, "Already own it? Share this guide with someone who needs it.", align="C", new_x="LMARGIN", new_y="NEXT")

# Save
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
pdf.output(OUTPUT)
size = os.path.getsize(OUTPUT)
print(f"Saved lead magnet PDF: {OUTPUT}")
print(f"Size: {size:,} bytes ({size/1024:.1f} KB)")
print(f"Pages: {pdf.page_no()}")
