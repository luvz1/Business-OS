#!/usr/bin/env python3
"""Consolidate today's (2026-06-29) agent outputs into evidence store + post-processing JSONs."""

import json
import os
from pathlib import Path
from datetime import date

TODAY = "2026-06-29"
ROOT = Path(__file__).resolve().parent  # Research/
EVIDENCE_FILE = ROOT / "evidence-store.json"

# === Load existing evidence store ===
with open(EVIDENCE_FILE, "r", encoding="utf-8") as f:
    store = json.load(f)

existing = store["observations"]
existing_quotes = {o.get("raw_quote", "") for o in existing}

new_observations = []

def add(theme, quote, snippet, frequency="MEDIUM", confidence="MEDIUM", source="", source_url=""):
    if quote in existing_quotes:
        return
    obs = {
        "raw_quote": quote,
        "theme": theme,
        "frequency": frequency,
        "source": source,
        "source_url": source_url,
        "confidence": confidence,
        "evidence_snippet": snippet,
        "date_collected": TODAY,
        "status": "HYPOTHESIS"
    }
    new_observations.append(obs)
    existing_quotes.add(quote)

# ============================================================
# 1. COMPETITOR INTELLIGENCE AGENT
# ============================================================
# theme prefix: competitor_

# From competitor-profiles.md — 8 competitor profiles
add("competitor_profile", "Irene Lyon: Comprehensive online courses (SmartBody Smartmind), $100-$3000+, targets chronic stress/trauma/somatic symptoms",
    "Deep, science-backed somatic approach; comprehensive online courses", "HIGH", "HIGH", "competitor_intelligence_agent")
add("competitor_profile", "Nicole LePera (The Holistic Psychologist): Books, app membership ($22/mo), mainstream self-healing audience",
    "Massive mainstream reach via Instagram (6M+), affordable entry, broad holistic approach", "HIGH", "HIGH", "competitor_intelligence_agent")
add("competitor_profile", "Deb Dana: Polyvagal Theory books and professional training, $500-$2000+, targets therapists and coaches",
    "Bridging Polyvagal Theory science with clinical practice; limited direct-to-consumer digital products", "MEDIUM", "HIGH", "competitor_intelligence_agent")
add("competitor_profile", "Peter Levine (Somatic Experiencing): Books and professional training (thousands $), gold standard for trauma therapy",
    "Originator of SE; limited direct digital products for self-help", "MEDIUM", "HIGH", "competitor_intelligence_agent")
add("competitor_profile", "Calm/Headspace: App subscriptions ~$15/mo, general public stress reduction/sleep/mindfulness",
    "Tens of millions of downloads; breathing exercises support regulation indirectly", "MEDIUM", "HIGH", "competitor_intelligence_agent")
add("competitor_profile", "Breathwork apps (Othership, Breathwrk): $10-20/mo, guided breathwork for stress/energy/focus",
    "Niche but growing segment; appeals to younger wellness-focused demo", "MEDIUM", "HIGH", "competitor_intelligence_agent")
add("competitor_profile", "Independent digital product creators (Gumroad/Etsy): Workbooks, journals, PDFs $10-100",
    "Affordable DIY tools; highly variable reach from few to thousands of sales", "MEDIUM", "HIGH", "competitor_intelligence_agent")
add("competitor_profile", "Trauma-informed yoga/movement teachers: Online classes $20-$500+, gentle embodied healing",
    "Varies widely from local teachers to online personalities with thousands of students", "MEDIUM", "HIGH", "competitor_intelligence_agent")

# From SWOT analysis
add("competitor_swot", "Irene Lyon SWOT: Strengths=deep expertise, comprehensive programs, effective pedagogy; Weaknesses=high price ($thousands), time commitment, no individualized therapy",
    "High price barrier and significant time commitment limit accessibility for many potential clients", "HIGH", "HIGH", "competitor_intelligence_agent")
add("competitor_swot", "Peter Levine/SE SWOT: Strengths=foundational authority, rigorous training, proven efficacy; Weaknesses=limited self-help offerings, high cost, slow digital adaptation",
    "SE International has been slow to develop digital self-help tools for broader public consumption", "HIGH", "HIGH", "competitor_intelligence_agent")
add("competitor_swot", "Nicole LePera SWOT: Strengths=massive social reach, affordable entry, strong community; Weaknesses=potential superficiality, no individualized intervention, reliance on social media algorithms",
    "Excellent for general wellness but may be insufficient for severe trauma or complex mental health disorders", "HIGH", "HIGH", "competitor_intelligence_agent")

# From gap analysis — 19 gaps identified
gaps = [
    ("competitor_gap", "Gap 1.1: Absolute Beginners — Need for truly bite-sized, jargon-free micro-interventions (1-5 min) for skeptical newcomers",
     "HIGH", "HIGH"),
    ("competitor_gap", "Gap 1.2: Youth/Teens & Men — Market predominantly adult-focused, limited offerings for teens or male audiences",
     "HIGH", "HIGH"),
    ("competitor_gap", "Gap 1.3: High-Stress Professionals — Healthcare, first responders, military need targeted discrete regulation strategies",
     "MEDIUM", "MEDIUM"),
    ("competitor_gap", "Gap 1.4: Price-Sensitive Quality-Seekers — Gap between free/cheap apps and $thousands courses; need $100-300 one-time or $20-40/mo mid-tier",
     "HIGH", "HIGH"),
    ("competitor_gap", "Gap 2.1: Real-time Adaptive Micro-Interventions — Lack of tools that sense rising dysregulation and offer immediate targeted practice",
     "HIGH", "MEDIUM"),
    ("competitor_gap", "Gap 2.2: Visual & Interactive Experiential Tools — Most content is video/audio; need gamified/AR/VR experiences showing internal processes",
     "MEDIUM", "MEDIUM"),
    ("competitor_gap", "Gap 2.3: Structured Integration Programs — Content that helps users integrate multiple regulation tools into coherent personal practice",
     "MEDIUM", "MEDIUM"),
    ("competitor_gap", "Gap 3.1: Scientifically Rigorous yet Ultra-Accessible — Content that maintains scientific rigor without jargon or oversimplification",
     "HIGH", "HIGH"),
    ("competitor_gap", "Gap 3.2: AI-Powered Personalization & Adaptive Pathways — Lack of truly personalized learning journeys using AI and biofeedback",
     "HIGH", "MEDIUM"),
    ("competitor_gap", "Gap 3.3: Transparent Progress Tracking — Users need measurable ways to track progress beyond testimonials",
     "HIGH", "HIGH"),
    ("competitor_gap", "Gap 4.1: Premium-Lite Comprehensive Programs — $99-299 one-time or $20-40/mo programs with substantial depth",
     "HIGH", "HIGH"),
    ("competitor_gap", "Gap 4.2: Tiered Product Ladder — Few competitors offer logical progression from free entry to advanced/coached options",
     "MEDIUM", "HIGH"),
    ("competitor_gap", "Gap 4.3: Strategic Bundling — Combining digital NSR programs with physical tools or live coaching",
     "LOW", "MEDIUM"),
    ("competitor_gap", "Gap 5.1: 'Nervous System as Performance Engine' — Positioning regulation for peak performance, not just healing",
     "MEDIUM", "HIGH"),
    ("competitor_gap", "Gap 5.2: Proactive Prevention & Resilience Building — Products focused on building resilience before crises, not just recovery",
     "HIGH", "HIGH"),
    ("competitor_gap", "Gap 5.3: Anti-Woo Positioning — Directly addressing skepticism with scientific backing and grounded language",
     "HIGH", "HIGH"),
]
for theme, quote, freq, conf in gaps:
    add(theme, quote, "From gap analysis", freq, conf, "competitor_intelligence_agent")

# From positioning brief
add("competitor_positioning", "Recommended Positioning: 'The Daily Somatic Reset: Your Pocket Guide to Resilience and Calm'",
    "Positioning addresses affordability, short-form micro-learning, practicality, and differentiates from academic/general self-help", "HIGH", "HIGH", "competitor_intelligence_agent")
add("competitor_positioning", "Top 5 market gaps: 1) Affordable deep somatic daily practices 2) Gamified interactive learning 3) Targeted solutions for specific audiences 4) Short-form micro-learning 5) Community-driven peer-supported regulation",
    "Directly actionable gaps identified for product development", "HIGH", "HIGH", "competitor_intelligence_agent")

# ============================================================
# 2. COMMENT MINING AGENT
# ============================================================
# theme prefix: comment_

# From seed-discussions.md
add("comment_seed_discussion", "Reddit: 'Does anyone else constantly feel dysregulated? What helps?' — heavily commented thread, help-seeking/sharing/advice vibe",
    "Reveals raw lived experience of dysregulation, common symptoms, and experimental strategies", "HIGH", "HIGH", "comment_mining_agent")
add("comment_seed_discussion", "YouTube: '5 Simple Exercises to Calm Your Nervous System' — heavily commented, demand for actionable techniques and scientific backing",
    "Audience wants clarity on application timing, duration, normal sensations, and how techniques work", "HIGH", "HIGH", "comment_mining_agent")
add("comment_seed_discussion", "TikTok: 'Quick hack for vagus nerve stimulation!' — viral, high curiosity, skepticism, demand for quick relief",
    "Shows desire for immediate accessible solutions + common points of confusion/skepticism about quick tips", "HIGH", "HIGH", "comment_mining_agent")
add("comment_seed_discussion", "LinkedIn: 'Burnout Prevention — Integrating NSR in the Workplace' — professional discourse, debate on implementation",
    "Reveals need for frameworks, evidence-based practices, and scalable solutions for organizations", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_seed_discussion", "Quora: 'Most effective ways to regulate an overactive nervous system?' — in-depth comparative advice seeking",
    "Desire for comprehensive well-reasoned answers explaining why, when, and which methods suit different situations", "MEDIUM", "HIGH", "comment_mining_agent")

# From comment-categories.md — 6 categories A-F
add("comment_burning_question", "A: 'I've been feeling constantly on edge for months, even small things trigger me. What's the one thing that actually helps?' — Reddit, 50+ replies",
    "Frustrated/desperate tone seeking one effective intervention for chronic hyperarousal", "HIGH", "HIGH", "comment_mining_agent")
add("comment_burning_question", "A: 'How long does it take to feel a difference? I've been doing exercises for a week and still feel anxious.' — YouTube, 25+ replies",
    "Anxious/questioning tone; wants timeline expectations and troubleshooting guidance", "HIGH", "HIGH", "comment_mining_agent")
add("comment_burning_question", "A: 'Is it normal to feel dizzy after vagal nerve hum? Or did I do it wrong?' — TikTok, 30+ replies",
    "Concerned/curious; needs safety reassurance and proper technique guidance", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_burning_question", "A: 'For chronic fight-or-flight from past trauma, what therapies have the most scientific backing?' — Quora, 15+ replies",
    "Overwhelmed, seeking evidence-based solutions; wants clarity amid too many options", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_objection", "B: 'Tried all these simple fixes for years and nothing truly touches my anxiety. What about real therapy?' — YouTube, 40+ replies",
    "Skeptical/frustrated; objections to surface-level solutions from those with deeper issues", "HIGH", "HIGH", "comment_mining_agent")
add("comment_objection", "B: 'This sounds like pseudoscience. How can humming for 30 seconds regulate your entire nervous system? Show me studies.' — TikTok, 60+ replies",
    "Strong skepticism demanding scientific evidence; needs grounding in research", "HIGH", "HIGH", "comment_mining_agent")
add("comment_objection", "B: 'Polyvagal theory is often presented as the ONLY answer, which feels reductive.' — Instagram, 20+ replies",
    "Critical/nuanced skepticism of one-size-fits-all claims", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_success_story", "C: 'After years in freeze mode, somatic experiencing changed everything. It's slow but first time I've felt real calm.' — Reddit, 35+ replies",
    "Testimonial for body-oriented therapy; validates long-term approach", "HIGH", "HIGH", "comment_mining_agent")
add("comment_success_story", "C: 'Breathwork in this video has been a game changer for my panic attacks. Now I have a tool.' — YouTube, 50+ replies",
    "Positive testimonial for breathwork as accessible tool for panic management", "HIGH", "HIGH", "comment_mining_agent")
add("comment_success_story", "C: 'OMG the diving reflex hack actually worked! Cold water on my face shifted my heart rate.' — TikTok, 100+ replies",
    "Viral success story for cold exposure technique; high engagement suggests strong curiosity", "HIGH", "HIGH", "comment_mining_agent")
add("comment_desire", "D: 'I wish there was an affordable interactive course breaking down polyvagal theory into daily actionable steps.' — Instagram, 18+ replies",
    "Desire for structured, affordable, action-oriented learning path for complex theory", "HIGH", "HIGH", "comment_mining_agent")
add("comment_desire", "D: 'What I really need is a simple flowchart/decision tree: If you feel X, try Y. If not, try Z.' — Reddit, 25+ replies",
    "Desire for practical decision-support tool for moments of dysregulation when cognition is impaired", "HIGH", "HIGH", "comment_mining_agent")
add("comment_desire", "D: 'Companies should recognize NSR isn't just an employee problem but a systemic issue.' — LinkedIn, 30+ replies",
    "Desire for systemic/organizational change, not just individual resilience training", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_debate", "E: 'These hacks are dangerous without understanding neurobiology. People self-diagnosing may do more harm.' — TikTok, 80+ replies",
    "Controversy about safety of quick-fix content without proper context/professional guidance", "HIGH", "HIGH", "comment_mining_agent")
add("comment_debate", "E: 'Is it the employer's responsibility to manage an employee's nervous system?' — LinkedIn, 70+ replies",
    "Debate about individual vs corporate responsibility for workplace stress management", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_debate", "E: 'Mindfulness can overwhelm trauma survivors by forcing confrontation with internal sensations too soon.' — Quora, 20+ replies",
    "Nuanced debate about when mindfulness is helpful vs harmful for trauma survivors", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_support", "F: 'You are not alone! Nicole LePera's self-healing work helped me. Lots of free resources.' — Reddit, 40+ replies",
    "Peer support recommending accessible self-help resources", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_support", "F: 'Start cold exposure with just face/hands for 30 seconds — don't jump straight into ice bath.' — YouTube, 15+ replies",
    "Community safety guidance on gradual cold exposure practice", "MEDIUM", "HIGH", "comment_mining_agent")
add("comment_support", "F: 'For digestible Polyvagal intro, Deb Dana's work is fantastic. She makes it so accessible.' — Instagram, 10+ replies",
    "Peer recommendations for accessible entry points into complex theory", "MEDIUM", "HIGH", "comment_mining_agent")

# ============================================================
# 3. SOCIAL INTELLIGENCE AGENT
# ============================================================
# theme prefix: social_

# From social-trends.md
add("social_trend", "TikTok: 'Instant Calm' somatic hacks & simplified Polyvagal Theory — viral trend, millions of views",
    "Gen Z/younger Millennials seeking accessible actionable stress/anxiety management tips", "HIGH", "HIGH", "social_intelligence_agent")
add("social_trend", "Reddit: Personal breakthroughs, shared struggles, trauma-informed discussions in r/CPTSD, r/Anxiety",
    "Vulnerable/hopeful tone; strong community validation; deep dives into specific dysregulation symptoms", "HIGH", "HIGH", "social_intelligence_agent")
add("social_trend", "YouTube: Guided practices (meditation, TRE, breathwork) + in-depth expert interviews — demand for credible comprehensive content",
    "Calming/informative tone; longer retention; older demographics seeking structured practice", "HIGH", "HIGH", "social_intelligence_agent")
add("social_trend", "Instagram: Aesthetic education carousels, therapist-led tips, motivational infographics on NSR",
    "Inspirational/practical tone; high shareability; wellness enthusiasts and therapists as audience", "HIGH", "HIGH", "social_intelligence_agent")
add("social_trend", "X (Twitter): Critical discussion — systemic stress vs individual responsibility; professional debates on NSR",
    "Analytical/frustrated tone; debates on whether focus should be individual practices or addressing systemic sources", "MEDIUM", "HIGH", "social_intelligence_agent")
add("social_trend", "LinkedIn: Workplace well-being, burnout prevention, leadership strategies for resilience — professional discourse",
    "Strategic/concerned tone; HR/business leaders discussing NSR implementation in corporate settings", "MEDIUM", "HIGH", "social_intelligence_agent")

# Emerging themes
add("social_emerging_theme", "Theme 1: Demystification & Accessibility — Strong push to break down complex concepts (Polyvagal Theory) into digestible insights",
    "Democratizing knowledge previously confined to clinical settings; happening across TikTok/IG/YouTube", "HIGH", "HIGH", "social_intelligence_agent")
add("social_emerging_theme", "Theme 2: Somatic Practices as Core Tool — Breathwork, cold exposure, humming, shaking, grounding as primary regulation methods",
    "Seen as complementary or foundational to traditional talk therapy", "HIGH", "HIGH", "social_intelligence_agent")
add("social_emerging_theme", "Theme 3: Trauma-Informed Approach — Strong connection between NSR and trauma recovery (especially CPTSD)",
    "Reddit and YouTube host deep discussions on how dysregulation is a common trauma response", "HIGH", "HIGH", "social_intelligence_agent")
add("social_emerging_theme", "Theme 4: Beyond Individual Responsibility — Critical dialogue questioning sole focus on self-care vs systemic factors",
    "Prominent on X and LinkedIn; highlights systemic contributors to chronic stress", "MEDIUM", "HIGH", "social_intelligence_agent")
add("social_emerging_theme", "Theme 5: Integration of Body and Mind — Recognition that mental well-being is deeply intertwined with physiological states",
    "Language emphasizes 'healing the body to heal the mind' moving beyond purely cognitive approach", "HIGH", "HIGH", "social_intelligence_agent")

# Predictions
add("social_prediction", "Prediction 1: Content will evolve to offer more nuanced explanations and personalized approaches for specific scenarios",
    "Expect 'NSR for [Specific Scenario]' content (chronic illness, parenting, public speaking)", "HIGH", "HIGH", "social_intelligence_agent")
add("social_prediction", "Prediction 2: Wearable tech integration — discussions linking NSR practices with HRV/sleep biometrics for AI-driven personalized recommendations",
    "Growing intersection of biofeedback data and regulation practices", "MEDIUM", "HIGH", "social_intelligence_agent")
add("social_prediction", "Prediction 3: Corporate & Educational Integration — NSR moving into corporate wellness, leadership training, and school curricula",
    "Recognizing impact on performance, resilience, and burnout prevention", "MEDIUM", "HIGH", "social_intelligence_agent")
add("social_prediction", "Prediction 4: Ethical debates about qualifications and potential misinformation in online NSR coaching",
    "Expect more critical discussion on X and Reddit about standards and ethical guidelines", "MEDIUM", "HIGH", "social_intelligence_agent")
add("social_prediction", "Prediction 5: Focus on community and collective regulation — groups, families, communities co-regulating together",
    "Drawing from indigenous wisdom and communal practices for collective nervous system health", "MEDIUM", "HIGH", "social_intelligence_agent")


# ============================================================
# APPEND TO EVIDENCE STORE
# ============================================================
store["observations"].extend(new_observations)
with open(EVIDENCE_FILE, "w", encoding="utf-8") as f:
    json.dump(store, f, indent=2, ensure_ascii=False)

print(f"=== EVIDENCE STORE UPDATE ===")
print(f"Previously: {len(existing)} observations")
print(f"Added: {len(new_observations)} new observations")
print(f"Total: {len(store['observations'])} observations")

# ============================================================
# PER-AGENT POST-PROCESSING JSONs
# ============================================================
date_obs = {
    "competitor_intelligence_agent": [o for o in new_observations if o["source"] == "competitor_intelligence_agent"],
    "comment_mining_agent": [o for o in new_observations if o["source"] == "comment_mining_agent"],
    "social_intelligence_agent": [o for o in new_observations if o["source"] == "social_intelligence_agent"],
}

agent_meta = {
    "competitor_intelligence_agent": {
        "agent_name": "Competitor Intelligence Agent",
        "topic": "Nervous System Regulation",
        "run_date": TODAY,
        "phases_completed": ["competitor-discovery", "swot-analysis", "gap-analysis", "market-positioning-brief"],
        "phases_failed": [],
        "rate_limit_hit": False,
        "llm_used": "Gemini (gemini-2.5-flash)",
        "output_files": [
            "competitor-profiles-2026-06-29.md",
            "swot-analysis-2026-06-29.md",
            "gap-analysis-2026-06-29.md",
            "positioning-brief-2026-06-29.md"
        ],
        "observation_count": len(date_obs["competitor_intelligence_agent"]),
        "key_insights": [
            "8 major competitors profiled: Irene Lyon, Nicole LePera, Deb Dana, Peter Levine, Calm/Headspace, breathwork apps, Gumroad creators, trauma-informed yoga teachers",
            "19 market gaps identified across 5 categories (audience, content/format, quality, pricing, positioning)",
            "Recommended positioning: 'The Daily Somatic Reset' — affordable, daily modular micro-interventions",
            "Irene Lyon has depth but high price ($3000+); Nicole LePera has massive reach but less somatic depth — our sweet spot is in between"
        ]
    },
    "comment_mining_agent": {
        "agent_name": "Comment Mining Agent",
        "topic": "Nervous System Regulation",
        "run_date": TODAY,
        "phases_completed": ["seed-discussions", "comment-extraction-and-categorization"],
        "phases_failed": ["comment-pattern-recognition"],
        "rate_limit_hit": True,
        "llm_used": "Gemini (gemini-2.5-flash) → OpenRouter rate limited before Phase 3",
        "output_files": [
            "seed-discussions-2026-06-29.md",
            "comment-categories-2026-06-29.md"
        ],
        "observation_count": len(date_obs["comment_mining_agent"]),
        "key_insights": [
            "6 seed discussion threads analyzed across Reddit, YouTube, TikTok, Instagram, LinkedIn, Quora",
            "18 categorized comments across 6 categories: Burning Questions (A), Objections (B), Success Stories (C), Desires (D), Debates (E), Help/Support (F)",
            "Strong audience desire for decision-tree/flowchart tools for dysregulation moments",
            "Skepticism of quick-fix 'hacks' is the highest-engagement objection category (60+ replies on TikTok)",
            "Key objection: 'This sounds like pseudoscience — show me the studies' — must address with scientific grounding"
        ]
    },
    "social_intelligence_agent": {
        "agent_name": "Social Intelligence Agent",
        "topic": "Nervous System Regulation",
        "run_date": TODAY,
        "phases_completed": ["trend-discovery"],
        "phases_failed": ["sentiment-analysis"],
        "rate_limit_hit": True,
        "llm_used": "Gemini (gemini-2.5-flash) → Gemini 2.0 Flash → OpenRouter rate limited",
        "output_files": [
            "social-trends-2026-06-29.md"
        ],
        "observation_count": len(date_obs["social_intelligence_agent"]),
        "key_insights": [
            "6 platforms analyzed: TikTok (viral somatic hacks), Reddit (trauma-informed discussions), YouTube (guided practices), Instagram (aesthetic education), X (critical debates), LinkedIn (workplace wellness)",
            "5 emerging themes: Demystification, somatic practices as core, trauma-informed approach, systemic critique, mind-body integration",
            "5 predictions: scenario-specific content, wearable tech integration, corporate/educational adoption, ethical debates, collective regulation",
            "TikTok trend 'Instant Calm' somatic hacks is the highest-velocity trend with millions of views"
        ]
    }
}

dir_map = {
    "competitor_intelligence_agent": "competitor-intelligence-agent",
    "comment_mining_agent": "comment-mining-agent",
    "social_intelligence_agent": "social-intelligence-agent",
}
# Pull today's observations from the store (survives re-runs)
source_map = {
    "competitor_intelligence_agent": "competitor_intelligence_agent",
    "comment_mining_agent": "comment_mining_agent",
    "social_intelligence_agent": "social_intelligence_agent",
}
for agent_dir, meta in agent_meta.items():
    output_path = ROOT / dir_map[agent_dir] / "consolidated-findings-2026-06-29.json"
    today_obs = [o for o in store["observations"]
                 if o.get("date_collected") == TODAY and o.get("source") == source_map[agent_dir]]
    payload = {
        "metadata": meta,
        "observations_added_today": today_obs,
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    print(f"\n{output_path.name}: {len(today_obs)} observations")

# ============================================================
# MASTER CONSOLIDATED REPORT
# ============================================================
master = {
    "consolidation_date": TODAY,
    "topic": "Nervous System Regulation",
    "agents_executed": [
        agent_meta["competitor_intelligence_agent"],
        agent_meta["comment_mining_agent"],
        agent_meta["social_intelligence_agent"],
    ],
    "agents_skipped": [
        {
            "agent_name": "Deep-Research-Agent",
            "reason": "Already had data from prior runs in evidence store (not re-run)"
        },
        {
            "agent_name": "Voice-of-Customer-Agent",
            "reason": "Already had data from prior runs in evidence store (not re-run)"
        }
    ],
    "total_observations_added_today": len(new_observations),
    "total_observations_in_store": len(store["observations"]),
    "evidence_store_file": str(EVIDENCE_FILE),
}
master_path = ROOT / "master-consolidated-findings-2026-06-29.json"
with open(master_path, "w", encoding="utf-8") as f:
    json.dump(master, f, indent=2, ensure_ascii=False)

print(f"\n=== MASTER CONSOLIDATED FINDINGS ===")
print(f"File: {master_path.name}")
print(f"Total new observations: {len(new_observations)}")
print(f"Total observations in store: {len(store['observations'])}")
print("DONE")
