#!/usr/bin/env python3
"""
UX Researcher Agent — research plans and survey templates.

Generates structured, actionable UX research artifacts for the
Digital Products Business brand. Supports two output modes:

- **Research Plan** (``--plan``): research questions, methodology,
  participant criteria, tasks / scenarios, success metrics, and a phased
  timeline. Each plan is grounded in one of four research topics and
  optionally scoped to a target persona.

- **Survey Template** (``--survey``): a ready-to-deploy mix of Likert
  scale items, open-ended probes, and multiple-choice questions tailored
  to the chosen topic, with ethical research notes on consent, privacy,
  and bias mitigation.

Usage
-----
    python agent.py --topic usability
    python agent.py --topic conversion --persona "anxious professional"
    python agent.py --topic discovery --survey --json
    python agent.py --help

Author
------
UX Research Agent · Business-OS Digital Products Business
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
import textwrap
from typing import Any, Dict, List

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)-8s %(name)s | %(message)s",
)
log = logging.getLogger("ux-researcher")


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

VALID_TOPICS = frozenset({"usability", "conversion", "discovery", "satisfaction"})

VALID_PERSONAS = frozenset({
    "anxious professional",
    "busy parent",
    "wellness beginner",
    "therapist",
})

PROMPT_HELP = """\
Generate research artifacts for the Business-OS Digital Products Business.

modes:
  --plan     Generate a structured research plan (default).
  --survey   Generate survey / questionnaire template.

options:
  --topic    Research topic (usability, conversion, discovery, satisfaction).
  --persona  Optional target persona for scoping.
  --json     Output raw JSON instead of formatted text.
  --help     Show this message and exit.
"""

# ---------------------------------------------------------------------------
# Template data
# ---------------------------------------------------------------------------

TOPIC_META: Dict[str, Dict[str, Any]] = {
    "usability": {
        "label": "Usability Research",
        "focus": "Ease of use, navigation efficiency, error recovery, and learnability of the digital product.",
        "methodologies": [
            "Moderated usability testing (remote, 1:1, think-aloud protocol)",
            "Unmoderated task-based testing (e.g., Maze, UserTesting)",
            "Heuristic evaluation against Nielsen's 10 heuristics",
            "Cognitive walkthrough for key onboarding flows",
        ],
        "sample_questions": [
            "How easily can participants complete the primary task on their first attempt?",
            "Where do users encounter friction or confusion?",
            "Do users notice and correctly interpret the main call-to-action?",
            "How long does it take to recover from a common error state?",
        ],
        "sample_metrics": [
            "Task success rate (binary: completed / abandoned)",
            "Time on task (seconds, median + IQR)",
            "Error rate per task / screen",
            "System Usability Scale (SUS) score",
            "Single Ease Question (SEQ) post-task rating",
            "Net Promoter Score (contextualised to product)",
        ],
        "survey_intro": "This survey helps us understand how easy and intuitive your experience is with the product. There are no right or wrong answers — we want your honest experience.",
    },
    "conversion": {
        "label": "Conversion Research",
        "focus": "Barriers and drivers in the purchase / sign-up funnel, pricing perception, and trust signals.",
        "methodologies": [
            "A/B testing of landing-page variants and CTAs",
            "Funnel analysis (quantitative; requires analytics integration)",
            "Session replays + rage-click tracking",
            "Exit-intent surveys and on-page micro-surveys",
            "Competitive benchmarking of pricing pages",
        ],
        "sample_questions": [
            "What is the single biggest hesitation before clicking 'Buy' / 'Sign Up'?",
            "Which trust signals (reviews, guarantees, case studies) matter most?",
            "At what point in the funnel do users drop off most frequently?",
            "How does the pricing page compare to competitor offerings in perceived value?",
        ],
        "sample_metrics": [
            "Conversion rate (session -> completed goal)",
            "Drop-off rate per funnel step",
            "Average revenue per visitor (ARPV)",
            "Cart / form abandonment rate",
            "Time-to-purchase from first visit (days)",
        ],
        "survey_intro": "We want to understand what drives — or prevents — your decision to purchase or subscribe. Your feedback will help us create a smoother experience.",
    },
    "discovery": {
        "label": "Discovery Research",
        "focus": "How users find the product, first impressions, information architecture, and content findability.",
        "methodologies": [
            "First-click testing on landing page and IA wireframes",
            "Tree testing (reverse card sort) for navigation structure",
            "Open card sort to inform taxonomy and labelling",
            "Search-log analysis (on-site search queries)",
            "Diary study (7-day): record every touchpoint before purchase",
        ],
        "sample_questions": [
            "How did you first hear about this product?",
            "What were you looking for when you arrived on the site?",
            "Did you find what you needed within the first 30 seconds?",
            "What label or category name would you expect to find this under?",
        ],
        "sample_metrics": [
            "First-click success rate",
            "Time to first meaningful interaction",
            "Bounce rate (segmented by traffic source)",
            "On-site search success rate (click-through after search)",
            "Category / navigation findability score (tree test)",
        ],
        "survey_intro": "We want to know how people discover us and whether they find what they are looking for quickly. Your answers help us improve navigation and content.",
    },
    "satisfaction": {
        "label": "Satisfaction & Loyalty Research",
        "focus": "Overall satisfaction, feature delight, pain points, retention drivers, and churn risk.",
        "methodologies": [
            "Longitudinal satisfaction survey (weekly / monthly pulse)",
            "Customer churn interviews (qualitative, 30 min each)",
            "Sentiment analysis on support tickets and app-store reviews",
            "Feature adoption analysis (product analytics)",
            "Customer Effort Score (CES) survey after key interactions",
        ],
        "sample_questions": [
            "How satisfied are you with the product overall?",
            "Which feature would you be most disappointed to lose?",
            "What is the one thing you would change if you could?",
            "How likely are you to recommend this product to a colleague or friend?",
        ],
        "sample_metrics": [
            "Customer Satisfaction Score (CSAT) — 1-to-5 scale",
            "Net Promoter Score (NPS) — 0-to-10 scale",
            "Customer Effort Score (CES)",
            "Monthly / weekly active users (MAU / WAU)",
            "Churn rate (voluntary)",
        ],
        "survey_intro": "We care about your experience and want to make sure this product continues to meet your needs. Please share your honest thoughts.",
    },
}

PERSONA_PROMPTS: Dict[str, str] = {
    "anxious professional": (
        "This participant is highly time-sensitive, resistant to unclear processes, and values "
        "reassurance through transparency. They may abandon a task if instructions are ambiguous "
        "and respond positively to progress indicators, clear error messages, and undo capabilities."
    ),
    "busy parent": (
        "This participant operates in short, interrupted sessions and prioritises speed and "
        "simplicity. They need quick wins, minimal text, and forgiving interactions that allow "
        "them to resume where they left off. Interruptions are a design constraint."
    ),
    "wellness beginner": (
        "This participant is new to digital wellness products and may have low technical confidence. "
        "They respond well to gentle onboarding, non-judgmental language, and visible progress. "
        "Avoid clinical jargon and prioritise encouragement over data density."
    ),
    "therapist": (
        "This participant is a professional who evaluates the product through clinical and "
        "ethical lenses. They care deeply about privacy, evidence-backed claims, and whether "
        "the product complements (rather than replaces) professional care. Credibility signals "
        "are critical."
    ),
}

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _validate_topic(topic: str) -> None:
    """Raise ``ValueError`` if *topic* is not recognised."""
    if topic not in VALID_TOPICS:
        raise ValueError(
            f"Unknown topic {topic!r}. Valid topics: {', '.join(sorted(VALID_TOPICS))}"
        )


def _validate_persona(persona: str) -> None:
    """Raise ``ValueError`` if *persona* is not recognised."""
    if persona not in VALID_PERSONAS:
        raise ValueError(
            f"Unknown persona {persona!r}. Valid personas: {', '.join(sorted(VALID_PERSONAS))}"
        )


def _json_safe(obj: Any) -> Any:
    """Recursively normalise objects for JSON serialisation."""
    if isinstance(obj, dict):
        return {k: _json_safe(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_json_safe(item) for item in obj]
    return obj


# ---------------------------------------------------------------------------
# Research plan generation
# ---------------------------------------------------------------------------


def build_research_plan(topic: str, persona: str | None = None) -> Dict[str, Any]:
    """Return a complete research-plan dictionary for *topic*, optionally scoped to *persona*."""
    _validate_topic(topic)
    if persona:
        _validate_persona(persona)

    meta = TOPIC_META[topic]
    plan: Dict[str, Any] = {
        "title": f"{meta['label']} — Research Plan",
        "topic": topic,
        "focus": meta["focus"],
        "persona": persona,
    }

    # -- research questions ---------------------------------------------------
    if persona:
        persona_desc = PERSONA_PROMPTS[persona]
    else:
        persona_desc = "General audience — no specific persona segmentation."

    plan["research_questions"] = [
        {
            "id": f"RQ-{i + 1:02d}",
            "question": q,
            "persona_context": persona_desc if persona else "",
        }
        for i, q in enumerate(meta["sample_questions"])
    ]

    # -- methodology ----------------------------------------------------------
    plan["methodologies"] = [
        {"name": m, "rationale": _rationale_for_method(m, topic, persona)}
        for m in meta["methodologies"]
    ]

    # -- participant criteria -------------------------------------------------
    plan["participant_criteria"] = _participant_criteria(topic, persona)

    # -- tasks / scenarios ----------------------------------------------------
    plan["tasks_and_scenarios"] = _build_tasks(topic, persona)

    # -- success metrics ------------------------------------------------------
    plan["success_metrics"] = [
        {
            "metric": m,
            "target": _default_target_for_metric(m),
            "collection_method": "Quantitative — analytics / tooling or post-task survey",
        }
        for m in meta["sample_metrics"]
    ]

    # -- timeline -------------------------------------------------------------
    plan["timeline"] = _build_timeline(meta["label"], persona)

    # -- ethical notes --------------------------------------------------------
    plan["ethical_notes"] = _ethical_notes()

    return plan


def _rationale_for_method(method: str, topic: str, persona: str | None) -> str:
    """Return a one-sentence rationale for *method* given *topic* and optional *persona*."""
    if persona:
        return (f"Ideal for {topic} research with {persona} participants — "
                f"identifies behavioural and attitudinal patterns relevant to this group.")
    return (f"Industry-standard method for {topic} research; balances rigour with "
            f"practical constraints.")


def _participant_criteria(topic: str, persona: str | None) -> List[Dict[str, str]]:
    """Return inclusion / exclusion criteria for the study."""
    criteria = [
        {"type": "inclusion", "criterion": "Age 18+ (or applicable regional minimum)"},
        {"type": "inclusion", "criterion": "Has used or attempted to use the product within the last 30 days"},
        {"type": "inclusion", "criterion": "Comfortable with screen-sharing and remote research tools"},
        {"type": "exclusion", "criterion": "Current employee, contractor, or family of the product team"},
        {"type": "exclusion", "criterion": "Participated in a research session for the same product within the last 90 days"},
    ]

    if topic == "conversion":
        criteria.append(
            {"type": "inclusion", "criterion": "Has visited the pricing or checkout page in the current session"}
        )
    elif topic == "satisfaction":
        criteria.append(
            {"type": "inclusion", "criterion": "Has been an active user for at least 14 days"}
        )

    if persona:
        criteria.append(
            {"type": "inclusion", "criterion": f"Self-identifies as a '{persona}'"}
        )

    return criteria


def _build_tasks(topic: str, persona: str | None) -> List[Dict[str, str]]:
    """Return a list of task / scenario dictionaries anchored to *topic*."""
    tasks: List[Dict[str, str]] = []

    if topic == "usability":
        tasks = [
            {"scenario": "Sign up for a new account using only the on-screen cues.",
             "task": "Register and complete the first-run experience without asking for help."},
            {"scenario": "Locate and adjust a key setting (e.g., notification preferences).",
             "task": "Navigate to the settings area and toggle one option off, then back on."},
            {"scenario": "Complete a core workflow (e.g., create a journal entry, run a report).",
             "task": "Produce at least one complete output from the primary feature."},
            {"scenario": "Introduce an error (e.g., submit an empty form).",
             "task": "Observe how the user recovers — do they notice the error message?"},
        ]
    elif topic == "conversion":
        tasks = [
            {"scenario": "Arrive at the landing page with the goal of exploring the offer.",
             "task": "Review the pricing page and verbalise your thought process."},
            {"scenario": "Simulate a purchase decision with a fixed budget.",
             "task": "Decide between two pricing tiers and explain your reasoning."},
            {"scenario": "Encounter a common objection (e.g., 'Is there a free trial?').",
             "task": "Find and interpret the refund / trial policy on the site."},
        ]
    elif topic == "discovery":
        tasks = [
            {"scenario": "Land on the homepage for the first time.",
             "task": "Describe what you think this product does in one sentence."},
            {"scenario": "Use the main navigation to find a specific feature or article.",
             "task": "Navigate from the homepage to a named resource without using search."},
            {"scenario": "Use on-site search.",
             "task": "Search for a topic and rate the relevance of the top three results."},
        ]
    elif topic == "satisfaction":
        tasks = [
            {"scenario": "Reflect on your most recent positive experience with the product.",
             "task": "Describe what happened and why it felt positive."},
            {"scenario": "Reflect on your most recent frustration.",
             "task": "Describe the issue and what a good resolution would look like."},
            {"scenario": "Imagine the product did not exist tomorrow.",
             "task": "What would you miss most, and what would you use instead?"},
        ]

    if persona:
        tasks.append({
            "scenario": "Persona-specific probe",
            "task": PERSONA_PROMPTS.get(persona, "Consider the scenario through your own context."),
        })

    return tasks


def _default_target_for_metric(metric: str) -> str:
    """Return a sensible benchmark target based on the metric name."""
    metric_lower = metric.lower()
    if "sus" in metric_lower or "system usability" in metric_lower:
        return "> 68 (above average)"
    if "nps" in metric_lower:
        return "> 30 (good)"
    if "csat" in metric_lower:
            return "> 4.0 / 5.0"
    if "ces" in metric_lower:
        return "< 3 (low effort)"
    if "success rate" in metric_lower:
        return "> 80 %"
    if "conversion" in metric_lower or "arpv" in metric_lower:
        return "TBD — baseline first, then +10 % improvement"
    if "churn" in metric_lower:
        return "< 5 % monthly"
    if "bounce" in metric_lower:
        return "< 50 % (segmented)"
    return "To be benchmarked after first study cycle"


def _build_timeline(label: str, persona: str | None) -> List[Dict[str, str]]:
    """Return a phased timeline dictionary."""
    scoping = "Scoping & stakeholder alignment (1 week)"
    if persona:
        scoping += f" — include persona-specific screeners"
    return [
        {"phase": "Phase 1 — Scoping", "duration": "Week 1", "activities": scoping},
        {"phase": "Phase 2 — Recruitment", "duration": "Week 2",
         "activities": "Screen, schedule, and consent participants (n=8–12 recommended)"},
        {"phase": "Phase 3 — Data collection",
         "duration": "Weeks 3–4",
         "activities": f"Conduct {label.lower()} sessions; record observations"},
        {"phase": "Phase 4 — Analysis", "duration": "Week 5",
         "activities": "Thematic analysis, affinity mapping, metric calculation"},
        {"phase": "Phase 5 — Reporting", "duration": "Week 6",
         "activities": "Deliver research report, highlight reel (video), and recommendations workshop"},
    ]


# ---------------------------------------------------------------------------
# Survey generation
# ---------------------------------------------------------------------------


def build_survey(topic: str, persona: str | None = None) -> Dict[str, Any]:
    """Return a survey-template dictionary for *topic*, optionally scoped to *persona*."""
    _validate_topic(topic)
    if persona:
        _validate_persona(persona)

    meta = TOPIC_META[topic]
    questions: List[Dict[str, Any]] = []

    # Likert-scale questions (5-point: Strongly Disagree -> Strongly Agree)
    likert_items = _likert_items(topic)
    for item in likert_items:
        questions.append({
            "type": "likert_5",
            "scale": ["Strongly Disagree", "Disagree", "Neutral", "Agree", "Strongly Agree"],
            "question": item,
        })

    # Multiple-choice questions
    mc_items = _multiple_choice_items(topic)
    for mc in mc_items:
        questions.append({
            "type": "multiple_choice",
            "question": mc["question"],
            "options": mc["options"],
            "allow_multiple": mc.get("allow_multiple", False),
        })

    # Open-ended questions
    open_items = _open_ended_items(topic, persona)
    for oe in open_items:
        questions.append({
            "type": "open_ended",
            "question": oe,
        })

    survey: Dict[str, Any] = {
        "title": f"{meta['label']} — Survey Template",
        "topic": topic,
        "persona": persona or "general",
        "introduction": meta["survey_intro"],
        "question_count": len(questions),
        "estimated_completion_minutes": max(3, round(len(questions) * 0.7)),
        "questions": questions,
    }

    return survey


def _likert_items(topic: str) -> List[str]:
    """Return Likert-scale statements for *topic*."""
    items: Dict[str, List[str]] = {
        "usability": [
            "I found the product easy to use from the start.",
            "I was able to recover quickly when I made a mistake.",
            "The navigation labels were clear and matched my expectations.",
            "I would feel confident using this product without instructions.",
            "The product felt slow or unresponsive at key moments.",
        ],
        "conversion": [
            "The pricing page clearly explained what I would receive.",
            "I felt confident entering my payment information.",
            "The free trial (or refund policy) reduced my hesitation.",
            "I saw enough social proof (reviews, testimonials) to trust the product.",
            "The checkout process was simpler than I expected.",
        ],
        "discovery": [
            "I quickly understood what this product does.",
            "I found the information I needed within the first minute.",
            "The search function returned relevant results.",
            "The navigation categories matched how I think about the content.",
            "I discovered features or content I did not expect to find.",
        ],
        "satisfaction": [
            "Overall, I am satisfied with this product.",
            "The product meets the needs I bought it for.",
            "I would be disappointed if this product were no longer available.",
            "I have recommended (or would recommend) this product to others.",
            "The product has improved my daily routine or work.",
        ],
    }
    return items.get(topic, items["satisfaction"])


def _multiple_choice_items(topic: str) -> List[Dict[str, Any]]:
    """Return multiple-choice question dicts for *topic*."""
    bank: Dict[str, List[Dict[str, Any]]] = {
        "usability": [
            {
                "question": "Which of the following best describes your experience learning the product?",
                "options": [
                    "I did not need any guidance — it was intuitive.",
                    "I needed a quick tutorial or walkthrough.",
                    "I had to search for help or ask someone.",
                    "I am still unsure how to use it properly.",
                ],
            },
            {
                "question": "What type of device do you primarily use this product on?",
                "options": ["Desktop / laptop", "Tablet", "Smartphone", "Multiple devices"],
            },
        ],
        "conversion": [
            {
                "question": "What almost stopped you from purchasing? (Select all that apply)",
                "options": [
                    "Price was too high",
                    "I was not sure it would solve my problem",
                    "I did not trust the website with my payment info",
                    "The sign-up process asked for too much information",
                    "I wanted to compare competitors first",
                    "Nothing — the purchase was easy",
                ],
                "allow_multiple": True,
            },
            {
                "question": "Which trust signal matters most to you?",
                "options": [
                    "Customer reviews / testimonials",
                    "Money-back guarantee",
                    "Case studies or results data",
                    "Security badges (SSL, etc.)",
                    "Brand reputation / recognition",
                ],
            },
        ],
        "discovery": [
            {
                "question": "How did you first hear about this product?",
                "options": [
                    "Search engine (Google, Bing, etc.)",
                    "Social media (Twitter, LinkedIn, Instagram, etc.)",
                    "Word of mouth / referral",
                    "Online ad",
                    "Podcast or newsletter",
                    "App store browse",
                ],
            },
            {
                "question": "When you landed on the site for the first time, what did you do?",
                "options": [
                    "Scrolled the homepage to understand the offer",
                    "Clicked directly to the pricing page",
                    "Used the search bar immediately",
                    "Navigated to the blog or resources section",
                    "Left within 10 seconds",
                ],
            },
        ],
        "satisfaction": [
            {
                "question": "How likely are you to continue using this product in the next 3 months?",
                "options": [
                    "Very likely — I rely on it.",
                    "Somewhat likely — it depends on updates or pricing.",
                    "Not sure — I am evaluating alternatives.",
                    "Unlikely — I am planning to cancel or stop using it.",
                ],
            },
            {
                "question": "Which area needs the most improvement?",
                "options": [
                    "User interface and design",
                    "Customer support",
                    "Feature completeness",
                    "Performance and speed",
                    "Pricing and value",
                ],
            },
        ],
    }
    return bank.get(topic, bank["satisfaction"])


def _open_ended_items(topic: str, persona: str | None) -> List[str]:
    """Return open-ended probe questions for *topic*."""
    base: Dict[str, List[str]] = {
        "usability": [
            "Describe a moment when you felt confused or stuck while using the product.",
            "If you could change one thing about how the product works, what would it be?",
            "What did you enjoy most about the experience?",
        ],
        "conversion": [
            "What was the biggest concern you had before purchasing?",
            "What nearly made you leave the checkout page?",
            "What could we add to the pricing page to make your decision easier?",
        ],
        "discovery": [
            "What was your first impression when you landed on the site?",
            "Was there anything you were looking for but could not find?",
            "What search term would you use to find this product again?",
        ],
        "satisfaction": [
            "What feature do you get the most value from?",
            "What is the most frustrating part of your experience?",
            "If the product disappeared tomorrow, what would you use instead?",
        ],
    }
    items = base.get(topic, base["satisfaction"])

    if persona:
        items.append(
            f"Speaking as a '{persona}', is there anything about this product "
            f"that feels particularly well-suited — or poorly suited — to your context?"
        )

    return items


# ---------------------------------------------------------------------------
# Ethical notes (shared by both plan and survey)
# ---------------------------------------------------------------------------


def _ethical_notes() -> List[Dict[str, str]]:
    """Return standard ethical research notes for consent, privacy, and bias."""
    return [
        {
            "domain": "Informed Consent",
            "note": "Participants must receive a plain-language consent form before the session "
                    "that explains: purpose, duration, data collected, how recordings will be "
                    "stored / used, and their right to withdraw at any time without penalty.",
        },
        {
            "domain": "Privacy & Data Handling",
            "note": "All session recordings, transcripts, and survey responses must be stored on "
                    "encrypted infrastructure with access limited to the core research team. "
                    "Personally identifying information (PII) must be pseudonymised in all "
                    "outputs. Retention: delete raw recordings within 90 days of study end.",
        },
        {
            "domain": "Bias Mitigation",
            "note": "Use a diverse participant pool across demographics, experience levels, and "
                    "device types. Avoid leading questions in moderation guides. Run a pilot "
                    "session to catch wording bias. Use at least two analysts for thematic "
                    "coding (investigator triangulation).",
        },
        {
            "domain": "Accessibility & Inclusion",
            "note": "Ensure research materials (consent forms, surveys, task prompts) are "
                    "available in accessible formats. Offer accommodations for participants "
                    "with disabilities (screen-reader-compatible tools, extended session times).",
        },
        {
            "domain": "Compensation",
            "note": "Participants should be fairly compensated for their time. Industry standard: "
                    "$30–50 USD for a 30–45 min moderated session; $5–10 USD for unmoderated "
                    "tasks. Gift cards or charitable donations are acceptable.",
        },
    ]


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------


def _section(title: str, body: str, indent: int = 0) -> str:
    """Return a formatted section heading + body."""
    pad = "  " * indent
    lines = []
    lines.append(f"\n{pad}{'-' * 60}")
    lines.append(f"{pad}{title.upper()}")
    lines.append(f"{pad}{'-' * 60}")
    for line in body.strip().split("\n"):
        lines.append(f"{pad}{line}")
    return "\n".join(lines)


def format_plan(plan: Dict[str, Any], width: int = 72) -> str:
    """Format a research-plan dictionary as human-readable text."""
    w = textwrap.TextWrapper(width=width, subsequent_indent="  ")
    parts: List[str] = []

    parts.append(f"{'=' * width}")
    parts.append(plan["title"].center(width))
    parts.append(f"{'=' * width}")
    parts.append(f"  Focus   : {plan['focus']}")
    if plan["persona"]:
        parts.append(f"  Persona  : {plan['persona']}")
    parts.append("")

    # Research Questions
    rq_lines = []
    for rq in plan.get("research_questions", []):
        rq_lines.append(f"  [{rq['id']}] {rq['question']}")
        if rq.get("persona_context"):
            rq_lines.append(f"         Context: {rq['persona_context']}")
    parts.append(_section("Research Questions", "\n".join(rq_lines)))

    # Methodologies
    meth_lines = []
    for m in plan.get("methodologies", []):
        meth_lines.append(f"  * {m['name']}")
        meth_lines.append(f"       {m.get('rationale', '')}")
    parts.append(_section("Methodology", "\n".join(meth_lines)))

    # Participant Criteria
    crit_lines = []
    for c in plan.get("participant_criteria", []):
        icon = "+" if c["type"] == "inclusion" else "-"
        crit_lines.append(f"  [{icon}] {c['criterion']}")
    parts.append(_section("Participant Criteria", "\n".join(crit_lines)))

    # Tasks & Scenarios
    task_lines = []
    for t in plan.get("tasks_and_scenarios", []):
        task_lines.append(f"  * Scenario: {t.get('scenario', '')}")
        task_lines.append(f"    Task:      {t.get('task', '')}")
    parts.append(_section("Tasks & Scenarios", "\n".join(task_lines)))

    # Success Metrics
    met_lines = []
    for m in plan.get("success_metrics", []):
        met_lines.append(f"  * {m['metric']}")
        met_lines.append(f"    Target: {m['target']}")
    parts.append(_section("Success Metrics", "\n".join(met_lines)))

    # Timeline
    time_lines = []
    for t in plan.get("timeline", []):
        time_lines.append(f"  {t['duration']:14s}  {t['phase']}")
        time_lines.append(f"  {'':14s}  {t.get('activities', '')}")
    parts.append(_section("Timeline", "\n".join(time_lines)))

    # Ethical Notes
    eth_lines = []
    for e in plan.get("ethical_notes", []):
        eth_lines.append(f"  * {e['domain']}")
        eth_lines.append(f"    {e['note']}")
    parts.append(_section("Ethical Research Notes", "\n".join(eth_lines)))

    return "\n".join(parts)


def format_survey(survey: Dict[str, Any], width: int = 72) -> str:
    """Format a survey-template dictionary as human-readable text."""
    parts: List[str] = []

    parts.append(f"{'=' * width}")
    parts.append(survey["title"].center(width))
    parts.append(f"{'=' * width}")
    parts.append(f"  Topic     : {survey['topic']}")
    parts.append(f"  Persona   : {survey['persona']}")
    parts.append(f"  Questions : {survey['question_count']}")
    parts.append(f"  Est. time : ~{survey['estimated_completion_minutes']} min")
    parts.append("")

    parts.append(_section("Introduction", survey.get("introduction", "")))

    for i, q in enumerate(survey.get("questions", []), 1):
        parts.append("")
        parts.append(f"{'-' * 60}")
        parts.append(f"  Q{i:02d}  [{q['type']}]")
        parts.append(f"{'-' * 60}")
        parts.append(f"  {q['question']}")

        if q["type"] == "likert_5":
            scale = q.get("scale", [])
            parts.append(f"    Scale:  {', '.join(scale)}")
        elif q["type"] == "multiple_choice":
            opts = q.get("options", [])
            for j, opt in enumerate(opts, 1):
                parts.append(f"    [{j}] {opt}")
            if q.get("allow_multiple"):
                parts.append("    (Select all that apply)")
        elif q["type"] == "open_ended":
            parts.append("    (Open text — no character limit suggested)")

    # Ethical notes on surveys
    eth_lines = []
    for e in _ethical_notes():
        eth_lines.append(f"  * {e['domain']}")
        eth_lines.append(f"    {e['note']}")
    parts.append(_section("Ethical Research Notes", "\n".join(eth_lines)))

    return "\n".join(parts)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def parse_args(argv: List[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments and return a namespace."""
    parser = argparse.ArgumentParser(
        prog="ux-researcher",
        description="UX Research Agent — generate research plans and survey templates.",
        epilog="Example: python agent.py --topic usability --persona 'busy parent'",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        "--plan",
        action="store_true",
        default=True,
        dest="plan",
        help="Generate a structured research plan (default).",
    )
    mode.add_argument(
        "--survey",
        action="store_true",
        dest="survey",
        help="Generate a survey / questionnaire template.",
    )

    parser.add_argument(
        "--topic",
        type=str,
        default="usability",
        choices=sorted(VALID_TOPICS),
        help=f"Research topic (default: usability). Choices: {', '.join(sorted(VALID_TOPICS))}",
    )
    parser.add_argument(
        "--persona",
        type=str,
        default=None,
        choices=sorted(VALID_PERSONAS),
        help=f"Optional target persona. Choices: {', '.join(sorted(VALID_PERSONAS))}",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        dest="json_output",
        help="Output as JSON instead of formatted text.",
    )

    # Parse; if --help is given explicitly, argparse prints and exits anyway.
    args = parser.parse_args(argv)

    log.debug("Parsed args: %s", args)
    return args


def main(argv: List[str] | None = None) -> int:
    """Entry point for the UX Researcher agent.

    Parameters
    ----------
    argv
        Command-line argument list (defaults to ``sys.argv[1:]``).

    Returns
    -------
    int
        Exit code (0 on success, 1 on error).
    """
    try:
        args = parse_args(argv)
    except SystemExit as exc:
        return exc.code  # e.g. --help or bad input
    except Exception as exc:
        log.error("Argument parsing failed: %s", exc)
        return 1

    # Determine mode
    if getattr(args, "survey", False):
        mode = "survey"
    else:
        mode = "plan"

    log.info("Mode=%s  topic=%s  persona=%s", mode, args.topic, args.persona)

    try:
        if mode == "plan":
            artifact = build_research_plan(topic=args.topic, persona=args.persona)
            if args.json_output:
                sys.stdout.write(json.dumps(_json_safe(artifact), indent=2) + "\n")
            else:
                sys.stdout.write(format_plan(artifact) + "\n")
        elif mode == "survey":
            artifact = build_survey(topic=args.topic, persona=args.persona)
            if args.json_output:
                sys.stdout.write(json.dumps(_json_safe(artifact), indent=2) + "\n")
            else:
                sys.stdout.write(format_survey(artifact) + "\n")
        else:
            log.error("Unknown mode: %s", mode)
            return 1
    except ValueError as exc:
        log.error(str(exc))
        return 1
    except Exception as exc:
        log.exception("Unexpected error while generating artifact")
        return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
