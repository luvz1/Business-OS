#!/usr/bin/env python3
"""
Persona Walkthrough Specialist Agent

Generates persona-based cognitive walkthrough scripts for testing web pages,
marketing assets, and product flows from a defined persona perspective.

Walkthroughs simulate human emotional reactions — fears, impatience, delight,
friction — and produce structured CRO recommendations grounded in the LIFT,
Cialdini, and Fogg Behavior Model frameworks.

Usage:
    python agent.py --persona "anxious professional" --page /product/checkout
    python agent.py --persona "busy parent" --page /pricing --json
    python agent.py --help

Owner: Persona Walkthrough Specialist (under Brand Department)
"""

import argparse
import json
import logging
import os
import sys
import textwrap
from dataclasses import dataclass, field, asdict
from typing import Optional

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("persona-walkthrough")


# ---------------------------------------------------------------------------
# Persona definitions
# ---------------------------------------------------------------------------

# These are the canonical wellness/Digital-Products-Business personas used
# when the --persona flag references them by shorthand name. Each definition
# fuels the walkthrough generation engine.


@dataclass
class Persona:
    """A persona profile used to frame a cognitive walkthrough."""

    key: str
    label: str
    description: str
    demographics: str
    goals: list[str]
    pain_points: list[str]
    objections: list[str]
    triggers: list[str]
    emotional_state_before: str
    trust_triggers: list[str]
    anxiety_triggers: list[str]
    success_criteria: list[str]
    decision_criteria: list[str]


BUILTIN_PERSONAS: dict[str, Persona] = {}


def _define_personas() -> dict[str, Persona]:
    """Populate built-in persona definitions.

    These reflect the Digital-Products-Business context (wellness, digital
    courses, guided programs) and serve as defaults when Knowledge-Base data
    is unavailable.
    """
    personas: dict[str, Persona] = {}

    personas["anxious professional"] = Persona(
        key="anxious_professional",
        label="Anxious Professional",
        description=(
            "A high-achieving 28–45-year-old professional (lawyer, consultant, "
            "engineer, executive) who is burned out, experiencing imposter "
            "syndrome about self-care, and highly analytical before trusting "
            "anything labeled 'wellness.'"
        ),
        demographics=(
            "28–45, $80–200K/yr, urban professional, salaried or self-employed, "
            "works 50+ hrs/week, historically skeptical of anything 'woo-woo'"
        ),
        goals=[
            "Find evidence-based stress relief without joining a cult",
            "Regain focus and sleep quality without more caffeine or alcohol",
            "A credible, low-time-investment solution",
            "Prove to themselves this isn't a waste of money",
        ],
        pain_points=[
            "Exhausted by grinding, can't sustain current pace",
            "Skeptical of wellness marketing that makes bold claims without data",
            "Already tried meditation apps and abandoned them (too slow, too vague)",
            "Doesn't have 30+ minutes a day for 'self-care'",
        ],
        objections=[
            "This looks like every other wellness scam",
            "Where are the peer-reviewed studies / clinical data?",
            "I don't have time for another daily habit",
            "Can't justify spending on myself when I have deadlines",
        ],
        triggers=[
            "Sees specific, verifiable claims (e.g., 'reduced cortisol by 32% in a 200-person trial')",
            "A colleague or trusted authority figure mentions it",
            "Hits a health warning sign (ER visit, burnout diagnosis, chronic insomnia)",
            "Perceives time efficiency — 'this is 5 minutes a day'",
        ],
        emotional_state_before=(
            "Tense, slightly defensive, running on empty. Feels guilty for even "
            "looking at this page — 'I should be working.' Guard against anything "
            "that feels like hype. Craves permission to pause but won't admit it."
        ),
        trust_triggers=[
            "Clinical language, citations, numbers",
            "Before/after measured outcomes",
            "Money-back guarantee without fine print",
            "Endorsement from a known medical or scientific source",
        ],
        anxiety_triggers=[
            "Vague testimonials ('It changed my life!')",
            "Countdown timers on health products — feels predatory",
            "Hidden pricing or 'schedule a call' CTAs",
            "Overwhelming density on first scroll",
        ],
        success_criteria=[
            "Leaves the page feeling 'this might actually work for someone like me'",
            "Can articulate exactly what the product is and what it promises in one sentence",
            "Is willing to read one more page (FAQ, science page) without bouncing",
            "Has a clear next-step CTA that feels low-commitment",
        ],
        decision_criteria=[
            "Time to first value < 10 minutes/day",
            "Evidence-backed (study, trial, measurable outcome)",
            "Low financial risk (guarantee)",
            "Doesn't require belief in anything unscientific",
        ],
    )

    personas["busy parent"] = Persona(
        key="busy_parent",
        label="Busy Parent",
        description=(
            "A 30–50-year-old parent (often a mother, but not exclusively) "
            "juggling work, childcare, household management, and elder care. "
            "Their time is fragmented into 5–15 minute pockets. Self-care feels "
            "selfish. Every buying decision is weighed against 'could this money "
            "go to the kids instead?'"
        ),
        demographics=(
            "30–50, $50–150K/yr household income, suburban or urban, 1–3 children "
            "at home, often the primary household manager regardless of employment status"
        ),
        goals=[
            "Carve out ANY consistent self-care without guilt",
            "Find something that works around unpredictable schedule",
            "Model healthy behavior for their kids",
            "Feel like themselves again — not just 'mom/dad'",
        ],
        pain_points=[
            "Zero uninterrupted time — constant interruptions",
            "Guilt about spending time/money on themselves",
            "Has tried and failed at routines that require consistency",
            "Mental load is maxed out; can't add another decision",
        ],
        objections=[
            "I don't have 20 minutes to myself, let alone for a course",
            "This probably requires daily commitment and I'll just fail again",
            "My kids come first — I can't justify this expense",
            "Another thing on my to-do list? No thanks.",
        ],
        triggers=[
            "Frame that positions self-care as a parenting act ('You show up better for them')",
            "Extreme flexibility — 'do it in 3 minutes or 30, your call'",
            "Sees another parent (real or depicted) in the same situation",
            "A 'lowest-friction' guarantee — no setup, no extra gear",
        ],
        emotional_state_before=(
            "Exhausted, guilty, hopeful-but-skeptical. Surfing in a stolen 10-minute "
            "window between carpool and bedtime. One hand on the phone, one eye on "
            "the clock. Half-wondering if they even deserve to look at this."
        ),
        trust_triggers=[
            "Relatable imagery — real parents, not stock perfection",
            "Flexibility-centric language ('Your pace, your time')",
            "Social proof from other parents specifically",
            "Low price point or payment plan",
        ],
        anxiety_triggers=[
            "Perfectionistic imagery (yoga at sunrise, spotless home)",
            "Fixed schedules or 'must do daily' requirements",
            "Long onboarding or setup process",
            "Pushy upsells during checkout",
        ],
        success_criteria=[
            "Sees a clear path to fitting this into their actual life",
            "Feels permission, not pressure",
            "The commitment ask is smaller than their smallest time pocket",
            "Leaves thinking 'I could actually do this' instead of 'I should do this'",
        ],
        decision_criteria=[
            "Minimum time commitment clearly stated and tiny",
            "Works on mobile in short bursts",
            "Money-back guarantee — low risk",
            "Doesn't require anyone else's cooperation",
        ],
    )

    personas["wellness beginner"] = Persona(
        key="wellness_beginner",
        label="Wellness Beginner",
        description=(
            "A 22–38-year-old who is new to wellness entirely. They never "
            "exercised regularly, never meditated, and don't know the vocabulary. "
            "They want to start but are intimidated by jargon, advanced routines, "
            "and the implicit expectation that they should already know things. "
            "High fear of looking stupid."
        ),
        demographics=(
            "22–38, $30–80K/yr, often first-generation professional, may have grown "
            "up without wellness culture exposure. Diverse backgrounds."
        ),
        goals=[
            "Start somewhere without feeling judged",
            "Learn the basics without gatekeeping jargon",
            "Build confidence, not just competence",
            "Find a community that welcomes beginners",
        ],
        pain_points=[
            "Wellness spaces feel exclusionary — expensive gear, Greek-alphabet poses, paleo diets",
            "Afraid of doing it 'wrong' and being mocked",
            "Overwhelmed by choice — apps, courses, influencers all saying different things",
            "Past attempts fizzled because they didn't know what to do after day 1",
        ],
        objections=[
            "I'm not 'a wellness person' — this isn't for people like me",
            "Everyone else seems to know what they're doing",
            "I'll just look stupid or give up like last time",
            "Can't afford expensive gear/memberships",
        ],
        triggers=[
            "No-jargon language — plain English explanations",
            "Explicit 'this is for absolute beginners' framing",
            "Structured starting point — 'start here, do this first'",
            "Price visible early and affordable",
        ],
        emotional_state_before=(
            "Nervous, curious, easily overwhelmed. Scanning for signs they don't "
            "belong — athletic bodies, advanced vocabulary, photos of people who "
            "look nothing like them. Craves a clear starting point."
        ),
        trust_triggers=[
            "Beginner-specific content (not just 'scaled down' advanced content)",
            "Transparent pricing — no 'book a call to see if you qualify'",
            "Inclusive imagery — real bodies, real diversity",
            "Clear progression path (step 1, step 2, step 3)",
        ],
        anxiety_triggers=[
            "Jargon without explanation ('activate your parasympathetic vagal tone')",
            "Photos of advanced practitioners only",
            "Hard-sell tactics ('enrollment closes in 3 hours')",
            "No clear starting point — 'where do I even click?'",
        ],
        success_criteria=[
            "Leaves thinking 'I could do this' instead of 'I'm not ready'",
            "Can describe what they'd do on day 1 in one sentence",
            "Price is visible and feels accessible",
            "Doesn't encounter a gate (signup wall, quiz, call booking) before they understand the value",
        ],
        decision_criteria=[
            "Explicitly beginner-friendly branding",
            "Clear first step, no ambiguity",
            "Accessible price (under $50 for entry)",
            "Community aspect — 'we start together'",
        ],
    )

    personas["therapist"] = Persona(
        key="therapist",
        label="Therapist / Mental Health Professional",
        description=(
            "A 30–65-year-old licensed therapist, counselor, psychiatrist, or "
            "clinical social worker. They are evaluating the product as either "
            "a potential tool to RECOMMEND to clients or as a personal resource. "
            "They bring clinical skepticism and will assess for safety, evidence "
            "base, and potential harm to vulnerable populations."
        ),
        demographics=(
            "30–65, licensed mental health professional (LCSW, LMFT, PhD, PsyD, MD), "
            "$60–200K/yr, works in private practice, clinic, or hospital setting"
        ),
        goals=[
            "Find safe, evidence-supported resources to recommend to clients",
            "Understand the mechanism of action (does this actually work?)",
            "Assess contraindications — could this hurt someone?",
            "Evaluate cost-to-benefit for client populations",
        ],
        pain_points=[
            "Most wellness products lack clinical evidence or exaggerate claims",
            "Can't afford to recommend something that could harm a vulnerable client",
            "Clients ask about trends (breathwork, cold plunge, biohacking) and they need informed answers",
            "Regulatory and ethical responsibility for recommendations",
        ],
        objections=[
            "Where is the evidence base?",
            "Who developed this? What are their credentials?",
            "Is this safe for people with trauma, anxiety disorders, or PTSD?",
            "This looks like it overpromises — where are the limitations and risks?",
        ],
        triggers=[
            "Developer/team credentials front and center — relevant degrees, licenses, or supervised research",
            "Contraindications and limitations discussed honestly",
            "Published studies, clinical trials, or IRB-approved research cited",
            "Language of 'aid' rather than 'cure' — appropriate scope claims",
        ],
        emotional_state_before=(
            "Professionally skeptical, ethically vigilant, time-pressed. Skimming rapidly "
            "with a clinical lens. Looking for red flags: overpromising, pseudoscientific "
            "language, missing credentials. Hoping to find something useful but expecting "
            "disappointment."
        ),
        trust_triggers=[
            "Credentials of the clinical/development team",
            "Citations to peer-reviewed research",
            "Honest scope boundaries ('works for mild-to-moderate X, not a substitute for Y')",
            "Professional advisory board or clinical oversight",
        ],
        anxiety_triggers=[
            "Over-the-top claims ('Cure anxiety in 7 days!')",
            "No credentials or vague 'wellness expert' bios",
            "Language that could trigger shame in vulnerable populations ('lazy,' 'toxic')",
            "No discussion of contraindications or when NOT to use",
        ],
        success_criteria=[
            "Can confidently determine whether this is appropriate for their specific client population",
            "Finds the evidence base within 15 seconds of searching",
            "Feels the product is honest about limitations",
            "Would consider recommending it with appropriate caveats — or feels justified dismissing it",
        ],
        decision_criteria=[
            "Evidence cited with actual references, not vague 'studies show'",
            "Clear developer credentials with relevant training",
            "Honest scope communication — what it does AND doesn't do",
            "Price appropriate for client population (or reasonable out-of-pocket cost)",
        ],
    )

    return personas


BUILTIN_PERSONAS = _define_personas()


# ---------------------------------------------------------------------------
# Knowledge-Base integration
# ---------------------------------------------------------------------------

def load_personas_from_knowledge_base(path: Optional[str] = None) -> dict[str, Persona]:
    """Attempt to load and merge persona definitions from Knowledge-Base.

    The Knowledge-Base file (customer-personas.md) defines business personas
    (e.g., Solo Creator Alex, Agency Owner Maya). These are structurally
    different from walkthrough personas, but goals, pain_points, objections,
    and triggers can still enrich the walkthrough.

    Args:
        path: Explicit path to a Knowledge-Base personas file. If None,
              searches standard locations.

    Returns:
        dict of persona key -> Persona, potentially empty.
    """
    kb_personas: dict[str, Persona] = {}

    if path is None:
        candidates = [
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "Knowledge-Base", "customer-personas.md"),
            os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", "Knowledge-Base", "customer-personas.md"),
            os.path.join(os.getcwd(), "Knowledge-Base", "customer-personas.md"),
        ]
    else:
        candidates = [path]

    for candidate in candidates:
        resolved = os.path.abspath(candidate)
        if os.path.isfile(resolved):
            logger.info("Loading Knowledge-Base personas from %s", resolved)
            try:
                with open(resolved, "r", encoding="utf-8") as fh:
                    content = fh.read()
                kb_personas = _parse_knowledge_base_markdown(resolved, content)
                if kb_personas:
                    logger.info(
                        "Loaded %d persona(s) from Knowledge-Base", len(kb_personas)
                    )
                break
            except (OSError, ValueError) as exc:
                logger.warning("Failed to load Knowledge-Base personas: %s", exc)
        else:
            logger.debug("Knowledge-Base file not found at %s (skipping)", resolved)

    return kb_personas


def _parse_knowledge_base_markdown(path: str, content: str) -> dict[str, Persona]:
    """Parse a Knowledge-Base customer-personas.md file into Persona objects.

    This is a best-effort parser that extracts persona sections using
    markdown heading structure. It is forgiving — if parsing fails for
    a specific persona, it logs a warning and continues.

    Args:
        path: File path (for error messages).
        content: Raw markdown content.

    Returns:
        dict of persona key -> Persona (key is lowercased label slug).
    """
    from dataclasses import field
    import re

    personas: dict[str, Persona] = {}
    # Basic heuristic: look for "### Persona Name — Subtitle" headings
    # followed by a table or field list.

    # Match sections starting with ### Some Name — Optional Subtitle
    section_pattern = re.compile(
        r"^###\s+(.+?)(?:\s*[—–-]\s*(.+?))?\s*$",
        re.MULTILINE,
    )

    # Match table rows: | Field | Detail |
    table_row = re.compile(r"^\|\s*(.+?)\s*\|\s*(.+?)\s*\|")

    lines = content.split("\n")
    current_key: Optional[str] = None
    current_label: Optional[str] = None
    current_data: dict[str, str] = {}

    for line in lines:
        heading_match = section_pattern.match(line)
        if heading_match:
            # Save previous persona if we were building one
            if current_key and current_data:
                built = _build_persona_from_kb_section(current_key, current_label or current_key, current_data)
                if built:
                    personas[current_key] = built

            name_part = heading_match.group(1).strip()
            subtitle = heading_match.group(2)
            current_label = name_part
            current_key = name_part.lower().replace(" ", "_").replace("—", "").replace("–", "")
            current_data = {}
            continue

        if current_key is not None:
            row_match = table_row.match(line)
            if row_match:
                field_name = row_match.group(1).strip().lower().replace(" ", "_").replace("**", "")
                field_value = row_match.group(2).strip()
                if "narrative" in field_name or "relevant" in field_name:
                    # Multi-line fields — store as array
                    if field_name not in current_data:
                        current_data[field_name] = ""
                    current_data[field_name] += ("\n" if current_data[field_name] else "") + field_value
                else:
                    current_data[field_name] = field_value

    # Don't forget the last section
    if current_key and current_data:
        built = _build_persona_from_kb_section(current_key, current_label or current_key, current_data)
        if built:
            personas[current_key] = built

    return personas


def _build_persona_from_kb_section(
    key: str, label: str, data: dict[str, str]
) -> Optional[Persona]:
    """Convert a parsed Knowledge-Base section dict into a Persona object.

    Returns None if the section lacks a meaningful label, in which case it
    is skipped (likely not a real persona entry).
    """
    # Guard: skip sections that aren't actual personas
    if not data.get("demographics", "").strip():
        return None

    def _list_field(value: Optional[str]) -> list[str]:
        if not value:
            return []
        # Split on common list delimiters: newlines, "/", sentence ends
        import re
        items = re.split(r"\s*/\s*|\.\s+", value.strip().rstrip("."))
        return [i.strip() for i in items if i.strip()]

    goals = _list_field(data.get("goals", ""))
    pain_points = _list_field(data.get("pain_points", ""))
    objections = _list_field(data.get("objections", ""))
    triggers = _list_field(data.get("triggers", ""))

    # For KB personas we don't have walkthrough-specific fields, so derive
    # reasonable defaults from what we do have.
    demographics = data.get("demographics", "").strip()
    description = data.get("description", f"A {label} persona loaded from Knowledge-Base.")

    emotional_state_before = (
        f"Approaching with {label.lower()} priorities and constraints. "
        f"Likely {', '.join(pain_points[:2]).lower() if pain_points else 'evaluating'}."
    )

    return Persona(
        key=key,
        label=label,
        description=description,
        demographics=demographics,
        goals=goals,
        pain_points=pain_points,
        objections=objections,
        triggers=triggers,
        emotional_state_before=emotional_state_before,
        trust_triggers=[],
        anxiety_triggers=_list_field(data.get("anxiety_triggers", "")),
        success_criteria=[
            "Leaves with a clear understanding of the value proposition",
            "Can articulate what action to take next",
        ],
        decision_criteria=goals if goals else [],
    )


# ---------------------------------------------------------------------------
# Walkthrough generation
# ---------------------------------------------------------------------------

WALKTHROUGH_PHASES = [
    "pre-arrival",
    "five-second-test",
    "progressive-scroll",
    "verdict",
    "recommendations",
]


@dataclass
class WalkthroughStep:
    """A single step in a walkthrough script."""

    phase: str
    step_number: int
    title: str
    persona_monologue: str
    analyst_note: str
    framework_tags: list[str] = field(default_factory=list)


@dataclass
class WalkthroughResult:
    """Complete walkthrough output."""

    persona_key: str
    persona_label: str
    page_path: str
    emotional_state_before: str
    trigger_points: list[str]
    friction_points: list[str]
    success_criteria: list[str]
    steps: list[WalkthroughStep] = field(default_factory=list)
    confidence_score: int = 0
    clarity_score: int = 0
    relevance_score: int = 0
    recommendations: list[str] = field(default_factory=list)


def generate_walkthrough(persona: Persona, page_path: str) -> WalkthroughResult:
    """Generate a full persona walkthrough for the given page path.

    Args:
        persona: The Persona to simulate.
        page_path: The page URL or file path being walked through.

    Returns:
        A structured WalkthroughResult.
    """
    logger.info(
        "Generating walkthrough for persona '%s' on page '%s'",
        persona.label,
        page_path,
    )

    result = WalkthroughResult(
        persona_key=persona.key,
        persona_label=persona.label,
        page_path=page_path,
        emotional_state_before=persona.emotional_state_before,
        trigger_points=persona.triggers,
        friction_points=persona.anxiety_triggers,
        success_criteria=persona.success_criteria,
    )

    # -- Phase 0: Pre-Arrival ------------------------------------------------
    result.steps.append(
        WalkthroughStep(
            phase="pre-arrival",
            step_number=0,
            title="Pre-Arrival State",
            persona_monologue=_generate_pre_arrival_monologue(persona, page_path),
            analyst_note=_generate_pre_arrival_analyst_note(persona),
            framework_tags=["Fogg: Motivation"],
        )
    )

    # -- Phase 1: Five-Second Test -------------------------------------------
    result.steps.append(
        WalkthroughStep(
            phase="five-second-test",
            step_number=1,
            title="Five-Second Test — Above the Fold",
            persona_monologue=_generate_five_second_monologue(persona, page_path),
            analyst_note=(
                "The five-second test answers three questions:\n"
                "1. What is this?\n"
                "2. Is it for me?\n"
                "3. What do I do?\n\n"
                f"For {persona.label}, the critical failure mode is "
                f"{_identify_five_second_risk(persona)}."
            ),
            framework_tags=["LIFT: Clarity", "LIFT: Relevance", "Fogg: Prompt"],
        )
    )

    # -- Phase 2: Progressive Scroll (3 folds) --------------------------------
    folds = _generate_scroll_folds(persona, page_path)
    for i, fold in enumerate(folds):
        result.steps.append(
            WalkthroughStep(
                phase="progressive-scroll",
                step_number=i + 2,
                title=fold["title"],
                persona_monologue=fold["monologue"],
                analyst_note=fold["analyst_note"],
                framework_tags=fold["tags"],
            )
        )

    # -- Phase 3: Verdict ----------------------------------------------------
    verdict = _generate_verdict(persona, page_path)
    result.steps.append(
        WalkthroughStep(
            phase="verdict",
            step_number=len(folds) + 2,
            title="Verdict — Closing Reaction",
            persona_monologue=verdict["monologue"],
            analyst_note=verdict["analyst_note"],
            framework_tags=verdict["tags"],
        )
    )
    result.confidence_score = verdict["confidence"]
    result.clarity_score = verdict["clarity"]
    result.relevance_score = verdict["relevance"]

    # -- Phase 4: Recommendations --------------------------------------------
    result.recommendations = _generate_recommendations(persona, page_path)

    logger.info("Walkthrough complete — %d steps generated", len(result.steps))
    return result


# -- Phase generation helpers ------------------------------------------------


def _generate_pre_arrival_monologue(persona: Persona, page_path: str) -> str:
    """Generate the persona's internal monologue before the page loads."""
    triggers_sample = persona.triggers[:2] if persona.triggers else ["an unknown trigger"]
    return (
        f"[{persona.label} sits down to research/search. "
        f"They arrived here via {triggers_sample[0]}.]\n\n"
        f"\"Let's see what this is. I'm {persona.description.split('.')[0].lower()}, "
        f"so I'm already skeptical. {persona.objections[0] if persona.objections else ''} "
        f"I just need the page to show me, fast, whether I should keep scrolling or close this tab.\"\n\n"
        f"[Mental context: {_condense(persona.emotional_state_before, 3)}]"
    )


def _generate_pre_arrival_analyst_note(persona: Persona) -> str:
    return (
        f"Pre-arrival state for {persona.label}: motivation is "
        f"{'HIGH' if len(persona.triggers) > 1 else 'LOW'} (triggered by "
        f"'{persona.triggers[0] if persona.triggers else 'curiosity'}'), "
        f"ability is {'LOW' if 'time' in str(persona.pain_points).lower() else 'MODERATE'}. "
        f"Per Fogg: B = M × A × P. If the prompt is weak at the top of the page, "
        f"they close the tab before we even start."
    )


def _generate_five_second_monologue(persona: Persona, page_path: str) -> str:
    """Generate the five-second-test inner monologue."""
    return (
        "\"Okay, landing... [glance].\n\n"
        f"1. What is this? {_five_second_what_is_this(persona)}\n\n"
        f"2. Is it for me? {_five_second_is_it_for_me(persona)}\n\n"
        f"3. What do I do? {_five_second_what_do_i_do(persona)}\"\n\n"
        f"[If any answer is 'no' or 'I don't know', the persona bounces.]"
    )


def _five_second_what_is_this(persona: Persona) -> str:
    if persona.key == "anxious_professional":
        return "If I see clinical language and a clear headline: 'okay, I get it.' If vague: 'another wellness site, next.'"
    elif persona.key == "busy_parent":
        return "I need to know in 2 seconds. If it's about ME (not my kids) and I can tell: 'maybe this is for me.'"
    elif persona.key == "wellness_beginner":
        return "If it LOOKS like a beginner space (friendly, not intimidating, no jargon) I might stay. If it looks like advanced stuff: 'not for me, moving on.'"
    elif persona.key == "therapist":
        return "Scanning for credentials and evidence language. If I see clinical foundations: 'I'll give it 30 more seconds.' If fluff: dismissed."
    return "Uncertain — depends on headline clarity and personal resonance."


def _five_second_is_it_for_me(persona: Persona) -> str:
    if persona.key == "anxious_professional":
        return "Do I see evidence-based language? Yes = maybe for me. No 'transform your life' nonsense = good sign."
    elif persona.key == "busy_parent":
        return "If the imagery or copy acknowledges BUSY PARENTS specifically: 'yes, this sees me.' If generic: 'this isn't for my life.'"
    elif persona.key == "wellness_beginner":
        return "Looking for the words 'beginner' or 'start here' or imagery that includes people like me. If absent: 'I'll come back when I'm more ready' (I won't)."
    elif persona.key == "therapist":
        return "Looking for professional framing. 'Clinically validated,' 'therapist-recommended,' or an advisory board. If consumer-only framing: 'for clients, not me.'"
    return "Sensing whether the page speaks to their specific situation."


def _five_second_what_do_i_do(persona: Persona) -> str:
    if persona.key == "anxious_professional":
        return "Is there a clear, low-commitment CTA? 'Learn more' is fine. 'Book a call' is not — too high effort."
    elif persona.key == "busy_parent":
        return "I want one obvious button that tells me what happens next. If there are 7 options: 'I don't have time for this maze.'"
    elif persona.key == "wellness_beginner":
        return "I need a clear 'start here' or 'get started' that feels like beginning, not committing. 'Join now' feels scary."
    elif persona.key == "therapist":
        return "Looking for a way to quickly access evidence or credentials — 'View research,' 'Meet our team.' If only 'Buy Now' or 'Sign Up': 'not thorough enough.'"
    return "Needs an unambiguous, low-friction next step."


def _identify_five_second_risk(persona: Persona) -> str:
    risks = {
        "anxious_professional": "not communicating evidence/credibility in the hero section",
        "busy_parent": "not acknowledging time constraints or parenting context in the first screenful",
        "wellness_beginner": "intimidating the user with advanced language or imagery before they feel safe",
        "therapist": "failing to surface credentials or evidence base above the fold",
    }
    return risks.get(persona.key, "generic messaging that doesn't signal relevance to this persona")


def _generate_scroll_folds(persona: Persona, page_path: str) -> list[dict]:
    """Generate 3 progressive-scroll fold experiences."""
    fold_themes = [
        ("Scroll 1 — The Pitch", "Value Proposition", ["LIFT: Value Proposition", "Cialdini: Authority/Liking"]),
        ("Scroll 2 — The Proof", "Social Proof & Evidence", ["LIFT: Anxiety", "Cialdini: Social Proof", "Cialdini: Authority"]),
        ("Scroll 3 — The Ask", "CTA & Commitment", ["LIFT: Urgency", "LIFT: Anxiety", "Fogg: Prompt"]),
    ]

    folds = []
    for i, (title, theme, tags) in enumerate(fold_themes):
        folds.append({
            "title": f"{title} ({theme})",
            "monologue": _generate_fold_monologue(persona, i, theme),
            "analyst_note": _generate_fold_analyst_note(persona, i, theme),
            "tags": tags,
        })
    return folds


def _generate_fold_monologue(persona: Persona, fold_index: int, theme: str) -> str:
    """Generate the persona's reaction at a given scroll fold."""
    monologues = {
        "anxious_professional": [
            (
                "\"Okay, what's the actual offer? Is it specific or vague? "
                "I'm scanning for numbers, data points, a claim I can verify. "
                "If I see 'evidence-based' without citations: red flag. "
                "If I see specific claims + data: I'm leaning in.\""
            ),
            (
                "\"Where's the proof? I need to see something I can trust. "
                "Testimonials from people like me (professionals, not influencers), "
                "a study citation, a before/after with numbers. "
                "Without it, this is just marketing.\""
            ),
            (
                "\"Alright, what's the ask? If it's a risk-free trial or a "
                "one-time small purchase: I might act. If it's a subscription "
                "with no guarantee: I'm hesitating. Show me the price, show me "
                "the guarantee, and make the next step obvious but not pushy.\""
            ),
        ],
        "busy_parent": [
            (
                "\"Does this acknowledge my actual life? If I see pictures of "
                "people with spotless homes and unlimited time: I'm out. "
                "If it says '3 minutes' or 'while the coffee brews': you get me. "
                "I need to know the effort-to-benefit ratio RIGHT NOW.\""
            ),
            (
                "\"Other parents use this? Show me real ones — tired eyes, "
                "messy bun, real kitchen in the background. If it's all polished "
                "influencers: 'great for them, not for me.' Also: can I do this "
                "on my phone while hiding in the bathroom?\""
            ),
            (
                "\"How much? Can I pay in installments? What if I fail at it? "
                "I need a safety net — 'cancel anytime,' 'money-back.' "
                "And please don't show me a 'limited time offer' timer. "
                "I have enough urgency in my life.\""
            ),
        ],
        "wellness_beginner": [
            (
                "\"Reading the headline... okay, I understand the words. "
                "That's good. But what do I actually DO? Is this a course? "
                "An app? A download? Steps? I need to know before I keep scrolling. "
                "And please don't use words I'd have to Google.\""
            ),
            (
                "\"Who else has done this? If I see 'join 10,000 + members' — "
                "that's nice but are they beginners like me? I want to see "
                "someone's photo who looks like they started from zero. "
                "Also: HOW does this work? Do I need equipment? A mat? "
                "A quiet room? Downloaded anything?\""
            ),
            (
                "\"Now you want me to do something. Click? Buy? Sign up? "
                "I need to know what I'm agreeing to. No hidden upsells. "
                "Can I just TRY the first step without a credit card? "
                "If the ask is too big: 'I'll do this later' and I never come back.\""
            ),
        ],
        "therapist": [
            (
                "\"Let me see the framework. How does this work at a mechanistic "
                "level? I'm looking for citations, theoretical orientation, "
                "evidence of clinical foundation. If I see 'ancient wisdom' without "
                "modern corroboration: I'm skeptical. If I see a well-reasoned "
                "mechanism: I'm interested.\""
            ),
            (
                "\"Who is behind this? What are their credentials? I need real "
                "names, degrees, institutional affiliations. An 'advisory board' "
                "with recognized names goes a long way. I'm also scanning for "
                "contraindications — does this mention when NOT to use it? "
                "Warning signs? Ethical practice means acknowledging limits.\""
            ),
            (
                "\"The ask. Price, obviously — can my clients afford this? "
                "Is there a professional discount or sliding scale? Is it FSA/HSA "
                "eligible? And citations again — I need to justify this "
                "recommendation clinically. If I can't easily retrieve the evidence, "
                "I can't responsibly recommend it.\""
            ),
        ],
    }

    default_monologues = [
        "\"What's the offer? Is it clear? Does it feel relevant to me?\"",
        "\"Do I trust this? Show me social proof, evidence, or both — or I'm gone.\"",
        "\"What am I being asked to do? Is the risk acceptable? Show me the path forward.\"",
    ]

    persona_folds = monologues.get(persona.key, default_monologues)
    if fold_index < len(persona_folds):
        return persona_folds[fold_index]
    return default_monologues[fold_index % len(default_monologues)]


def _generate_fold_analyst_note(persona: Persona, fold_index: int, theme: str) -> str:
    """Generate the analyst's framework-based note for a scroll fold."""
    notes = [
        (
            f"LIFT — Value Proposition: Does this fold make it immediately "
            f"obvious what {persona.label} gains? Relevance is the gatekeeper. "
            f"If they don't feel seen, they don't scroll."
        ),
        (
            f"Cialdini — Social Proof + Authority: {persona.label} needs "
            f"{'clinical authority' if persona.key == 'therapist' else 'relatable proof'} "
            f"at this stage. Anxiety rises when evidence is missing or "
            f"feels manufactured."
        ),
        (
            f"Fogg — Prompt + Ability: Is the CTA at this fold calibrated to "
            f"{persona.label}'s ability level? If the prompt exceeds their "
            f"perceived ability (too expensive, too time-consuming, too complex), "
            f"behavior does not occur."
        ),
    ]
    return notes[fold_index] if fold_index < len(notes) else f"LIFT / Cialdini / Fogg review for {theme}."


def _generate_verdict(persona: Persona, page_path: str) -> dict:
    """Generate the closing verdict for a walkthrough."""
    confidence = 3
    clarity = 3
    relevance = 3

    # Derive scores based on persona concerns — in a real run these would
    # come from the analyst assessing each fold. Here we provide defaults
    # that the user can refine post-hoc.
    if persona.key == "anxious_professional":
        confidence = 4  # High if evidence presented; this persona WILL act if convinced
        clarity = 3
        relevance = 3
    elif persona.key == "busy_parent":
        confidence = 2
        clarity = 4  # Needs crystal clarity on time commitment
        relevance = 4  # Relatability is everything
    elif persona.key == "wellness_beginner":
        confidence = 1  # Fragile confidence — easy to break
        clarity = 4  # Beginner-friendly clarity is make-or-break
        relevance = 3
    elif persona.key == "therapist":
        confidence = 3
        clarity = 3
        relevance = 3  # Entirely dependent on evidence depth

    return {
        "monologue": (
            f"\"So... do I trust this?\n\n"
            f"My {persona.label.lower()} verdict: "
            f"{_verdict_monologue_by_persona(persona)}"
            f"\"\n\n"
            f"[The persona either takes the next step or closes the tab "
            f"based on the above analysis.]"
        ),
        "analyst_note": (
            f"Confidence: {confidence}/5 — "
            f"{'High if evidence visible' if confidence >= 4 else 'Fragile — needs reinforcement' if confidence <= 2 else 'Moderate — depends on fold execution'}.\n"
            f"Clarity: {clarity}/5 — "
            f"{'Must be immediately obvious' if clarity >= 4 else 'Average — improve headline and CTAs'}.\n"
            f"Relevance: {relevance}/5 — "
            f"{'Persona identification is critical' if relevance >= 4 else 'Needs stronger persona targeting'}.\n\n"
            f"LIFT anxiety score for this persona: "
            f"{'HIGH — guarantee, credentials, and risk reversal are urgent' if persona.key in ('anxious_professional', 'therapist') else 'MODERATE — friction is mostly about time and guilt' if persona.key == 'busy_parent' else 'HIGH — fear of not belonging is magnified'}."
        ),
        "tags": ["LIFT: Anxiety", "LIFT: Value Proposition", "Fogg: Motivation"],
        "confidence": confidence,
        "clarity": clarity,
        "relevance": relevance,
    }


def _verdict_monologue_by_persona(persona: Persona) -> str:
    verdicts = {
        "anxious_professional": (
            "if they showed me data and a real guarantee, I'm interested. "
            "If they showed me 'believe in yourself' fluff, I already left. "
            "Right now: cautious but intrigued IF the evidence holds up on the next page."
        ),
        "busy_parent": (
            "if they made me feel seen and the commitment is actually tiny, "
            "I might try it. If I felt guilty or pressured browsing: I'm out. "
            "Right now: hopeful but watching for the catch."
        ),
        "wellness_beginner": (
            "if they didn't make me feel stupid, that's already a win. "
            "I need one clear next step that feels like TRYING not COMMITTING. "
            "Right now: I might take one small step if it's safe and cheap."
        ),
        "therapist": (
            "I found what I was looking for — or I didn't. The evidence base "
            "is either there and I can evaluate it, or it's not and I move on. "
            "Right now: evaluating fit for clinical context."
        ),
    }
    return verdicts.get(persona.key, "leaning based on the evidence presented so far.")


def _generate_recommendations(persona: Persona, page_path: str) -> list[str]:
    """Generate prioritized CRO recommendations for this persona."""
    base_recs = [
        f"Ensure the hero section addresses {persona.label}'s primary objection: "
        f"'{persona.objections[0] if persona.objections else ''}'",
        f"Surface {persona.pain_points[0] if persona.pain_points else 'the core pain point'} "
        f"in the first 200px of content to signal relevance immediately",
    ]

    specific_recs = {
        "anxious_professional": [
            "Add clinical citations and quantitative outcomes to the hero section",
            "Include a 'How It Works' section that explains mechanism before benefits",
            "Offer a money-back guarantee in the first CTA fold",
            "Remove countdown timers — they trigger skepticism, not urgency",
        ],
        "busy_parent": [
            "Lead with time commitment ('3 minutes a day') in the subheadline",
            "Use parent-focused imagery (real, not stock) throughout",
            "Offer a 'try one session free' option — zero commitment entry",
            "Remove any language about 'daily commitment' or streaks — triggers failure guilt",
        ],
        "wellness_beginner": [
            "Add 'For Absolute Beginners' badge or banner to the hero",
            "Define all specialized terms on first use with a tooltip or inline explanation",
            "Show a 'Day 1 Experience' preview — what exactly happens on first use",
            "Include testimonials explicitly from beginners ('I'd never done this before')",
        ],
        "therapist": [
            "Feature clinical credentials and advisory board prominently — not buried in About",
            "Include a 'For Clinicians' section or toggle with full evidence citations",
            "Clearly state contraindications — shows clinical responsibility",
            "Offer a professional/clinical resource page separate from consumer marketing",
        ],
    }

    persona_recs = specific_recs.get(persona.key, [])
    return base_recs + persona_recs


def _condense(text: str, sentences: int = 2) -> str:
    """Return the first N sentences of a string."""
    import re
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return " ".join(parts[:sentences])


# ---------------------------------------------------------------------------
# Output formatting
# ---------------------------------------------------------------------------


def format_walkthrough_text(result: WalkthroughResult) -> str:
    """Format a walkthrough result as a human-readable script.

    Args:
        result: The walkthrough result to format.

    Returns:
        A formatted markdown string suitable for manual execution.
    """
    lines: list[str] = []
    sep = "─" * 72

    # Header
    lines.append(f"# Persona Walkthrough Script")
    lines.append(f"")
    lines.append(f"**Persona:** {result.persona_label}")
    lines.append(f"**Page:** {result.page_path}")
    lines.append(f"")
    lines.append(sep)

    # Emotional state
    lines.append(f"")
    lines.append(f"## Emotional State Before")
    lines.append(f"")
    lines.append(f"{textwrap.fill(result.emotional_state_before, width=72)}")
    lines.append(f"")

    # Trigger points
    lines.append(f"**Trigger Points (what brought them here):**")
    for t in result.trigger_points:
        lines.append(f"- {t}")
    lines.append(f"")

    # Friction points
    lines.append(f"**Friction Points (anxiety triggers to watch):**")
    for f in result.friction_points:
        lines.append(f"- {f}")
    lines.append(f"")

    # Success criteria
    lines.append(f"**Success Criteria:**")
    for s in result.success_criteria:
        lines.append(f"- [ ] {s}")
    lines.append(f"")
    lines.append(sep)

    # Walkthrough steps
    lines.append(f"")
    lines.append(f"## Walkthrough Steps")
    lines.append(f"")

    for i, step in enumerate(result.steps):
        lines.append(f"### Step {step.step_number}: {step.title}")
        lines.append(f"")
        lines.append(f"**Phase:** {step.phase}")
        lines.append(f"")
        lines.append(f"**Persona Monologue:**")
        lines.append(f"{textwrap.dedent(step.persona_monologue).strip()}")
        lines.append(f"")
        lines.append(f"**Analyst Note:**")
        lines.append(f"{textwrap.fill(step.analyst_note, width=72)}")
        lines.append(f"")
        if step.framework_tags:
            lines.append(f"**Frameworks:** {', '.join(step.framework_tags)}")
        lines.append(f"")
        if i < len(result.steps) - 1:
            lines.append(sep)
            lines.append(f"")

    # Scores
    lines.append(sep)
    lines.append(f"## Verdict Scores")
    lines.append(f"")
    lines.append(f"| Dimension | Score (out of 5) |")
    lines.append(f"|-----------|-----------------|")
    lines.append(f"| Confidence | {result.confidence_score} |")
    lines.append(f"| Clarity    | {result.clarity_score} |")
    lines.append(f"| Relevance  | {result.relevance_score} |")
    lines.append(f"")

    # Recommendations
    if result.recommendations:
        lines.append(sep)
        lines.append(f"## Recommendations")
        lines.append(f"")
        for i, rec in enumerate(result.recommendations, 1):
            lines.append(f"{i}. {rec}")
        lines.append(f"")

    lines.append(sep)
    lines.append(f"*Generated by Persona Walkthrough Specialist agent*")

    return "\n".join(lines)


def format_walkthrough_json(result: WalkthroughResult) -> str:
    """Format a walkthrough result as JSON.

    Args:
        result: The walkthrough result to serialize.

    Returns:
        A JSON string.
    """
    data = asdict(result)
    return json.dumps(data, indent=2, ensure_ascii=False)


# ---------------------------------------------------------------------------
# Persona resolution
# ---------------------------------------------------------------------------


def resolve_persona(
    persona_name: str,
    kb_personas: dict[str, Persona],
) -> tuple[Persona, bool]:
    """Resolve a persona name to a Persona object.

    Tries built-in personas first, then Knowledge-Base personas. Matching
    is case-insensitive and supports partial matching.

    Args:
        persona_name: The persona name string from the CLI.
        kb_personas: Personas loaded from Knowledge-Base.

    Returns:
        Tuple of (Persona, from_knowledge_base: bool).

    Raises:
        ValueError: If no persona matches the given name.
    """
    name_lower = persona_name.strip().lower()

    # Built-in personas (primary definitions for walkthrough)
    if name_lower in BUILTIN_PERSONAS:
        return BUILTIN_PERSONAS[name_lower], False

    # Knowledge-Base personas
    for key, persona in kb_personas.items():
        if name_lower == key or name_lower == persona.label.lower():
            logger.info("Matched persona '%s' from Knowledge-Base", persona_name)
            return persona, True

    # Fuzzy matching
    all_known: dict[str, tuple[Persona, bool]] = {}
    for key, p in BUILTIN_PERSONAS.items():
        all_known[key] = (p, False)
        all_known[p.label.lower()] = (p, False)
    for key, p in kb_personas.items():
        all_known[key] = (p, True)
        all_known[p.label.lower()] = (p, True)

    # Exact after normalization
    normalized = name_lower.replace("_", " ").replace("-", " ").strip()
    for known_key, (p, from_kb) in all_known.items():
        if known_key == normalized:
            return p, from_kb

    # Partial match
    matches: list[tuple[str, Persona, bool]] = []
    for known_key, (p, from_kb) in all_known.items():
        if normalized in known_key or known_key in normalized:
            matches.append((known_key, p, from_kb))

    if len(matches) == 1:
        logger.info("Fuzzy matched persona '%s' -> '%s'", persona_name, matches[0][0])
        return matches[0][1], matches[0][2]
    elif len(matches) > 1:
        suggestions = ", ".join(m[0] for m in matches[:5])
        raise ValueError(
            f"Ambiguous persona '{persona_name}'. Did you mean one of: {suggestions}?"
        )

    available = list(BUILTIN_PERSONAS.keys())
    raise ValueError(
        f"Unknown persona '{persona_name}'. Available: {', '.join(available)}. "
        f"Use --help for details."
    )


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog="persona-walkthrough",
        description=(
            "Generate persona-based cognitive walkthrough scripts for testing "
            "web pages, marketing assets, and product flows."
        ),
        epilog=(
            "Example:\n"
            "  python agent.py --persona \"anxious professional\" --page /checkout\n"
            "  python agent.py --persona \"busy parent\" --page /pricing --json\n"
            "  python agent.py --persona wellness_beginner --page /product/landing > walkthrough.md"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    parser.add_argument(
        "--persona",
        type=str,
        default="anxious professional",
        help=(
            "Persona to simulate. Built-in options: "
            "'anxious professional', 'busy parent', 'wellness beginner', "
            "'therapist'. Additional personas from Knowledge-Base are also "
            "loaded if available."
        ),
    )

    parser.add_argument(
        "--page",
        type=str,
        default="/",
        help="Page path or URL to walk through (e.g., '/product/checkout', '/pricing').",
    )

    parser.add_argument(
        "--json",
        action="store_true",
        default=False,
        help="Output walkthrough as JSON instead of formatted markdown script.",
    )

    parser.add_argument(
        "--kb-path",
        type=str,
        default=None,
        help=(
            "Explicit path to a Knowledge-Base customer-personas.md file. "
            "If omitted, standard repository paths are searched automatically."
        ),
    )

    parser.add_argument(
        "--list-personas",
        action="store_true",
        default=False,
        help="List all available personas and exit.",
    )

    return parser


def list_personas(kb_personas: dict[str, Persona]) -> str:
    """Build a human-readable listing of all available personas.

    Args:
        kb_personas: Personas loaded from Knowledge-Base.

    Returns:
        Formatted string listing personas.
    """
    lines = ["# Available Personas", ""]

    lines.append("## Built-in (Walkthrough Personas)")
    lines.append("")
    for key, p in BUILTIN_PERSONAS.items():
        lines.append(f"  {p.label}")
        lines.append(f"    {p.description.split('.')[0]}.")
        lines.append(f"    Use: --persona \"{key}\"")
        lines.append(f"")

    if kb_personas:
        lines.append("## Knowledge-Base (Business Personas)")
        lines.append("")
        for key, p in kb_personas.items():
            lines.append(f"  {p.label}")
            lines.append(f"    {p.description.split('.')[0]}.")
            lines.append(f"    Use: --persona \"{key}\"")
            lines.append(f"")

    return "\n".join(lines)


def main() -> None:
    """Main entry point for the Persona Walkthrough Specialist agent."""
    parser = build_parser()
    args = parser.parse_args()

    # Set log level
    if args.json:
        # Quieter in JSON mode — structure matters more than logs
        logger.setLevel(logging.WARNING)

    logger.info("Persona Walkthrough Specialist agent starting")

    # Load Knowledge-Base personas (best-effort)
    kb_personas: dict[str, Persona] = {}
    try:
        kb_personas = load_personas_from_knowledge_base(args.kb_path)
    except Exception as exc:
        logger.warning("Failed to load Knowledge-Base personas (continuing): %s", exc)

    # Handle --list-personas
    if args.list_personas:
        print(list_personas(kb_personas))
        return

    # Resolve persona
    try:
        persona, from_kb = resolve_persona(args.persona, kb_personas)
    except ValueError as exc:
        logger.error("Persona resolution failed: %s", exc)
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if from_kb:
        logger.info(
            "Using Knowledge-Base persona '%s' (may lack walkthrough-specific fields)",
            persona.label,
        )
    else:
        logger.info("Using built-in persona '%s'", persona.label)

    # Generate walkthrough
    try:
        result = generate_walkthrough(persona, args.page)
    except Exception as exc:
        logger.exception("Walkthrough generation failed")
        print(f"Error generating walkthrough: {exc}", file=sys.stderr)
        sys.exit(1)

    # Output
    try:
        if args.json:
            output = format_walkthrough_json(result)
        else:
            output = format_walkthrough_text(result)
        print(output)
    except Exception as exc:
        logger.exception("Output formatting failed")
        print(f"Error formatting output: {exc}", file=sys.stderr)
        sys.exit(1)

    logger.info("Persona walkthrough for '%s' on '%s' complete", persona.label, args.page)


if __name__ == "__main__":
    main()
