#!/usr/bin/env python3
"""Add appendix quick reference cards and additional content sections to blueprint_expansion2.py"""
import re

PATH = r"C:\Users\tnduk\Business-OS\Scripts\blueprint_expansion2.py"

with open(PATH, "r", encoding="utf-8") as f:
    content = f.read()

# Check if appendix already exists
if "QUICK_REFERENCE_CARDS" in content:
    print("Appendix already exists, skipping.")
    exit(0)

appendix = """

# ===== APPENDIX: QUICK REFERENCE CARDS =====
QUICK_REFERENCE_CARDS = {
    1: ("5-4-3-2-1 Grounding", "When anxiety hits, engage your senses: SEE 5 things, TOUCH 4 things, HEAR 3 things, SMELL 2 things, TASTE 1 thing. Takes 60-90 seconds. Works by shifting brain activity from fear centers to sensory processing centers. Best used at the FIRST sign of anxiety. Can be done anywhere, anytime, without anyone noticing."),
    2: ("Physiological Sighing", "Inhale fully through nose, take one more sip of air, exhale slowly through mouth. Repeat 2-3 times. The fastest known way to reduce physiological arousal (30 seconds). The double inhale re-inflates collapsed alveoli; the long exhale activates the vagus nerve. Use before stressful events and after recovery."),
    3: ("Cognitive Defusion", "Separate from your thoughts rather than believing them. Use the 'I notice' prefix: 'I notice I am having the thought that...' Name the story your mind is telling. Thank your mind for trying to protect you. You are not your thoughts -- you are the observer of your thoughts."),
    4: ("The Worry Window", "Designate 15-30 minutes at the same time and place each day for worrying. Outside the window, postpone worries: 'I will deal with this at 4 PM.' Write them down. This contains worry to a specific context and trains your brain not to worry outside that context."),
    5: ("The Thought Record", "7-column CBT tool: 1) Situation, 2) Emotions (rate 1-100), 3) Automatic thought, 4) Evidence FOR the thought, 5) Evidence AGAINST, 6) Balanced thought, 7) Re-rate emotions. Catches automatic negative thoughts and examines them against reality."),
    6: ("Behavioral Activation", "Action breaks the anxiety loop. Plan small activities (mastery + pleasure). Rate each 1-10. Motivation follows action, not the other way around. Start so small that failure is impossible. The anti-avoidance ladder rebuilds confidence step by step."),
    7: ("Box Breathing", "Inhale 4 counts, Hold 4 counts, Exhale 4 counts, Hold 4 counts. Repeat 4-6 rounds. Used by Navy SEALs and first responders. Creates neural coherence. Use before high-stakes moments. The equal rhythm forces the nervous system toward balance."),
    8: ("Progressive Muscle Relaxation", "Systematically tense and release 12-16 muscle groups. Hold each tension for 5 seconds, release for 10. Teaches your body the difference between tension and relaxation. Full version: 15 minutes. Quick version: 3 minutes (fists, shoulders, jaw)."),
    9: ("Journaling for Anxiety", "Externalize thoughts by writing them down. Formats: Morning Pages (3 pages stream-of-consciousness), Worry Log, Gratitude Practice, Anxiety Narrative. The act of writing tells your brain: I have captured this. You can let go."),
    10: ("The STOP Technique", "S - Stop physically. T - Take one breath. O - Observe (body, mind, emotions). P - Proceed with intention. Takes 5-10 seconds. Creates a pause between trigger and response. In that pause lies your freedom to choose rather than react."),
    11: ("Decatastrophizing", "When catastrophizing, ask: What is the actual worst case? How likely? Can I cope? What would I tell a friend? Most feared outcomes never happen. You have survived 100% of your worst days. The goal is not toxic positivity -- it is realistic perspective."),
    12: ("The 2-Minute Rule", "If a decision takes 2 minutes or less, make it immediately. Dont deliberate. This bypasses analysis paralysis. Most decisions are reversible. The anxiety that makes them feel permanent is misleading you. Deciding fast frees mental energy."),
    13: ("Sleep Hygiene (7-Part Protocol)", "1) Dim lights 2 hours before bed, 2) Warm bath 90 min before, 3) No food/drink 3 hours before, 4) No screens 60 min before, 5) Cool, dark, quiet bedroom, 6) Consistent wake time, 7) Get out if awake >20 min."),
    14: ("The RAIN Technique", "R - Recognize the emotion. A - Allow it to be present (dont fix or fight). I - Investigate with curiosity (where in the body?). N - Nurture (offer yourself compassion). A full practice takes 5-10 minutes. Process emotions without overwhelm."),
    15: ("Systematic Exposure", "Create a hierarchy of feared situations ranked 0-100. Start at the bottom and work up. Stay until anxiety drops by 50%. Repeat each step 3 times. Break the avoidance cycle."),
    16: ("Values Clarification", "Identify your top 5 values across 9 domains (family, relationships, work, health, growth, community, spirituality, leisure, creativity). Values are directions, not destinations. Use as a compass when anxiety tries to steer you toward safety."),
    17: ("Mindful Movement", "Combine physical activity with present-moment awareness. Forms: walking meditation, yoga, stretching, gentle qigong, dancing. The key is attention, not intensity. 5 minutes of mindful movement daily beats 30 minutes done once."),
    18: ("Nutrition and the Gut-Brain Axis", "Stable blood sugar = stable mood. Prioritize protein at every meal, magnesium-rich foods (leafy greens, nuts), omega-3s (fatty fish, flaxseeds), and fermented foods for gut health. Limit caffeine and alcohol."),
    19: ("Digital Boundaries", "No phone first 30 minutes of waking. Notification audit (turn off all non-essential). Scheduled social media (timer required). Email batching. Phone-free zones (bedroom, dinner table). News once daily only."),
    20: ("Building Your Support System", "Map your support network in concentric circles (inner: emergency contacts, middle: regular support, outer: positive presences). Identify one person you can be honest with. Anxiety thrives in isolation."),
    21: ("Relapse Prevention", "Identify your early warning signs. Create a written plan. Practice daily maintenance. Accept that anxiety will return -- what matters is your response time. Progress is not absence of setbacks but speed of recovery."),
}

# ===== ENVIRONMENT FOR CALM SECTION =====
PART_FOUR_ENVIRONMENT = [
    ("Designing Your Environment for Calm", "Your environment shapes your nervous system more than conscious thought. If your environment signals danger, your brain produces a stress response regardless of what you tell yourself. Designing your environment for calm is a foundational strategy that amplifies every technique in this book."),
    ("The Bedroom Sanctuary", "Remove work materials from your bedroom. Use blackout curtains. Keep temperature 65-68F. Remove phone chargers from beside the bed. Consider a white noise machine. The goal is an environment that automatically signals rest and safety to your ancient brain."),
    ("The Calm Workspace", "Separate work and rest spaces as much as possible. Good natural lighting. Plants (visible greenery reduces cortisol). A dedicated spot for a water bottle. A visible STOP sticky note. Organize for focus, not stimulation."),
    ("The Home as Recovery Space", "Audit each room for anxiety triggers. Is there clutter that creates mental noise? Are there reminders of unfinished tasks? Is there a dedicated calm corner? Create one space in your home that is purely for relaxation -- no work, no screens, no stress allowed."),
]

# ===== COMMON OBSTACLES =====
COMMON_OBSTACLES = [
    ("The Bootstrap Myth", "Believing you should be able to do everything at once. Correction: You are learning a new skill. Would you expect to play Chopin after one piano lesson? Start where you are, not where you think you should be."),
    ("The Comparison Trap", "Comparing your Day 3 with someone elses Day 300. Correction: Everyones journey is unique. The only valid comparison is between you today and you yesterday."),
    ("All-or-Nothing Thinking", "I missed one day, so I have failed. Correction: Missing one day is not failure. Giving up because you missed one day IS failure. Get back on track tomorrow. One slip does not erase all progress."),
    ("Waiting to Feel Ready", "I will practice grounding when I feel calm enough. Correction: You practice precisely because you are NOT calm. That is the whole point. Readiness follows action, not the other way around."),
    ("Ignoring Maintenance", "I feel better now, so I dont need to practice. Correction: Feeling better is PROOF that the practice works. Stopping now is like stopping antibiotics because you feel better -- the infection returns."),
    ("Overcomplicating the Practice", "Thinking you need to do all 21 techniques every day. Correction: Pick 3-5 core techniques and practice them daily. The others are backups. Mastery comes from depth, not breadth."),
]

# ===== CROSS-APPLICATIONS MATRIX =====
CROSS_APPLICATIONS = [
    ("Using Techniques Together: Integrated Practice", "The 21 techniques are not isolated tools -- they work synergistically. Learning how to combine them creates a comprehensive anxiety management system more powerful than the sum of its parts."),
    ("The Morning Integration", "Morning is perfect for a combined practice: 1) Wake at the same time (Sleep Hygiene). 2) Box Breathing while still in bed (2 min). 3) Write 3 gratitudes (Journaling, 2 min). 4) Set one intention aligned with your values (30 sec). Total: 5 minutes. This sets a regulated, intentional tone for the day."),
    ("The Trigger Response Chain", "When anxiety triggers hit: 1) STOP (creates the pause). 2) Physiological Sigh (resets nervous system). 3) Cognitive Defusion (separate from anxious thought). 4) Decatastrophizing (bring perspective). 5) Choose your response. This 2-3 minute chain is the most effective protocol for acute anxiety spikes."),
    ("The Evening Recovery Chain", "End a difficult day: 1) Worry Window entry (5 min). 2) Full PMR (release physical tension, 15 min). 3) RAIN on remaining emotional charge (5 min). 4) Sleep Hygiene protocol (prepare for rest, 30 min). This ensures todays stress does not carry into tomorrow."),
    ("The Weekly Review Protocol", "Once per week: 1) Review practice logs (which techniques worked best?). 2) Check values (are you living in alignment?). 3) Identify early warning signs. 4) Adjust practice plan for the coming week. This 30-minute review prevents drift and maintains progress."),
]
"""

content += appendix

with open(PATH, "w", encoding="utf-8") as f:
    f.write(content)

print(f"Appendix added to {PATH}")
print(f"Total file size: {len(content)} chars")
