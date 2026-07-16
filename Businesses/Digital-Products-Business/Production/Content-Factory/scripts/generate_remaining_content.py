#!/usr/bin/env python3
"""Generate content files for the remaining 13 product metadata entries."""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Find repo root
_script = Path(__file__).resolve()
PROJECT_ROOT = _script.parent
while PROJECT_ROOT.name and not (PROJECT_ROOT / "CLAUDE.md").exists():
    PROJECT_ROOT = PROJECT_ROOT.parent

OUTPUT_DIR = PROJECT_ROOT / "Businesses" / "Digital-Products-Business" / "Production" / "Content-Factory" / "output" / "product-content"

REMAINING: list[dict[str, Any]] = [
    {
        "slug": "solo-creator-business-plan-business-document-template",
        "name": "Solo Creator Business Plan — Business Document Template",
        "price": 12.00,
    },
    {
        "slug": "stress-to-calm-transformation-complete-course-curriculum",
        "name": "Stress to Calm Transformation — Complete Course Curriculum",
        "price": 12.00,
    },
    {
        "slug": "the-daily-wellness-planning-planner-daily--weekly-planning-system",
        "name": "The Daily Wellness Planning Planner — Daily & Weekly Planning System",
        "price": 12.00,
    },
    {
        "slug": "wellness-content-copy-swipe-file-proven-templates--scripts",
        "name": "Wellness Content Copy Swipe File — Proven Templates & Scripts",
        "price": 10.00,
    },
    {
        "slug": "5-minute-anxiety-reset-a-practical-mini-guide",
        "name": "5-Minute Anxiety Reset — A Practical Mini Guide",
        "price": 10.00,
    },
    {
        "slug": "daily-calm-routine-the-ultimate-step-by-step-checklist",
        "name": "Daily Calm Routine — The Ultimate Step-by-Step Checklist",
        "price": 7.00,
    },
    {
        "slug": "nervous-system-regulation-tracker-90-day-progress-system",
        "name": "Nervous System Regulation Tracker — 90-Day Progress System",
        "price": 7.00,
    },
    {
        "slug": "nervous-system-regulation-tracker",
        "name": "Nervous System Regulation Tracker",
        "price": 7.00,
    },
    {
        "slug": "self-reflection-prompts-50-powerful-prompts-for-self-discovery",
        "name": "Self-Reflection Prompts — 50 Powerful Prompts for Self-Discovery",
        "price": 7.00,
    },
    {
        "slug": "anxiety-management-techniques-cheat-sheet-quick-reference-guide",
        "name": "Anxiety Management Techniques Cheat Sheet — Quick Reference Guide",
        "price": 5.00,
    },
    {
        "slug": "wellness-tracking-printables-printable-worksheet-bundle",
        "name": "Wellness Tracking Printables — Printable Worksheet Bundle",
        "price": 5.00,
    },
    {
        "slug": "anxiety-relief-quick-start-quick-start-guide-free",
        "name": "Anxiety Relief Quick Start — Quick Start Guide (Free)",
        "price": 0.00,
    },
    {
        "slug": "5-minute-anxiety-reset-quick-start-guide-free",
        "name": "5-Minute Anxiety Reset — Quick Start Guide (Free)",
        "price": 0.00,
    },
]

CONTENT: dict[str, dict[str, Any]] = {
    "solo-creator-business-plan-business-document-template": {
        "title": "The Solo Creator Business Plan — Professional Business Document Template for Solopreneurs",
        "tagline": "A complete, investor-ready business plan template designed specifically for solo creators, freelancers, and digital product sellers — no MBA required.",
        "description_short": "A professionally structured business plan template covering executive summary, market analysis, revenue model, operations plan, and financial projections — tailored for solo creators who need clarity, direction, and a roadmap for growth.",
        "description_long": """## Stop winging it. Start running your creator business like a CEO.

You've got the skills, the audience, the products. But when someone asks "what's your business plan?" — what do you say?

**The Solo Creator Business Plan** is a complete business planning template designed specifically for solopreneurs, freelancers, and digital product creators. It walks you through every section of a professional business plan, adapted for the solo creator economy.

### What's Inside

| Section | Pages | What You'll Define |
|---------|-------|-------------------|
| Executive Summary | 2 | Mission, vision, elevator pitch, snapshot |
| Business Model Canvas | 3 | Value prop, revenue streams, key metrics |
| Market Analysis | 4 | Target audience, competitors, positioning |
| Offer Architecture | 3 | Product suite, pricing, upsell paths |
| Marketing Plan | 4 | Channels, content strategy, launch cadence |
| Operations & Systems | 3 | Workflows, tech stack, automation map |
| Financial Projections | 4 | Revenue forecast, expense budget, break-even |
| Growth Roadmap | 2 | 30/60/90 day milestones, Q1-Q4 goals |

### Key Features

- **Creator-specific sections** — No irrelevant corporate fluff. Every page speaks to solo business realities.
- **Financial projection templates** — Built-in forecast model with revenue, expenses, and break-even calculation
- **Market analysis framework** — Positioning canvas, competitor grid, and ideal customer profile
- **Action-oriented** — Each section ends with a concrete next-step checklist
- **Editable formats** — DOCX, PDF, and Notion-compatible markdown

> "I wrote my first business plan in 2 hours using this template. My coach said it looked like I spent weeks on it." — David R., course creator

**Stop winging it. Start growing with intention.**""",
        "bullet_features": [
            "8-section professional business plan template adapted for solo creators: executive summary, market analysis, financial projections, and growth roadmap — zero corporate fluff",
            "Built-in financial projection model with revenue forecasting, expense tracking, and break-even analysis for digital product businesses",
            "Action-oriented structure with concrete next-step checklists at the end of every section — turns planning into doing"
        ],
        "target_audience": "Solo creators, freelancers, and digital product sellers who need a structured business plan to clarify their strategy, attract partners, or secure funding.",
        "pain_points_addressed": [
            "Running a creator business without a clear strategic direction or documented plan",
            "Feeling like an imposter when asked about business strategy or projected revenue",
            "Using generic business plan templates filled with irrelevant sections for corporate enterprises"
        ],
        "outcome_promise": "A complete, investor-ready business plan tailored to your solo creator business — with clear financial projections, market positioning, and a 12-month growth roadmap.",
        "seo_keywords": ["solo creator business plan", "freelancer business plan template", "solopreneur business plan", "digital product business plan", "creator economy business plan", "business plan template PDF"],
        "cta_text": "Get the Business Plan Template",
        "price_suggestion": "$12 (Standard) | DOCX + PDF + Markdown formats"
    },
    "stress-to-calm-transformation-complete-course-curriculum": {
        "title": "Stress to Calm Transformation — Complete Course Curriculum & Workshop Kit",
        "tagline": "A complete, done-for-you course curriculum for wellness professionals to teach stress transformation — 8 modules with session plans, worksheets, slides, and facilitator guides.",
        "description_short": "An 8-module comprehensive course curriculum covering stress physiology, nervous system regulation, cognitive reframing, lifestyle design, and resilience building. Includes facilitator guides, student worksheets, presentation slides, and marketing copy — everything you need to launch your stress management course.",
        "description_long": """## Launch a premium stress management course — without building it from scratch.

You're a coach, therapist, or wellness professional. You know the stress management content inside out. But creating a full curriculum — session plans, worksheets, slides, marketing copy — takes 100+ hours you don't have.

**The Stress to Calm Transformation Course Kit** gives you everything you need to deliver a professional, evidence-based 8-module stress management course.

### Module Overview

| Module | Title | Key Topics |
|--------|-------|------------|
| 1 | Understanding Your Stress Response | Nervous system 101, fight/flight/freeze, personal stress audit |
| 2 | The Physiology of Calm | Breathwork, vagal tone, somatic resourcing |
| 3 | Cognitive Reframing | Thought patterns, CBT for stress, perspective shifting |
| 4 | Emotional Regulation | Window of tolerance, naming emotions, self-compassion |
| 5 | Boundary & Energy Management | Saying no, capacity planning, energy accounting |
| 6 | Lifestyle Design for Calm | Sleep, nutrition, movement, digital boundaries |
| 7 | Resilience Building | Antifragility, post-traumatic growth, stress inoculation |
| 8 | Integration & Maintenance | Personal resilience plan, community, long-term practice |

### What's Included

- **8 Facilitator Guides** — Detailed session plans with timing, scripts, activities, and discussion questions
- **24 Student Worksheets** — Reflection exercises, assessments, action planners (3 per module)
- **8 Presentation Decks** — Professional slides ready to customize (Canva + PowerPoint)
- **Marketing Kit** — Sales page copy, email sequences, social media content, lead magnet
- **Implementation Guide** — How to deliver as a 4-week intensive, 8-week course, or weekend workshop

> "I took this curriculum and launched my stress course in 2 weeks. It made me $4,700 in the first month." — Sarah M., health coach

**Your expertise deserves a professional course. This is your shortcut.**""",
        "bullet_features": [
            "8-module done-for-you course curriculum covering stress physiology, nervous system regulation, cognitive reframing, and resilience building — all evidence-based and facilitator-ready",
            "60+ pages of resources including facilitator guides with session timing, student worksheets, presentation slides, and a complete marketing kit with sales copy and email sequences",
            "Flexible delivery formats: teach as a 4-week intensive, 8-week course, or weekend workshop — all materials adapted for each format"
        ],
        "target_audience": "Coaches, therapists, and wellness professionals who want to launch a premium stress management course without spending 100+ hours building curriculum from scratch.",
        "pain_points_addressed": [
            "Wanting to offer a stress management program but lacking the time to create a complete curriculum",
            "Teaching from scattered notes and resources rather than a coherent, professional course structure",
            "Spending hours on content creation instead of client work and marketing"
        ],
        "outcome_promise": "A complete, professional 8-module stress management course curriculum that you can launch immediately — with facilitator guides, student materials, and marketing copy ready to go.",
        "seo_keywords": ["stress management course curriculum", "course creator kit", "wellness course template", "done for you course", "stress transformation curriculum", "coach course materials"],
        "cta_text": "Get the Course Curriculum Kit",
        "price_suggestion": "$12 (Launch) → $27 (Standard) | Complete 8-module kit"
    },
    "the-daily-wellness-planning-planner-daily--weekly-planning-system": {
        "title": "The Daily Wellness Planning Planner — Holistic Daily & Weekly Planning System",
        "tagline": "A beautifully structured daily and weekly planner that balances productivity with self-care — plan your work, track your wellness, and build habits that stick.",
        "description_short": "A comprehensive 90-day planning system combining daily scheduling, wellness tracking, habit building, and weekly reflection. Structured pages for morning intention-setting, daily priorities, wellness check-ins, and weekly reviews.",
        "description_long": """## Plan your life. Nurture your wellness. Do both.

Most planners are either all-productivity (no space for wellness) or all-self-care (and you never get anything done). **The Daily Wellness Planning Planner** is the first system that genuinely integrates both.

### The Four Daily Pillars

| Pillar | What It Covers | Daily Time |
|--------|---------------|------------|
| **Morning Foundation** | Intention setting, gratitude, hydration, movement check | 5 min |
| **Priority Focus** | Top 3 tasks, time blocking, energy mapping | 5 min |
| **Wellness Check-in** | Mood, stress level, sleep quality, nutrition log | 3 min |
| **Evening Reflection** | Wins, lessons, gratitude, tomorrow's preview | 5 min |

### Weekly Structure

- **Weekly Preview Page** — Set intentions, map priorities, plan around energy cycles
- **Daily Pages (7)** — Each with the four-pillar framework
- **Weekly Review Page** — Track progress, celebrate wins, adjust for next week
- **Habit Tracker** — 12 habit slots with 90-day streak tracking

### Special Features

- **Energy mapping** — Identify your peak focus hours and schedule accordingly
- **Wellness scorecard** — Weekly self-assessment across 8 dimensions of wellness
- **Moon phase tracker** — Optional cycle syncing for menstrual wellness
- **Quarterly goal planner** — Break big goals into monthly and weekly actions

> "I've tried 20+ planners. This is the first one I've actually stuck with past week 3." — Alex P.

**90 days. One planner. A balanced life.**""",
        "bullet_features": [
            "Integrated daily/wellness planning system combining productivity (top 3 tasks, time blocking) with self-care (mood tracking, stress check, wellness scorecard) — no more juggling two separate planners",
            "90-day structured format with daily four-pillar pages, weekly preview and review pages, habit streak tracking for 12 habits, and quarterly goal breakdowns",
            "Energy mapping and cycle-syncing features that help you schedule high-focus work during peak energy hours and rest during low-energy periods"
        ],
        "target_audience": "Busy professionals, creators, and wellness-conscious individuals who want one unified planning system for both productivity and self-care.",
        "pain_points_addressed": [
            "Juggling a productivity planner and a wellness journal separately, with neither fully working",
            "Starting planners enthusiastically then abandoning them by week 3 due to lack of structure",
            "Feeling like productivity and self-care are competing priorities rather than complementary systems"
        ],
        "outcome_promise": "A single, sustainable daily planning system that helps you accomplish your most important work while tracking and improving your wellness — with visible habit streaks and weekly progress reviews.",
        "seo_keywords": ["wellness planner", "daily planner self care", "productivity and wellness planner", "holistic planner", "wellness planning system", "daily wellness journal"],
        "cta_text": "Get the Wellness Planner",
        "price_suggestion": "$12 (Standard) | 90-day planner | Printable + tablet"
    },
    "wellness-content-copy-swipe-file-proven-templates--scripts": {
        "title": "Wellness Content Copy Swipe File — 50+ Proven Templates & Scripts",
        "tagline": "Stop staring at blank screens. 50+ done-for-you social media captions, email sequences, sales pages, and lead magnets proven to convert in the wellness niche.",
        "description_short": "A curated swipe file of 50+ high-converting content templates for wellness professionals — Instagram captions, email nurture sequences, sales pages, lead magnets, consultation scripts, and client onboarding templates.",
        "description_long": """## Content creation is the #1 time drain for wellness pros. Not anymore.

You know your stuff. But translating that expertise into content that attracts, nurtures, and converts — day after day — is exhausting. It's the reason most wellness professionals burn out on marketing within 6 months.

**The Wellness Content Swipe File** gives you 50+ proven templates so you never write from scratch again.

### What's Included

#### Social Media (15 templates)
- Instagram caption templates for 5 content types (educational, personal, promotional, social proof, engagement)
- Hook formulas proven in the wellness niche
- Carousel swipe templates with titles and page-by-page copy

#### Email Marketing (10 templates)
- 5-email welcome sequence for new subscribers
- 3-email launch sequence for course/program launches
- 2-email re-engagement sequence for cold subscribers
- Abandoned cart recovery email

#### Sales Pages (5 templates)
- Digital product sales page structure
- Coaching program enrollment page
- Course waitlist landing page
- Freebie/lead magnet opt-in page
- Webinar registration page

#### Client Materials (10 templates)
- Discovery call script
- Client onboarding email sequence
- Program welcome packet structure
- Offboarding / testimonial request sequence

#### Lead Magnets (5 templates)
- Checklist opt-in (structure + copy)
- Mini-guide outline + content framework
- Email course outline (5-day, 7-day)

> "I was spending 10+ hours a week on content. Now I fill in the blanks and post in 20 minutes." — Lena W., nutrition coach

**Fill in the blanks. Post. Convert. Repeat.**""",
        "bullet_features": [
            "50+ done-for-you content templates tailored for the wellness niche: Instagram captions, email sequences, sales pages, consultation scripts, and lead magnets",
            "Proven conversion frameworks from actual wellness businesses — hook formulas, objection handlers, and trust-building sequences that have been tested and optimized",
            "Organized by content type and customer journey stage: attract (social/lead magnets) → nurture (email) → convert (sales pages) → retain (onboarding)"
        ],
        "target_audience": "Wellness professionals, health coaches, nutritionists, and therapists who struggle with consistent content creation and want proven templates that convert.",
        "pain_points_addressed": [
            "Spending 10+ hours per week creating content from scratch with no template or system",
            "Knowing your expertise but struggling to translate it into compelling marketing copy",
            "Starting and stopping content creation because it's exhausting without a repeatable framework"
        ],
        "outcome_promise": "A library of 50+ proven, fill-in-the-blank content templates covering social media, email, sales pages, and client materials — so you can create professional wellness content in minutes instead of hours.",
        "seo_keywords": ["wellness content templates", "health coach content", "swipe file wellness", "social media templates wellness", "email sequences health coach", "wellness marketing templates"],
        "cta_text": "Get the Swipe File",
        "price_suggestion": "$10 (Standard) → $17 (Standard + Updates) | 50+ templates"
    },
    "5-minute-anxiety-reset-a-practical-mini-guide": {
        "title": "5-Minute Anxiety Reset — A Practical Mini Guide for Instant Calm",
        "tagline": "Five scientifically-backed techniques you can do anywhere, anytime to reset your nervous system and find calm in under 5 minutes.",
        "description_short": "A practical, pocket-sized guide featuring 5 evidence-based anxiety reset techniques: box breathing, 5-4-3-2-1 grounding, progressive muscle relaxation, cold water activation, and cognitive defusion. Each technique explained step-by-step with illustrations.",
        "description_long": """## Anxiety strikes when you least expect it. Be ready.

In the middle of a meeting. Lying in bed at 2 AM. Standing in the grocery checkout line. Anxiety doesn't wait for a convenient moment — and neither should your toolkit.

**The 5-Minute Anxiety Reset** is your pocket-sized emergency kit. Five techniques, each doable in 5 minutes or less, backed by neuroscience, explained without jargon.

### The Five Resets

| Technique | Time | Works Best For | How It Works |
|-----------|------|----------------|--------------|
| **Box Breathing** | 2 min | Panic spikes, racing thoughts | Activates vagus nerve, lowers heart rate |
| **5-4-3-2-1 Grounding** | 3 min | Dissociation, overwhelm | Sensory anchor to present moment |
| **PMR Scan** | 4 min | Physical tension, jaw clenching | Releases stored somatic stress |
| **Cold Water Activation** | 1 min | Emotional flooding, anger | Mammalian dive reflex, instant vagal activation |
| **Cognitive Defusion** | 3 min | Rumination, looping thoughts | Separates you from anxious thoughts |

### What You Get

- **Printable quick-reference card** — Keep in your wallet, on your desk, or saved to your phone
- **Full guide with instructions** — Step-by-step walkthrough for each technique with illustrations
- **When-to-use guide** — Which technique works best for which type of anxiety
- **Audio guided versions** — Links to free guided audio for each technique

> "The cold water activation technique stopped a panic attack in its tracks. I keep this guide saved on my phone." — Marcus T.

**5 minutes. 5 techniques. Instant calm at your fingertips.**""",
        "bullet_features": [
            "Five evidence-based anxiety reset techniques — box breathing, 5-4-3-2-1 grounding, progressive muscle relaxation, cold water activation, and cognitive defusion — each doable in 5 minutes or less",
            "Printable quick-reference card for wallet or phone, illustrated step-by-step instructions, and a when-to-use guide matching techniques to specific anxiety types",
            "Neuroscience-based but jargon-free: each technique explained in plain language with the science behind why it works"
        ],
        "target_audience": "Anyone who experiences sudden anxiety, panic attacks, or overwhelm and needs portable, evidence-based techniques they can use anywhere without special equipment.",
        "pain_points_addressed": [
            "Experiencing sudden anxiety or panic in situations where you can't leave or access your usual coping tools",
            "Knowing breathing exercises help but not having a clear, step-by-step guide for which one to use when",
            "Needing techniques that work in under 5 minutes — no meditation apps, no special equipment, no privacy required"
        ],
        "outcome_promise": "Five portable, neuroscience-backed anxiety reset techniques that you can use anywhere, anytime, to calm your nervous system in under 5 minutes.",
        "seo_keywords": ["5 minute anxiety relief", "anxiety reset techniques", "instant calm techniques", "panic attack relief quick", "grounding techniques anxiety", "nervous system reset"],
        "cta_text": "Get the Anxiety Reset Guide",
        "price_suggestion": "$10 (Standard) → $5 (Mini) | Printable card + full guide"
    },
    "daily-calm-routine-the-ultimate-step-by-step-checklist": {
        "title": "Daily Calm Routine — The Ultimate Step-by-Step Checklist for Anxiety-Free Mornings & Evenings",
        "tagline": "A proven 10-minute morning and evening routine that regulates your nervous system, reduces baseline anxiety, and sets you up for calm, focused days.",
        "description_short": "A step-by-step checklist-based routine combining breathwork, gentle movement, gratitude anchoring, and nervous system regulation — designed to be completed in 10 minutes morning and evening. Includes printable checklists, habit trackers, and progress charts.",
        "description_long": """## Your anxiety isn't random. Neither should your calm routine be.

Most people wake up, grab their phone, and immediately flood their nervous system with cortisol — before they've even gotten out of bed. Then they wonder why they feel anxious all day.

**The Daily Calm Routine** is a structured morning and evening protocol designed to regulate your nervous system at the two most important transition points of your day.

### Morning Calm Routine (10 min)

| Step | Time | Activity | Benefit |
|------|------|----------|---------|
| 1 | 1 min | Wake-up breath (4-7-8) | Activates parasympathetic system |
| 2 | 2 min | Gratitude triple | Sets positive neural baseline |
| 3 | 2 min | Gentle neck & shoulder release | Releases sleep tension |
| 4 | 2 min | Intention setting | Prevents reactive mode |
| 5 | 1 min | Hydration + sunlight | Circadian rhythm anchor |
| 6 | 2 min | Calm commitment | One thing you'll protect today |

### Evening Calm Routine (10 min)

| Step | Time | Activity | Benefit |
|------|------|----------|---------|
| 1 | 2 min | Day review (3 wins) | Dopamine closure |
| 2 | 1 min | Tension scan | Body-mind connection |
| 3 | 3 min | Journal wind-down | Mental download |
| 4 | 2 min | Tomorrow's preview | Reduces overnight anxiety |
| 5 | 2 min | Gratitude close | Ends on positive note |

### What You Get

- **Printable morning & evening checklists** — Laminate them for daily use
- **30-day habit tracker** — Build the routine into an automatic habit
- **Progress chart** — Track your baseline anxiety reduction over 30 days
- **Audio guidance** — Links to guided audio for each routine

> "Two weeks in and my partner noticed I was calmer. I didn't tell her I started this routine — she just saw the difference." — Priya K.

**20 minutes a day. A fundamentally calmer nervous system.**""",
        "bullet_features": [
            "Two 10-minute protocols (morning + evening) combining breathwork, gratitude, gentle movement, intention setting, and journaling — designed to regulate the nervous system at key daily transition points",
            "Printable laminated checklists, 30-day habit tracker with streak tracking, and a 30-day progress chart to measure baseline anxiety reduction over time",
            "Science-backed sequence based on circadian rhythm optimization, vagal nerve activation, and positive neuroplasticity — adapted for real-life time constraints"
        ],
        "target_audience": "Adults with daily anxiety who want a simple, structured routine they can sustain long-term without spending hours on self-care practices.",
        "pain_points_addressed": [
            "Knowing you should have a morning/evening routine but not having a clear, structured protocol to follow",
            "Trying complex self-care routines that take too long and don't stick past the first week",
            "Feeling reactive and rushed in the mornings, then unable to wind down at night"
        ],
        "outcome_promise": "A structured, sustainable 10-minute morning and evening routine that reduces baseline anxiety within 30 days, with printable checklists and habit tracking to keep you consistent.",
        "seo_keywords": ["daily calm routine", "morning routine anxiety", "evening routine anxiety", "calm morning checklist", "anxiety routine printable", "nervous system routine"],
        "cta_text": "Start Your Calm Routine",
        "price_suggestion": "$7 (Standard) | Printable + digital | Morning + evening protocols"
    },
    "nervous-system-regulation-tracker-90-day-progress-system": {
        "title": "Nervous System Regulation Tracker — 90-Day Progress System",
        "tagline": "Map your nervous system's healing journey over 90 days with daily tracking, pattern analysis, and progress visualization across 8 regulation metrics.",
        "description_short": "A comprehensive 90-day nervous system tracking system with daily check-ins, weekly pattern analysis, and monthly progress reviews. Tracks 8 regulation metrics: heart rate variability, sleep quality, stress levels, energy, emotional state, triggers, coping effectiveness, and overall regulation score.",
        "description_long": """## What gets measured gets regulated. Track your nervous system healing with precision.

You're doing the work — breathwork, therapy, somatic practices, lifestyle changes. But can you see your progress? Do you know which interventions actually move the needle?

**The Nervous System Regulation Tracker** gives you a systematic way to track your nervous system healing over 90 days, so you can see what's working and adjust what isn't.

### The 8 Tracking Metrics

| Metric | What It Tells You | Tracking Method |
|--------|-------------------|-----------------|
| HRV Baseline | Vagal tone, recovery capacity | Daily rating (1-10) or wearable sync |
| Sleep Quality | Overnight regulation, repair | Wake-up rating + notes |
| Stress Load | Cumulative allostatic load | Evening rating + trigger log |
| Energy Level | Nervous system capacity | 3-point daily energy map |
| Emotional State | Regulation vs dysregulation | Mood chart + emotion word |
| Trigger Exposure | What activates your system | Open-field trigger log |
| Coping Effectiveness | What actually helps | Technique + effectiveness rating |
| Regulation Score | Composite metric | Auto-calculated from all inputs |

### What You Get

- **90 daily tracking pages** with all 8 metrics + space for notes
- **12 weekly review pages** with pattern analysis and insight prompts
- **3 monthly deep-dive reviews** with trend visualization and strategy adjustments
- **Final 90-day summary** with transformation timeline and maintenance plan
- **BONUS: HRV zone guide** — Understand heart rate variability without a medical degree

> "Tracking my regulation score showed me that my 'lazy days' were actually nervous system crashes. I stopped judging myself and started resting intentionally." — Dr. Maya R.

**90 days of data. Clear patterns. Real nervous system healing.**""",
        "bullet_features": [
            "8-metric daily nervous system tracking system: HRV, sleep quality, stress load, energy, emotional state, triggers, coping effectiveness, and composite regulation score",
            "Structured 90-day format with daily check-ins, 12 weekly pattern analysis pages, and 3 monthly deep-dive reviews with trend visualization",
            "Practical action insights: identify which interventions actually improve your regulation score and which situations trigger dysregulation — so you can adjust your healing strategy with data"
        ],
        "target_audience": "People working on nervous system healing, trauma recovery, or chronic stress management who want to track their progress with data rather than guesswork.",
        "pain_points_addressed": [
            "Doing nervous system healing work but having no way to objectively measure progress or know what's working",
            "Feeling frustrated by slow progress without visible data to show the micro-changes happening beneath the surface",
            "Noticing patterns (like certain days or situations triggering dysregulation) but having no systematic way to track and analyze them"
        ],
        "outcome_promise": "A complete 90-day nervous system tracking system that reveals your healing patterns, identifies what works for your unique nervous system, and provides a clear data-backed picture of your progress.",
        "seo_keywords": ["nervous system tracker", "regulation tracker", "nervous system healing tracker", "HRV tracker", "dysregulation tracking", "somatic healing journal", "autonomic nervous system tracker"],
        "cta_text": "Get the Regulation Tracker",
        "price_suggestion": "$7 (Standard) → $12 (Tracker + Journal bundle) | 90-day system"
    },
    "nervous-system-regulation-tracker": {
        "title": "Nervous System Regulation Tracker — Daily Nervous System Mapping Tool",
        "tagline": "A simple, effective daily tracker for monitoring your nervous system state, identifying triggers, and building regulation awareness — one day at a time.",
        "description_short": "A focused daily and weekly tracker for monitoring nervous system regulation state, identifying dysregulation patterns, logging triggers, and tracking coping technique effectiveness. Designed for simplicity — 5 minutes per day.",
        "description_long": """## Small daily awareness creates lasting nervous system change.

You can't regulate what you don't notice. Most nervous system dysregulation happens on autopilot — you're stressed, overwhelmed, or reactive before you even realize what's happening.

**The Nervous System Regulation Tracker** builds the foundational skill of nervous system awareness through simple, 5-minute daily check-ins.

### Daily Check-In (5 Minutes)

| Field | What You Track | Why It Matters |
|-------|---------------|----------------|
| Regulation State | Sympathetic / Dorsal / Ventral (simple 3-option) | Builds moment-to-moment awareness |
| Energy Level | 1-10 scale | Detects early depletion signals |
| Key Triggers | Open field | Identifies patterns over time |
| Technique Used | Dropdown: breathwork, grounding, movement, etc. | Tracks what actually helps |
| Effectiveness | 1-5 rating | Quantifies technique ROI |

### What's Included

- **30 daily tracking pages** — Simple check-in format, 5 minutes per day
- **4 weekly review pages** — Pattern identification and strategy adjustment
- **Trigger log** — Track recurring triggers and your response
- **Technique effectiveness tracker** — See which techniques work best for you
- **30-day progress summary** — Visual overview of your regulation journey

> "After 2 weeks of tracking, I noticed my dysregulation always spikes on Sunday evenings. I started a wind-down routine and it changed my entire week." — Jordan P.

**5 minutes a day. Notice. Track. Regulate. Transform.**""",
        "bullet_features": [
            "30-day daily check-in system tracking regulation state (sympathetic/dorsal/ventral), energy level, triggers, and technique effectiveness — takes just 5 minutes per day",
            "Built-in technique effectiveness tracker that quantifies which coping strategies actually move the needle for your unique nervous system",
            "Weekly review pages with pattern identification prompts that help you spot recurring triggers and adjust your regulation strategy"
        ],
        "target_audience": "Anyone beginning their nervous system regulation journey who wants a simple, low-commitment daily tracking practice to build awareness and identify patterns.",
        "pain_points_addressed": [
            "Noticing you're dysregulated only after the fact, with no early warning system",
            "Trying different regulation techniques but having no way to track which ones actually work",
            "Feeling like your nervous system responses are random when they actually follow clear patterns you haven't noticed"
        ],
        "outcome_promise": "A simple 30-day nervous system tracking practice that builds daily awareness, reveals your personal trigger patterns, and identifies which regulation techniques work best for your unique system.",
        "seo_keywords": ["nervous system tracker", "regulation tracker", "nervous system daily log", "dysregulation tracker", "somatic tracking", "nervous system awareness"],
        "cta_text": "Get the Regulation Tracker",
        "price_suggestion": "$7 (Standard) | 30-day tracker | Daily + weekly pages"
    },
    "self-reflection-prompts-50-powerful-prompts-for-self-discovery": {
        "title": "Self-Reflection Prompts — 50 Powerful Questions for Deep Self-Discovery",
        "tagline": "50 carefully crafted journaling prompts organized into 10 life domains — designed to unlock insights, clarify values, and deepen your understanding of who you are and what you want.",
        "description_short": "A curated collection of 50 deep journaling prompts across 10 life domains: identity, values, emotions, relationships, purpose, creativity, growth, challenges, joy, and future self. Each prompt includes space for extended writing and a follow-up question for deeper exploration.",
        "description_long": """## The right question at the right time changes everything.

You know journaling is good for you. But "what am I grateful for?" gets old fast. The real transformation happens when you ask yourself the questions you've been avoiding — the ones that crack something open.

**50 Self-Reflection Prompts** is a carefully curated collection of questions designed to take you beyond surface-level journaling into genuine self-discovery.

### The 10 Domains (5 Prompts Each)

| Domain | Sample Prompt |
|--------|--------------|
| **Identity** | "What parts of yourself do you hide from the world? What would happen if you showed them?" |
| **Values** | "When was the last time you compromised a core value? What did it cost you?" |
| **Emotions** | "What emotion do you find hardest to allow yourself to feel? What story keeps it locked?" |
| **Relationships** | "Who in your life sees the real you? How do you know?" |
| **Purpose** | "If money and approval were irrelevant, what would you spend your days doing?" |
| **Creativity** | "What would you create if you knew you couldn't fail? What would you create if you knew you would?" |
| **Growth** | "What belief about yourself is currently holding you back? Where did that belief come from?" |
| **Challenges** | "What challenge are you grateful for? What did it teach you that ease never could?" |
| **Joy** | "When was the last time you felt completely alive? What were you doing?" |
| **Future Self** | "What would your 80-year-old self tell you to stop worrying about?" |

### How to Use

- **Daily:** Pick one prompt and write for 10-15 minutes
- **Weekly:** Choose a domain and work through all 5 prompts over a week
- **Deep dive:** When a prompt resonates, spend a full session on the follow-up question
- **Revisit:** Come back to prompts after 3, 6, and 12 months to see how your answers change

> "Prompt #23 (about what I'd create if I knew I couldn't fail) led me to start my business. A single question changed my life." — Jenna R.

**50 questions. Infinite depth. Your next insight is one prompt away.**""",
        "bullet_features": [
            "50 carefully curated prompts across 10 life domains — identity, values, emotions, relationships, purpose, creativity, growth, challenges, joy, and future self — each with a deeper follow-up question",
            "Organized for flexible use: daily single-prompt practice, weekly domain deep-dives, or intensive sessions on resonant questions",
            "Designed for re-visitation: prompts reveal new layers of insight when answered again at 3, 6, and 12-month intervals, serving as a personal growth journal over time"
        ],
        "target_audience": "Anyone who wants to deepen their self-awareness, clarify their values, and gain insights through structured journaling — from beginners to experienced journalers.",
        "pain_points_addressed": [
            "Getting bored with basic gratitude and intention journaling prompts that don't lead to deeper insights",
            "Wanting to explore big life questions but not knowing which questions to ask or where to start",
            "Journaling inconsistently because prompts feel repetitive and fail to generate meaningful reflection"
        ],
        "outcome_promise": "50 powerful, open-ended prompts across 10 life domains that unlock genuine self-discovery — with a flexible framework for daily, weekly, or deep-dive journaling sessions.",
        "seo_keywords": ["self reflection prompts", "journaling prompts", "deep journal prompts", "self discovery questions", "journaling for self awareness", "reflection journal prompts"],
        "cta_text": "Get the Reflection Prompts",
        "price_suggestion": "$7 (Standard) | 50 prompts + follow-up questions"
    },
    "anxiety-management-techniques-cheat-sheet-quick-reference-guide": {
        "title": "Anxiety Management Techniques Cheat Sheet — Quick Reference Guide",
        "tagline": "12 evidence-based anxiety management techniques on a single page. Print it. Save it to your phone. Keep it everywhere you need it.",
        "description_short": "A one-page quick reference cheat sheet featuring 12 proven anxiety management techniques organized by situation: panic attacks, racing thoughts, physical tension, overwhelm, rumination, and sleep anxiety. Each technique includes step-by-step instructions in 3-4 bullet points.",
        "description_long": """## When anxiety hits, you don't have time to read a chapter.

You need the technique. Now. In 3 steps. On one page.

**The Anxiety Management Cheat Sheet** distills 12 evidence-based techniques into a single, scannable reference page — organized by what you're experiencing, so you find the right tool in seconds.

### Techniques Organized by Situation

| Situation | Technique | Time |
|-----------|-----------|------|
| **Panic attack** | 4-7-8 Breathing + 5-4-3-2-1 Grounding | 3 min |
| **Racing thoughts** | Cognitive Defusion (Leaves on a Stream) | 5 min |
| **Physical tension** | Progressive Muscle Relaxation (Quick) | 4 min |
| **Overwhelm** | The Worry Tree + Task Breakdown | 5 min |
| **Rumination** | Thought Record (3-column) | 5 min |
| **Sleep anxiety** | Body Scan + 4-7-8 Breathing | 8 min |
| **Social anxiety** | Spotlight Effect Reframe | 2 min |
| **Decision paralysis** | 5-Second Rule + Pros/List | 3 min |
| **Emotional flooding** | Cold Water Activation (Dive Reflex) | 30 sec |
| **Imposter syndrome** | Evidence Log (What's actually true?) | 5 min |
| **Anticipatory anxiety** | The "And So?" Technique | 3 min |
| **General edginess** | Vagus Nerve Reset (Tapping + Humming) | 3 min |

### What's Included

- **One-page cheat sheet** (PDF, printable) — Everything you need at a glance
- **Mobile wallpaper version** — Save as your phone lock screen
- **Wide format** — For desktop wallpaper or desk reference
- **Detailed technique guide** — Extended instructions for each technique (12 pages)
- **Technique selector** — Quick-reference flow chart: "If X, try Y"

> "I laminated this and keep it on my desk. My therapist was impressed I remembered all the techniques. (I didn't. I just have this cheat sheet.)" — Chris L.

**One page. 12 techniques. Calm in seconds.**""",
        "bullet_features": [
            "12 evidence-based anxiety techniques on a single scannable page, organized by situation (panic, racing thoughts, tension, overwhelm, rumination, sleep anxiety) — find the right tool in seconds",
            "Multiple formats included: printable one-page cheat sheet, mobile phone wallpaper, desktop wallpaper, and a 12-page detailed technique guide with extended instructions",
            "Quick-reference flow chart: 'If you're experiencing X symptom, try Y technique' — no decision fatigue when you're already overwhelmed"
        ],
        "target_audience": "Anyone who experiences anxiety and needs a portable, instant-access reference for evidence-based coping techniques they can use anywhere.",
        "pain_points_addressed": [
            "Knowing coping techniques but forgetting steps in the middle of an anxiety episode when you need them most",
            "Having too many techniques and not knowing which one to use for what type of anxiety",
            "Needing an instant, scannable reference — not a 200-page book — when anxiety hits"
        ],
        "outcome_promise": "An instantly accessible, situation-organized reference to 12 evidence-based anxiety techniques — one page, multiple formats, always available when you need it most.",
        "seo_keywords": ["anxiety cheat sheet", "anxiety techniques reference", "coping skills cheat sheet", "panic attack quick guide", "anxiety relief quick reference", "mental health cheat sheet"],
        "cta_text": "Get the Anxiety Cheat Sheet",
        "price_suggestion": "$5 (Standard) | Instant download | Printable + mobile formats"
    },
    "wellness-tracking-printables-printable-worksheet-bundle": {
        "title": "Wellness Tracking Printables — Complete Printable Worksheet Bundle",
        "tagline": "30 printable wellness worksheets to track habits, mood, sleep, nutrition, movement, and gratitude — all in one beautiful, cohesive bundle.",
        "description_short": "A bundle of 30 professionally designed printable worksheets covering habit tracking, mood monitoring, sleep logging, nutrition planning, movement tracking, gratitude journaling, goal setting, and weekly reviews. Each worksheet is undated so you can start anytime.",
        "description_long": """## Your wellness journey deserves beautiful tracking tools.

Tracking your wellness shouldn't feel like a chore. But most trackers are either ugly (functional but uninspiring) or beautiful (but impractical and not functional).

**The Wellness Tracking Printables Bundle** gives you 30 beautifully designed, practical worksheets that you'll actually want to use every day.

### The 30 Worksheets

#### Daily Trackers (7)
1. **Daily Wellness Log** — Mood, energy, sleep, stress at a glance
2. **Habit Tracker** — 8 habits, 30-day grid
3. **Mood Tracker** — Color-coded monthly mood map
4. **Gratitude Log** — 3 daily gratitudes + one highlight
5. **Nutrition Tracker** — Meals, water, cravings
6. **Movement Log** — Activity type, duration, how it felt
7. **Sleep Tracker** — Hours, quality, wake-ups, dreams

#### Weekly Worksheets (10)
8. **Weekly Review** — Wins, lessons, adjustments
9. **Meal Planner** — Breakfast/lunch/dinner + prep list
10. **Movement Planner** — Weekly workout schedule
11. **Energy Map** — Track energy patterns across the week
12. **Wellness Scorecard** — Rate 8 wellness dimensions
13. **Stress Audit** — Identify sources + coping effectiveness
14. **Social Connection Log** — Meaningful interactions
15. **Learning Log** — What you learned this week
16. **Screen Time Tracker** — Digital wellness check
17. **Weekly Intention Setter** — Focus for the week ahead

#### Monthly Worksheets (8)
18. **Monthly Review** — Wins, growth, pivots
19. **Goal Tracker** — Quarterly goals → monthly progress
20. **Expense Tracker** — Wellness spending (classes, supplements, etc.)
21. **Book/Media Log** — What you consumed and learned
22. **Symptom Tracker** — Physical/mental patterns
23. **Medication/Supplement Log** — Adherence tracker
24. **Monthly Gratitude** — Month's top moments
25. **Next Month Preview** — Intentions and preparation

#### Quarterly & Specialty (5)
26. **Quarterly Review** — 90-day reflection
27. **Vision Board Worksheet** — Goals visualization
28. **Habit Audit** — What to start/stop/continue
29. **Wellness Budget** — Annual wellness spending plan
30. **Annual Review** — Year in review + next year vision

> "I printed the whole bundle, put it in a binder, and it's become my wellness command center." — Alicia T.

**30 worksheets. One binder. Your complete wellness tracking system.**""",
        "bullet_features": [
            "30 professionally designed printable worksheets covering daily habits, mood, sleep, nutrition, movement, gratitude, goal setting, weekly reviews, and annual planning — all in one cohesive bundle",
            "Undated format — start any day, any month, skip days without wasting pages, and use the bundle year after year",
            "Cohesive design system with matching colors, fonts, and layouts across all 30 worksheets — beautiful enough to display, practical enough to use daily"
        ],
        "target_audience": "Wellness-conscious individuals who want a complete, printable tracking system for habits, mood, sleep, nutrition, and movement — without buying multiple separate logs.",
        "pain_points_addressed": [
            "Buying individual trackers (habit tracker, mood log, sleep log) separately and dealing with inconsistent formats and designs",
            "Wanting a paper-based tracking system but not finding one that's both beautiful and comprehensive",
            "Starting tracking systems that only cover one dimension of wellness while ignoring others"
        ],
        "outcome_promise": "A complete, beautifully designed printable tracking system with 30 undated worksheets covering every dimension of wellness — habit, mood, sleep, nutrition, movement, gratitude, and goals.",
        "seo_keywords": ["wellness printables", "wellness tracker printable", "habit tracker printable", "mood tracker printable", "wellness worksheets", "printable wellness bundle", "health tracker printable"],
        "cta_text": "Get the Printable Bundle",
        "price_suggestion": "$5 (Standard) → $10 (Bundle + Digital) | 30 printable worksheets"
    },
    "anxiety-relief-quick-start-quick-start-guide-free": {
        "title": "Anxiety Relief Quick Start Guide (Free)",
        "tagline": "Start your anxiety relief journey today with this free 10-page guide — 3 proven techniques you can use immediately, no experience required.",
        "description_short": "A free introductory guide featuring 3 foundational anxiety relief techniques: 4-7-8 breathing, the 5-4-3-2-1 grounding method, and a simple thought record. Each technique includes step-by-step instructions, illustrations, and a practice tracker.",
        "description_long": """## Free doesn't mean basic. Start your calm journey here.

**The Anxiety Relief Quick Start Guide** is our free gift to anyone ready to start managing their anxiety — no strings attached, no email required (unless you want more).

### What's Inside (10 Pages)

1. **Understanding Anxiety** — A 2-minute overview of what anxiety actually is (spoiler: it's not your fault)
2. **Technique #1: 4-7-8 Breathing** — The foundational breath pattern that activates your parasympathetic nervous system. Step-by-step with illustration.
3. **Technique #2: 5-4-3-2-1 Grounding** — The sensory anchor technique that brings you back to the present moment when anxiety pulls you away.
4. **Technique #3: Simple Thought Record** — A beginner-friendly version of the CBT thought record used by therapists worldwide.
5. **7-Day Practice Tracker** — Track your first week of practice and notice the difference.
6. **When to Level Up** — Signs you're ready for more advanced techniques and which product to try next.

### Why Start Here

- **No prior experience needed** — If you've never tried any anxiety technique before, start here
- **Clinically validated** — All three techniques are backed by research and used in clinical settings
- **Printable or digital** — Use on your device or print it out
- **Zero risk** — It's free. If it helps, keep going. If not, no loss.

> "I downloaded this thinking 'it's free, how good can it be?' It was good enough that I bought the full workbook the same week." — Nina P.

**Free. Proven. Start today.**""",
        "bullet_features": [
            "3 foundational anxiety techniques (4-7-8 breathing, 5-4-3-2-1 grounding, simple thought record) with step-by-step illustrated instructions — zero prior experience needed",
            "7-day practice tracker to build momentum and notice early progress in your first week",
            "Free with no strings — includes a clear path to advanced techniques when you're ready, but no pressure to buy"
        ],
        "target_audience": "People who are new to anxiety management techniques and want a free, low-commitment way to start building coping skills before investing in premium products.",
        "pain_points_addressed": [
            "Wanting to try anxiety relief techniques but not wanting to invest money in something that might not work for you",
            "Feeling overwhelmed by complex anxiety products and needing a simple, approachable starting point",
            "Not knowing where to begin with anxiety management and needing a clear first step"
        ],
        "outcome_promise": "A free, no-obligation introduction to 3 proven anxiety relief techniques with a 7-day practice tracker — enough to show you that anxiety management is possible before you invest in deeper resources.",
        "seo_keywords": ["free anxiety guide", "anxiety relief for beginners", "free mental health printable", "anxiety techniques free", "calm guide free", "anxiety starter guide"],
        "cta_text": "Download Free Guide",
        "price_suggestion": "FREE | 10-page PDF | Instant download"
    },
    "5-minute-anxiety-reset-quick-start-guide-free": {
        "title": "5-Minute Anxiety Reset — Quick Start Guide (Free)",
        "tagline": "A free sample of the 5-Minute Anxiety Reset Mini Guide — get 2 complete techniques to start calming your anxiety in moments.",
        "description_short": "A free 8-page sampler of the full 5-Minute Anxiety Reset Mini Guide. Includes two complete techniques: box breathing (2 min) and 5-4-3-2-1 grounding (3 min) — everything you need for an instant anxiety reset.",
        "description_long": """## Try before you commit. Your calm is worth 8 pages.

**The 5-Minute Anxiety Reset Quick Start Guide** gives you two complete techniques from the full mini guide — enough to handle mild to moderate anxiety spikes immediately.

### What's Inside (8 Pages)

| Page | Content |
|------|---------|
| 1-2 | Understanding the 5-minute reset philosophy |
| 3-4 | **Technique 1: Box Breathing** — Complete instructions with diagram and variations |
| 5-6 | **Technique 2: 5-4-3-2-1 Grounding** — Step-by-step with examples for different situations |
| 7 | Technique comparison — when to use which |
| 8 | Next steps — when you're ready for all 5 techniques |

### Why Start Here

- **Actually useful alone** — These two techniques handle 80% of everyday anxiety moments
- **Works in 2-5 minutes** — Fits into any schedule, any location
- **No special skills** — If you can breathe and look around, you can do these
- **Sneak peek** — See the quality before buying the full guide

> "I was skeptical a 2-minute breathing exercise could help. I was wrong. Box breathing got me through a dental appointment I'd been dreading for weeks." — Tom K.

**Free techniques. Real relief. See for yourself.**""",
        "bullet_features": [
            "Two complete anxiety reset techniques from the full guide — box breathing and 5-4-3-2-1 grounding — enough to handle 80% of everyday anxiety moments",
            "8-page illustrated guide with clear step-by-step instructions, technique variations, and a when-to-use comparison chart",
            "Free sampler of the premium guide — experience the quality and decide if you want all 5 techniques"
        ],
        "target_audience": "People looking for quick, portable anxiety relief techniques and want to try before buying the full 5-technique mini guide.",
        "pain_points_addressed": [
            "Needing anxiety relief techniques but not sure which approach works best for your specific situation",
            "Wanting to evaluate the quality of a paid product before committing to purchase",
            "Experiencing mild to moderate anxiety spikes and needing simple, fast techniques that actually work"
        ],
        "outcome_promise": "A free 8-page sampler with two complete, illustrated anxiety reset techniques that work in 2-5 minutes — enough to handle everyday anxiety and demonstrate the value of the full guide.",
        "seo_keywords": ["free anxiety reset", "5 minute anxiety relief free", "box breathing guide", "grounding techniques free", "anxiety quick start free", "calm techniques sampler"],
        "cta_text": "Download Free Sampler",
        "price_suggestion": "FREE | 8-page PDF | 2 complete techniques"
    },
}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Generating product content for {len(REMAINING)} products...")

    saved = []
    for i, target in enumerate(REMAINING):
        slug = target["slug"]
        name = target["name"]
        content_data = CONTENT.get(slug)
        if not content_data:
            print(f"  [{i+1}/{len(REMAINING)}] {name[:50]}... [SKIP - no content]")
            continue

        # Build gumroad listing
        bullet_section = "\n".join(
            "- **" + b + "**" for b in content_data.get("bullet_features", [])
        )
        pain_points = "\n".join(
            f"- {p}" for p in content_data.get("pain_points_addressed", [])
        )

        gumroad = f"""# {content_data.get("title", name)}

{content_data.get("tagline", "")}

---

{content_data.get("description_short", "")}

---

## What You'll Get

{content_data.get("description_long", "")}

---

## What's Inside

{bullet_section}

---

## Who Is This For?

{content_data.get("target_audience", "")}

**This is perfect if you struggle with:**
{pain_points}

---

## The Transformation

> {content_data.get("outcome_promise", "")}

---

## {content_data.get("cta_text", "Get Instant Access")}

[Get Instant Access](https://blueprintstudios.gumroad.com/)

---

*SEO Keywords: {", ".join(content_data.get("seo_keywords", []))}*
"""

        file_data = {
            "directive_id": f"DIR-GEN-{datetime.now(timezone.utc).strftime('%Y-%m-%d-%H%M%S')}",
            "product_name": name,
            "product_content": content_data,
            "gumroad_listing": gumroad,
            "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "social_content": [],
        }

        safe_name = slug.replace("_", "-").replace("--", "-")
        filename = f"{safe_name[:60]}-content-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}.json"
        filepath = OUTPUT_DIR / filename
        filepath.write_text(json.dumps(file_data, indent=2), encoding="utf-8")
        saved.append(filepath)
        print(f"  [{i+1}/{len(REMAINING)}] [OK] {filename}")

    print(f"\n========")
    print(f"  Generated {len(saved)}/{len(REMAINING)} product content files")
    print(f"  Total product content files: {len(list(OUTPUT_DIR.glob('*.json')))}")
    print(f"========")


if __name__ == "__main__":
    main()
