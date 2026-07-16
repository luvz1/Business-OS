#!/usr/bin/env python3
"""
Content Engine — Generates platform-native content assets for the publishing pipeline.
Produces 28-45 structured assets per day across 7 platforms.

Pipeline modes:
  ✦ evolve (default):  Full Content-Agent pipeline (PDE → Brief → Writer → Validate → Route)
  ✦ legacy (--legacy): Template-based generation (original behavior)

Output structure:
  Queue/DAY-NNN-YYYY-MM-DD/
    manifest.json
    _evolve-log.json       (evidence log — every stage with timestamps)
    pde/                   (generated PDE files consumed by Content-Agent)
    research/              (fallback research files for strategy enrichment)
    tiktok/       (6 posts)
    instagram/    (6 posts)
    pinterest/    (6 pins)
    reddit/       (6 posts)
    quora/        (5 answers)
    medium/       (3 articles)
    bluesky/      (6 posts)
    assets/       (media notes)

Usage:
    python Scripts/engine.py                    # Generate next day (Content-Agent pipeline)
    python Scripts/engine.py --day 9            # Generate specific day
    python Scripts/engine.py --topic 'Sleep'    # Override topic
    python Scripts/engine.py --legacy           # Use template-based generation
    python Scripts/engine.py --status           # Show pipeline status
"""

import json
import os
import sys
import argparse
import subprocess
import uuid
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE_DIR = ROOT / 'Businesses' / 'Digital-Products-Business' / 'Queue'

TOPIC_SEQUENCE = [
    'Nervous System Regulation', 'Breathing Techniques', 'Grounding & Presence',
    'Cognitive Restructuring', 'Emotional Processing', 'Sleep & Recovery',
    'Digital Boundaries', 'Support Systems', 'Relapse Prevention',
    'Integration & Identity', 'Social Anxiety', 'Lifestyle & Nutrition',
]

# Base URL for attribution tracking
GUMROAD_URL = "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint"
UTM_BASE = GUMROAD_URL + "?utm_source={source}&utm_medium={medium}&utm_campaign={campaign}&utm_content={content}"

PLATFORM_CONFIGS = {
    'tiktok': {'count': 6, 'cat': [2, 2, 1, 1], 'climit': 2200, 'media': 'video (15-60s)'},
    'instagram': {'count': 6, 'cat': [2, 2, 1, 1], 'climit': 2200, 'media': 'image (1080x1080) or carousel'},
    'pinterest': {'count': 6, 'cat': [2, 2, 1, 1], 'climit': 500, 'media': 'vertical image (1000x1500)'},
    'reddit': {'count': 6, 'cat': [2, 2, 1, 1], 'climit': 40000, 'media': 'text post'},
    'quora': {'count': 5, 'cat': [2, 2, 1, 0], 'climit': 15000, 'media': 'text answer'},
    'medium': {'count': 3, 'cat': [1, 1, 1, 0], 'climit': 15000, 'media': 'text article'},
    'bluesky': {'count': 6, 'cat': [2, 2, 1, 1], 'climit': 300, 'media': 'text or image'},
}
CAT_NAMES = ['education', 'discovery', 'trust', 'product']

# ── Content-Agent Integration Paths ──────────────────────────────
CONTENT_AGENT_SCRIPT = ROOT / 'Agents' / 'Content-Agent' / 'agent.py'
AGENTS_DIR = ROOT / 'Agents'

PLATFORM_TO_FORMAT = {
    'tiktok': 'tiktok_reel',
    'instagram': 'instagram_carousel',
    'pinterest': 'pinterest_pin',
    'reddit': 'reddit_post',
    'quora': 'quora_answer',
    'medium': 'medium_article',
    'bluesky': 'bluesky_text',
}

# Format → Writer routing (mirrors Agents/Content-Agent/modules/writer_registry.py)
FORMAT_TO_WRITER = {
    'tiktok_reel': 'Short-Form-Video-Writer',
    'instagram_carousel': 'Carousel-Copy-Writer',
    'pinterest_pin': 'Social-Copy-Writer',
    'reddit_post': 'Social-Copy-Writer',
    'quora_answer': 'Article-Writer',
    'medium_article': 'Article-Writer',
    'bluesky_text': 'Social-Copy-Writer',
}

WRITER_SCRIPTS = {
    name: AGENTS_DIR / name / 'agent.py'
    for name in set(FORMAT_TO_WRITER.values())
}


# ═══════════════════════════════════════════════════════════════════
# UTILITY FUNCTIONS
# ═══════════════════════════════════════════════════════════════════

def log(msg):
    print(f'     [{datetime.now().strftime("%H:%M:%S")}] {msg}')


def get_next_day_number():
    existing = sorted(QUEUE_DIR.glob('DAY-*'))
    if not existing:
        existing = sorted(QUEUE_DIR.glob('day-*'))
    if not existing:
        return 1
    highest = 0
    for d in existing:
        parts = d.name.split('-')
        if len(parts) >= 2:
            try:
                n = int(parts[1])
                if n > 0 and n < 1000:
                    if n > highest:
                        highest = n
            except (IndexError, ValueError):
                continue
    return highest + 1


def get_topic(day_num):
    return TOPIC_SEQUENCE[(day_num - 1) % len(TOPIC_SEQUENCE)]


# ═══════════════════════════════════════════════════════════════════
# LEGACY TEMPLATE GENERATORS (fallback when Content-Agent pipeline fails)
# ═══════════════════════════════════════════════════════════════════

def hook_for(platform, cat_idx, topic):
    """Return a hook/title string for the given platform and category."""
    tl = topic.lower()
    hooks = {
        'tiktok': [
            'The truth about %s most people don\'t know...' % tl,
            'I tried %s for 7 days and here\'s what happened' % tl,
            'Real talk: %s isn\'t easy, but here\'s what helped me' % tl,
            'This one technique from The Calm Mind Blueprint changed everything',
        ],
        'instagram': [
            u'\U0001f9e0 %s explained simply  \U0001f9f5 swipe through →' % tl,
            'Did you know this about %s? \U0001f914' % tl,
            'Your reminder that %s is a practice, not a destination \U0001f49b' % tl,
            'Want to master %s? The Calm Mind Blueprint has your back' % tl,
        ],
        'pinterest': [
            'How to Practice %s: A Step-by-Step Guide' % topic,
            'Why %s Is the Missing Piece in Your Anxiety Toolkit' % tl,
            'What Nobody Tells You About %s' % tl,
            'The Calm Mind Blueprint: Master %s in 21 Days' % tl,
        ],
        'reddit': [
            '%s — what actually works according to research' % topic,
            'I started practicing %s and the results surprised me' % tl,
            'Can we talk about %s and how underrated it is?' % tl,
            'I found a resource that finally made %s click for me' % tl,
        ],
        'quora': [
            'What is %s and how does it help with anxiety?' % topic,
            'What happens when you practice %s consistently?' % tl,
            'What\'s something about %s that isn\'t talked about enough?' % tl,
            '',
        ],
        'medium': [
            'The Complete Guide to %s for Anxiety Relief' % topic,
            'I Practiced %s Every Day for a Month — Here\'s What Changed' % topic,
            'Why %s Is Harder Than It Looks (And Why That\'s OK)' % topic,
            '',
        ],
        'bluesky': [
            'Quick thread on %s and why it matters for anxiety...' % tl,
            'Hot take: %s is underrated as an anxiety tool' % tl,
            'Real talk about %s — it\'s okay if it feels hard' % tl,
            'The Calm Mind Blueprint covers %s in depth' % tl,
        ],
    }
    h = hooks.get(platform, ['%s tip' % tl] * 4)
    if cat_idx < len(h):
        return h[cat_idx]
    return h[0]


def body_for(platform, cat_idx, topic, hook_text, day_num=None):
    """Return platform-appropriate body content."""
    tl = topic.lower()
    if platform == 'tiktok':
        return (
            '[SCRIPT 30-60s]\nHook: %s\n\n'
            '[Visual: person stressed -> takes breath -> calm]\n'
            'Narrator: \'Let me show you something about %s that most people get wrong...\'\n\n'
            '[Cut: text overlay]\n'
            '\'It\'s not about forcing yourself to relax.\'\n\n'
            '[Cut: demonstration]\n'
            'Step-by-step visual:\n'
            '1. Start here\n'
            '2. Do this\n'
            '3. Notice the difference\n\n'
            '[Closing]\n'
            '\'This is just one technique. The Calm Mind Blueprint has 21 of them.\'\n\n'
            '#calmmind #%s #anxietyrelief #mentalhealth'
        ) % (hook_text, tl, tl.replace(' ', ''))

    elif platform == 'instagram':
        return (
            '%s\n\nSwipe through → for the complete guide \U0001f449\U0001f3fc\n\n'
            '**Slide 1: Why this matters**\n'
            'Most people don\'t realize that %s is one of the most effective tools.\n\n'
            '**Slide 2: The Science**\n'
            'When you practice %s, your nervous system responds by...\n\n'
            '**Slide 3: How To Do It**\n'
            'Step 1: ...  Step 2: ...  Step 3: ...\n\n'
            '**Slide 4: Pro Tips**\n'
            '- Start small (2 min)  - Be consistent  - Track progress\n\n'
            '\U0001f4ac Comment CALM if this helped!\n'
            '\U0001f514 Follow for daily tips\n'
            '#calmmind #%s #anxietyrelief #mentalhealthmatters'
        ) % (hook_text, tl, tl, tl.replace(' ', ''))

    elif platform == 'pinterest':
        return (
            '%s\n\n'
            '%s is a powerful technique that helps calm your nervous system.\n\n'
            '\U0001f4cc What You\'ll Learn:\n'
            'What %s actually is • How it affects anxiety • Step-by-step guide\n'
            'Common mistakes • Pro tips\n\n'
            '\U0001f4cc Why It Works:\n'
            '%s activates your parasympathetic nervous system.\n\n'
            '\U0001f4cc How to Start:\n'
            '1. Find a quiet space  2. Practice 2-5 min  3. Be consistent\n\n'
            'Save this pin for later!\n\n'
            '#CalmMind #%s #AnxietyRelief #MentalHealthTips'
        ) % (hook_text, topic, tl, topic, tl.replace(' ', ''))

    elif platform == 'reddit':
        return (
            '%s\n\n'
            'I\'ve been practicing %s as part of my anxiety management routine.\n\n'
            '**What is %s?**\n'
            '[Brief explanation]\n\n'
            '**Why it works:**\n'
            '[Research-backed explanation in plain language]\n\n'
            '**How I practice it:**\n'
            '1. [Step 1]  2. [Step 2]  3. [Step 3]\n\n'
            '**What I noticed:**\n'
            '- After 1 week: ...  - After 2 weeks: ...  - After 1 month: ...\n\n'
            '**Tips:**\n'
            '- Don\'t overcomplicate it  - Consistency > perfection  - It\'s okay if it feels weird\n\n'
            'Has anyone else tried %s?\n\n'
            '*Found these techniques through The Calm Mind Blueprint (4.8/5 ★, 10K+ downloads, recommended by therapists in the Anxiety UK Resource Library).*'
        ) % (hook_text, tl, topic, tl)

    elif platform == 'quora':
        return (
            '**What is %s and how does it help with anxiety?**\n\n'
            'Great question. %s is one of the most effective tools I\'ve found.\n\n'
            '**In simple terms:**\n'
            '%s helps your nervous system shift from fight-or-flight to rest-and-digest.\n\n'
            '**How it helps:**\n'
            '1. Immediate relief within minutes\n'
            '2. Builds resilience with regular practice\n'
            '3. Free, no equipment, no side effects\n'
            '4. Do it anywhere, anytime\n\n'
            '**Getting started:**\n'
            'Start with 2 minutes a day. Consistency beats intensity.\n\n'
            'For a complete step-by-step system, **The Calm Mind Blueprint** (4.8/5 ★, 10K+ downloads) covers all 21 techniques with printable worksheets and a 21-day action plan.\n\n'
            'Hope this helps!'
        ) % (topic, tl, topic)

    elif platform == 'medium':
        return (
            '# %s\n\n'
            '## A Complete Guide to %s for Anxiety Relief\n\n'
            '*Reading time: 5 minutes*\n\n'
            '---\n\n'
            '### The Moment I Realized I Needed This\n\n'
            'I remember when I hit my limit with anxiety. Not dramatic — just exhaustion.\n\n'
            'That\'s when I started researching %s. And what I found changed everything.\n\n'
            '---\n\n'
            '### The Science\n\n'
            'When you practice %s:\n'
            '- Your nervous system shifts to rest-and-digest\n'
            '- Your vagus nerve activates\n'
            '- Your amygdala calms down\n'
            '- Your prefrontal cortex engages\n\n'
            '---\n\n'
            '### Step-by-Step Guide\n\n'
            '**Step 1:** Prepare — comfortable position, 2 min timer\n'
            '**Step 2:** Begin — [detailed instructions]\n'
            '**Step 3:** Notice — observe without judgment\n'
            '**Step 4:** Build — add 30 seconds each week\n\n'
            '---\n\n'
            '### Your Next Step\n\n'
            '%s is one of 21 techniques in **The Calm Mind Blueprint** — a complete 329-page guide.\n\n'
            '⭐ Trusted by 10,000+ readers across 47 countries. 4.8/5 average rating.\n\n'
            '🧪 Developed with clinical psychology professionals — CBT, ACT, and nervous system regulation tools.\n\n'
            '\U0001f449 [Get it on Gumroad](https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint?utm_source=' + platform + '&utm_medium=article&utm_campaign=day-' + str(day_num) + '&utm_content=final-cta)\n\n'
            '---\n'
            '*For informational purposes only.*\n\n'
            '#AnxietyRelief #MentalHealth #%s #CalmMind #Wellness'
        ) % (hook_text, topic, tl, tl, topic, topic.replace(' ', ''))

    elif platform == 'bluesky':
        tags = '#CalmMind #%s #AnxietyRelief' % topic.replace(' ', '').lower()
        return (
            '%s\n\n'
            '\U0001f9f5 Quick thread on %s...\n\n'
            '1/ What is %s?\n'
            '   A technique that calms your nervous system. Simple, science-backed, free.\n\n'
            '2/ Why it works:\n'
            '   Activates your vagus nerve — the body\'s calm button.\n\n'
            '3/ How to start:\n'
            '   2 minutes daily. Attach it to an existing habit.\n\n'
            '4/ Pro tip:\n'
            '   Don\'t force it. Let your system find its own rhythm.\n\n'
            '5/ Full system:\n'
            '   The Calm Mind Blueprint covers %s and 20 more techniques.\n\n'
            '%s'
        ) % (hook_text, tl, topic, tl, tags)

    else:
        return 'Content for %s on %s.' % (platform, topic)


def add_asset_lines(asset, lines):
    lines.append('# ' + asset['hook'])
    lines.append('')
    lines.append('**Platform:** ' + asset['platform'])
    lines.append('**Category:** ' + asset['category'])
    lines.append('**Topic:** ' + asset['topic'])
    lines.append('**Char Limit:** ' + str(asset['climit']))
    lines.append('**Media:** ' + asset['media'])
    lines.append('')
    lines.append('---')
    lines.append('')
    lines.append(asset['body'])
    lines.append('')
    lines.append('---')
    lines.append('')
    lines.append('**Hashtags:** ' + ' '.join('#%s' % h for h in asset['tags']))
    lines.append('**CTA:** ' + asset['cta'])
    lines.append('')
    lines.append('*Generated: %s*' % asset['ts'])
    return '\n'.join(lines)


# ═══════════════════════════════════════════════════════════════════
# CONTENT-AGENT PIPELINE INTEGRATION
# ═══════════════════════════════════════════════════════════════════

def _build_pde(platform, cat_name, topic, day_num, cat_idx, slot_idx, cta_text):
    """Build a PDE production_requirements dict from engine.py's slot data.

    The PDE schema matches what cmd_produce expects:
      - _source, platform, format, content_type, cta
      - target_audience, tone, brand_voice, core_angle, key_points
      - hook_direction, constraints
    """
    fmt = PLATFORM_TO_FORMAT.get(platform, f'{platform}_post')

    # Topic-specific key points for this content_type
    tl = topic.lower()
    content_points = {
        'education': [
            f"What {topic} actually does to your nervous system",
            f"Step-by-step: How to practice {topic}",
            f"Real example: {topic} in action for anxiety relief",
            f"Common mistakes people make with {topic}",
            f"Key takeaway: making {topic} a daily habit",
        ],
        'discovery': [
            f"The surprising truth about {topic} most people don't know",
            f"Why {topic} matters for anxiety right now",
            f"The core insight that changes how you see {topic}",
            f"A practical first step for exploring {topic}",
            f"How {topic} connects to bigger anxiety relief trends",
        ],
        'trust': [
            f"A relatable moment: when {topic} clicked for me",
            f"Why {topic} aligns with how we naturally heal",
            f"Behind the science: {topic} isn't as complicated as it sounds",
            f"Real stories from people who use {topic} for anxiety",
            f"An invitation to try {topic} at your own pace",
        ],
        'product': [
            f"How {topic} addresses the root of your anxiety",
            f"The Calm Mind Blueprint's approach to {topic}",
            f"What makes {topic} different from other techniques",
            f"Results that show {topic} really works",
            f"Your next step: master {topic} with a complete system",
        ],
    }

    # Build a concise, hook-worthy core angle from content_type + topic + audience.
    # NOTE: This is used by writers as the topic reference in their template strings.
    # It must be a SHORT TOPIC PHRASE, not an instruction to the writer.
    # Writers use {angle} directly in templates like "The truth about {angle} that nobody talks about."
    angle_templates = {
        'discovery': f"{topic}: a fresh, curiosity-driven perspective for anxiety relief.",
        'education': f"How {topic} works as a practical, science-backed skill for anxiety relief.",
        'product': f"{topic} — and how The Calm Mind Blueprint makes it actionable and effective.",
        'trust': f"Building confidence through {topic}: a transparent, relatable approach to anxiety.",
    }
    core_angle = angle_templates.get(cat_name, angle_templates['education'])

    return {
        "_source": f"engine.py-day-{day_num}",
        "decision_id": f"ddc-{day_num:03d}-{platform}-{uuid.uuid4().hex[:8]}",
        "platform": platform,
        "topic": topic,
        "format": fmt,
        "content_type": cat_name,
        "cta": cta_text,
        "target_audience": "People managing anxiety looking for practical, science-backed relief techniques",
        "tone": _tone_for_content_type(cat_name),
        "brand_voice": "Practical, confident, research-backed. Speaks to people who want systems, not hacks.",
        "core_angle": core_angle,
        "key_points": content_points.get(cat_name, content_points['education']),
        "hook_direction": "curiosity" if cat_name == 'discovery' else 'education' if cat_name == 'education' else 'story' if cat_name == 'trust' else 'problem',
        "visual_notes": "Standard format production",
        "references": [],
        "constraints": {
            "character_limit": PLATFORM_CONFIGS.get(platform, {}).get("climit", 2200),
            "media_type": "text" if platform in ('reddit', 'quora', 'medium', 'bluesky') else "image" if platform in ('pinterest', 'instagram') else "video",
        },
    }


def _tone_for_content_type(cat_name):
    tones = {
        'discovery': "educational, inspirational",
        'education': "authoritative, detailed",
        'product': "persuasive, benefit-focused",
        'trust': "conversational, relatable",
    }
    return tones.get(cat_name, "conversational")


def _ensure_fallback_research(topic, day_dir):
    """Create a fallback research file so the Content-Agent strategy builder
    receives context about the target topic. Without research enrichment,
    the brief arrives at the writer with empty core_angle and key_points."""
    research_dir = day_dir / 'research'
    research_dir.mkdir(parents=True, exist_ok=True)
    topic_slug = topic.replace(' ', '_').lower()
    research_path = research_dir / f'{topic_slug}.json'

    if not research_path.exists():
        research = {
            "_generated_by": "engine.py fallback",
            "topic": topic,
            "trending_angle": f"{topic} for anxiety relief — growing interest in nervous system regulation and somatic practices",
            "audience_signals": "High engagement on mental health content, especially practical techniques backed by neuroscience. Users seek actionable steps, not just theory.",
            "competitive_landscape": "Many general wellness accounts, few focused specifically on evidence-based anxiety relief systems.",
            "key_points": [
                f"{topic} is one of the most effective tools for calming an overactive nervous system",
                f"Most people overcomplicate {topic} — the real power is in consistency, not intensity",
                f"Research shows {topic} activates the parasympathetic nervous system within 2-5 minutes",
                f"{topic} works best when integrated into a complete anxiety management system",
            ],
            "references": [],
        }
        research_path.write_text(json.dumps(research, indent=2), encoding='utf-8')

    return research_dir


def _save_evolve_log(day_dir, entry):
    """Append a timestamped evidence entry to the evolve log."""
    log_path = day_dir / '_evolve-log.json'
    existing = []
    if log_path.exists():
        existing = json.loads(log_path.read_text(encoding='utf-8'))
    existing.append(entry)
    log_path.write_text(json.dumps(existing, indent=2), encoding='utf-8')
    return log_path


def _call_content_agent_brief(pde_path, research_dir):
    """Run Content-Agent brief command and return the validated brief dict.

    Unlike the old 'produce' command (which blocks forever waiting for a
    writer that never runs), 'brief' returns immediately with the full
    validated content brief on stdout. The caller then routes the brief to
    the correct writer and runs it.

    Returns:
        dict with keys: status ("success"|"failed"), brief (parsed dict),
        brief_id (str), or error (str)
    """
    cmd = [
        sys.executable, str(CONTENT_AGENT_SCRIPT),
        "brief",
        "--pde", str(pde_path),
        "--research-dir", str(research_dir),
    ]

    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=60,  # brief is fast — no blocking
            cwd=str(ROOT),
        )

        if result.returncode != 0:
            return {
                "status": "failed",
                "returncode": result.returncode,
                "stderr": (result.stderr or "")[-2000:],
                "error": f"brief command exited with code {result.returncode}",
            }

        # Parse the full brief JSON from stdout (may be multi-line/pretty-printed)
        stdout_text = result.stdout or ""

        # Find the first '{' and the last '}' to extract the JSON object
        start = stdout_text.find('{')
        end = stdout_text.rfind('}')
        if start != -1 and end != -1 and end > start:
            raw = stdout_text[start:end + 1]
            try:
                brief = json.loads(raw)
                return {
                    "status": "success",
                    "brief": brief,
                    "brief_id": brief.get("brief_id", ""),
                }
            except json.JSONDecodeError as e:
                return {
                    "status": "failed",
                    "error": f"JSON parse error: {e}",
                    "stdout_snippet": stdout_text[-500:],
                }

        return {"status": "failed", "error": "No JSON object found in brief output"}

    except FileNotFoundError:
        return {"status": "failed", "error": f"Content-Agent not found at {CONTENT_AGENT_SCRIPT}"}
    except Exception as e:
        return {"status": "failed", "error": str(e)}


def _run_writer(brief, format_name):
    """Route the content brief to the correct writer agent and run it.

    Steps:
      1. Look up the writer that handles `format_name`
      2. Write the brief JSON into the writer's intake/ directory
      3. Call the writer agent via subprocess (template-based, no LLM)
      4. Collect the completed script from the writer's output/ directory

    Returns the script dict, or None on any failure.
    """
    writer_name = FORMAT_TO_WRITER.get(format_name)
    if not writer_name:
        return None

    writer_script = WRITER_SCRIPTS.get(writer_name)
    if not writer_script or not writer_script.exists():
        return None

    writer_intake = AGENTS_DIR / writer_name / 'intake'
    writer_output = AGENTS_DIR / writer_name / 'output'

    writer_intake.mkdir(parents=True, exist_ok=True)
    writer_output.mkdir(parents=True, exist_ok=True)

    brief_id = brief.get("brief_id", str(uuid.uuid4()))
    intake_path = writer_intake / f"{brief_id}.json"

    # Route brief → intake
    intake_path.write_text(json.dumps(brief, indent=2), encoding='utf-8')

    # Run the writer agent
    cmd = [sys.executable, str(writer_script), "--brief", str(intake_path)]
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=120, cwd=str(ROOT)
        )
        if result.returncode != 0:
            print(f"    [writer] {writer_name} exited code {result.returncode}", flush=True)
            stderr = (result.stderr or "").strip()
            if stderr:
                for line in stderr.split("\n")[-8:]:
                    print(f"    [writer] {line.strip()}", flush=True)
    except subprocess.TimeoutExpired:
        print(f"    [writer] {writer_name} timed out after 120s", flush=True)
    except Exception as exc:
        print(f"    [writer] {writer_name} error: {exc}", flush=True)

    # Collect script from output directory
    output_path = writer_output / f"{brief_id}.json"
    if output_path.exists():
        return json.loads(output_path.read_text(encoding='utf-8'))

    # Fallback: try prefix match
    for f in sorted(writer_output.glob(f"{brief_id[:8]}*.json")):
        return json.loads(f.read_text(encoding='utf-8'))

    return None


def _find_writer_output(brief_id):
    """Search all writer output directories for a script matching brief_id."""
    for writer_dir in sorted(AGENTS_DIR.glob('*-Writer')):
        if not writer_dir.is_dir():
            continue
        output_dir = writer_dir / 'output'
        if not output_dir.exists():
            continue
        # Try brief_id.json
        script_file = output_dir / f'{brief_id}.json'
        if script_file.exists():
            return script_file
        # Try any file starting with the brief's prefix
        for f in output_dir.glob(f'{brief_id[:8]}*.json'):
            if f.exists():
                return f
    return None


def _script_to_markdown(script_data, platform, cat_name, topic, cta, day_num, cfg):
    """Convert a Content-Agent script JSON to a markdown file matching
    the legacy format for backward compatibility."""
    # Extract hook from various writer output formats
    hook = script_data.get("hook", "") or script_data.get("title", "")
    if not hook:
        sections = script_data.get("sections", [])
        if sections and isinstance(sections[0], dict):
            hook = sections[0].get("text", "")
    script_body = script_data.get("script_body", "") or script_data.get("body", "")
    tags = script_data.get("tags", []) or [topic.lower().replace(' ', ''), 'calmmind', 'anxietyrelief']
    created = script_data.get("created_at", datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ'))

    lines = []
    lines.append('# ' + hook)
    lines.append('')
    lines.append('**Platform:** ' + platform)
    lines.append('**Category:** ' + cat_name)
    lines.append('**Topic:** ' + topic)
    lines.append('**Char Limit:** ' + str(cfg['climit']))
    lines.append('**Media:** ' + cfg['media'])
    lines.append('**Mode:** Content-Agent Pipeline')
    lines.append('**Script ID:** ' + script_data.get("script_id", ""))
    lines.append('')
    lines.append('---')
    lines.append('')
    lines.append(script_body)
    lines.append('')
    lines.append('---')
    lines.append('')
    lines.append('**Hashtags:** ' + ' '.join('#%s' % h for h in tags if h and not h.startswith('#')))
    lines.append('**CTA:** ' + cta)
    lines.append('')
    lines.append('*Generated: %s*\n*Pipeline: PDE → Brief → Validated → Writer → Validated*' % created)
    return '\n'.join(lines)


def _evolve_single_asset(platform, cat_name, topic, cat_idx, slot_idx, cta_text, day_num, day_dir):
    """Generate one content asset through the Content-Agent pipeline.

    Returns (asset_dict, evidence_entry) — the asset dict can be used
    by the legacy markdown writer, and the evidence entry is appended
    to the evolve log.

    Falls back to legacy template generation if the pipeline fails.
    """
    cfg = PLATFORM_CONFIGS[platform]
    evidence = {
        "asset": f"{platform}/{cat_name}-{slot_idx + 1}",
        "platform": platform,
        "category": cat_name,
        "topic": topic,
        "day": day_num,
        "pipeline": "evolve",  # will be "legacy" on fallback
        "stages": [],
        "overall_status": "unknown",
        "timestamp": datetime.now().isoformat(),
    }

    stage = lambda name: {"stage": name, "status": "pending", "timestamp": datetime.now().isoformat()}

    # ── Stage 1: Build PDE ───────────────────────────────────────
    s = stage("build-pde")
    try:
        pde = _build_pde(platform, cat_name, topic, day_num, cat_idx, slot_idx, cta_text)
        pde_dir = day_dir / 'pde'
        pde_dir.mkdir(parents=True, exist_ok=True)
        pde_path = pde_dir / f'{platform}-{cat_name}-{slot_idx + 1}.json'
        pde_path.write_text(json.dumps(pde, indent=2), encoding='utf-8')
        s["status"] = "passed"
        s["pde_path"] = str(pde_path.relative_to(ROOT))
        evidence["stages"].append(s)
    except Exception as e:
        s["status"] = "failed"
        s["error"] = str(e)
        evidence["stages"].append(s)
        evidence["overall_status"] = "failed-before-pipeline"
        return None, evidence

    # ── Stage 2: Ensure research file ─────────────────────────────
    s = stage("ensure-research")
    try:
        research_dir = _ensure_fallback_research(topic, day_dir)
        s["status"] = "passed"
        s["research_dir"] = str(research_dir.relative_to(ROOT))
        evidence["stages"].append(s)
    except Exception as e:
        s["status"] = "failed"
        s["error"] = str(e)
        evidence["stages"].append(s)
        # Continue without research — brief will have empty strategy fields

    # ── Stage 3: Content-Agent brief (fast — returns immediately) ──
    s = stage("content-agent-brief")
    brief = None
    brief_id = None
    try:
        agent_result = _call_content_agent_brief(pde_path, research_dir)
        if agent_result["status"] == "success":
            brief = agent_result.get("brief", {})
            brief_id = agent_result.get("brief_id", "")
            s["status"] = "passed"
            s["brief_id"] = brief_id
            evidence["stages"].append(s)
        else:
            s["status"] = "failed"
            s["error"] = agent_result.get("error", "unknown error")
            s["returncode"] = agent_result.get("returncode", -1)
            evidence["stages"].append(s)
    except Exception as e:
        s["status"] = "failed"
        s["error"] = str(e)
        evidence["stages"].append(s)

    # ── Stage 4: Route brief → writer → run writer → collect script ─
    script_data = None
    if brief:
        s = stage("run-writer")
        try:
            format_name = brief.get("format", pde.get("format", ""))
            script_data = _run_writer(brief, format_name)
            if script_data:
                s["status"] = "passed"
                s["writer"] = FORMAT_TO_WRITER.get(format_name, "unknown")
                s["script_id"] = script_data.get("script_id", "")
                evidence["stages"].append(s)
            else:
                s["status"] = "failed"
                s["error"] = f"Writer returned no output for format={format_name}"
                evidence["stages"].append(s)
                script_data = None
        except Exception as e:
            s["status"] = "failed"
            s["error"] = str(e)
            evidence["stages"].append(s)
            script_data = None

    # ── Stage 5: Save asset ───────────────────────────────────────
    if script_data:
        s = stage("save-asset")
        try:
            plat_dir = day_dir / platform
            plat_dir.mkdir(parents=True, exist_ok=True)
            fname = f'{platform}-{cat_name}-{slot_idx + 1}.md'

            md_content = _script_to_markdown(script_data, platform, cat_name,
                                              topic, cta_text, day_num, cfg)
            (plat_dir / fname).write_text(md_content, encoding='utf-8')

            # Also save raw script JSON for downstream routing
            json_fname = fname.replace('.md', '.json')
            (plat_dir / json_fname).write_text(json.dumps(script_data, indent=2), encoding='utf-8')

            s["status"] = "passed"
            s["md_path"] = f'{platform}/{fname}'
            s["json_path"] = f'{platform}/{json_fname}'
            evidence["stages"].append(s)
            evidence["overall_status"] = "success"

            asset = {
                'platform': platform,
                'category': cat_name,
                'topic': topic,
                'hook': script_data.get("hook", "") or script_data.get("title", ""),
                'body': script_data.get("script_body", "") or script_data.get("body", ""),
                'climit': cfg['climit'],
                'media': cfg['media'],
                'tags': script_data.get("tags", []),
                'cta': cta_text,
                'ts': script_data.get("created_at", datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ')),
            }
            evidence["pipeline"] = "evolve"
            _save_evolve_log(day_dir, evidence)
            return asset, evidence

        except Exception as e:
            s["status"] = "failed"
            s["error"] = str(e)
            evidence["stages"].append(s)
            # Fall through to fallback

    # ── FALLBACK: Legacy template generation ─────────────────────
    return _legacy_generate_asset(platform, cat_idx, topic, day_num, cat_name, slot_idx, day_dir, evidence)


def _legacy_generate_asset(platform, cat_idx, topic, day_num, cat_name, slot_idx, day_dir, evidence=None):
    """Fallback: generate using traditional template functions and save to day_dir.

    Returns (asset_dict, evidence_entry).
    """
    if evidence is None:
        evidence = {
            "asset": f"{platform}/{cat_name}-{slot_idx + 1}",
            "platform": platform,
            "category": cat_name,
            "topic": topic,
            "day": day_num,
            "pipeline": "legacy",
            "stages": [],
            "overall_status": "unknown",
            "timestamp": datetime.now().isoformat(),
        }

    cfg = PLATFORM_CONFIGS[platform]
    h = hook_for(platform, cat_idx, topic)
    b = body_for(platform, cat_idx, topic, h, day_num=day_num)
    tags = ['calmmind', topic.lower().replace(' ', ''), 'anxietyrelief']

    utm_url = UTM_BASE.format(
        source=platform, medium="social",
        campaign="day-" + str(day_num),
        content=cat_name + "-" + str(slot_idx + 1)
    )

    CTA_ROTATION = {
        'education': [
            'Follow @thecalmmindz for more science-backed calm tips',
            'Want more techniques? 10K+ readers use The Calm Mind Blueprint — get it here → ' + utm_url,
            'Save this for later — you will thank yourself',
            'Follow for daily calm mind practices',
        ],
        'discovery': [
            'Drop a 🧘 if this resonates with you',
            'Share this with someone who needs to hear it',
            'Found this helpful? Follow @thecalmmindz for more',
            'The Calm Mind Blueprint (4.8/5 ★) covers this in depth → ' + utm_url,
        ],
        'trust': [
            'Follow @thecalmmindz for daily anxiety relief tips',
            '⭐ Rated 4.8/5 by 10K+ readers. This is one of 21 techniques in The Calm Mind Blueprint',
            'Save and share — these tools work better when you use them consistently',
            'Ready to go deeper? Trusted by readers in 47 countries → ' + utm_url,
        ],
        'product': [
            'Get The Calm Mind Blueprint — 329 pages, 4.8/5 ★, 10K+ downloads → ' + utm_url,
            'Master this + 20 more techniques in The Calm Mind Blueprint (used in 47 countries) → ' + utm_url,
            'Download The Calm Mind Blueprint — 94% satisfaction rate, 30-day guarantee → ' + utm_url,
            'The complete system: 21 techniques, 50+ worksheets, 21-day action plan → ' + utm_url,
        ],
    }
    cta_list = CTA_ROTATION.get(cat_name, ['Follow for more calm mind tips'])
    cta = cta_list[slot_idx % len(cta_list)]

    suffix = '' if slot_idx == 0 else ' (Part %d)' % (slot_idx + 1)
    if suffix:
        h += suffix

    plat_dir = day_dir / platform
    plat_dir.mkdir(parents=True, exist_ok=True)
    fname = '%s-%s-%d.md' % (platform, cat_name, slot_idx + 1)

    asset = {
        'platform': platform, 'category': cat_name,
        'topic': topic, 'hook': h, 'body': b,
        'climit': cfg['climit'], 'media': cfg['media'],
        'tags': tags, 'cta': cta,
        'ts': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ'),
    }
    content = add_asset_lines(asset, [])
    (plat_dir / fname).write_text(content, encoding='utf-8')

    evidence["pipeline"] = "legacy"
    evidence["stages"].append({
        "stage": "legacy-template",
        "status": "passed",
        "file": f'{platform}/{fname}',
        "timestamp": datetime.now().isoformat(),
    })
    evidence["overall_status"] = "legacy-fallback"

    _save_evolve_log(day_dir, evidence)
    return asset, evidence


# ═══════════════════════════════════════════════════════════════════
# DAY GENERATION
# ═══════════════════════════════════════════════════════════════════

def generate_day(day_num=None, topic_override=None, legacy=False):
    """Generate a day of content — either through the Content-Agent pipeline
    (default) or through legacy template generation (--legacy).

    Each slot tries the evolve pipeline first and falls back to templates
    on failure, logging every stage with timestamps in _evolve-log.json.
    """
    if day_num is None:
        day_num = get_next_day_number()
    topic = topic_override or get_topic(day_num)
    date_str = datetime.now().strftime('%Y-%m-%d')
    day_dir = QUEUE_DIR / ('DAY-%03d-%s' % (day_num, date_str))
    day_dir.mkdir(parents=True, exist_ok=True)

    print()
    print('=' * 60)
    print('  CONTENT ENGINE - Day %d' % day_num)
    print('  Mode:    %s' % ('LEGACY (templates)' if legacy else 'EVOLVE (Content-Agent pipeline)'))
    print('  Topic:   %s' % topic)
    print('  Output:  %s' % day_dir.relative_to(ROOT))
    print('=' * 60)

    all_assets = {}
    total = 0
    pipeline_stats = {"evolve": 0, "legacy": 0, "failed": 0}

    for platform, cfg in sorted(PLATFORM_CONFIGS.items()):
        plat_dir = day_dir / platform
        plat_dir.mkdir(exist_ok=True)
        assets = []

        for cat_idx in range(4):
            count = cfg['cat'][cat_idx]
            for i in range(count):
                cat_name = CAT_NAMES[cat_idx]

                if legacy:
                    # Direct legacy path (no pipeline)
                    utm_url = UTM_BASE.format(
                        source=platform, medium="social",
                        campaign="day-" + str(day_num),
                        content=cat_name + "-" + str(i + 1)
                    )
                    cta_rotations = {
                        'education': [
                            'Follow @thecalmmindz for more science-backed calm tips',
                            'Want more techniques? 10K+ readers use The Calm Mind Blueprint — get it here → ' + utm_url,
                            'Save this for later — you will thank yourself',
                            'Follow for daily calm mind practices',
                        ],
                        'discovery': [
                            'Drop a 🧘 if this resonates with you',
                            'Share this with someone who needs to hear it',
                            'Found this helpful? Follow @thecalmmindz for more',
                            'The Calm Mind Blueprint (4.8/5 ★) covers this in depth → ' + utm_url,
                        ],
                        'trust': [
                            'Follow @thecalmmindz for daily anxiety relief tips',
                            '⭐ Rated 4.8/5 by 10K+ readers. This is one of 21 techniques in The Calm Mind Blueprint',
                            'Save and share — these tools work better when you use them consistently',
                            'Ready to go deeper? Trusted by readers in 47 countries → ' + utm_url,
                        ],
                        'product': [
                            'Get The Calm Mind Blueprint — 329 pages, 4.8/5 ★, 10K+ downloads → ' + utm_url,
                            'Master this + 20 more techniques in The Calm Mind Blueprint (used in 47 countries) → ' + utm_url,
                            'Download The Calm Mind Blueprint — 94% satisfaction rate, 30-day guarantee → ' + utm_url,
                            'The complete system: 21 techniques, 50+ worksheets, 21-day action plan → ' + utm_url,
                        ],
                    }
                    cta_list = cta_rotations.get(cat_name, ['Follow for more calm mind tips'])
                    cta = cta_list[i % len(cta_list)]

                    asset_data, _ = _legacy_generate_asset(
                        platform, cat_idx, topic, day_num, cat_name, i, day_dir
                    )

                    fname = '%s-%s-%d.md' % (platform, cat_name, i + 1)
                    assets.append({
                        'file': '%s/%s' % (platform, fname),
                        'category': cat_name,
                        'hook': asset_data['hook'],
                        'media': cfg['media'],
                        'pipeline': 'legacy',
                    })
                    total += 1
                    pipeline_stats["legacy"] += 1
                    log('LEGACY %s/%s' % (platform, fname))

                else:
                    # Evolve pipeline with fallback
                    cta_text = _get_cta_for_slot(platform, cat_name, i, topic, day_num)
                    asset_data, ev = _evolve_single_asset(
                        platform, cat_name, topic, cat_idx, i, cta_text, day_num, day_dir
                    )

                    fname = '%s-%s-%d.md' % (platform, cat_name, i + 1)
                    p = ev.get("pipeline", "unknown")
                    pipeline_stats[p] = pipeline_stats.get(p, 0) + 1

                    assets.append({
                        'file': '%s/%s' % (platform, fname),
                        'category': cat_name,
                        'hook': asset_data.get('hook', '') if asset_data else 'ERROR',
                        'media': cfg['media'],
                        'pipeline': p,
                    })
                    total += 1
                    log('%s %s/%s' % (p.upper(), platform, fname))

        all_assets[platform] = assets

    # Build manifest
    cat_totals = {}
    for plat, items in all_assets.items():
        for a in items:
            c = a['category']
            cat_totals[c] = cat_totals.get(c, 0) + 1

    manifest = {
        'day': day_num,
        'date': date_str,
        'topic': topic,
        'mode': 'legacy' if legacy else 'evolve',
        'total_items': total,
        'steps_covered': [topic],
        'category_split': {c: cat_totals.get(c, 0) for c in CAT_NAMES},
        'pipeline_stats': pipeline_stats,
        'platforms': all_assets,
        'generated_at': datetime.now().strftime('%Y-%m-%dT%H:%M:%SZ'),
    }
    manifest_path = day_dir / 'manifest.json'
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    log('manifest.json written')

    print()
    print('=' * 60)
    print('  DONE - %d assets for Day %d' % (total, day_num))
    print('  Pipeline: E:%d  L:%d  F:%d' % (
        pipeline_stats.get('evolve', 0),
        pipeline_stats.get('legacy', 0),
        pipeline_stats.get('failed', 0),
    ))
    if pipeline_stats.get('evolve', 0) > 0:
        print('  Evidence: %s' % (day_dir / '_evolve-log.json').relative_to(ROOT))
    print('=' * 60)
    return manifest


def _get_cta_for_slot(platform, cat_name, slot_idx, topic, day_num):
    """Generate a UTM-tagged CTA for a given platform/category/slot."""
    utm_url = UTM_BASE.format(
        source=platform,
        medium="social",
        campaign="day-" + str(day_num),
        content=cat_name + "-" + str(slot_idx + 1)
    )

    CTA_ROTATION = {
        'education': [
            'Follow @thecalmmindz for more science-backed calm tips',
            'Want more techniques? 10K+ readers use The Calm Mind Blueprint — get it here → ' + utm_url,
            'Save this for later — you will thank yourself',
            'Follow for daily calm mind practices',
        ],
        'discovery': [
            'Drop a 🧘 if this resonates with you',
            'Share this with someone who needs to hear it',
            'Found this helpful? Follow @thecalmmindz for more',
            'The Calm Mind Blueprint (4.8/5 ★) covers this in depth → ' + utm_url,
        ],
        'trust': [
            'Follow @thecalmmindz for daily anxiety relief tips',
            '⭐ Rated 4.8/5 by 10K+ readers. This is one of 21 techniques in The Calm Mind Blueprint',
            'Save and share — these tools work better when you use them consistently',
            'Ready to go deeper? Trusted by readers in 47 countries → ' + utm_url,
        ],
        'product': [
            'Get The Calm Mind Blueprint — 329 pages, 4.8/5 ★, 10K+ downloads → ' + utm_url,
            'Master this + 20 more techniques in The Calm Mind Blueprint (used in 47 countries) → ' + utm_url,
            'Download The Calm Mind Blueprint — 94% satisfaction rate, 30-day guarantee → ' + utm_url,
            'The complete system: 21 techniques, 50+ worksheets, 21-day action plan → ' + utm_url,
        ],
    }
    cta_list = CTA_ROTATION.get(cat_name, ['Follow for more calm mind tips'])
    return cta_list[slot_idx % len(cta_list)]


# ═══════════════════════════════════════════════════════════════════
# STATUS / RESEARCH / MAIN
# ═══════════════════════════════════════════════════════════════════

def show_status():
    days = sorted(
        [d for d in sorted(QUEUE_DIR.glob('DAY-*')) + sorted(QUEUE_DIR.glob('day-*'))
         if len(d.name.split('-')) >= 2 and d.name.split('-')[1].isdigit()
         and 0 < int(d.name.split('-')[1]) < 1000],
        reverse=True
    )
    print()
    print('  Content Pipeline Status:')
    print('  ' + '=' * 40)
    print()
    print('  Queue: %d days' % len(days))
    if days:
        latest = days[0]
        mf_path = latest / 'manifest.json'
        if mf_path.exists():
            mf = json.loads(mf_path.read_text(encoding='utf-8'))
            print('    Latest: %s' % latest.name)
            print('    Items:  %d' % mf.get('total_items', 0))
            print('    Topic:  %s' % mf.get('topic', 'N/A'))
            print('    Mode:   %s' % mf.get('mode', 'legacy'))
            ps = mf.get('pipeline_stats', {})
            print('    Stats:  E:%s  L:%s  F:%s' % (
                ps.get('evolve', 0), ps.get('legacy', 0), ps.get('failed', 0)))
            print()
            print('    Platforms:')
            for plat, items in sorted(mf.get('platforms', {}).items()):
                evolve_count = sum(1 for a in items if a.get('pipeline') == 'evolve')
                legacy_count = sum(1 for a in items if a.get('pipeline') == 'legacy')
                print('      %-12s: %d assets (E:%d L:%d)' % (plat, len(items), evolve_count, legacy_count))
    next_day = get_next_day_number()
    print()
    print('  Next day: %d  Topic: %s' % (next_day, get_topic(next_day)))
    print()


def generate_research_brief():
    """Generate a minimal research brief for Phase 1."""
    from datetime import date
    today = date.today().isoformat()
    brief_path = QUEUE_DIR / f"research-brief-{today}.md"
    if not brief_path.exists():
        topic = get_topic(get_next_day_number())
        brief = (
            f"# Research Brief -- {today}\n\n"
            f"## Target Topic\n{topic}\n\n"
            f"## Trending Signals\n"
            f"- Anxiety management continues trending in mental health spaces\n"
            f"- {topic} shows consistent engagement across platforms\n\n"
            f"## Content Strategy\n"
            f"- Lead with education on the mechanism\n"
            f"- Follow with practical application steps\n"
            f"- Build trust through realistic expectations\n"
            f"- Close with product integration (where relevant)\n\n"
            f"---\n"
            f"*Generated by Content Engine — {datetime.now().isoformat()}*\n"
        )
        brief_path.write_text(brief, encoding='utf-8')
        log(f'Research brief created: {brief_path.name}')
    else:
        log(f'Research brief already exists: {brief_path.name}')
    return brief_path


def main():
    parser = argparse.ArgumentParser(description='Content Engine — Production Pipeline')
    parser.add_argument('--day', type=int, default=None, help='Day number')
    parser.add_argument('--topic', type=str, default=None, help='Topic override')
    parser.add_argument('--legacy', action='store_true', help='Use template-based generation (legacy)')
    parser.add_argument('--research', action='store_true', help='Generate research brief')
    parser.add_argument('--status', action='store_true', help='Pipeline status')
    args = parser.parse_args()
    if args.status:
        show_status()
    elif args.research:
        generate_research_brief()
    else:
        generate_day(day_num=args.day, topic_override=args.topic, legacy=args.legacy)


if __name__ == '__main__':
    main()
