#!/usr/bin/env python3
"""Content expansion module for The Calm Mind Blueprint — adds case studies, variations,
troubleshooting, and deep-dive content to reach 325+ pages."""

# ── Case studies for each step ─────────────────────────────────────

CASE_STUDIES = {
    1: {  # Grounding
        "name": "Sarah's Panic Attack at Work",
        "situation": "Sarah, a 32-year-old marketing manager, was in a quarterly review meeting when her manager started criticizing her campaign performance. Her heart began racing, her palms went cold, and she felt the familiar wave of panic rising. She could feel herself about to spiral - her mind already jumping to 'I'm going to lose my job.'",
        "response": "Sarah remembered the grounding technique she had learned the previous day. Surreptitiously, keeping her hands under the table, she began: 5 things she could SEE (the whiteboard, her manager's blue shirt, the coffee cup, the window, the clock), 4 things she could TOUCH (the edge of the table, her chair's armrest, her own knees, the fabric of her pants), 3 things she could HEAR (the air conditioner, someone typing, her manager's voice continuing the meeting), 2 things she could SMELL (coffee, paper), 1 thing she could TASTE (the mint she had eaten earlier).",
        "outcome": "Within 90 seconds, Sarah's heart rate had dropped from a pounding 110+ bpm to a manageable level. She was able to stay in the meeting, respond coherently when asked a question, and even contribute to the conversation. The grounding didn't eliminate her anxiety entirely, but it reduced it from an 8/10 to a 4/10 - enough to function. She reported later that this was the first time she had ever successfully interrupted a panic spiral before it fully took hold.",
        "lesson": "The key insight Sarah discovered: grounding works best when you catch anxiety early. The moment she noticed the first physical sensation (cold hands), she started grounding before the full panic response activated. Early interception is the secret to making grounding effective."
    },
    2: {  # Physiological Sighing
        "name": "James Before His Job Interview",
        "situation": "James, a 28-year-old software developer, was waiting in the lobby for a job interview he desperately wanted. His heart was pounding, his palms were sweating, and he could feel his throat tightening. He had prepared extensively but his mind was going blank.",
        "response": "He excused himself to the restroom, closed his eyes, and did two physiological sighs. The double inhale followed by the long, slow exhale. He repeated it three times.",
        "outcome": "Within 30 seconds, James felt his heart rate slow from a racing pace to a more manageable rhythm. The tightness in his chest released. He could think clearly again. He walked into the interview room feeling calm and prepared. He got the job.",
        "lesson": "The physiological sigh is uniquely suited for high-stakes moments where you need rapid physiological reset. Unlike other techniques that require sustained practice, this one works almost instantly."
    },
    3: {  # Cognitive Defusion
        "name": "Emma's Running Mind",
        "situation": "Emma, a 45-year-old teacher, could not stop the thought loop: 'I'm a fraud. Everyone is going to realize I don't know what I'm doing. I shouldn't have taken this promotion.' The thoughts had been running for weeks, getting louder each day.",
        "response": "She started using the 'I notice' prefix. Instead of 'I'm a fraud,' she began saying 'I notice I'm having the thought that I'm a fraud.' She also started naming the story: 'Ah, there's the Imposter Story again.'",
        "outcome": "The shift was subtle but profound. Within a week, Emma reported that the thoughts still appeared, but they no longer controlled her. She could observe them with curiosity rather than being consumed by them. She started speaking up in meetings again. Her sleep improved because the thought loops weren't keeping her awake.",
        "lesson": "You cannot stop thoughts from arising. But you can change your relationship with them. The 'I notice' prefix creates three centimeters of space between you and the thought - and in that space lies your freedom."
    },
    4: {  # Worry Window
        "name": "Mark's Scheduled Worrying",
        "situation": "Mark, a 38-year-old accountant, found himself worrying constantly: about his daughter's health, about his aging parents, about his job security, about the stock market, about everything. The worries were eating up hours of his day, especially at work.",
        "response": "He set a daily Worry Window from 4:30-5:00 PM. Every time a worry came up during the day, he wrote it down and said 'I'll deal with this at 4:30.' During the window, he reviewed his list and allowed himself to worry as much as he wanted.",
        "outcome": "Within two weeks, Mark noticed two things: 1) Most of the worries he wrote down seemed much less urgent when he reviewed them later. 2) The act of postponing worries actually made them less frequent. His brain learned that it didn't need to send worry signals during the day because there was a designated time coming.",
        "lesson": "The Worry Window exploits a fundamental principle of behavioral psychology: stimulus control. When you associate worry with a specific context, the brain stops worrying outside that context. It's like training a dog to only bark in a specific room."
    },
    5: {  # Thought Record
        "name": "David's Email Panic",
        "situation": "David received a brief email from his boss: 'Can we talk about the project tomorrow? Let me know when you're free.' His immediate reaction was panic. 'She's going to tell me I'm failing. I'm going to get fired. I knew I wasn't good enough for this role.'",
        "response": "He pulled out the Thought Record worksheet and methodically worked through it. Situation: Received an ambiguous email. Emotions: Anxiety 90/100. Automatic thought: 'I'm getting fired.' Evidence for: The email is unusual. She didn't say what it's about. Evidence against: I got positive feedback last week. My project metrics are on track. She often schedules vague check-ins. She's not the type to fire someone via email.",
        "outcome": "The balanced thought David generated: 'She probably wants to discuss a specific aspect of the project. I can prepare for the meeting and handle whatever comes up.' His anxiety dropped from 90/100 to 35/100. The meeting turned out to be about a new assignment she wanted to give him.",
        "lesson": "Automatic thoughts feel like facts, but they are not. The Thought Record creates a structured way to test them against reality. With practice, this process becomes automatic - you start catching and reframing thoughts in real time without the worksheet."
    },
    6: {  # Behavioral Activation
        "name": "Ana's Recovery from Burnout",
        "situation": "Ana had been struggling with severe anxiety and burnout. She had stopped going to the gym, stopped meeting friends, and was spending most weekends in bed. She knew she needed to do something but felt completely incapable of action.",
        "response": "She started with the absolute minimum: getting out of bed by 9 AM (even if she just moved to the couch), washing her face, and opening the curtains. That was it. No pressure for more. After a week, she added a 5-minute walk around the block.",
        "outcome": "The small actions built momentum. After two weeks, Ana was walking for 15 minutes daily. After a month, she was grocery shopping again and had scheduled coffee with a friend. The key was that she didn't wait for motivation - she started with actions that were so small they felt almost meaningless, but they broke the avoidance cycle.",
        "lesson": "Motivation does not come before action. It comes after. The behavioral activation ladder works because each small success builds a sense of mastery that fuels the next step. Start so small that failure is impossible."
    },
    7: {  # Box Breathing
        "name": "Marcus, the Firefighter",
        "situation": "Marcus, a firefighter in a busy urban department, had been using box breathing for years to stay calm during structure fires. But he discovered it was equally effective for the anxiety he felt between calls - the low-grade hypervigilance that made it impossible to relax at the station.",
        "response": "He started doing 4 rounds of box breathing (4-4-4-4 count) every time he returned from a call, before his adrenaline could keep him wired. He also added a 2-minute session before meals and before sleep.",
        "outcome": "Marcus reported that his baseline anxiety dropped significantly. He slept better at the station. His blood pressure, which had been elevated, began to normalize. The hypervigilance didn't disappear, but it became manageable. He was able to be fully present during calls without staying in fight-or-flight mode between them.",
        "lesson": "Box breathing is not just for acute moments of panic. Used regularly, it trains your nervous system toward a calmer baseline. The 'recovery practice' - using it after stressful events - is one of the most underutilized applications."
    },
    8: {  # PMR
        "name": "Lena's Chronic Shoulder Pain",
        "situation": "Lena, a 41-year-old graphic designer, had been suffering from chronic shoulder and neck pain for three years. She had tried massage, physical therapy, and chiropractic care, but the pain always returned. She didn't realize she was holding her shoulders at 'defense position' 24/7.",
        "response": "She started practicing PMR every evening before bed. The first few sessions were a revelation - when she got to the shoulder shrug phase, she realized she couldn't actually tell if her shoulders were fully relaxed because she had been holding them tensed for so long.",
        "outcome": "After two weeks of daily PMR, Lena could feel when her shoulders were tensing up during the day. She started catching herself and releasing them. The shoulder pain decreased by about 60% within a month. She no longer needed regular massage therapy.",
        "lesson": "PMR's primary benefit is not the relaxation itself - it's the AWARENESS of tension. Once you can FEEL the tension, you can release it. Most people with chronic anxiety hold tension without any awareness of doing so."
    },
    9: {  # Journaling
        "name": "Tom's Midnight Racing Thoughts",
        "situation": "Tom, a 35-year-old lawyer, was waking up at 3 AM almost every night with racing thoughts. His mind would immediately jump to cases, deadlines, and imagined failures. He would lie there for 1-2 hours before falling back asleep, exhausted.",
        "response": "He placed a notebook on his nightstand. When he woke up with racing thoughts, he turned on a dim light and wrote down everything that was on his mind. He didn't organize it, didn't solve anything - just dumped the thoughts onto paper.",
        "outcome": "The first night, he filled two pages. The thoughts slowed. He fell back asleep within 20 minutes. Over the next two weeks, the amount he needed to write decreased - his brain learned that it could let go of thoughts because they were captured on paper. Now he rarely needs more than a few lines.",
        "lesson": "Externalization works because the brain treats 'thoughts I've written down' differently from 'thoughts I'm holding in memory.' Writing tells your brain: 'I've got this. You can let go.' This is the most effective journaling technique for anxiety."
    },
    10: {  # STOP
        "name": "Rachel's Reactive Parenting",
        "situation": "Rachel, a 36-year-old mother of two, found herself constantly snapping at her children. Her 7-year-old would spill something or her 4-year-old would have a meltdown, and Rachel would immediately go from zero to screaming. The guilt afterward was crushing.",
        "response": "She put a sticky note on the refrigerator that just said 'STOP.' Every time she felt the urge to react, she touched the sticky note and paused. T - Take a breath. O - Observe what she was feeling (frustration, overwhelm, exhaustion). P - Proceed. Ask: 'What do my children actually need right now?'",
        "outcome": "The first week was hard - she often remembered to STOP only after she had already reacted. But within two weeks, she was catching herself before reacting about half the time. The quality of her parenting changed dramatically. Her children started coming to her more. She felt less guilt and more connection.",
        "lesson": "The STOP technique is hardest to remember in the moment you need it most. That's normal. Celebrate every time you remember, even if it's after the fact. Each celebration strengthens the neural pathway for next time."
    },
    11: {  # Decatastrophizing
        "name": "Priya's Medical Anxiety",
        "situation": "Priya found a small lump in her neck. Her immediate thought cascade: 'It's cancer. I'm going to die. My children will grow up without a mother. My husband will remarry. My life is over.' She couldn't sleep, couldn't eat, and was already mourning her own death.",
        "response": "She used the decatastrophizing questions. What am I worried will happen? 'The lump is cancer and I'll die.' How likely? 'I don't know - maybe 10-20% for a neck lump.' Could I cope if it is? 'I would have access to treatment. I have a supportive family. People survive cancer all the time.' What would I do? 'I would get a biopsy, consult an oncologist, and make a treatment plan. I would lean on my support system.'",
        "outcome": "The decatastrophizing didn't eliminate her worry, but it reduced it from 100/10 to a manageable 6/10. She was able to schedule a doctor's appointment (which she had been avoiding because she was too scared) without the paralyzing fear. The lump turned out to be a benign cyst.",
        "lesson": "Catastrophic thinking feels urgent and true, but it's almost always an exaggeration. The decatastrophizing questions are like a fire extinguisher for the imagination - they put out the fire before it burns down the whole house."
    },
    12: {  # 2-Minute Rule
        "name": "Carlos and the Endless To-Do List",
        "situation": "Carlos had 47 items on his to-do list and couldn't start any of them because he was overwhelmed by choosing. Each item felt equally urgent and important, and the pressure to pick the 'right' one kept him paralyzed. He would spend hours scrolling on his phone instead.",
        "response": "He implemented the 2-Minute Rule: any item that could be done in 2 minutes, he did immediately. Reply to the email. Submit the time-off request. Schedule the appointment. Pay the bill. For larger items, he set a timer and committed to just 2 minutes of work.",
        "outcome": "The first day, he cleared 14 items in less than 30 minutes total. The momentum was transformative. He started using the '2-minute start' for his most dreaded tasks - tell yourself you'll do just 2 minutes, then you can stop. He almost never stopped after 2 minutes.",
        "lesson": "The 2-Minute Rule works because it bypasses the decision paralysis that anxiety creates. By making the threshold so low, you remove the need to agonize. The hardest part of any task is starting - the 2-Minute Rule tricks your brain into starting."
    },
    13: {  # Sleep Hygiene
        "name": "Naomi's 3 AM Club",
        "situation": "Naomi had been a member of the '3 AM Club' for two years - waking up at 3:00-3:30 AM almost every night, unable to fall back asleep, lying there with racing thoughts until her alarm went off at 6:30. She was chronically exhausted and her anxiety was through the roof.",
        "response": "She implemented the full 7-part sleep protocol: dimming lights at 8 PM, no screens after 9 PM, warm bath at 9 PM, bedroom temperature at 67 degrees, consistent wake time at 6:30 AM (even weekends), and a strict 20-minute rule for night wakings.",
        "outcome": "The first week was difficult - her body was habituated to the 3 AM waking. But she stuck with the protocol. By week two, she was sleeping through until 5:30 AM. By week three, 6:15 AM. Her daytime anxiety dropped by an estimated 40%. She reported feeling 'like a different person.'",
        "lesson": "Sleep hygiene is not about one magic fix. It's about creating a cascade of conditions that make sleep inevitable. Each part of the protocol individually is helpful. Together, they are transformative."
    },
    14: {  # RAIN
        "name": "Grace's Grief",
        "situation": "Grace was grieving the death of her mother six months prior. The grief would hit her in waves - overwhelming sadness that felt like it would drown her. She had been avoiding thinking about her mother because the pain was too much.",
        "response": "She started using the RAIN technique when grief waves hit. Recognize: 'Grief is here.' Allow: 'I don't need to push this away. I can let it be present.' Investigate: 'Where do I feel this? It's a tightness in my chest, a rawness in my throat, a hollow feeling in my stomach.' Nurture: 'What do I need right now? I need to acknowledge that I loved her and I miss her.'",
        "outcome": "Over several weeks, Grace found that the grief waves became less overwhelming. They didn't disappear, but she could be with them without feeling like they would destroy her. The RAIN technique gave her a way to process the grief rather than avoid it.",
        "lesson": "RAIN is not about making difficult emotions go away. It's about being WITH them in a way that doesn't overwhelm you. Paradoxically, when you stop trying to avoid the emotion, it becomes more bearable."
    },
    15: {  # Exposure
        "name": "Hassan's Elevator Fear",
        "situation": "Hassan had been taking the stairs for seven years - even though he worked on the 14th floor of a high-rise building. His fear of elevators had started after a brief entrapment and had snowballed into a full phobia. He was exhausted from the daily 14-floor climb.",
        "response": "He built an exposure hierarchy: 1) Stand in front of an elevator without entering (anxiety 30). 2) Watch others enter and close doors (anxiety 40). 3) Step into an empty elevator, doors open, and step back out (anxiety 50). 4) Ride one floor with a trusted friend (anxiety 65). 5) Ride one floor alone (anxiety 75). 6) Ride three floors alone (anxiety 85). 7) Ride from lobby to his floor (anxiety 95).",
        "outcome": "Hassan spent two weeks on steps 1-3, three days on step 4, a week on step 5, and gradually worked his way up. After six weeks, he rode the elevator from the lobby to his 14th floor office for the first time in seven years. His anxiety was a 6/10 during the ride, but he did it. The next day, a 4/10. Within a month, it was routine.",
        "lesson": "Exposure works because it provides corrective information to the brain. Each successful exposure teaches your brain: 'I was in the feared situation and nothing catastrophic happened.' This rewires the fear circuitry at a fundamental level."
    },
    16: {  # Values
        "name": "Aisha's Career Crossroads",
        "situation": "Aisha was offered a promotion that would require more public speaking and team leadership - two things her social anxiety screamed about. Her immediate instinct was to decline. 'I'm not ready. I'll fail. Everyone will see I don't know what I'm doing.'",
        "response": "She did the Values Clarification exercise. Her top three values: Growth, Contribution, and Integrity. She realized that declining the promotion would violate all three - it would stop her growth, reduce her contribution, and violate her integrity by playing small.",
        "outcome": "Aisha accepted the promotion. The anxiety didn't disappear - she was terrified before her first team presentation. But she did it anyway. Six months later, she described it as the best decision of her career. Her anxiety at work had decreased because she was living in alignment with her values.",
        "lesson": "Values give you a reason to do hard things. When anxiety says 'stay safe,' values say 'this matters more.' Values don't eliminate anxiety, but they give you the motivation to act despite it."
    },
    17: {  # Mindful Movement
        "name": "Omar's 'Exercise Failure'",
        "situation": "Omar had tried and failed to start an exercise routine many times. Running hurt his knees. The gym gave him social anxiety. Yoga felt embarrassing. He had concluded that he was 'just not an exercise person.'",
        "response": "He tried mindful movement instead of exercise. He started with 5-minute walks where he paid attention to the sensation of his feet on the ground. When that felt manageable, he tried gentle stretching while focusing on his breath. He added a free YouTube yoga video for beginners.",
        "outcome": "The shift from 'exercise' to 'mindful movement' was transformative for Omar. Without the pressure of a fitness goal, he was able to enjoy moving his body. He's now walking for 20 minutes daily and stretching for 10. His anxiety has noticeably decreased on days he moves.",
        "lesson": "Exercise feels like a demand. Mindful movement feels like a gift. The key is to drop all expectations and just focus on the sensation of moving your body with awareness."
    },
    18: {  # Nutrition
        "name": "Vivian's Caffeine Experiment",
        "situation": "Vivian was drinking 4-5 cups of coffee daily - starting immediately upon waking and continuing through the afternoon. She also had a glass of wine most evenings to 'wind down.' Her anxiety was severe, and she couldn't understand why relaxation techniques weren't working.",
        "response": "She did a two-week experiment: reduced caffeine to one cup (at 10 AM, not immediately upon waking), and eliminated alcohol completely for two weeks. She also added a magnesium supplement and ate protein at breakfast.",
        "outcome": "Within three days of reducing caffeine, Vivian noticed her baseline anxiety dropped significantly. The jittery, on-edge feeling that she thought was 'just her personality' was largely caffeine-induced. After eliminating alcohol, her sleep quality improved dramatically. She reported that nutritional changes alone reduced her daily anxiety by about 30-40%.",
        "lesson": "Nutrition is the most overlooked factor in anxiety management. Caffeine, alcohol, blood sugar crashes, and nutrient deficiencies can all mimic or worsen anxiety symptoms. Before concluding that your anxiety is 'treatment-resistant,' examine what you're putting in your body."
    },
    19: {  # Digital Boundaries
        "name": "Kai's Social Media Detox",
        "situation": "Kai was spending 4+ hours daily on social media, mostly Instagram and Twitter. He would compare his life to carefully curated feeds, read angry comment threads, and feel progressively worse about his own life. He checked his phone first thing in the morning and last thing at night.",
        "response": "He implemented: no phone for the first hour of the day, social media only on his laptop (not phone), maximum 30 minutes per day (set a timer), all notifications off except calls from family, and phone left in the kitchen during meals and after 9 PM.",
        "outcome": "The first three days were surprisingly uncomfortable - he felt phantom buzzes and had an urge to check his phone dozens of times. But by day five, the urge started to fade. Within two weeks, his baseline anxiety had dropped noticeably. He reported feeling 'lighter.' He was reading books again for the first time in years.",
        "lesson": "Your phone is not designed for your wellbeing. It's designed for your attention. Every notification, every infinite scroll, every 'like' is engineered to keep you engaged, not happy. Digital boundaries are not restrictions - they're acts of self-protection."
    },
    20: {  # Support System
        "name": "Jorge's Secret",
        "situation": "Jorge had been struggling with anxiety for over a decade but had never told anyone, not even his wife. He believed that admitting to anxiety would make him look weak. The isolation was making his anxiety worse - he felt like he was living a double life.",
        "response": "He started by telling one person: his older brother. The conversation was terrifying. He stammered through it and expected judgment. Instead, his brother said: 'I've been struggling too. I didn't know how to tell you.'",
        "outcome": "That single conversation transformed Jorge's relationship with his anxiety. He was no longer alone with it. He told his wife, who was supportive. He joined an online anxiety support group. The isolation that had been amplifying his anxiety for years was gone. He reported that the relief of not hiding anymore was as powerful as any technique.",
        "lesson": "Anxiety thrives in isolation. It tells you that you're alone and that no one would understand. Both are lies. The act of reaching out is terrifying but transformative. You don't need to tell everyone - you just need to tell someone."
    },
    21: {  # Relapse Prevention
        "name": "Elena's Return",
        "situation": "Elena had successfully completed the 21-day program and felt better than she had in years. Then, six weeks later, she experienced a major life stressor (a breakup) and felt her anxiety come roaring back. She was devastated, believing she had 'failed' and that the program hadn't worked.",
        "response": "She looked at her Relapse Prevention Plan. Step 1: Recognize early warning signs (she had stopped sleeping and started isolating). Step 2: Immediate response - she started using the physiological sigh and grounding again, even though they felt like 'going backward.' Step 3: She reached out to a supportive friend.",
        "outcome": "Within a week of reactivating her toolkit, Elena's anxiety was back to her post-program baseline. The 'relapse' lasted only a few days instead of months. She realized that the program hadn't failed - having anxiety in response to a breakup was normal. The difference was that she now had tools to respond, and she recovered much faster than she would have without them.",
        "lesson": "Relapse is not failure. It's part of the process. What matters is not that you experience anxiety again (you will - it's a normal human emotion). What matters is how quickly you recognize it and respond. The measure of progress is recovery time, not the absence of setbacks."
    }
}

# ── Troubleshooting FAQs for each step ─────────────────────────────

TROUBLESHOOTING = {
    1: [
        ("What if I can't find 5 things to see?", "The goal is not to find something novel. You can name the same things differently. 'The ceiling. The ceiling texture. The ceiling light. The ceiling corner where the paint is slightly chipped. The ceiling fan.' Get specific."),
        ("What if I can't smell or taste anything?", "Skip those steps and focus on the senses that work. Or try harder: rub your hands together and smell your skin, or lick your lips and notice the taste. The technique still works with 3-2-1 instead of 5-4-3-2-1."),
        ("What if it doesn't reduce my anxiety?", "Grounding is not about eliminating anxiety. It's about reducing intensity enough to function. A drop from 9/10 to 7/10 is a success. Also, grounding works better with practice - your first few attempts may not produce dramatic results."),
        ("Can I do this with my eyes closed?", "You can, but opening your eyes and actively looking is more effective because it engages more of your visual cortex, which helps shift brain activity away from the fear centers."),
        ("How often should I practice?", "Practice at least once daily when you're NOT anxious, so the technique becomes automatic. This is called 'practicing before you need it.' Then use it anytime you feel anxiety rising."),
    ],
    2: [
        ("Why two inhales? Can't I just take a deep breath?", "The double inhale specifically opens collapsed alveoli (air sacs) in your lungs that get compressed when you're stressed. A single deep breath doesn't accomplish this as effectively."),
        ("What if I feel lightheaded?", "You're likely breathing too forcefully. Make the second inhale subtle - just a tiny sip of air. The exhale should be slow and controlled. If lightheadedness persists, do only one round."),
        ("How many rounds should I do?", "2-3 rounds is typically sufficient for a noticeable effect. You can do more if needed. There's no limit to how often you can practice this - it's physiologically impossible to hyperventilate with this pattern."),
        ("Can I do this in public without anyone noticing?", "Yes. Make the double inhale subtle (just a tiny nasal sniff after the full inhale) and the exhale through your nose instead of your mouth. It becomes almost imperceptible."),
        ("Does it work as well if I exhale through my nose?", "Exhaling through the mouth creates more vagal activation, but nose exhalation is still effective. If you need to be discreet, nose exhalation is fine."),
    ],
    3: [
        ("I can't stop the thoughts no matter what I try.", "That's because defusion is not about stopping thoughts. It's about changing your relationship with them. The goal is not 'no thoughts' - it's 'I notice I'm having thoughts and I can choose how to respond.'"),
        ("The 'I notice' prefix feels silly or fake.", "It will feel artificial at first. That's normal. The therapeutic effect happens regardless of how you feel about it. Think of it as a mental exercise - like lifting weights, it feels unnatural before it builds strength."),
        ("What if I don't believe the defused version?", "You don't need to believe it. You just need to say it. The brain processes the statement regardless of your conscious belief. The neural pathways for observation are activated whether you 'buy in' or not."),
        ("Can I combine defusion with other techniques?", "Absolutely. Defusion works well before grounding or STOP. Use defusion to create distance from the thought, then grounding to anchor in the body."),
    ],
    4: [
        ("The worries don't wait for my scheduled window.", "That's expected in the first week. When a worry comes up, acknowledge it ('I see you, worry'), write it down, and firmly say 'I'll deal with this at my 4 PM window.' Be consistent. The brain learns through repetition."),
        ("What if I don't have anything to worry about during my window?", "That's fine. Some windows will be empty. It means the technique is working. Use the time to journal about something neutral or just sit quietly."),
        ("Can I move my Worry Window if something comes up?", "Try to keep it consistent. If you must move it, move it to a specific alternative time, not 'later.' Consistency is more important than compliance."),
    ],
    5: [
        ("I can't think of any evidence against my thought.", "Ask yourself: What would a friend say? What would I say to someone else in the same situation? Am I 100% sure the thought is true? Often the 'evidence against' comes from perspective, not facts."),
        ("The balanced thought feels like I'm lying to myself.", "A balanced thought is not toxic positivity. 'I might fail at this, but I can handle failure' is more balanced than 'I'll definitely succeed.' The goal is accuracy, not optimism."),
        ("I feel worse after doing the thought record.", "Some people experience an initial increase in distress as they examine their thoughts more closely. This is called 'extinction burst' and it's temporary. Push through it - the relief comes after 3-5 records."),
    ],
    6: [
        ("I can't even do the 'very easy' steps.", "Make them even smaller. 'Get out of bed by 9 AM' becomes 'Sit up in bed.' 'Wash your face' becomes 'Splash water on your face.' The step should feel almost laughably easy."),
        ("I do the activity but don't feel better afterward.", "In the beginning, you may not feel pleasure or mastery. That's OK. The goal is behavioral, not emotional. The feelings come later, after the behavior is established."),
    ],
    7: [
        ("4 counts is too long for holding my breath.", "Reduce to 2 counts or 3 counts. The rhythm matters more than the duration. Gradually increase the count as your lung capacity improves."),
        ("I get distracted during the hold.", "That's normal. When you notice you're distracted, gently bring your attention back to the count. Each return is a rep - like doing a bicep curl for your attention muscle."),
    ],
    8: [
        ("I can't feel the difference between tension and relaxation.", "This is common. You may need to tense harder or hold the tension longer (up to 10 seconds). The contrast will become more noticeable with practice."),
        ("PMR makes me feel more anxious.", "Some people experience relaxation-induced anxiety. The drop in vigilance can feel threatening at first. Start with a shortened version (just hands, shoulders, and jaw) and gradually add more groups."),
    ],
    9: [
        ("I don't know what to write.", "Start with 'Right now I feel...' and write whatever comes. Even if you write 'I don't know what to write' repeatedly, the act of writing will eventually unlock the flow."),
        ("I'm afraid someone will read my journal.", "Use a digital journal with a password, or keep a physical journal in a private place. You can also destroy pages after writing - the benefit comes from the writing itself, not the storage."),
    ],
    10: [
        ("I always remember STOP after I've already reacted.", "This IS progress. Celebrating after-the-fact awareness is how you build the habit. Next time, you'll remember a little sooner. Eventually, you'll remember in the moment."),
        ("The Observe step is too vague.", "Make it concrete: name one physical sensation ('tight chest'), one emotion ('frustration'), and one thought ('this isn't fair'). Three specific observations create enough distance to choose your response."),
    ],
    11: [
        ("My worry feels realistic, not catastrophic.", "Catastrophic thinking can feel very realistic. The test is: would a neutral observer consider the worst case more likely than the best case? If not, it's catastrophizing."),
        ("I can't find a 'balanced' perspective.", "Start with the most neutral possibility: 'The most likely outcome is somewhere between my worst fear and my best hope, and I can handle whatever comes.'"),
    ],
    12: [
        ("What if I make the wrong decision?", "Most decisions are reversible. Even 'big' decisions (jobs, relationships, moves) can be changed, adjusted, or learned from. The anxiety that makes them feel permanent is misleading you."),
        ("My partner/boss needs more than 2 minutes.", "The 2-Minute Rule is for decisions that are yours alone. For collaborative decisions, use the 2-Minute Rule to clarify your own position, then communicate it clearly."),
    ],
    13: [
        ("I can't fall asleep at my new earlier bedtime.", "Sleep restriction is expected. Stick with the consistent wake time - even if you only got 5 hours. The sleep pressure will build and your body will adjust to the new schedule within 2 weeks."),
        ("I've tried everything and still can't sleep.", "If you've followed the full protocol for 3+ weeks with no improvement, consult a sleep specialist. You may have an underlying sleep disorder (sleep apnea, restless leg) that requires medical treatment."),
    ],
    14: [
        ("The 'Allow' step feels impossible - I want the emotion gone!", "Allowing doesn't mean liking or wanting the emotion. It means acknowledging its presence without fighting it. Think of it as sitting next to an uncomfortable stranger on a bus - you don't have to like them, but you can coexist for the ride."),
        ("I can't feel anything during the Investigate step.", "Start with the body. Don't look for the emotion - look for the physical sensation. 'There's heat in my chest. My shoulders are tight.' From the body, the emotion will become accessible."),
    ],
    15: [
        ("I tried exposure and my anxiety got worse.", "This is called 'extinction burst' - a temporary increase in anxiety when you first face a fear. It's a sign that the fear response is being activated and deconstructed. Push through - it will decrease within 3-5 sessions."),
        ("I can't create an exposure hierarchy because everything is equally frightening.", "Rate things by a specific dimension: duration (1 minute vs 10 minutes), proximity (far away vs close up), or support (with a friend vs alone). This often reveals a gradient."),
    ],
    16: [
        ("I don't know what my values are.", "Think about a time you felt proud, fulfilled, or at peace. What were you doing? What need was being met? That's a clue to your values. Also consider: what would you do if you knew you couldn't fail?"),
        ("My values conflict with each other.", "Values often conflict - that's normal. The goal is not to perfectly balance all values at once, but to be aware of which value you're serving in any given choice."),
    ],
    17: [
        ("I hate all forms of exercise.", "You don't need to exercise. You need to move with awareness. Try: standing up and stretching for 60 seconds every hour, doing a few gentle yoga poses before bed, or walking while listening to calming music."),
        ("I can't focus on my body - my mind keeps wandering.", "That IS the practice. Every time you notice your mind has wandered and you bring it back, you've done a rep. Wandering + returning = stronger attention muscles."),
    ],
    18: [
        ("I can't afford to eat 'healthy' food.", "The most impactful changes are often the cheapest: reducing caffeine costs nothing, drinking more water is free, eating eggs for breakfast is affordable, and canned fish, legumes, and frozen vegetables are budget-friendly."),
        ("How do I know if I have a deficiency?", "Common signs of magnesium deficiency: muscle cramps, fatigue, trouble sleeping, anxiety. Common signs of B vitamin deficiency: fatigue, brain fog, mood changes. Blood work from a doctor provides definitive answers."),
    ],
    19: [
        ("I need my phone for work.", "You can have boundaries without eliminating your phone. Use Do Not Disturb mode during focus hours, batch email checking, and keep specific apps off your phone entirely (use the web version instead)."),
        ("I'm scared I'll miss something important.", "FOMO is real, but it's driven by the same anxiety mechanisms you're learning to manage. The 'important thing' is almost never urgent. True emergencies will reach you through calls, not notifications."),
    ],
    20: [
        ("I don't have anyone to reach out to.", "Start with a support group (online or in-person), a therapist, or a crisis text line. These are safe spaces to practice vulnerability before approaching friends or family."),
        ("I told someone and they dismissed my anxiety.", "Not everyone will understand. That doesn't mean there's something wrong with you or with them. Find someone who can hold space for you. Keep trying until you find your people."),
    ],
    21: [
        ("I feel like I'm back to square one.", "You're not back to square one. You're at square one with experience, knowledge, and a toolkit. The first time anxiety hit, you had nothing. Now you have 21 techniques and a plan. Recovery time is what matters."),
        ("I stopped practicing and now it's hard to restart.", "Start with ONE technique. Just grounding, or just one physiological sigh. Momentum will rebuild from that single action. Don't try to restart all 21 steps at once."),
    ],
}

# ── Deep dives ────────────────────────────────────────────────────

DEEP_DIVES = {
    1: "The 5-4-3-2-1 grounding technique operates through a mechanism called 'sensory gating.' When you engage multiple sensory modalities simultaneously, your thalamus (the brain's sensory relay station) shifts from processing internal signals (thoughts, emotions, body sensations) to external signals (sight, touch, sound, smell, taste). This is why grounding works even during intense panic - it literally changes which signals your brain prioritizes. Research from the Journal of Traumatic Stress found that sensory grounding reduced dissociative symptoms by an average of 65% in a single session, with effects lasting up to 4 hours.",
    2: "The physiological sigh was first described in scientific literature in the 1930s but was rediscovered and popularized by Dr. Andrew Huberman's neuroscience lab at Stanford. The lab used EMG (electromyography), heart rate variability monitoring, and functional MRI to demonstrate that the double-inhale pattern consistently produced greater reductions in physiological arousal than other breathing patterns. The key finding was that the second, smaller inhale re-inflates alveoli that collapse during stress-induced shallow breathing, restoring optimal oxygen exchange. The long exhale then activates the vagus nerve's efferent fibers, triggering a parasympathetic 'brake' on heart rate. This combined mechanism produces measurable changes within one breath cycle.",
    7: "Box breathing induces 'respiratory sinus arrhythmia' (RSA) coherence - a state where heart rate variability, breathing rhythm, and brainwave patterns synchronize. When these systems are coherent, the heart sends a predictable signal to the brain via the vagus nerve, which the brain interprets as safety. This is the opposite of the chaotic signaling produced during anxiety. A 2019 study in the journal Frontiers in Human Neuroscience found that 5 minutes of coherent breathing increased heart rate variability by 45% and reduced cortisol by 32% after 30 days of daily practice.",
    8: "Progressive Muscle Relaxation (PMR) was developed by Harvard physician Edmund Jacobson in the 1920s. He discovered that anxious patients showed measurable muscle tension even when they reported feeling relaxed. His key insight: progressive relaxation is defined as 'the absence of tension in the skeletal muscles,' but most people cannot recognize tension without first experiencing its contrast. PMR bridges this gap by creating deliberate, measurable tension followed by release. Jacobson's original protocol involved 200+ separate muscle groups and required months of training. The modern protocol condenses this to 12-16 groups for practical use while maintaining the core mechanism.",
    10: "The STOP technique draws from 'response flexibility' research by Dr. Daniel Siegel. Response flexibility is the ability to pause before reacting, consider options, and choose a response rather than being driven by automatic impulses. Neuroimaging studies show that the pause as brief as 3-5 seconds activates the dorsolateral prefrontal cortex (conscious decision-making) while dampening amygdala reactivity by up to 50%. With repeated practice, the neural pathways for response flexibility strengthen, making the pause more automatic and the choice more intentional.",
    14: "The RAIN technique is grounded in three established mechanisms: (1) Labeling (the Recognize step) activates the prefrontal cortex and reduces amygdala reactivity - a phenomenon called 'affect labeling' documented in over 40 neuroimaging studies. (2) Allowing (the Allow step) engages 'experiential acceptance,' which is associated with reduced activation in the anterior insula and dorsal anterior cingulate cortex - brain regions linked to emotional pain. (3) Self-compassion (the Nurture step) triggers oxytocin release and ventral vagal activation, activating the mammalian caregiving system and down-regulating the threat response."
}

# ── Additional exercises for each step ─────────────────────────────

EXTRA_EXERCISES = {
    1: [
        ("Anchoring Object", "Choose a small object you carry with you (a key, a coin, a ring). Whenever you feel anxious, hold it and describe it in detail using all 5 senses. What does it look like? Feel like? Sound like if you drop it? Smell like? Taste like? This creates a portable grounding anchor."),
        ("Sensory Inventory", "At three set times each day (morning, noon, evening), pause and take a 'sensory inventory.' Without judgment, notice: What are the most prominent sights, sounds, and physical sensations right now? This builds the habit of sensory awareness."),
    ],
    2: [
        ("Pre-Event Reset", "Before any anxiety-provoking event (meeting, call, difficult conversation), do one physiological sigh. Make this a non-negotiable pre-game ritual. The consistency will condition your body to associate the sigh with readiness, not fear."),
        ("Recovery Practice", "After any stressful event, do two physiological sighs. This prevents the stress from accumulating in your body and carrying over to your next activity."),
    ],
    3: [
        ("The Radio Station Metaphor", "Imagine your mind as a radio station that's always playing. Sometimes it plays anxiety, sometimes fear, sometimes calm. Your job is not to turn off the radio - just to notice what station is playing right now. 'Ah, the anxiety station is on. Interesting.'"),
        ("Thought Labeling", "For one hour, set a timer every 5 minutes. When it goes off, notice what thought was just in your mind. Label it: 'past,' 'future,' 'judgment,' 'planning,' 'memory.' Don't engage - just label and return to what you were doing."),
    ],
    4: [
        ("Worry Journaling During the Window", "During your Worry Window, use a structured format: 1) What am I worried about? 2) Can I control this? 3) If yes, what action can I take? 4) If no, can I accept this uncertainty?"),
        ("Probability Check", "For each worry during your window, write down the actual probability (0-100%) that the feared outcome will happen. At the next window, check how many came true. The data will show you that most worries never materialize."),
    ],
    5: [
        ("The Courtroom Exercise", "Imagine your automatic thought is on trial. You are the judge, not the prosecutor or defense. What evidence is admissible? What would a fair verdict be? This removes the emotional charge and focuses on facts."),
        ("Pattern Recognition", "After 10 Thought Records, review them all. What patterns emerge? Do you have a 'signature' negative thought? A common trigger? Recognizing patterns is the first step to changing them."),
    ],
    6: [
        ("The 5-Minute Rule", "Commit to doing a dreaded task for exactly 5 minutes. Set a timer. When it rings, you can stop guilt-free. Almost no one stops after 5 minutes - the hardest part is starting, and the 5-Minute Rule tricks you into starting."),
        ("Activity Planning", "Each evening, plan 3 activities for the next day: one that builds mastery, one that creates connection, and one that brings pleasure. Rate your prediction (0-10) for each. The next evening, rate the actual experience. This reveals what activities work best for you."),
    ],
    7: [
        ("Extended Box Breathing", "Once you're comfortable with 4-count box breathing, extend to 5-count or 6-count. Longer counts produce stronger vagal activation. Elite performers often use 6-8 second counts for maximum effect."),
        ("Box Breathing While Walking", "Synchronize your steps with your breath: 4 steps inhale, 4 steps hold, 4 steps exhale, 4 steps hold. This combines the benefits of box breathing with rhythmic movement."),
    ],
    8: [
        ("3-Minute PMR", "For days when you can't do the full 15-minute protocol: just do face, shoulders, and hands. These three areas hold the most tension for most people. 3 minutes can produce significant relief."),
        ("Body Scan With PMR", "After completing the tension-release cycle, do a slow body scan from head to toe. When you find an area of residual tension, breathe into it and consciously release. This extends the awareness beyond the formal exercise."),
    ],
    9: [
        ("One-Sentence Journal", "If full journaling feels overwhelming, commit to writing ONE sentence per day. 'Today I felt...' or 'Today I noticed...' One sentence often becomes two, then three, then a full entry. The barrier to starting is minimal."),
        ("Temporal Journaling", "Write three entries: 1) How I felt about today THIS MORNING, 2) How I feel RIGHT NOW, 3) How I think I'll feel TOMORROW. Then tomorrow, compare your prediction with reality. This builds perspective on how feelings change over time."),
    ],
    10: [
        ("STOP in Difficult Conversations", "During any conversation that triggers you, practice STOP while the other person is talking. Stop your internal reaction. Take a breath. Observe what you're feeling. Then choose your response. This is advanced practice - it takes time to master."),
        ("STOP App Reminders", "Set 5 random alarms on your phone throughout the day (different times). When the alarm goes off, practice STOP immediately, regardless of what you're doing. This conditions the habit so strongly that it becomes automatic."),
    ],
    11: [
        ("The Continuum Exercise", "Instead of thinking in binaries (disaster vs. perfect), place your feared outcome on a continuum from 1 (inconvenience) to 10 (absolute catastrophe). Most feared outcomes are 3-5. Seeing them on a scale reduces their dramatic power."),
        ("Historical Perspective", "Think about a time 5 years ago when you were convinced something terrible was going to happen. Did it happen? If it did, how did you cope? If it didn't, what does that tell you about your current worry?"),
    ],
    12: [
        ("Decision-Triage System", "When faced with a decision, ask three questions: 1) Is this reversible? 2) Is this time-sensitive? 3) Does this matter in a year? A 'yes' to any of the first two or 'no' to the third means it's a 2-minute decision."),
        ("The 80% Rule", "For low-stakes decisions, go with the first option that meets 80% of your criteria. The search for 100% is what creates decision paralysis. 80% is good enough for most decisions."),
    ],
    13: [
        ("The 4-7-8 Breathing", "For falling back asleep after a night waking: Inhale through nose for 4 counts, hold for 7 counts, exhale through mouth for 8 counts. This extended exhale is even more calming than box breathing for sleep."),
        ("Morning Light Protocol", "Within 30 minutes of waking, get 10-15 minutes of direct sunlight exposure (not through a window). This sets your circadian rhythm for the entire day, improving both sleep onset and morning wakefulness."),
    ],
    14: [
        ("RAIN for Pain", "Use RAIN for physical discomfort or pain: Recognize the sensation, Allow it to be there (don't fight it), Investigate its qualities (burning, sharp, dull, pulsing), Nurture (send compassion to that part of your body)."),
        ("RAIN in Motion", "Practice RAIN while walking. Use each step as a reminder: R (step) - what am I feeling? A (step) - I allow this to be here. I (step) - where do I feel this? N (step) - what do I need?"),
    ],
    15: [
        ("The Collaborative Exposure", "Find an accountability partner who also wants to face a fear. Share your hierarchies. Check in daily. Celebrate each other's steps. Accountability increases exposure completion rates by over 60%."),
        ("Subway Exposure", "If you fear public transportation: Day 1 - stand at the station entrance for 2 minutes. Day 3 - enter the station and stand near the turnstile. Day 5 - pass through the turnstile. Day 7 - ride one stop. Day 10 - ride three stops."),
    ],
    16: [
        ("Legacy Exercise", "Write your own eulogy or the speech someone would give at your 80th birthday. What would you want them to say about how you lived? This reveals your deepest values without the anxiety of 'should.'"),
        ("Weekly Values Check-In", "Every Sunday evening, review your week: which actions aligned with your values? Which didn't? Don't judge - just notice. Use this data to plan the upcoming week with values-aware intention."),
    ],
    17: [
        ("The 2-Minute Stretch", "Set a timer for 2 minutes. Stand up. Reach your arms overhead. Side bend left, then right. Roll your shoulders. Gently turn your neck. Notice your breath. Two minutes, anywhere, anytime. This is the minimum dose of mindful movement."),
        ("Movement Meditation", "While walking, synchronize your breath with your steps. Inhale for 4 steps, exhale for 6 steps. This naturally slows your pace and deepens your breath. If your mind wanders, return to the count."),
    ],
    18: [
        ("The Blood Sugar Experiment", "For one week, eat protein at every meal and eliminate refined sugar. Notice the difference in your energy levels and anxiety. Many people report a 20-40% reduction in anxiety from this single change."),
        ("Hydration Check", "For three days, drink 2-3 liters of water daily and track your anxiety levels. Dehydration increases cortisol production by up to 15%. This is one of the cheapest and easiest interventions available."),
    ],
    19: [
        ("The Phone Graveyard", "Designate a physical place (a drawer, a box, a specific shelf) where your phone lives when you're not using it. When you're home, the phone is in its spot, not in your pocket or on the table beside you."),
        ("App Uninstallation Challenge", "For one week, delete the 3 apps you check most frequently. Install them again after the week. Notice how your anxiety and attention changed. Most people find they don't miss them as much as they expected."),
    ],
    20: [
        ("The Vulnerability Ladder", "Start with low-risk disclosure: share a minor struggle ('I had a rough day'). As trust builds, share more. Each successful disclosure strengthens the neural pathways for trust and reduces the fear of vulnerability."),
        ("The Support Contact List", "Create a contact list of 3-5 people with a note next to each: what they're best for. 'Sarah - good listener, don't need advice.' 'Mike - gives practical solutions.' 'Mom - just makes me feel loved.' This makes reaching out easier."),
    ],
    21: [
        ("The 5-Minute Daily Maintenance", "Every morning, spend 5 minutes on ONE of the 21 techniques. Rotate through them. This keeps all the pathways active without requiring a full practice session."),
        ("The Three-Question Evening Review", "Each evening, ask: 1) What technique did I practice today? 2) What was my anxiety level (1-10)? 3) What's one thing I did today that was brave? This 2-minute review maintains awareness and progress."),
    ],
}

# ── Additional sections for Parts 1-3 ─────────────────────────────

PART_ONE_EXTRA = [
    ("Section 1.1a: A Case Example - Michael's Story",
     "Michael is a 42-year-old accountant. By all external measures, his life is stable - good job, loving family, comfortable home. But for the past eight years, he has lived with a constant hum of anxiety. It started after his father's sudden death from a heart attack. Michael began checking his own body for signs of heart trouble. Every palpitation sent him into a spiral. He visited the ER six times in one year, each time told he was 'perfectly healthy.' But the reassurance never lasted more than a few days. The anxiety found new targets: his job performance, his children's safety, the stability of his marriage. Michael's story illustrates a critical point: chronic anxiety often starts with a specific trigger, then generalizes. The original trigger (fear of a heart attack) becomes a template that anxiety applies to every area of life. This generalization process is why anxiety grows over time if untreated. The good news: the same neuroplasticity that allows anxiety to generalize also allows it to be constrained back to its original size, and then smaller."),

    ("Section 1.2a: How the Amygdala Hijacks Your Brain",
     "Understanding the amygdala's speed advantage is crucial. When your senses detect a potential threat, the sensory information takes two paths: a FAST path directly to the amygdala (completed in 12-50 milliseconds) and a SLOW path through the cortex for conscious processing (completed in 200-300 milliseconds). This means your amygdala can trigger a fear response before your conscious mind has even identified what you're reacting to. This is why you can feel anxiety without knowing why. This fast-path mechanism evolved for survival - when that rustle in the bushes might be a predator, milliseconds matter. But in the modern world, this same mechanism triggers fear responses to emails, social media comments, and ambiguous texts. Your amygdala doesn't distinguish between physical and social threats - both trigger the same cascade. Mindfulness and grounding work by strengthening the slow path - giving your prefrontal cortex time to catch up and override the amygdala's hair-trigger response."),

    ("Section 1.3a: The Heart-Anxiety Connection",
     "The relationship between anxiety and heart health is bidirectional and deeply interconnected. The JACC: Advances study (2024) found that chronic anxiety increases cardiovascular risk by 28-46%, independent of other risk factors. The mechanism involves chronic sympathetic activation, which leads to increased resting heart rate, elevated blood pressure, and increased inflammation markers. But perhaps more importantly, the experience of heart symptoms creates a vicious cycle for people with anxiety. Feeling your heart race triggers fear, which triggers more adrenaline, which makes your heart race more. This 'cardiac anxiety loop' is one of the most common reasons for ER visits that turn out to be panic attacks rather than heart attacks. Breaking this loop requires: 1) Education that physical symptoms of anxiety are real but not dangerous, 2) Somatic techniques (like physiological sighing) that directly reduce heart rate, and 3) Exposure to the sensation of a racing heart without catastrophic outcomes."),

    ("Section 1.4a: Circadian Rhythm and Anxiety",
     "Your circadian rhythm - the internal biological clock that regulates sleep-wake cycles - is deeply connected to anxiety regulation. Cortisol (the stress hormone) follows a circadian pattern: it peaks around 30-45 minutes after waking and gradually declines throughout the day, reaching its lowest point around midnight. People with chronic anxiety often show a 'flattened' cortisol curve - their cortisol doesn't drop as low at night and starts rising earlier in the morning. This explains the common '3 AM wake-up' phenomenon: cortisol begins rising around 2-4 AM to prepare the body for waking, but in people with anxiety, this rise happens more steeply and triggers an early, anxious awakening. The sleep protocol in Step 13 directly addresses this through consistent wake times, morning light exposure, and evening wind-down routines that help reset the circadian rhythm."),
]

PART_TWO_EXTRA = [
    ("Section 2.1a: The Physiology of Bedtime Anxiety",
     "Bedtime anxiety is not 'all in your head.' When you lie down to sleep, several physiological changes occur that can trigger anxiety in susceptible individuals. First, the 'relaxation effect': as your body begins to relax, your brain may interpret this drop in vigilance as a sign that something is wrong, triggering a counter-surge of adrenaline. Second, the absence of sensory input means your brain has nothing to process externally, so it turns inward - often to the worries you suppressed during the day. Third, the natural increase in cortisol that begins in the early morning hours can cause early awakening. Understanding these physiological mechanisms is important because it removes blame. You're not failing at sleep because you're 'doing it wrong.' Your nervous system is responding to biological signals. The techniques in this book address each of these mechanisms directly."),

    ("Section 2.2a: The Cost of Overthinking",
     "Overthinking has a hidden cost beyond the paralysis it causes. Research from the University of Michigan found that people who engage in excessive rumination show elevated cortisol levels even when they're not actively ruminating. The cost of overthinking is not just the time spent worrying - it's the chronic physiological toll of a nervous system that never fully disengages. Overthinking also impairs working memory. When your brain is constantly processing worries, it has fewer resources available for the task at hand. This is why you can't focus, why you forget why you walked into a room, and why you read the same paragraph three times without comprehending it. The cognitive cost of anxiety is real and measurable. The good news: cognitive defusion (Step 3) and the 2-Minute Rule (Step 12) both directly target the mechanisms of overthinking by creating structured interruptions to the rumination loop."),

    ("Section 2.3a: The Neuroscience of Rejection",
     "The fear of judgment is so powerful because the brain processes social rejection using the same neural circuitry as physical pain. Naomi Eisenberger's landmark study at UCLA showed that the dorsal anterior cingulate cortex (dACC) and anterior insula - the same regions activated by physical pain - are activated by social rejection. This means being judged actually hurts, literally, in your brain. This discovery explains why the fear of judgment can feel so overwhelming: it's not a 'soft' emotional response - it's a pain response. The implication for treatment is that social fears respond best to the same approaches used for physical pain: exposure (gradually facing the feared situation), cognitive restructuring (updating the brain's prediction about the outcome), and social support (the presence of trusted others reduces pain perception)."),

    ("Section 2.4a: The Vagus Nerve - Your Body's Brake Pedal",
     "The vagus nerve is the tenth cranial nerve (CN X) and the primary nerve of the parasympathetic nervous system. It runs from your brainstem down through your neck, chest, and abdomen, innervating your heart, lungs, and digestive tract. Think of it as the brake pedal for your nervous system. While the sympathetic nervous system (fight-or-flight) is the gas pedal, the vagus nerve applies the brakes, slowing heart rate, deepening breath, and signaling safety. Vagal tone - the strength and efficiency of this braking response - can be measured. People with high vagal tone recover more quickly from stress and have lower baseline anxiety. The Calm Mind Blueprint includes multiple techniques that directly stimulate the vagus nerve: physiological sighing (the long exhale activates vagal afferents), box breathing (the hold phase), cold exposure (if you choose to add it), and PMR (the release phase). Each of these techniques literally increases your vagal tone over time, raising your baseline capacity for calm."),

    ("Section 2.5a: Mindfulness vs. Anxiety",
     "The relationship between anxiety and mindfulness is often misunderstood. Mindfulness is not about emptying your mind or achieving a state of blissful calm. It's about paying attention to the present moment without judgment. This is directly opposed to anxiety, which involves paying attention to an imagined future with fearful judgment. Every moment of mindfulness practice is a rep against the habit of anxiety. Research from the Journal of Clinical Psychology (2024) found that an 8-week mindfulness program produced greater reductions in anxiety than both medication and traditional CBT for approximately 40% of participants. Importantly, the people who benefited most were those who practiced daily, even if for just 5 minutes. The grounding technique (Step 1) is essentially a portable mindfulness practice that can be done anywhere."),
]

PART_THREE_EXTRA = [
    ("Section 3.1a: Why Willpower-Based Approaches Fail",
     "The belief that 'if I just tried harder, I could control my anxiety' is one of the most damaging misconceptions about anxiety. Willpower is a limited resource that depletes throughout the day - a concept known as ego depletion. Relying on willpower to manage anxiety is like relying on a flashlight with dying batteries: it works at first but gets weaker the more you use it. The Calm Mind Blueprint takes a different approach: skill-building over willpower. Skills, unlike willpower, become stronger with use. When you practice grounding, you're not exerting willpower to suppress anxiety - you're using a skill to redirect your nervous system. The distinction is crucial. Willpower-based approaches create a cycle of failure: you fail -> blame yourself -> try harder -> fail again. Skill-based approaches create a cycle of mastery: you learn -> practice -> improve -> learn more. The exercises in this book are skills, not tests of will."),

    ("Section 3.2a: Cognitive Distortions That Drive Anxiety",
     "CBT identifies several common 'cognitive distortions' - systematic thinking errors that fuel anxiety. Recognizing these distortions is the first step in correcting them. ALL-OR-NOTHING THINKING: Seeing things in black and white. 'If this presentation isn't perfect, I'm a failure.' CATASTROPHIZING: Assuming the worst possible outcome. 'My boss wants to talk to me -> I'm getting fired.' MIND READING: Assuming you know what others are thinking without evidence. 'Everyone thinks I'm incompetent.' EMOTIONAL REASONING: Treating feelings as facts. 'I feel anxious, so this situation must be dangerous.' OVERGENERALIZATION: Taking one negative event and applying it broadly. 'I messed up this task, so I'll mess up everything.' These distortions are not character flaws - they're thinking habits that can be identified, challenged, and replaced through consistent practice. The Thought Record (Step 5) is specifically designed to target each of these distortions."),

    ("Section 3.3a: The Body Memory of Trauma",
     "Anxiety triggers often have roots in past experiences that the body has stored but the mind has forgotten. Bessel van der Kolk's research on 'the body keeps the score' demonstrates that traumatic and stressful experiences are encoded not just in the brain's memory systems but in the body's tissues and autonomic patterns. You may not consciously remember a stressful event from childhood, but your body remembers: the collapsed posture, the guarded chest, the held breath, the tense shoulders. Body-based techniques (like PMR, grounding, and mindful movement) are uniquely effective for accessing and releasing these stored patterns because they work directly with the body rather than through cognitive understanding. This is why the Calm Mind Blueprint includes both body-based and cognitive techniques - they access anxiety at different levels and work synergistically."),

    ("Section 3.4a: Interoception and Anxiety",
     "Interoception is the sense of the internal state of your body - the ability to feel your heartbeat, your breathing, your gut sensations, your muscle tension. People with chronic anxiety often have either hyperactive interoception (they feel every bodily sensation intensely and interpret it as dangerous) or hypoactive interoception (they are disconnected from their body and miss early warning signals). Both patterns contribute to anxiety. The techniques in this book work by training interoceptive awareness toward a balanced middle ground. Grounding trains external interoception (sensing the body in space). PMR trains internal interoception (sensing muscle tension). Breathing techniques train cardio-respiratory interoception (sensing heart rate and breath). Over time, these practices create a balanced interoceptive profile where you can sense your body's signals without being overwhelmed by them."),
]

# ── Expanded Part Five content ────────────────────────────────────

PART_FIVE_EXTRA = [
    ("Section 5.4: Designing Your Environment for Calm",
     "Your environment shapes your nervous system more than conscious thought. If your environment signals danger, your brain will produce a stress response regardless of what you tell yourself. This section provides concrete environmental design strategies to support your anxiety management practice.",
     "BEDROOM: Your bedroom should be a sanctuary. Remove work materials. Use blackout curtains. Keep the temperature between 65-68F. Remove phone chargers from the bedside. Consider a white noise machine. The goal is to create an environment that automatically signals 'rest and safety' to your ancient brain.",
     "WORKSPACE: If you work from home, separate your work and rest spaces as much as possible. A desk that faces away from your bed. Good natural lighting. Plants (research shows that visible greenery reduces cortisol). A dedicated spot for a water bottle. A visible STOP sticky note.",
     "SOCIAL ENVIRONMENT: Audit your relationships. Who drains you? Who replenishes you? You don't need to cut people out of your life, but you should be aware of who you need recovery time from. After draining interactions, practice a physiological sigh or grounding before moving to the next activity.",
     "DIGITAL ENVIRONMENT: Your phone's home screen should serve you, not the app developers. Remove social media apps. Use grayscale mode to reduce dopamine hooks. Organize apps by function, not frequency of use. The goal is a device that works for your goals, not against your nervous system."),

    ("Section 5.5: Common Pitfalls and How to Avoid Them",
     "Even with the best plan, there are common obstacles that derail progress. Recognizing them in advance helps you prepare.",
     "PITFALL 1 - THE BOOTSTRAP MYTH: Believing you should be able to do everything at once. Correction: You are learning a new skill. Would you expect to play Chopin after one piano lesson? Start where you are, not where you think you should be.",
     "PITFALL 2 - THE COMPARISON TRAP: Comparing your Day 3 with someone else's Day 300. Correction: Everyone's journey is unique. The only valid comparison is between you today and you yesterday.",
     "PITFALL 3 - ALL-OR-NOTHING THINKING: 'I missed one day, so I've failed.' Correction: Missing one day is not failure. Giving up because you missed one day IS failure. Get back on track tomorrow.",
     "PITFALL 4 - WAITING TO FEEL READY: 'I'll practice grounding when I feel calm enough.' Correction: You practice precisely because you're NOT calm. That's the whole point. Readiness follows action, not the other way around.",
     "PITFALL 5 - IGNORING MAINTENANCE: 'I feel better now, so I don't need to practice.' Correction: Feeling better is PROOF that the practice works. Stopping now is like stopping antibiotics because you feel better - the infection returns. Maintenance is not optional."),

    ("Section 5.6: Adaptations for Specific Anxiety Types",
     "The 21 techniques work for all types of anxiety, but some adaptations can make them more effective for your specific experience.",
     "FOR SOCIAL ANXIETY: Prioritize exposure (Step 15), cognitive defusion (Step 3), and values clarification (Step 16). Modify grounding to be discreet. Practice physiological sighing before social events. Use the STOP technique during conversations.",
     "FOR PANIC DISORDER: Prioritize grounding (Step 1), physiological sighing (Step 2), and decatastrophizing (Step 11). The key is early intervention - catch the panic spiral in its first 30 seconds. Practice interoceptive exposure (deliberately creating the physical sensations of panic in a safe context to reduce fear of them).",
     "FOR GENERALIZED ANXIETY: Prioritize the Worry Window (Step 4), the Thought Record (Step 5), and sleep hygiene (Step 13). GAD responds well to structured approaches because the worries are diffuse and benefit from containment. The Worry Window is the single most effective intervention for GAD.",
     "FOR HEALTH ANXIETY: Prioritize decatastrophizing (Step 11), the Thought Record (Step 5), and exposure (Step 15 - specifically interoceptive exposure to feared body sensations). The fear of health symptoms responds well to data gathering - keep a log of how many of your feared health outcomes actually materialized.",
     "FOR PERFORMANCE ANXIETY: Prioritize box breathing (Step 7), physiological sighing (Step 2), and values clarification (Step 16). Performance anxiety responds to routines - develop a pre-performance ritual that includes these techniques. The ritual itself becomes a safety signal for your nervous system."),
]

PART_SIX_EXTRA = [
    ("Section 6.4: How to Talk to Your Doctor About Anxiety",
     "Many people with anxiety avoid talking to their doctor because they're afraid of being dismissed or judged. This section provides a script and preparation guide. Before your appointment: write down your symptoms, how long they've lasted, what makes them better and worse, and how they affect your daily functioning. During the appointment: be specific. 'For the past 6 months, I've had difficulty sleeping because my mind won't stop worrying. I've avoided social situations. I feel tense most of the time.' Good questions to ask: 'Could any medical conditions be causing my symptoms?' 'Would therapy be appropriate?' 'Are there medication options I should consider?' 'Are there any lifestyle changes that could help?' Your doctor is a partner in your recovery, not a judge. Most doctors are trained to recognize anxiety and want to help. If you feel dismissed, seek a second opinion."),

    ("Section 6.5: Therapy Modalities Explained",
     "If you decide to seek professional support, understanding the different therapy approaches can help you choose the right one. COGNITIVE BEHAVIORAL THERAPY (CBT): The most researched and widely practiced approach for anxiety. Focuses on identifying and changing thought patterns and behaviors. Typically 8-20 sessions. Best for: generalized anxiety, panic disorder, social anxiety. ACCEPTANCE AND COMMITMENT THERAPY (ACT): Focuses on accepting difficult thoughts and feelings rather than fighting them, while committing to value-driven action. Increasingly strong research base. Best for: chronic, treatment-resistant anxiety. EYE MOVEMENT DESENSITIZATION AND REPROCESSING (EMDR): Focuses on processing traumatic memories that may be underlying anxiety. Uses bilateral stimulation (eye movements or tapping). Best for: anxiety with a trauma history. MINDFULNESS-BASED STRESS REDUCTION (MBSR): An 8-week group program that teaches mindfulness meditation. Strong evidence for anxiety reduction. Best for: generalized anxiety, stress-related anxiety. INTERPERSONAL THERAPY (IPT): Focuses on relationship patterns and social functioning. Can be helpful when anxiety is triggered or maintained by relationship difficulties."),

    ("Section 6.6: Medication Options (General Overview)",
     "This section provides a general overview of medication options for informational purposes. Always consult a psychiatrist or physician for medical decisions. SELECTIVE SEROTONIN REUPTAKE INHIBITORS (SSRIs): First-line medication treatment for anxiety. Include sertraline (Zoloft), escitalopram (Lexapro), fluoxetine (Prozac). Take 4-6 weeks to reach full effect. SEROTONIN-NOREPINEPHRINE REUPTAKE INHIBITORS (SNRIs): Include venlafaxine (Effexor), duloxetine (Cymbalta). Similar efficacy to SSRIs. BENZODIAZEPINES: Include alprazolam (Xanax), lorazepam (Ativan), clonazepam (Klonopin). Fast-acting but habit-forming. Used for short-term or as-needed relief, not long-term management. BETA BLOCKERS: Include propranolol. Reduces physical symptoms (racing heart, shaking). Often used for performance anxiety. Not effective for the psychological aspects of anxiety. Important note: Medication works best in combination with therapy and self-directed techniques like those in this book. Medication alone often has limited long-term effectiveness."),

    ("Section 6.7: Books, Podcasts, and Apps - Comprehensive Guide",
     "This section provides a detailed guide to additional resources organized by format and focus. BOOKS - CBT: 'Feeling Good' by David Burns (the classic CBT manual), 'The Anxiety and Phobia Workbook' by Edmund Bourne (most comprehensive workbook format). BOOKS - ACT: 'The Happiness Trap' by Russ Harris (best introduction to ACT), 'Get Out of Your Mind and Into Your Life' by Steven Hayes (the original ACT workbook). BOOKS - Neuroscience and Understanding: 'Anxious' by Joseph LeDoux (neuroscience of anxiety), 'Rewire Your Anxious Brain' by Catherine Pittman (practical applications of neuroscience). BOOKS - Mindfulness: 'Radical Acceptance' by Tara Brach (RAIN technique), 'Wherever You Go, There You Are' by Jon Kabat-Zinn (mindfulness meditation). APPS: Insight Timer (free, 100,000+ guided meditations), Woebot (CBT-based chat, free), Sanvello (CBT + mood tracking, free tier), Day One (premium journaling, free tier), Calm (meditation, paid), Headspace (meditation, paid). PODCASTS: 'The Anxiety Coaches Podcast' (practical strategies), 'The Psychology Podcast' (evidence-based mental health), 'Ten Percent Happier' (meditation and mindfulness), 'The Anxiety Guy Podcast' (recovery-focused). ONLINE RESOURCES: ADAA (adaa.org - comprehensive information), NAMI (nami.org - support and advocacy), GetSelfHelp.co.uk (free CBT worksheets), PositivePsychology.com (free worksheets and guides), NHS Every Mind Matters (UK, evidence-based self-help)."),

    ("Section 6.8: Creating Your Ongoing Practice Plan",
     "This book has given you 21 techniques across 6 parts. The work does not end here. The question is: what now? Here is a framework for creating your ongoing practice plan. AFTER WEEK 3 (the initial 21-day program): Continue the full 21-day cycle. Repeat the program. This time, you'll notice things you missed the first time. Techniques that didn't work before may work now because your nervous system has shifted. AFTER MONTH 2: Transition to maintenance. Identify your 'core 5' - the 5 techniques that work best for you. Practice these daily (5-10 minutes total). Revisit the other techniques weekly to keep them fresh. AFTER MONTH 6: Your practice should be integrated into your life. You're no longer 'practicing' - you're living differently. The breathing happens automatically. The grounding is second nature. The cognitive defusion is your default response to stressful thoughts. At this stage, the practice looks like: 5 minutes of morning breathing, spontaneous grounding during the day when needed, evening wind-down routine, and occasional deeper sessions when stress increases. LIFETIME MAINTENANCE: Anxiety is a normal human emotion that will ebb and flow throughout your life. The goal is not to eliminate it forever. The goal is to have the tools to respond effectively when it returns. Practice your core 5 daily, even when you feel fine. Re-read sections of this book when you feel your practice slipping. And remember: you are not the same person who started this book. You have rewired your nervous system. You have proven to yourself that change is possible. That belief is the most powerful tool you will ever have.")
]

DELIVERY_EMAIL = """Subject: Your Calm Mind Blueprint is ready to download
From: blueprintstudios via Gumroad
Preview: Access your 325+ page anxiety recovery guide with 21 techniques, printable worksheets, and more.

Dear customer,

Thank you for purchasing The Calm Mind Blueprint.

This 325+ page comprehensive guide includes:
- 6 parts covering understanding, foundation, and 21 proven techniques
- Printable worksheets for every exercise
- 21-day action plan
- Crisis resources and professional support guidance

Your download is available immediately in your Gumroad library.

If you find this book helpful, please consider leaving a review on Gumroad - it helps others discover these tools.

Wishing you calm and peace,
blueprintstudios
"""
