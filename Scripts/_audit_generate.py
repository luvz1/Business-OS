"""Generate content for ONE topic across 10 platforms — for audit comparison."""
import json, sys, os, requests
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
os.chdir(ROOT)
from dotenv import load_dotenv
load_dotenv(ROOT / ".env")

API_KEY = os.getenv("OPENROUTER_API_KEY", "")
if not API_KEY:
    print("[FATAL] No OPENROUTER_API_KEY found in .env")
    sys.exit(1)

TOPIC = "The 2-Minute Rule for Anxious Decision Making"
TECHNIQUE_DESC = "A decision-making framework: if a decision takes <2 minutes, do it immediately. For anxious overthinkers, this lowers the initiation threshold and bypasses rumination. Based on behavioral activation and commitment therapy principles."

def call_llm(messages, max_tokens=1200, label=""):
    print(f"  [{label}] Generating...", file=sys.stderr)
    resp = requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"},
        json={
            "model": "gpt-4o-mini",
            "messages": messages,
            "max_tokens": max_tokens,
        },
        timeout=60,
    )
    if resp.status_code != 200:
        print(f"  [{label}] API error {resp.status_code}: {resp.text[:200]}", file=sys.stderr)
        return None
    text = resp.json()["choices"][0]["message"]["content"] or ""
    # Strip markdown fences
    if "```" in text:
        text = text.split("```", 2)[1]
        if text.startswith("json"):
            text = text[4:]
    print(f"  [{label}] Done ({len(text)} chars)", file=sys.stderr)
    return text.strip()

# Step 1: Master content
print("=== STEP 1: Master Content ===", file=sys.stderr)
master_prompt = f"""You are a content strategist for The Calm Mind Blueprint, a resource for anxiety relief.

Create a MASTER CONTENT OBJECT for the technique: {TOPIC}

Background: {TECHNIQUE_DESC}

Output JSON with these fields:
- technique_name
- core_mechanism (1 sentence)
- target_audience_pain (1 sentence)
- transformation (how user feels after)
- scientific_backing (1 sentence)
- unique_angle (what makes this different from generic advice)
- key_statistic (1 compelling data point)
- common_objection_and_rebuttal

Respond ONLY with valid JSON."""

master_raw = call_llm([{"role": "user", "content": master_prompt}], label="Master")
if master_raw is None:
    sys.exit(1)

try:
    master = json.loads(master_raw)
except json.JSONDecodeError:
    print(f"[WARN] Master not valid JSON: {master_raw[:300]}", file=sys.stderr)
    master = {"technique_name": TOPIC}

# Step 2: Generate for each platform
PLATFORM_PROMPTS = {
    "tiktok": """Create a TikTok video script for @thecalmmindz. TikTok is a DISCOVERY platform — users are in "entertain-me" mode.
Hook must grab in <2 seconds. 30-60 sec vertical video. Text overlays for each step. #Hashtags at end. Caption under 200 chars.

Output JSON: {"title": "string", "hook": "string", "on_screen_text": ["string"], "caption": "string", "hashtags": ["string"], "cta_text": "Get The Calm Mind Blueprint"}""",

    "instagram_carousel": """Create an Instagram Carousel (5-7 slides) for @dcalmmind. Instagram is a DISCOVERY+SAVE platform.
Slide 1: Hook/title. Slides 2-6: Step-by-step. Last slide: CTA. Write text for EACH slide.

Output JSON: {"title": "string", "slide_titles": ["string"], "slide_texts": ["string"], "caption": "string", "hashtags": ["string"], "cta_text": "Get The Calm Mind Blueprint"}""",

    "instagram_reel": """Create an Instagram Reel script for @dcalmmind. 15-30 sec vertical video, fast-paced.
Hook in first frame. Text overlays. Caption under 150 chars.

Output JSON: {"title": "string", "hook": "string", "on_screen_text": ["string"], "caption": "string", "hashtags": ["string"], "cta_text": "Get The Calm Mind Blueprint"}""",

    "pinterest": """Create Pinterest pins for board "anxiety-tools". Pinterest is SEARCH-first visual discovery.
Each pin: SEO title (40-60 chars), keyword-rich description (100-200 chars). Create 3 distinct pin variants.

Output JSON: [{"title": "string", "description": "string"}, {"title": "string", "description": "string"}, {"title": "string", "description": "string"}]""",

    "youtube_short": """YouTube Short: vertical video <60 sec, title under 100 chars. YouTube is SEARCH+SUBSCRIPTION.
Title matters for SEO. Hook must be visual. On-screen text.

Output JSON: {"title": "string", "hook": "string", "on_screen_text": ["string"], "description": "string", "hashtags": ["string"], "cta_text": "Get The Calm Mind Blueprint"}""",

    "youtube_longform": """YouTube long-form: 10-15 min educational. Title optimized for search.
Timestamps: 0:00 Hook, 0:30 Intro, 2:00 Science, 5:00 Tutorial, 10:00 Application, 13:00 Summary+CTA.
Each segment ~50 words.

Output JSON: {"title": "string", "description": "string", "segments": [{"timestamp": "string", "content": "string"}], "cta_text": "Get The Calm Mind Blueprint"}""",

    "reddit": """Reddit post for r/Anxiety. COMMUNITY platform — authentic, personal, not salesy.
Title: relatable statement or question. Body: 150-300 words, real story, ask for input.

Output JSON: {"title": "string", "body": "string"}""",

    "quora": """Quora answer. Q+A platform, search-driven. Answer a specific question thoroughly. 300-500 words.

Output JSON: {"question": "string", "answer": "string"}""",

    "bluesky": """Bluesky microblogging posts. CONVERSATIONAL. Each post max 300 chars, one idea.
Create 5 distinct posts. No hashtags needed.

Output JSON: ["post 1", "post 2", "post 3", "post 4", "post 5"]""",

    "medium": """Medium article. READING platform — thoughtful, long-form. Title optimized for search.
Subtitle (one line). 3-5 sections. Evidence-based. 500-800 words.

Output JSON: {"title": "string", "subtitle": "string", "sections": [{"heading": "string", "content": "string"}], "conclusion": "string", "cta": "string"}"""
}

results = {"topic": TOPIC, "master_content": master, "platforms": {}}

for platform, prompt_template in PLATFORM_PROMPTS.items():
    print(f"\n=== {platform.upper()} ===", file=sys.stderr)
    full_prompt = f"""Technique: {TOPIC}
Context: {TECHNIQUE_DESC}

Master content:
{json.dumps(master, indent=2)}

{prompt_template}
"""
    raw = call_llm([
        {"role": "system", "content": "You are a platform-native content creator. Output ONLY valid JSON. No markdown."},
        {"role": "user", "content": full_prompt},
    ], max_tokens=1500, label=platform)

    if raw is None:
        results["platforms"][platform] = {"_error": "API call failed"}
        continue

    try:
        parsed = json.loads(raw)
        results["platforms"][platform] = parsed
    except json.JSONDecodeError:
        results["platforms"][platform] = {"_raw": raw, "_parse_error": "JSON parse failed"}

# Output everything
print(json.dumps(results, indent=2))
