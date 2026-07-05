#!/usr/bin/env python3
"""Generate the 7-Day Anxiety Relief Quick-Start Guide PDF."""

from fpdf import FPDF
import os

OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
PDF_PATH = os.path.join(OUTPUT_DIR, "7-day-anxiety-relief-quick-start-guide.pdf")
FONT_DIR = "C:/Windows/Fonts"

class GuidePDF(FPDF):
    def _setup_fonts(self):
        self.add_font("Arial", "", os.path.join(FONT_DIR, "arial.ttf"), uni=True)
        self.add_font("Arial", "B", os.path.join(FONT_DIR, "arialbd.ttf"), uni=True)
        self.add_font("Arial", "I", os.path.join(FONT_DIR, "ariali.ttf"), uni=True)
        self.add_font("Arial", "BI", os.path.join(FONT_DIR, "arialbi.ttf"), uni=True)

    def header(self):
        if self.page_no() > 1:
            self.set_font("Arial", "I", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 6, "7-Day Anxiety Relief Quick-Start Guide", align="R", new_x="LMARGIN", new_y="NEXT")
            self.set_draw_color(226, 232, 240)
            self.line(10, 12, 200, 12)
            self.ln(4)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font("Arial", "I", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, f"Page {self.page_no() - 1}", align="C")

    def section_title(self, title):
        self.set_font("Arial", "B", 16)
        self.set_text_color(99, 102, 241)
        self.cell(0, 10, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def sub_title(self, title):
        self.set_font("Arial", "B", 13)
        self.set_text_color(30, 41, 59)
        self.cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def meta_line(self, label, value):
        self.set_font("Arial", "B", 10)
        self.set_text_color(71, 85, 105)
        self.cell(40, 6, label, new_x="END")
        self.set_font("Arial", "", 10)
        self.set_text_color(100, 116, 139)
        self.cell(0, 6, value, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

    def body_text(self, text):
        self.set_font("Arial", "", 10)
        self.set_text_color(30, 41, 59)
        self.multi_cell(0, 5.5, text)
        self.ln(2)

    def bullet(self, text):
        self.set_font("Arial", "", 10)
        self.set_text_color(30, 41, 59)
        self.cell(6, 5.5, "")
        self.cell(4, 5.5, "•")
        self.multi_cell(0, 5.5, text)
        self.ln(0.5)

    def pro_tip(self, text):
        self.set_fill_color(238, 242, 255)
        self.set_draw_color(99, 102, 241)
        self.set_font("Arial", "I", 9)
        self.set_text_color(99, 102, 241)
        x, y = self.get_x(), self.get_y()
        w = self.w - 2 * self.l_margin
        # Calculate required height
        self.set_xy(x + 4, y + 2)
        self.multi_cell(w - 8, 5.5, text)
        actual_y = self.get_y()
        # Draw the colored box around it
        self.set_fill_color(238, 242, 255)
        self.rect(x, y, w, actual_y - y, style="F")
        self.set_draw_color(99, 102, 241)
        self.rect(x, y, w, actual_y - y, style="D")
        # Reprint text on top
        self.set_xy(x + 4, y + 2)
        self.set_font("Arial", "I", 9)
        self.set_text_color(99, 102, 241)
        self.multi_cell(w - 8, 5.5, text)
        self.ln(4)

    def divider(self):
        self.set_draw_color(226, 232, 240)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)


def create_pdf():
    pdf = GuidePDF()
    pdf._setup_fonts()
    pdf.set_auto_page_break(auto=True, margin=20)

    # ===== COVER PAGE =====
    pdf.add_page()
    pdf.ln(60)
    pdf.set_font("Arial", "B", 28)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 14, "7-Day Anxiety Relief", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 18)
    pdf.set_text_color(99, 102, 241)
    pdf.cell(0, 12, "Quick-Start Guide", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(10)
    pdf.set_font("Arial", "I", 13)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 10, "21 proven techniques condensed into your first week", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(30)
    pdf.set_draw_color(99, 102, 241)
    pdf.set_line_width(0.5)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())
    pdf.ln(10)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 8, "From: The Calm Mind Blueprint", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "blueprintstudios.gumroad.com", align="C", new_x="LMARGIN", new_y="NEXT")

    # ===== PAGE 2: INTRODUCTION =====
    pdf.add_page()
    pdf.section_title("Welcome")
    pdf.body_text(
        "Congratulations on taking this first step toward reclaiming your peace of mind. "
        "This guide contains 7 evidence-based techniques — one for each day of your first week. "
        "Each takes between 10 seconds and 30 minutes. Some will resonate immediately. "
        "Others might not. That’s normal."
    )
    pdf.body_text(
        "Your only goal this week is to try each technique at least once. "
        "By Day 7, you’ll have a personalized toolkit you can use for the rest of your life."
    )
    pdf.ln(4)
    pdf.sub_title("How to Use This Guide")
    pdf.body_text(
        "1. Start with Day 1. Do the technique at least once.\n"
        "2. Move to the next day when you’re ready.\n"
        "3. Note which techniques work best for you.\n"
        "4. Repeat the ones that work.\n\n"
        "No pressure. No judgement. Just progress."
    )
    pdf.ln(4)
    pdf.sub_title("A Note on Consistency")
    pdf.body_text(
        "These techniques work best when practiced regularly, not just during moments of crisis. "
        "Think of them like exercise for your nervous system. Five minutes a day compounds into "
        "dramatic change over weeks and months."
    )

    # ===== DAY 1 =====
    pdf.add_page()
    pdf.section_title("Day 1: The 5-4-3-2-1 Grounding Technique")
    pdf.meta_line("Time Required:", "2 minutes")
    pdf.meta_line("Best For:", "Panic attacks, acute anxiety, feeling overwhelmed")
    pdf.ln(3)
    pdf.sub_title("What It Is")
    pdf.body_text(
        "The 5-4-3-2-1 technique is a sensory grounding exercise that forces your brain out of "
        "fight-or-flight mode and back to the present moment."
    )
    pdf.sub_title("Why It Works")
    pdf.body_text(
        "Anxiety is future-focused — your brain is trying to solve a problem that hasn’t happened yet. "
        "This technique forces your brain to process current sensory input, which interrupts the "
        "anxiety loop at a neurological level."
    )
    pdf.sub_title("How to Do It")
    pdf.body_text("Pause what you’re doing. Take a breath. Now:")
    pdf.bullet("SEE — Look around and name 5 things you can see (e.g., a lamp, a crack in the wall, your phone)")
    pdf.bullet("TOUCH — Notice 4 things you can physically feel (e.g., your feet on the floor, fabric of your chair)")
    pdf.bullet("HEAR — Listen for 3 things you can hear (e.g., a fan humming, traffic outside, your breathing)")
    pdf.bullet("SMELL — Identify 2 things you can smell (e.g., coffee brewing, scent of rain)")
    pdf.bullet("TASTE — Notice 1 thing you can taste (e.g., the last sip of water)")
    pdf.ln(2)
    pdf.pro_tip("Pro Tip: Do this the moment you feel anxiety rising. The sooner you catch it, the faster it works.")

    # ===== DAY 2 =====
    pdf.add_page()
    pdf.section_title("Day 2: Physiological Sighing")
    pdf.meta_line("Time Required:", "10 seconds")
    pdf.meta_line("Best For:", "Instant nervous system reset, any time")
    pdf.ln(3)
    pdf.sub_title("What It Is")
    pdf.body_text(
        "A breathing pattern that naturally reinflates tiny air sacs in your lungs (alveoli) that "
        "collapse under stress, sending a reset signal to your nervous system."
    )
    pdf.sub_title("Why It Works")
    pdf.body_text(
        "Research from Stanford University (Parker et al., 2020) found that this specific breathing "
        "pattern is the fastest known way to reduce physiological arousal. It activates the "
        "parasympathetic nervous system more effectively than any other breathing technique studied."
    )
    pdf.sub_title("How to Do It")
    pdf.body_text("1. Breathe in through your nose as deeply as comfortable")
    pdf.body_text("2. At the top of that inhale, take one more sip of air")
    pdf.body_text("3. Slowly exhale through your mouth (pursed lips, like blowing through a straw)")
    pdf.body_text("4. Repeat 3 times")
    pdf.ln(2)
    pdf.body_text(
        "Key detail: The double inhale is what makes this work. That extra sip reinflates the "
        "collapsed air sacs and triggers your vagus nerve."
    )
    pdf.ln(2)
    pdf.sub_title("When to Use")
    pdf.bullet("Before a stressful meeting")
    pdf.bullet("When you can’t fall asleep")
    pdf.bullet("After an anxiety spike")
    pdf.bullet("Any time you need a quick reset")
    pdf.ln(2)
    pdf.pro_tip("Pro Tip: This works so quickly (10 seconds) that it’s the perfect ‘emergency brake’ for any anxious moment. Keep it in your pocket at all times.")

    # ===== DAY 3 =====
    pdf.add_page()
    pdf.section_title("Day 3: The Thought Record (CBT)")
    pdf.meta_line("Time Required:", "5–10 minutes")
    pdf.meta_line("Best For:", "Racing thoughts, overthinking, cognitive distortions")
    pdf.ln(3)
    pdf.sub_title("What It Is")
    pdf.body_text(
        "A Cognitive Behavioral Therapy (CBT) tool that helps you identify, challenge, and reframe "
        "anxious thoughts."
    )
    pdf.sub_title("Why It Works")
    pdf.body_text(
        "Anxiety distorts your thinking. The Thought Record creates distance between you and your "
        "thoughts, allowing you to see them objectively rather than as absolute truth."
    )
    pdf.sub_title("The Worksheet")
    pdf.set_font("Arial", "", 8)
    pdf.set_text_color(30, 41, 59)
    columns = [("Column", 30), ("Question", 60), ("Example", 75)]
    rows = [
        ("Situation", "What triggered this?", "Boss sent ‘call me’"),
        ("Auto Thought", "What went through mind?", "I’m getting fired"),
        ("Emotion (1-10)", "What did you feel?", "Fear (9/10), dread (8/10)"),
        ("Evidence For", "What supports thought?", "Mistake on report"),
        ("Evidence Against", "What contradicts it?", "Good reviews overall"),
        ("New Thought", "A balanced thought", "Boss wants to discuss fix"),
        ("New Emotion", "How do you feel now?", "Concern (4/10)"),
    ]
    for header, w in columns:
        pdf.cell(w, 6, header, border=1, align="C")
    pdf.ln()
    for i, row in enumerate(rows):
        if i % 2 == 0:
            pdf.set_fill_color(248, 250, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        for j, (_, w) in enumerate(columns):
            pdf.cell(w, 6, row[j], border=1, fill=True)
        pdf.ln()
    pdf.ln(4)
    pdf.set_font("Arial", "", 10)
    pdf.sub_title("Common Cognitive Distortions")
    pdf.bullet("Catastrophizing: Assuming worst case — ‘If I fail, my career is over’")
    pdf.bullet("Mind Reading: Assuming you know what others think")
    pdf.bullet("All-or-Nothing: Black-and-white thinking")
    pdf.bullet("Should Statements: Rigid rules for yourself")
    pdf.ln(2)
    pdf.pro_tip("Pro Tip: Keep a Notes app version of this worksheet. Fill it out whenever you catch yourself spiraling.")

    # ===== DAY 4 =====
    pdf.add_page()
    pdf.section_title("Day 4: Box Breathing")
    pdf.meta_line("Time Required:", "2 minutes")
    pdf.meta_line("Best For:", "High-stress situations, panic, anxiety spikes")
    pdf.ln(3)
    pdf.sub_title("What It Is")
    pdf.body_text(
        "A structured breathing pattern used by Navy SEALs, first responders, and elite performers "
        "to stay calm under pressure."
    )
    pdf.sub_title("Why It Works")
    pdf.body_text(
        "Box breathing forces your heart rate variability (HRV) into a coherent pattern, activating "
        "your parasympathetic nervous system."
    )
    pdf.sub_title("How to Do It (4-4-4-4 Pattern)")
    pdf.set_font("Arial", "", 9)
    pdf.set_text_color(99, 102, 241)
    pdf.cell(0, 7, "INHALE --- through nose     4 seconds", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "HOLD  --- at the top        4 seconds", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "EXHALE --- through mouth     4 seconds", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "HOLD  --- empty             4 seconds", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(30, 41, 59)
    pdf.body_text("Repeat for 2 minutes (about 7–8 cycles). Imagine tracing a square with your breath.")
    pdf.ln(2)
    pdf.sub_title("When to Use")
    pdf.bullet("Before a presentation or interview")
    pdf.bullet("During a panic attack")
    pdf.bullet("When you can’t sleep")
    pdf.bullet("During conflict or difficult conversations")
    pdf.ln(2)
    pdf.pro_tip("Pro Tip: Practice this for 2 minutes, 3 times a day, even when you’re calm. Building the neural pathway when you don’t need it makes it automatic when you do.")

    # ===== DAY 5 =====
    pdf.add_page()
    pdf.section_title("Day 5: The Worry Window")
    pdf.meta_line("Time Required:", "15 minutes setup, ongoing")
    pdf.meta_line("Best For:", "Chronic worrying, anxiety that follows you through the day")
    pdf.ln(3)
    pdf.sub_title("What It Is")
    pdf.body_text(
        "Designated ‘worry time’ — a specific 15-minute window each day where you allow yourself to "
        "worry as much as you want. Outside this window, you defer worries."
    )
    pdf.sub_title("Why It Works")
    pdf.body_text(
        "The brain is trainable. By creating a structured time for worrying, you teach your brain "
        "that it doesn’t need to be in threat-detection mode all day. The Worry Window contains "
        "anxiety to a specific time and place."
    )
    pdf.sub_title("How to Set It Up")
    pdf.bullet("Choose a time: Pick 15 mins daily (not before bed, not morning)")
    pdf.bullet("Choose a place: A specific chair, spot, or room")
    pdf.bullet("During your window: Worry freely. Write it down. Feel it.")
    pdf.bullet("Outside: Write worry down, defer to worry time")
    pdf.ln(2)
    pdf.sub_title("The Deferral Script")
    pdf.set_font("Arial", "I", 10)
    pdf.set_text_color(99, 102, 241)
    pdf.cell(0, 6, '“I see you, worry. I’ll give you my full attention at 4:00 PM.”', new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(30, 41, 59)
    pdf.pro_tip("Pro Tip: Most worries feel much less urgent when you come back to them later. The emotional charge fades, leaving you with perspective.")

    # ===== DAY 6 =====
    pdf.add_page()
    pdf.section_title("Day 6: Sleep Hygiene — 7-Part Night Protocol")
    pdf.meta_line("Time Required:", "30–60 minutes before bed")
    pdf.meta_line("Best For:", "Sleep anxiety, racing thoughts at night, insomnia")
    pdf.ln(3)
    pdf.sub_title("What It Is")
    pdf.body_text(
        "A structured 7-part wind-down routine designed to signal your nervous system that it’s safe to sleep."
    )
    pdf.sub_title("Why It Works")
    pdf.body_text(
        "Sleep anxiety creates a vicious cycle: you’re anxious about not sleeping, which keeps you "
        "awake, which makes you more anxious. This protocol breaks that cycle."
    )
    pdf.sub_title("The 7-Part Protocol")
    pdf.set_font("Arial", "B", 10)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 7, "Part 1: Digital Sunset (60 min before bed)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.bullet("No screens (phone, laptop, TV) for at least 30 minutes")
    pdf.bullet("Blue light suppresses melatonin production")
    pdf.bullet("Put phone in another room if possible")
    pdf.ln(1)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Part 2: Temperature Drop (45 min before bed)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.bullet("Lower room temperature to 65-68°F (18-20°C)")
    pdf.bullet("Take a warm shower — the temperature drop signals sleep")
    pdf.ln(1)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Part 3: Brain Dump (30 min before bed)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.bullet("Write down everything on your mind")
    pdf.bullet("Tomorrow’s to-do list, worries, concerns, ideas")
    pdf.bullet("Close the notebook. It’s done for today.")
    pdf.ln(1)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Part 4: Relaxation Practice (20 min before bed)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.bullet("Progressive Muscle Relaxation OR")
    pdf.bullet("Physiological Sigh (3 rounds) OR")
    pdf.bullet("Box Breathing (2 minutes)")
    pdf.ln(1)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Part 5: Sensory Shift (15 min before bed)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.bullet("Dim lights")
    pdf.bullet("Relaxing music or brown noise")
    pdf.bullet("Weighted blanket if you have one")
    pdf.ln(1)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Part 6: The 3 Good Things (5 min before bed)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.bullet("Write 3 good things from today — any size")
    pdf.bullet("This trains your brain to scan for positive experiences")
    pdf.ln(1)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 7, "Part 7: Permission to Sleep (Lights out)", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.bullet("Say: ‘My only job is to rest.’")
    pdf.bullet("This removes performance anxiety around sleep")
    pdf.ln(2)
    pdf.pro_tip("Pro Tip: Don’t try all 7 parts on night one. Start with Part 1 and Part 7. Add one more every few nights.")

    # ===== DAY 7 =====
    pdf.add_page()
    pdf.section_title("Day 7: Review and Next Steps")
    pdf.meta_line("Time Required:", "10 minutes")
    pdf.meta_line("Best For:", "Solidifying progress, planning your next steps")
    pdf.ln(3)
    pdf.sub_title("Congratulations!")
    pdf.body_text(
        "You’ve completed 7 days of active anxiety management. Take a moment to acknowledge "
        "that — most people never take this first step. You did."
    )
    pdf.sub_title("Your Toolkit So Far")
    headers = ["Day", "Technique", "Time", "Rating (1-10)"]
    widths = [12, 68, 25, 30]
    rows = [
        ("1", "5-4-3-2-1 Grounding", "2 min", "____"),
        ("2", "Physiological Sigh", "10 sec", "____"),
        ("3", "Thought Record", "5-10 min", "____"),
        ("4", "Box Breathing", "2 min", "____"),
        ("5", "Worry Window", "15 min", "____"),
        ("6", "Sleep Protocol", "30-60 min", "____"),
        ("7", "Review", "10 min", "____"),
    ]
    pdf.set_font("Arial", "B", 9)
    pdf.set_fill_color(238, 242, 255)
    for i, h in enumerate(headers):
        pdf.cell(widths[i], 7, h, border=1, align="C", fill=True)
    pdf.ln()
    pdf.set_font("Arial", "", 9)
    for i, row in enumerate(rows):
        if i % 2 == 0:
            pdf.set_fill_color(248, 250, 252)
        else:
            pdf.set_fill_color(255, 255, 255)
        for j in range(len(headers)):
            pdf.cell(widths[j], 7, row[j], border=1, fill=True)
        pdf.ln()
    pdf.ln(6)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(30, 41, 59)
    pdf.sub_title("Review Questions")
    pdf.bullet("Which techniques worked best for you?")
    pdf.bullet("Which ones didn’t resonate? (That’s totally normal)")
    pdf.bullet("What patterns did you notice in your anxiety?")
    pdf.bullet("What’s the ONE technique you’ll keep using?")
    pdf.ln(4)
    pdf.sub_title("What’s Next?")
    pdf.body_text("These 7 techniques are powerful — but they’re just the beginning.")
    pdf.body_text(
        "The Calm Mind Blueprint contains 21 evidence-based techniques across 6 comprehensive parts, including:"
    )
    pdf.bullet("All 7 techniques you just learned in full depth")
    pdf.bullet("14 MORE techniques — Cognitive Defusion, RAIN, Exposure, and more")
    pdf.bullet("The 21-Day Launch Plan — complete schedule for your first 3 weeks")
    pdf.bullet("Printable worksheets, anxiety trackers, and infographics")
    pdf.bullet("Personalized plan based on your anxiety type")
    pdf.bullet("Crisis resources and when to seek professional help")
    pdf.ln(8)
    pdf.set_draw_color(99, 102, 241)
    pdf.set_line_width(0.3)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(6)
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(99, 102, 241)
    pdf.cell(0, 8, "The Calm Mind Blueprint", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(100, 116, 139)
    pdf.cell(0, 6, "21 Proven Steps to Overcome Chronic Anxiety", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, "Silence the Overthinking, and Reclaim Your Peace", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Arial", "B", 16)
    pdf.set_text_color(30, 41, 59)
    pdf.cell(0, 10, "$19.00 — One-time purchase, lifetime access", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Arial", "", 10)
    pdf.set_text_color(99, 102, 241)
    pdf.cell(0, 6, "Get it at: blueprintstudios.gumroad.com", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)
    pdf.set_font("Arial", "I", 9)
    pdf.set_text_color(148, 163, 184)
    pdf.cell(0, 6, "Your 21-day journey starts now.", align="C", new_x="LMARGIN", new_y="NEXT")

    # Save
    pdf.output(PDF_PATH)
    print(f"PDF generated: {PDF_PATH}")
    print(f"Size: {os.path.getsize(PDF_PATH)} bytes")
    return PDF_PATH


if __name__ == "__main__":
    create_pdf()
