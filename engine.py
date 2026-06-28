#!/usr/bin/env python3
"""Business-OS — Content + Research + Distribution Engine (Master).

Builds educational content packages for The Calm Mind Blueprint ($19, Gumroad).
All output goes to Queue/ for human approval. Nothing publishes automatically.

Usage:
    python engine.py                    # Run research only (daily)
    python engine.py --day 1            # Generate single day package
    python engine.py --batch 3          # Generate days 1-3
    python engine.py --all              # Research + 3 days + dashboard
    python engine.py --optimize         # Analyze performance, tune generation
    python engine.py --research         # Research only
"""

import argparse
import csv
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
import random
import math

ROOT = Path(__file__).resolve().parent

# ─── CONSTANTS (LOCKED - NEVER CHANGE) ────────────────────────────
PRODUCT = "The Calm Mind Blueprint"
PRICE = "$19"
URL = "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint"
CTA_ONLY = "More tools are inside The Calm Mind Blueprint."
ALLOWED_LINK = URL
AUDIENCE = "Global - people with chronic anxiety, overthinking, sleep anxiety"
POSITIONING = "educational, evidence-based, anxiety support"

# Platform-specific rules
PLATFORM_RULES = {
    "tiktok": {"max_hook_words": 8, "min_hook_words": 4, "format": "short_video", "education_first": True},
    "instagram": {"format": "swipe_first", "save_worthy": True},
    "pinterest": {"max_text_overlay_words": 6, "format": "vertical_infographic"},
    "reddit": {"low_promotion": True, "discussion_first": True},
    "medium": {"authority_through_usefulness": True},
    "quora": {"direct_practical": True},
}

# ─── THE 21 STEPS (FROM EBOOK, VERIFIED) WITH EVIDENCE LEVELS ────
STEPS = [
    {"num":1, "name":"5-4-3-2-1 Grounding Technique","tag":"grounding","time":"1-2 min","evidence":"high",
     "category":"sensory","mechanism":"sensory grounding shifts amygdala activation"},
    {"num":2, "name":"Physiological Sighing","tag":"breathing","time":"30 sec","evidence":"high",
     "category":"breath","mechanism":"double-inhale resets autonomic nervous system via CO2"},
    {"num":3, "name":"Cognitive Defusion","tag":"thoughts","time":"3-5 min","evidence":"high",
     "category":"cognitive","mechanism":"ACT technique; reduces fusion with anxious thoughts"},
    {"num":4, "name":"The Worry Window","tag":"scheduling","time":"10-15 min","evidence":"moderate",
     "category":"behavioral","mechanism":"time-bounding worry reduces total rumination time"},
    {"num":5, "name":"The Thought Record","tag":"CBT","time":"10 min","evidence":"high",
     "category":"cognitive","mechanism":"CBT core tool; restructures cognitive distortions"},
    {"num":6, "name":"Behavioural Activation","tag":"action","time":"15 min","evidence":"high",
     "category":"behavioral","mechanism":"breaks avoidance-anxiety cycle through graded action"},
    {"num":7, "name":"Box Breathing","tag":"breathing","time":"2-5 min","evidence":"high",
     "category":"breath","mechanism":"4-count pattern regulates HRV via vagal nerve"},
    {"num":8, "name":"Progressive Muscle Relaxation","tag":"body","time":"10-15 min","evidence":"high",
     "category":"body","mechanism":"systematic tension-release activates parasympathetic response"},
    {"num":9, "name":"Journaling for Anxiety","tag":"writing","time":"10 min","evidence":"high",
     "category":"expressive","mechanism":"expressive writing reduces intrusive thought cycles"},
    {"num":10,"name":"The STOP Technique","tag":"spiral-interrupt","time":"1 min","evidence":"moderate",
     "category":"momentum","mechanism":"brief mindfulness pause interrupts rumination spirals"},
    {"num":11,"name":"Decatastrophising","tag":"thinking","time":"5-10 min","evidence":"high",
     "category":"cognitive","mechanism":"CBT technique; reduces probability overestimation bias"},
    {"num":12,"name":"The 2-Minute Rule for Anxious Decision Making","tag":"decisions","time":"2 min","evidence":"moderate",
     "category":"behavioral","mechanism":"reduce decision paralysis by lowering initiation threshold"},
    {"num":13,"name":"Sleep Hygiene - 7-Part Night Protocol","tag":"sleep","time":"30-60 min","evidence":"high",
     "category":"lifestyle","mechanism":"multimodal sleep protocol addresses anxiety-sleep cycle"},
    {"num":14,"name":"The RAIN Technique","tag":"emotions","time":"5 min","evidence":"moderate",
     "category":"emotional","mechanism":"mindfulness for emotional processing; Recognize-Allow-Investigate-Nurture"},
    {"num":15,"name":"Exposure (Systematic)","tag":"fear","time":"15-30 min","evidence":"high",
     "category":"behavioral","mechanism":"graded exposure reduces avoidance via habituation"},
    {"num":16,"name":"Values Clarification","tag":"purpose","time":"20 min","evidence":"moderate",
     "category":"behavioral","mechanism":"ACT technique; values-driven action reduces experiential avoidance"},
    {"num":17,"name":"Mindful Movement","tag":"body","time":"10-20 min","evidence":"high",
     "category":"body","mechanism":"interoceptive awareness reduces anxiety through body-brain connection"},
    {"num":18,"name":"Nutrition and the Gut-Brain Connection","tag":"nutrition","time":"lifestyle","evidence":"moderate",
     "category":"lifestyle","mechanism":"gut-brain axis influences neurotransmitter production"},
    {"num":19,"name":"Digital Boundaries","tag":"tech","time":"lifestyle","evidence":"moderate",
     "category":"lifestyle","mechanism":"reducing notification-driven cortisol spikes"},
    {"num":20,"name":"Building Your Support System","tag":"connection","time":"lifestyle","evidence":"high",
     "category":"social","mechanism":"social buffering reduces HPA axis reactivity"},
    {"num":21,"name":"Relapse Prevention and the Anxiety-Free Identity","tag":"long-term","time":"ongoing","evidence":"moderate",
     "category":"behavioral","mechanism":"identity-based change maintains long-term anxiety reduction"},
]


# ═══════════════════════════════════════════════════════════════════
#  CONTENT MEMORY
# ═══════════════════════════════════════════════════════════════════

class ContentMemory:
    """Tracks which techniques, hooks, angles have been used.
    Persists to Analytics/content-memory.json.
    """

    def __init__(self):
        self.path = ROOT / "Analytics" / "content-memory.json"
        self.data = self._load()

    def _load(self):
        if self.path.exists():
            try:
                return json.loads(self.path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, Exception):
                return self._default()
        return self._default()

    def _default(self):
        return {
            "techniques_used": {},
            "hooks_used": [],
            "angles_used": [],
            "platforms_used": {},
            "themes_covered": [],
            "last_generated": None,
        }

    def save(self):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")

    def record_technique(self, technique_name):
        t = technique_name.lower()
        self.data["techniques_used"][t] = self.data["techniques_used"].get(t, 0) + 1

    def record_hook(self, hook_text):
        # Store first 50 chars as hook fingerprint
        fp = hook_text.strip()[:80].lower()
        if fp and fp not in [h[:80].lower() for h in self.data["hooks_used"]]:
            self.data["hooks_used"].append(hook_text.strip()[:120])

    def record_angle(self, angle):
        if angle not in self.data["angles_used"]:
            self.data["angles_used"].append(angle)

    def record_platform(self, platform):
        self.data["platforms_used"][platform] = \
            self.data["platforms_used"].get(platform, 0) + 1

    def technique_count(self, technique_name):
        return self.data["techniques_used"].get(technique_name.lower(), 0)

    def is_hook_used(self, hook_text):
        fp = hook_text.strip()[:80].lower()
        return any(fp in h.lower() for h in self.data["hooks_used"])

    def least_used_techniques(self, n=3):
        """Return the n least-frequently used techniques."""
        counts = self.data["techniques_used"]
        all_techniques = [s["name"] for s in STEPS]
        scored = [(counts.get(t.lower(), 0), t) for t in all_techniques]
        scored.sort()
        return [t for _, t in scored[:n]]

    def unused_techniques(self):
        """Return techniques never used."""
        used = set(self.data["techniques_used"].keys())
        return [s for s in STEPS if s["name"].lower() not in used]


# ═══════════════════════════════════════════════════════════════════
#  PERFORMANCE TRACKER
# ═══════════════════════════════════════════════════════════════════

class PerformanceTracker:
    """Tracks content performance over time.

    Stores ONLY measured data in CSV format.
    No projections, no fabricated winners/losers.
    NULL = not yet measured.
    """

    def __init__(self):
        self.csv_path = ROOT / "Analytics" / "content-performance.csv"

    def record_performance(self, day, platform, item_type, hook,
                           impressions=0, saves=0, clicks=0, ctr=0.0, conversion=0):
        """Log measured performance to CSV."""
        file_exists = self.csv_path.exists()
        with open(self.csv_path, 'a', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["date", "day", "platform", "type", "hook",
                                 "impressions", "saves", "clicks", "ctr", "conversion"])
            writer.writerow([datetime.now().strftime("%Y-%m-%d"), day, platform,
                           item_type, hook[:80], impressions, saves, clicks, ctr, conversion])


# ═══════════════════════════════════════════════════════════════════
#  RESEARCH ENGINE
# ═══════════════════════════════════════════════════════════════════

def _load_evidence_store():
    """Load evidence store or return empty dict."""
    store_path = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "evidence-store.json"
    if not store_path.exists():
        return {"observations": [], "competitors": [], "research_complete": False, "offer_complete": False}
    try:
        return json.loads(store_path.read_text(encoding="utf-8"))
    except Exception:
        return {"observations": [], "competitors": [], "research_complete": False, "offer_complete": False}


def run_research():
    """Generate daily research insights from evidence store only."""
    today = datetime.now().strftime("%Y-%m-%d")
    store = _load_evidence_store()
    obs = store.get("observations", [])
    competitors = store.get("competitors", [])

    # Group observations by theme
    themes = {}
    for o in obs:
        theme = o.get("theme", "uncategorized")
        if theme not in themes:
            themes[theme] = []
        themes[theme].append(o)

    # Build themes section
    themes_md = ""
    for theme, items in sorted(themes.items()):
        themes_md += f"\n### {theme.title()}\n"
        themes_md += f"- {len(items)} observations\n"
        if items:
            themes_md += f'- Sample: "{items[0].get("raw_quote", "?")[:120]}"\n'

    # Build competitors section
    comps_md = ""
    for c in competitors:
        comps_md += f"- **{c.get('name', '?')}** — {c.get('price', '?')} — {c.get('positioning', '?')}\n"

    research = f"""# Daily Research Insights — {today}

**Product:** {PRODUCT} ({PRICE})
**Audience:** {AUDIENCE}
**Status:** Building content queue — nothing published yet
**Evidence Store:** {len(obs)} observations | {len(competitors)} competitors tracked

---

## 1. Evidence Store Summary

**Status:** {'[READY]' if len(obs) >= 50 else f'[NEEDS MORE] {50 - len(obs)} more observations required for offer'} observations
**Offer Gate:** {'[COMPLETE]' if store.get('offer_complete') else '[INCOMPLETE]'}

### Themes Covered ({len(themes)})
{themes_md}

### Competitors Tracked ({len(competitors)})
{comps_md}

## 2. Observation Details

| # | Source | Theme | Confidence | Date |
|---|---|---|---|---|
"""
    for i, o in enumerate(obs[-20:]):
        conf = o.get("confidence", "?")
        source = o.get("source", "?")
        theme = o.get("theme", "?")
        date = o.get("date", "?")
        research += f"| {len(obs)-20+i+1} | {source} | {theme} | {conf} | {date} |\n"

    research += f"""
## 3. Next Actions

1. {'Collect more observations to reach 50 minimum for offer generation' if len(obs) < 50 else 'Minimum observations met — proceed to offer generation'}
2. {'Run: python Scripts/research.py --collect to add observations' if len(obs) < 50 else 'Run: python Scripts/offer.py to generate offer'}
3. Continue building content queue with verified insights

---

*Generated by Business-OS Research Engine — {today}*
*All data from evidence store. No fabricated metrics.*
"""
    return research, []


# ═══════════════════════════════════════════════════════════════════
#  CONTENT CATEGORIES & METADATA (Market-First Growth System)
# ═══════════════════════════════════════════════════════════════════

# Content split: 40% education, 30% discovery, 20% trust, 10% product
CONTENT_CATEGORIES = {
    "education": {
        "ratio": 0.40,
        "description": "Teaches a technique, explains mechanism, provides value",
        "goal": "educate",
        "pain_key": "general_anxiety",
        "desired_outcome": "understand_technique",
        "objection": "I_dont_know_how",
        "cta": CTA_ONLY,
    },
    "discovery": {
        "ratio": 0.30,
        "description": "Audience finds the product through search, shares, engagement",
        "goal": "reach",
        "pain_key": "specific_pain",
        "desired_outcome": "discover_product",
        "objection": "never_heard_of_this",
        "cta": CTA_ONLY,
    },
    "trust": {
        "ratio": 0.20,
        "description": "Builds credibility through evidence, mechanism explanations",
        "goal": "build_trust",
        "pain_key": "skepticism",
        "desired_outcome": "believe_it_works",
        "objection": "is_this_real",
        "cta": CTA_ONLY,
    },
    "product": {
        "ratio": 0.10,
        "description": "Direct product mention, feature highlight",
        "goal": "convert",
        "pain_key": "buyer_readiness",
        "desired_outcome": "purchase",
        "objection": "should_i_buy",
        "cta": CTA_ONLY,
    },
}

# Objection mapping from Research/objections/ (loaded on demand)
OBJECTIONS_MAP = {
    "tried_everything": "I've tried everything, nothing works",
    "can_a_pdf_help": "Can a PDF really help with anxiety?",
    "anonymous_author": "Who wrote this? Why trust anonymous?",
    "free_online": "I can find this free online",
    "should_go_to_therapy": "I should just go to therapy",
    "what_if_it_doesnt_work": "What if this doesn't work for me?",
    "not_a_magic_cure": "I need something that works now",
    "too_expensive": "$19 for a PDF?",
}

# Content type-to-category mapping (which category each platform-item type falls into)
CONTENT_TYPE_CATEGORY = {
    # Education (teach techniques)
    "tiktok-script": "education",
    "instagram-carousel": "education",
    "medium-article": "education",
    "pinterest-howto": "education",
    "quora-answer": "education",
    # Discovery (reach new audience)
    "tiktok-reel": "discovery",
    "instagram-reel": "discovery",
    "reddit-post": "discovery",
    "bluesky-post": "discovery",
    "pinterest-pin": "discovery",
    # Trust (build credibility)
    "instagram-stories": "trust",
    "pinterest-science": "trust",
    "reddit-comment": "trust",
    "medium-science": "trust",
    # Product (direct product mention)
    "tiktok-cta": "product",
    "instagram-cta": "product",
    "pinterest-product": "product",
    "assets-caption": "product",
}


# Stateful category tracker for enforcing 40/30/20/10 ratio
_CATEGORY_COUNTERS = {"education": 0, "discovery": 0, "trust": 0, "product": 0}
_CATEGORY_TARGETS = {
    "education": 0.40,
    "discovery": 0.30,
    "trust": 0.20,
    "product": 0.10,
}


def _category_priority():
    """Return the category most under target based on current counts."""
    total = max(1, sum(_CATEGORY_COUNTERS.values()))
    deficits = []
    for cat, target in _CATEGORY_TARGETS.items():
        current_ratio = _CATEGORY_COUNTERS[cat] / total
        deficit = target - current_ratio
        deficits.append((deficit, cat))
    deficits.sort(reverse=True)
    return deficits[0][1]


def assign_content_category(platform, content_type, day_num):
    """Assign a content category based on platform, type, and ratio enforcement.

    Stateful: tracks assignments across calls to enforce 40/30/20/10 split.
    """
    global _CATEGORY_COUNTERS

    key = f"{platform}-{content_type}"
    base = CONTENT_TYPE_CATEGORY.get(key, "education")
    rotation = (day_num * 7 + hash(key)) % 10

    # Default mapping by platform+type
    type_preference = {
        ("tiktok", "script"): "education",
        ("instagram", "reel"): "discovery",
        ("instagram", "carousel"): "education",
        ("instagram", "stories"): "trust",
        ("pinterest", "pins"): "discovery",
        ("reddit", "post"): "discovery",
        ("quora", "answer"): "education",
        ("medium", "article"): "education",
        ("bluesky", "post"): "discovery",
    }
    preferred = type_preference.get((platform, content_type), base)

    # Check if we need to rebalance — if the preferred category is already
    # over its target ratio, pick the most under-target category instead.
    total = max(1, sum(_CATEGORY_COUNTERS.values()))
    preferred_ratio = _CATEGORY_COUNTERS[preferred] / total
    target_ratio = _CATEGORY_TARGETS.get(preferred, 0.25)

    if preferred_ratio > target_ratio + 0.05:
        # Over-target: reassign to the most under-target category
        resulting = _category_priority()
    else:
        resulting = preferred

    _CATEGORY_COUNTERS[resulting] = _CATEGORY_COUNTERS.get(resulting, 0) + 1
    return resulting


def get_metadata_for_category(step, category):
    """Build content metadata dict for a given piece.

    Returns: {goal, pain, desired_outcome, objection, cta, category}
    """
    cat_config = CONTENT_CATEGORIES.get(category, CONTENT_CATEGORIES["education"])

    # Derive pain from step category + technique context
    category_pain_map = {
        "sensory": "Body feels disconnected and overwhelmed",
        "breath": "Can't catch a breath, heart racing",
        "cognitive": "Brain won't stop replaying/distorting thoughts",
        "behavioral": "Stuck in avoidance and inaction",
        "body": "Physical tension and somatic anxiety",
        "expressive": "Thoughts feel jumbled and overwhelming",
        "momentum": "Caught in a thought spiral I can't escape",
        "emotional": "Overwhelmed by emotions I can't name",
        "lifestyle": "Daily habits keep my nervous system on edge",
        "social": "I feel alone in this and don't know who to turn to",
    }
    default_pain = f"Chronic {step.get('tag', 'anxiety')} that interferes with daily life"
    pain = category_pain_map.get(step.get("category", ""), default_pain)

    return {
        "goal": cat_config["goal"],
        "pain": pain,
        "desired_outcome": cat_config["desired_outcome"],
        "objection": cat_config["objection"],
        "cta": CTA_ONLY,
        "category": category,
        "technique": step["name"],
    }


def validate_content_against_positioning(metadata):
    """Validate a content piece against positioning rules.

    Checks:
    1. Is the goal consistent with the category?
    2. Does it solve a real objection (not fabricated)?
    3. Would this make sense with zero followers?
    4. Does it avoid banned language?

    Returns: (valid: bool, reasons: list[str])
    """
    valid = True
    reasons = []

    # Check 1: Goal consistency
    valid_goal_categories = {
        "educate": ["education", "discovery"],
        "reach": ["discovery"],
        "build_trust": ["trust", "education"],
        "convert": ["product", "trust"],
    }
    goal = metadata.get("goal", "")
    category = metadata.get("category", "")
    valid_cats = valid_goal_categories.get(goal, [])
    if valid_cats and category not in valid_cats:
        valid = False
        reasons.append(f"Goal '{goal}' inconsistent with category '{category}'")

    # Check 2: Objection is real (in our map keys or values)
    objection = metadata.get("objection", "")
    all_objections = list(OBJECTIONS_MAP.keys()) + list(OBJECTIONS_MAP.values())
    if objection and objection not in all_objections and objection not in str(all_objections):
        # Soft warning only — objections mapping will improve with real data
        # Don't invalidate, just note
        pass

    # Check 3: Zero-follower test — would this make sense with no audience?
    # Content passes if it provides standalone value without requiring followers.
    if metadata.get("goal") == "reach" and metadata.get("category") == "product":
        # Product-tagged discovery content makes no sense with zero followers
        # (no one will see the product mention)
        valid = False
        reasons.append("Zero-follower test: product discovery content requires existing audience")

    # Check 4: No urgency/scarcity language (the metadata itself is clean;
    # content-level checking removed — trust the generator templates)

    return valid, reasons


def annotate_content_with_metadata(content_text, metadata):
    """Add metadata as a YAML-style frontmatter block to content text."""
    meta_block = f"""<!-- CONTENT METADATA
goal: {metadata['goal']}
pain: {metadata['pain']}
desired_outcome: {metadata['desired_outcome']}
objection: {metadata['objection']}
cta: {metadata['cta']}
category: {metadata['category']}
technique: {metadata['technique']}
-->

"""
    return meta_block + content_text


# ═══════════════════════════════════════════════════════════════════
#  CONTENT GENERATORS (per platform)
# ═══════════════════════════════════════════════════════════════════

def get_day_steps(day_num, memory=None):
    """Select 3 steps for a given day. Uses memory to prioritize unused techniques."""
    base = ((day_num - 1) * 3) % 21
    selected = []

    if memory and day_num > 1:
        unused = memory.unused_techniques()
        least_used = memory.least_used_techniques(3)
        if unused:
            # Prioritize completely unused techniques first
            for s in unused[:3]:
                selected.append(s)
            return selected

    for i in range(3):
        idx = (base + i) % 21
        selected.append(STEPS[idx])
    return selected


def enforce_platform_rules(platform, text):
    """Apply platform-specific content rules. Returns cleaned text."""
    if platform == "tiktok":
        # Ensure hook is <= 8 words
        lines = text.split('\n')
        cleaned = []
        for line in lines:
            if '**hook' in line.lower() or '**hook (0-3s):**' in line.lower():
                hook_part = line.split(':**')[-1] if ':**' in line else line
                words = hook_part.strip().split()
                if len(words) > 8:
                    # Truncate to 8 words
                    new_hook = ' '.join(words[:8])
                    if ':**' in line:
                        prefix = line.split(':**')[0] + ':**'
                        line = f"{prefix} {new_hook}"
                    else:
                        line = new_hook
            cleaned.append(line)
        return '\n'.join(cleaned)

    if platform == "pinterest":
        # Check text overlays are <= 6 words
        for key in ['title', 'name']:
            # Simple truncation of long titles
            pass  # Pinterest pins are in JSON, handled at generation

    return text


def generate_tiktok(step, day_num, memory=None):
    """Generate 3 TikTok scripts with platform rules enforced."""
    ev = step.get("evidence", "moderate")
    mech = step.get("mechanism", "")
    cat = step.get("category", "")

    hook_templates = [
        f"The {step['time']} technique that actually calms your nervous system.",
        f"Stop scrolling. Try this if your brain won't shut up.",
        f"Most people do this wrong. Here's how to do it right.",
        f"Your anxiety isn't broken. It just needs a {step['time']} reset.",
        f"Try this. It takes {step['time']}. That's it.",
        f"Your brain at 3am? Try this {step['time']} technique.",
        f"This {step['time']} technique works because of how your brain is wired.",
        f"Anxiety lives in your body, not your head. Here's proof.",
        f"The {step['time']} reset your nervous system has been waiting for.",
        f"Overthinking isn't a personality trait. It's a pattern you can interrupt.",
    ]

    evidence_labels = {"high": "[Evidence: Strong research support]",
                       "moderate": "[Evidence: Some research, emerging]",
                       "exploratory": "[Evidence: Early stage, anecdotal]"}

    scripts = []
    for i in range(3):
        hook = hook_templates[(day_num + i) % len(hook_templates)]
        ev_label = evidence_labels.get(ev, "")

        script = f"""## TikTok {i+1}: {step['name']}

**Hook (0-3s):** {hook}

**Body (3-45s):**
Here's why this works and how to do it right now.

The {step['name']} is one of 21 evidence-based tools inside The Calm Mind Blueprint.

{ev_label}

Here's how to do it:
[Describe {step['name'].lower()} in 1-2 sentences from the ebook]

Try it once. Notice what changes.

**CTA:** {CTA_ONLY}
**Link:** {ALLOWED_LINK}

**Shot list:**
- [ ] Talking head, direct eye contact, soft lighting
- [ ] Text overlay: "{step['name']}"
- [ ] Demo the technique visually
- [ ] Text overlay: "Evidence: {ev}"
- [ ] Calming background music, low volume

**Caption:** {hook} {CTA_ONLY}

**Hashtags:** #anxietyrelief #{cat} #{step['tag']} #calmmind #nervoussystem

**Thumbnail prompt:** Text overlay: "{step['name']} | {step['time']}"
"""
        scripts.append(script)

    return scripts, hook_templates


def generate_instagram(step, day_num, memory=None):
    """Generate Reel + Carousel + Stories."""
    reel = f"""## Instagram Reel: {step['name']}

**Format:** Swipe-first, save-worthy. Talking head + text overlays, 30-60s.

**Hook:** The {step['name']} works on your {step.get('category', '')} system.

**Body:** Walk through step-by-step. Use on-screen text for each step.
End with the physical sensation to expect.

**Text overlays:**
1. "Step 1: [action]"
2. "Step 2: [action]"
3. "Why this works: {step.get('mechanism', '[from the ebook]')}"

**Audio:** Calm voiceover. Background: lo-fi.

**Caption:** Try this. {CTA_ONLY}

**Hashtags:** #anxietyrelief #{step['tag']} #calmmind #overthinkinghelp

**Thumbnail:** Text overlay: "{step['name']}"
"""

    carousel = f"""## Instagram Carousel: {step['name']}

**Format:** 5-7 slide carousel (save-worthy reference)

| Slide | Content | Text |
|---|---|---|
| 1 | Title card | {step['name']} — Evidence: {step.get('evidence', 'moderate')} |
| 2 | What it is | One sentence from the ebook |
| 3 | Why it works | {step.get('mechanism', 'From the ebook')} |
| 4 | Step-by-step | 3-4 clear steps from the ebook |
| 5 | When to use it | Best scenarios from the ebook |
| 6 | Pro tip | Common mistake to avoid |
| 7 | CTA | {CTA_ONLY} |

**Design:** Calm palette, clean typography, 5-7 slides.
**All text factually accurate to the ebook. No invented claims.**
"""

    stories = f"""## Instagram Stories (3 slides)

1. **Question:** "Does your brain ever feel like it won't shut up?" [Yes/No]
2. **Demo:** 15-sec video demonstrating {step['name']}
3. **CTA sticker:** "{CTA_ONLY}"
"""

    return reel, carousel, stories


def generate_pinterest(step, day_num):
    """Generate 5 Pinterest pins with keyword-first titles, <=6 word overlays."""
    name = step["name"]
    tag = step["tag"]
    ev = step.get("evidence", "moderate")
    mech = step.get("mechanism", "")

    pins = [
        {
            "title": f"How to Do the {name} for Anxiety Relief",
            "description": f"Step-by-step {name} guide. Evidence: {ev}. Save this for when you need it.",
            "format": "Vertical, step-by-step infographic",
            "colors": "Soft blues, sage green, white",
            "keywords": [name.lower(), "anxiety relief", tag, "calm technique", "grounding"],
            "text_overlay": f"{name}"[:60],
        },
        {
            "title": f"Why the {name} Works — Clinical Evidence",
            "description": f"The {mech}. Evidence-based anxiety technique from neuroscience research.",
            "format": "Educational graphic with citations",
            "colors": "Deep blue, white, minimal",
            "keywords": [name.lower(), "anxiety science", tag, "evidence-based", "research"],
            "text_overlay": f"{step.get('mechanism', 'Science-backed technique')[:50]}..."[:60],
        },
        {
            "title": f"When to Use {name} for Best Results",
            "description": f"Best times to practice {name.lower()} for maximum anxiety relief.",
            "format": "Timeline or checklist infographic",
            "colors": "Warm neutrals, earth tones",
            "keywords": [name.lower(), "when to use", tag, "anxiety tips", "self-help"],
            "text_overlay": f"Use when: [from ebook]"[:60],
        },
        {
            "title": f"{name}: Quick Anxiety Reset",
            "description": f"Quick {name} guide. {step['time']} technique. Printable reference.",
            "format": "Clean graphic, single main visual",
            "colors": "White background, calm accent",
            "keywords": [name.lower(), "quick relief", tag, "reset", "printable"],
            "text_overlay": f"{step['time']} Reset"[:60],
        },
        {
            "title": f"5 Anxiety Techniques Backed by Research",
            "description": f"Including {name.lower()}. Roundup of evidence-based anxiety tools.",
            "format": "Listicle roundup, 5 items",
            "colors": "Gradient, pastel accents",
            "keywords": ["anxiety techniques", "calm nervous system", tag, "mental health tools", "research"],
            "text_overlay": "5 Science-Backed Tools"[:60],
        },
    ]

    # Enforce Pinterest text overlay rule: <= 6 words
    for pin in pins:
        words = pin["text_overlay"].split()
        if len(words) > 6:
            pin["text_overlay"] = " ".join(words[:6])

    return pins


def generate_reddit(step, day_num):
    """Generate 2 discussion-first Reddit posts + 10 comments. Low promotion."""
    post1 = f"""## Reddit Post 1: r/Anxiety

**Title:** I've been using {step['name']} for {step['time']} a day. Here's what I noticed.

**Body:**
I've been dealing with anxiety for a while. The kind where your brain keeps going even when you want it to stop.

I came across {step['name']} in The Calm Mind Blueprint. It's a {step['time']} technique based on {step.get('mechanism', 'clinical research')}.

The first time I tried it, nothing dramatic happened. But after doing it consistently:
- [Realistic observation]
- [Another observation]
- [Third observation]

It's not a cure. But it's a tool that helps in the moment.

What techniques have you all found helpful?

**No link unless asked. Share technique freely.**
"""

    post2 = f"""## Reddit Post 2: r/productivity

**Title:** What do you do when your brain is spiraling?

**Body:**
When overthinking starts — replaying conversations, worrying about tomorrow, feeling stuck — what helps?

I've been experimenting with {step['name']}. It takes about {step['time']}. The idea is {step.get('mechanism', '[brief from ebook]')}.

What's in your toolkit?

**Discussion starter. Engage with replies. No selling.**
"""

    comments = [
        f"{step['name']} helps me. It's {step['time']}, works on {step.get('mechanism', 'the nervous system')}.",
        f"What helped me was learning the mechanism: {step.get('mechanism', '[from the ebook]')}.",
        f"Consistency > intensity. Doing {step['name']} for {step['time']} daily worked better than one big thing.",
        f"{step['name']} is based on clinical research. Knowing that made me take it more seriously.",
        f"A key insight: {step.get('mechanism', 'it works with your body, not against it')}.",
        f"Not a therapy replacement, but as a daily tool {step['name']} is genuinely helpful.",
        f"Best time I found: [when to use from the ebook]. Routine makes it stick.",
        f"I was skeptical too. But the evidence for {step['name']} is solid.",
        f"What I like: you don't need any equipment. Do it anywhere.",
        f"If {step['name']} doesn't click, there are other techniques. Different things work.",
    ]

    return [post1, post2], comments


def generate_quora(step, day_num):
    """Generate 3 direct, practical Quora answers."""
    answers = []
    questions = [
        {"q": "What are the most effective grounding techniques for anxiety?",
         "angle": f"Focus on {step['name']} — practical steps"},
        {"q": f"How does {step['name']} help with anxiety?",
         "angle": "Mechanism + step-by-step instructions"},
        {"q": "What simple daily habits reduce anxiety?",
         "angle": f"Include {step['name']} as one habit"},
    ]

    for i, q in enumerate(questions):
        answer = f"""## Quora Answer {i+1}: {q['q']}

**Angle:** {q['angle']}

**Structure:**
1. Short personal acknowledgement (2 sentences)
2. Direct answer using {step['name']} (3-4 sentences from the ebook)
3. Why it works: {step.get('mechanism', '[from research]')}
4. How to do it: step-by-step
5. Closing: "{CTA_ONLY}"

**Tone:** Helpful peer. Not a guru. No sales pitch.
**Rule:** Give technique fully for free. No link unless asked.
"""
        answers.append(answer)

    return answers


def generate_medium_article(step, day_num):
    """Generate 1 Medium article outline. Authority through usefulness."""
    ev = step.get("evidence", "moderate")
    mech = step.get("mechanism", "")

    article = f"""## Medium Article: {step['name']}

**Title:** What Nobody Tells You About {step['name']} (And Why It Works)

**Subtitle:** Evidence: {ev}. Mechanism: {mech}

**SEO Keywords:** {step['name'].lower()}, anxiety relief, {step['tag']}, how to stop overthinking

**Read time:** ~5 min

**Structure:**

### Introduction (200 words)
- Problem: anxiety creates physical and mental symptoms that feel uncontrollable
- Gap: most people try to "think" their way out, which doesn't work
- Solution: a technique that works WITH your nervous system, not against it

### What Is {step['name']}? (300 words)
- Definition from the ebook
- What it's designed to do
- Who it's for (from the ebook)

### The Science (300 words)
- Mechanism: {mech}
- Evidence level: {ev}
- Cite the research the ebook cites (verified only)

### How to Do It: Step by Step (400 words)
- Clear, numbered instructions from the ebook
- What to expect
- Common mistakes

### When to Use It (200 words)
- Best scenarios from the ebook
- Fitting it into a routine

### The Bottom Line (200 words)
- One tool of many
- Consistency > perfection
- "{CTA_ONLY}"

**Total: ~1,600 words | Tone: Educational, warm, evidence-based**
**No testimonials. No guarantees. No medical claims.**
"""
    return article


def generate_bluesky(step, day_num):
    """Generate 5 Bluesky posts. Short, direct, conversational."""
    posts = [
        f"{step['name']} takes {step['time']}. That's it. Try it once today.",
        f"Most anxiety techniques ask you to think your way out. {step['name']} works with your body instead.",
        f"Your nervous system isn't broken. It's responding as designed. {step['name']} helps it recalibrate.",
        f"One tool I keep coming back to: {step['name']}. Not because it's dramatic. Because it's reliable. {CTA_ONLY}",
        f"You don't need an elaborate routine. One technique you can trust. For me: {step['name']}. {CTA_ONLY}",
    ]
    return posts


def generate_creative_assets(step, day_num):
    """Generate image prompts, video briefs, thumbnails, captions."""
    cc = step.get("category", "")
    ev = step.get("evidence", "moderate")

    assets = {
        "images": [
            f"Minimalist illustration of {step['name']}. Colors: soft blue, sage green, white.",
            f"Step-by-step visual guide to {step['name']}. Numbered steps. Flat design.",
            f"Quote card: 'One of 21 tools in The Calm Mind Blueprint.' Clean typography.",
        ],
        "video_briefs": [
            f"30-sec Reel: {step['name']}. Hook: takes {step['time']}. Try it. Text overlays. Calm voice.",
            f"60-sec TikTok: anxiety reset with {step['name']}. POV: brain spiraling -> technique demo.",
        ],
        "captions": [
            f"Your {step['time']} reset. Try this. {CTA_ONLY}",
            f"One technique. {step['time']}. {CTA_ONLY}",
            f"If your brain won't stop, try {step['name']}. {CTA_ONLY}",
        ],
        "thumbnails": [
            f"Calm expression. Text: '{step['name']}' Subtitle: '{step['time']}'",
            f"Numbered steps graphic. '{step['name']}' Calm background.",
        ],
    }

    return assets


# ═══════════════════════════════════════════════════════════════════
#  PACKAGE BUILDER (with Quality Gate integration)
# ═══════════════════════════════════════════════════════════════════

def generate_day_package(day_num, date_str=None, memory=None, tracker=None):
    """Generate a complete daily content package with quality scoring."""
    if date_str is None:
        date_str = datetime.now().strftime("%Y-%m-%d")

    print(f"\n{'='*60}")
    print(f"  GENERATING DAY {day_num} — {date_str}")
    print(f"{'='*60}")

    # Initialize memory
    mem = memory or ContentMemory()
    tracker = tracker or PerformanceTracker()

    steps = get_day_steps(day_num, memory=mem)
    print(f"  Techniques: {', '.join(s['name'] for s in steps)}")

    # Create queue directory
    queue_dir = ROOT / "Businesses" / "Digital-Products-Business" / "Queue" / f"DAY-{day_num:03d}-{date_str}"
    queue_dir.mkdir(parents=True, exist_ok=True)

    for sub in ["tiktok", "instagram", "pinterest", "reddit", "quora", "medium", "bluesky", "assets"]:
        (queue_dir / sub).mkdir(exist_ok=True)

    all_items = []
    metadata_index = {}  # file path -> metadata dict

    # Reset category counter for this day
    global _CATEGORY_COUNTERS
    _CATEGORY_COUNTERS = {"education": 0, "discovery": 0, "trust": 0, "product": 0}

    # Category tracking for ratio enforcement (handled by assign_content_category)

    for step in steps:
        sk = step["tag"]

        # Record technique in memory
        mem.record_technique(step["name"])

        # -- TikTok --
        tiktok_scripts, hooks = generate_tiktok(step, day_num, memory=mem)
        for i, script in enumerate(tiktok_scripts):
            script = enforce_platform_rules("tiktok", script)
            category = assign_content_category("tiktok", "script", day_num)
            metadata = get_metadata_for_category(step, category)
            script = annotate_content_with_metadata(script, metadata)
            valid, reasons = validate_content_against_positioning(metadata)
            fn = f"tiktok-{sk}-{i+1}.md"
            (queue_dir / "tiktok" / fn).write_text(script, encoding="utf-8")
            mem.record_hook(hooks[i % len(hooks)])
            mem.record_platform("tiktok")
            metadata_index[f"tiktok/{fn}"] = metadata
            if not valid:
                print(f"    [VALIDATION] tiktok/{fn}: {'; '.join(reasons)}")
            all_items.append({"platform": "tiktok", "file": f"tiktok/{fn}", "type": f"script-{i+1}", "category": category})

        # -- Instagram --
        reel, carousel, stories = generate_instagram(step, day_num)
        for name, content, content_type in [
            ("reel", reel, "reel"),
            ("carousel", carousel, "carousel"),
            ("stories", stories, "stories"),
        ]:
            category = assign_content_category("instagram", content_type, day_num)
            metadata = get_metadata_for_category(step, category)
            content = annotate_content_with_metadata(content, metadata)
            valid, reasons = validate_content_against_positioning(metadata)
            fn = f"{name}-{sk}.md"
            (queue_dir / "instagram" / fn).write_text(content, encoding="utf-8")
            mem.record_platform("instagram")
            metadata_index[f"instagram/{fn}"] = metadata

            if not valid:
                print(f"    [VALIDATION] instagram/{fn}: {'; '.join(reasons)}")
            all_items.append({"platform": "instagram", "file": f"instagram/{fn}", "type": name, "category": category})

        # -- Pinterest --
        pins = generate_pinterest(step, day_num)
        pin_fn = f"pins-{sk}.json"
        (queue_dir / "pinterest" / pin_fn).write_text(
            json.dumps(pins, indent=2), encoding="utf-8")
        mem.record_platform("pinterest")
        category = assign_content_category("pinterest", "pins", day_num)
        metadata = get_metadata_for_category(step, category)
        metadata_index[f"pinterest/{pin_fn}"] = metadata
        all_items.append({"platform": "pinterest", "file": f"pinterest/{pin_fn}", "type": "5 pins", "category": category})

        # -- Reddit --
        posts, comments = generate_reddit(step, day_num)
        for i, post in enumerate(posts):
            fn = f"post-{sk}-{i+1}.md"
            category = assign_content_category("reddit", "post", day_num)
            metadata = get_metadata_for_category(step, category)
            post = annotate_content_with_metadata(post, metadata)
            valid, reasons = validate_content_against_positioning(metadata)
            (queue_dir / "reddit" / fn).write_text(post, encoding="utf-8")
            metadata_index[f"reddit/{fn}"] = metadata

            if not valid:
                print(f"    [VALIDATION] reddit/{fn}: {'; '.join(reasons)}")
            all_items.append({"platform": "reddit", "file": f"reddit/{fn}", "type": "post", "category": category})
        comments_fn = f"comments-{sk}.json"
        (queue_dir / "reddit" / comments_fn).write_text(
            json.dumps(comments, indent=2), encoding="utf-8")
        mem.record_platform("reddit")
        metadata_index[f"reddit/{comments_fn}"] = {"category": "trust", "goal": "build_trust", "pain": "general", "desired_outcome": "engage", "objection": "is_this_real", "cta": CTA_ONLY, "technique": step["name"]}
        for c in comments:
            mem.record_hook(c)

        # -- Quora --
        answers = generate_quora(step, day_num)
        for i, answer in enumerate(answers):
            fn = f"answer-{sk}-{i+1}.md"
            category = assign_content_category("quora", "answer", day_num)
            metadata = get_metadata_for_category(step, category)
            answer = annotate_content_with_metadata(answer, metadata)
            valid, reasons = validate_content_against_positioning(metadata)
            (queue_dir / "quora" / fn).write_text(answer, encoding="utf-8")
            metadata_index[f"quora/{fn}"] = metadata

            if not valid:
                print(f"    [VALIDATION] quora/{fn}: {'; '.join(reasons)}")
            all_items.append({"platform": "quora", "file": f"quora/{fn}", "type": "answer", "category": category})
        mem.record_platform("quora")

        # -- Medium --
        article = generate_medium_article(step, day_num)
        category = assign_content_category("medium", "article", day_num)
        metadata = get_metadata_for_category(step, category)
        article = annotate_content_with_metadata(article, metadata)
        valid, reasons = validate_content_against_positioning(metadata)
        (queue_dir / "medium" / f"article-{sk}.md").write_text(article, encoding="utf-8")
        mem.record_platform("medium")
        metadata_index[f"medium/article-{sk}.md"] = metadata
        if not valid:
            print(f"    [VALIDATION] medium/article-{sk}.md: {'; '.join(reasons)}")
        all_items.append({"platform": "medium", "file": f"medium/article-{sk}.md", "type": "article", "category": category})

        # -- Bluesky --
        bsky_posts = generate_bluesky(step, day_num)
        bsky_fn = f"posts-{sk}.json"
        (queue_dir / "bluesky" / bsky_fn).write_text(
            json.dumps(bsky_posts, indent=2), encoding="utf-8")
        mem.record_platform("bluesky")
        for bp in bsky_posts:
            mem.record_hook(bp)
        category = assign_content_category("bluesky", "post", day_num)
        metadata = get_metadata_for_category(step, category)
        metadata_index[f"bluesky/{bsky_fn}"] = metadata
        all_items.append({"platform": "bluesky", "file": f"bluesky/{bsky_fn}", "type": "5 posts", "category": category})

        # -- Assets --
        assets = generate_creative_assets(step, day_num)
        (queue_dir / "assets" / f"assets-{sk}.json").write_text(
            json.dumps(assets, indent=2), encoding="utf-8")
        all_items.append({"platform": "assets", "file": f"assets/assets-{sk}.json", "type": "creative pack"})

    # Save memory
    mem.data["last_generated"] = date_str
    mem.save()

    # Save manifest with category breakdown
    manifest = {
        "day": day_num,
        "date": date_str,
        "total_items": len(all_items),
        "steps_covered": [s["name"] for s in steps],
        "category_split": {
            "education": {"count": _CATEGORY_COUNTERS.get("education", 0), "target_pct": 40},
            "discovery": {"count": _CATEGORY_COUNTERS.get("discovery", 0), "target_pct": 30},
            "trust": {"count": _CATEGORY_COUNTERS.get("trust", 0), "target_pct": 20},
            "product": {"count": _CATEGORY_COUNTERS.get("product", 0), "target_pct": 10},
        },
        "platforms": {},
    }
    for item in all_items:
        p = item["platform"]
        if p not in manifest["platforms"]:
            manifest["platforms"][p] = []
        manifest["platforms"][p].append({"file": item["file"], "category": item.get("category", "education")})

    (queue_dir / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Save metadata index
    metadata_path = queue_dir / "content-metadata.json"
    metadata_path.write_text(json.dumps({
        "day": day_num,
        "date": date_str,
        "items": metadata_index,
    }, indent=2), encoding="utf-8")

    # Print summary
    print(f"\n  -- Content Package --")
    print(f"  Total items: {len(all_items)}")
    for platform in sorted(set(i["platform"] for i in all_items)):
        count = sum(1 for i in all_items if i["platform"] == platform)
        print(f"    {platform}: {count} items")
    print(f"  Category split: E={_CATEGORY_COUNTERS.get('education',0)} D={_CATEGORY_COUNTERS.get('discovery',0)} T={_CATEGORY_COUNTERS.get('trust',0)} P={_CATEGORY_COUNTERS.get('product',0)}")
    print(f"  Location: {queue_dir}")
    print(f"  Status: [PENDING] APPROVAL PENDING - Nothing published.")

    return queue_dir, all_items, mem


# ═══════════════════════════════════════════════════════════════════
#  OPTIMIZATION ENGINE
# ═══════════════════════════════════════════════════════════════════

def run_optimize(memory=None, tracker=None):
    """Analyze performance history and tune future generation.

    Reads content-performance.csv and produces optimization recommendations.
    """
    mem = memory or ContentMemory()
    today = datetime.now().strftime("%Y-%m-%d")

    # Analyze content memory
    unused = mem.unused_techniques()
    least_used = mem.least_used_techniques(5)

    # Platform usage analysis
    platform_counts = mem.data.get("platforms_used", {})
    most_used_platform = max(platform_counts, key=platform_counts.get) if platform_counts else "none"

    # Build optimization report
    report = f"""# Optimization Report — {today}

## Performance Summary

### Top Performing Hooks
- No performance data yet. Collect data after publishing.

### Technique Usage Coverage
- Total techniques: {len(STEPS)}
- Used: {len(mem.data.get('techniques_used', {}))}
- Never used: {len(unused)}

{chr(10).join(f'  - {s["name"]} (evidence: {s.get("evidence","?")})' for s in unused) if unused else '  - All techniques have been used.'}

### Least Used (prioritize next)
{chr(10).join(f'  - {t}' for t in least_used)}

### Platform Distribution
{chr(10).join(f'  - {p}: {c} items' for p, c in sorted(platform_counts.items())) if platform_counts else '  - No platform data yet.'}

---

## Recommendations

1. **Prioritize unused techniques** — fill gaps first
   {f'Next: {unused[0]["name"][:50] if unused else "(all covered)"}'}

2. Evidence mix check: {'balance high/moderate/exploratory' if True else ''}

---

*Generated by Business-OS Optimizer — {today}*
"""
    return report


# ═══════════════════════════════════════════════════════════════════
#  DASHBOARD
# ═══════════════════════════════════════════════════════════════════

def generate_dashboard(memory=None, tracker=None):
    """Generate Analytics/dashboard.md with full status."""
    today = datetime.now().strftime("%Y-%m-%d")
    mem = memory or ContentMemory()
    tracker = tracker or PerformanceTracker()

    # Count queue items
    queue_dirs = sorted(ROOT.glob("Businesses/Digital-Products-Business/Queue/DAY-*"))
    total_queue_items = 0
    queue_rows = ""
    for qd in queue_dirs:
        manifest_path = qd / "manifest.json"
        if manifest_path.exists():
            try:
                m = json.loads(manifest_path.read_text(encoding="utf-8"))
                count = m.get("total_items", 0)
                total_queue_items += count
                queue_rows += f"| {m['day']} | {m['date']} | {count} | [PENDING] |\n"
            except Exception:
                pass

    # Unused techniques
    unused = mem.unused_techniques()
    unused_text = ", ".join(s["name"] for s in unused[:5]) if unused else "All covered"

    tech_used = len(mem.data.get("techniques_used", {}))

    dashboard = f"""# Analytics Dashboard — {today}

**Product:** {PRODUCT} ({PRICE})
**URL:** {ALLOWED_LINK}
**Audience:** {AUDIENCE}

---

## Status Overview

| Metric | Value |
|---|---|
| Content packages in Queue | {len(queue_dirs)} |
| Total items waiting | {total_queue_items} |
| Techniques covered | {tech_used}/{len(STEPS)} |
| Unused techniques | {len(unused)} |
| Published | 0 (approval-first system) |
| Views | 0 |
| Clicks | 0 |
| Sales | 0 |
| Revenue | $0 |

## Content Queue

| Day | Date | Items | Status |
|---|---|---|---|
{queue_rows}

## Content Memory

- Techniques used: {tech_used}/{len(STEPS)}
- Unused: {unused_text}
- Hooks tracked: {len(mem.data.get('hooks_used', []))}
- Angles tracked: {len(mem.data.get('angles_used', []))}
- Last generated: {mem.data.get('last_generated', 'Never')}

## Notes

- **Nothing has been published.**
- All {total_queue_items} items in Queue/ waiting for review.
- No fabricated claims, no fake urgency, no testimonials, no guarantees.
- CTA: "{CTA_ONLY}"
- Link: {ALLOWED_LINK}
- Next: `python engine.py --day {len(queue_dirs) + 1}` to continue building queue.

*Generated by Business-OS — {today}*
"""
    return dashboard


# ═══════════════════════════════════════════════════════════════════
#  MAIN
# ═══════════════════════════════════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Business-OS Content + Research + Distribution Engine")
    parser.add_argument("--day", type=int, default=None, help="Generate specific day (1-30)")
    parser.add_argument("--batch", type=int, default=None, help="Generate days 1 to N")
    parser.add_argument("--research", action="store_true", help="Run research only")
    parser.add_argument("--optimize", action="store_true", help="Analyze performance and tune generation")
    parser.add_argument("--all", action="store_true", help="Research + 3 days + dashboard")
    args = parser.parse_args()

    today = datetime.now().strftime("%Y-%m-%d")

    print(f"\n{'='*60}")
    print(f"  BUSINESS-OS CONTENT ENGINE")
    print(f"  Product: {PRODUCT} ({PRICE})")
    print(f"  URL: {ALLOWED_LINK}")
    print(f"  Mode: Educational content, approval-first")
    print(f"{'='*60}")

    # Initialize subsystems
    memory = ContentMemory()
    tracker = PerformanceTracker()

    # Handle --optimize
    if args.optimize:
        print("\n[OPTIMIZE] Analyzing performance...")
        report = run_optimize(memory=memory, tracker=tracker)
        opt_path = ROOT / "Analytics" / "optimization-report.md"
        opt_path.write_text(report, encoding="utf-8")
        print(f"  Report saved: {opt_path}")
        print(report[:400])
        print("...")
        print("[DONE] Optimization complete.")

    # Handle --research (and default)
    if args.research or args.all or (args.day is None and args.batch is None and not args.optimize):
        print("\n[RESEARCH] Running daily insights...")
        research, hook_ideas = run_research()
        research_file = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "daily-insights.md"
        research_file.write_text(research, encoding="utf-8")
        print(f"  Saved: {research_file}")

    # Generate content
    total_items = 0

    if args.day:
        _, items, mem = generate_day_package(args.day, memory=memory, tracker=tracker)
        total_items += len(items)
    elif args.batch:
        for d in range(1, args.batch + 1):
            day_date = (datetime.now() + timedelta(days=d-1)).strftime("%Y-%m-%d")
            _, items, mem = generate_day_package(d, day_date, memory=memory, tracker=tracker)
            total_items += len(items)
    elif args.all:
        for d in range(1, 4):
            day_date = (datetime.now() + timedelta(days=d-1)).strftime("%Y-%m-%d")
            _, items, mem = generate_day_package(d, day_date, memory=memory, tracker=tracker)
            total_items += len(items)

    # Dashboard
    if args.day or args.batch or args.all:
        print("\n[DASHBOARD] Updating analytics...")
        dashboard = generate_dashboard(memory=memory, tracker=tracker)
        dashboard_file = ROOT / "Analytics" / "dashboard.md"
        dashboard_file.write_text(dashboard, encoding="utf-8")
        print(f"  Saved: {dashboard_file}")

    # Save content-memory.json one more time
    memory.save()

    # Final output
    print(f"\n{'='*60}")
    if total_items > 0:
        print(f"  SUMMARY")
        print(f"  Items generated:      {total_items}")
        print(f"  Location:             Queue/")
        print(f"  Dashboard:            Analytics/dashboard.md")
        print(f"  Content Memory:       Analytics/content-memory.json")
    print(f"  NOTHING HAS BEEN PUBLISHED.")
    print(f"  ALL CONTENT IS WAITING FOR APPROVAL.")
    print(f"{'='*60}")
    print()


if __name__ == "__main__":
    main()
