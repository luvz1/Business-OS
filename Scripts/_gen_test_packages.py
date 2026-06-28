#!/usr/bin/env python3
"""Generate all platform packages for one test topic — direct OpenAI call, no pydantic_ai."""
import json, os, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Agents.Shared.env import load_env, status_banner

keys = load_env("test-gen")
status_banner(keys, "Test Content Generation — STOP Technique")

# Load brand style
ROOT = Path(__file__).resolve().parent.parent
brand_path = ROOT / "Assets" / "Branding" / "brand_style.json"
brand = json.loads(brand_path.read_text())
brand_json = json.dumps(brand, indent=2)

# Set up OpenAI client (pointing at OpenRouter)
from openai import OpenAI
client = OpenAI(
    api_key=keys.get("openrouter") or keys.get("openai"),
    base_url="https://openrouter.ai/api/v1" if keys.get("openrouter") else None,
)

def call_llm(system: str, prompt: str, max_tokens: int = 4096, model: str = "gpt-4o") -> str:
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        max_tokens=max_tokens,
        temperature=0.7,
    )
    raw = resp.choices[0].message.content
    # Strip markdown fences
    if "```json" in raw:
        raw = raw.split("```json")[1].split("```")[0].strip()
    elif "```" in raw:
        raw = raw.split("```")[1].split("```")[0].strip()
    return raw

CONTENT_IDEA = "The STOP Technique for interrupting anxiety spirals"
TECHNIQUE = "stop-technique"
TECHNIQUE_NAME = "The STOP Technique"

# ── STEP 1: Master Content ──
print("\n" + "="*60)
print("  STEP 1/2: Master Content Object")
print("="*60)

master_prompt = f"""You are a world-class content strategist specializing in anxiety-relief and mental wellness content.

Generate a comprehensive Master Content Object for the following content idea and technique.

Content Idea: {CONTENT_IDEA}
Technique: {TECHNIQUE_NAME}

BRAND STYLE REFERENCE:
{brand_json}

You MUST produce valid JSON matching this schema exactly:
{{
  "content_idea": "string — the original input idea",
  "technique": "string — the technique name",
  "primary_hook": "string — one scroll-stopping hook that works across all platforms",
  "core_message": "string — single sentence: what the audience must remember",
  "value_proposition": "string — what the audience gains by using this technique",
  "story_arc": ["opener", "struggle", "solution", "outcome", "cta"],
  "key_points": ["string"] (3-8 distinct, actionable points),
  "emotional_triggers": ["string"] (2-5 triggers: urgency, relief, curiosity, hope, etc.),
  "target_audience": "string — who this is for",
  "brand_ref": "string",
  "generated_at": "ISO-8601 timestamp"
}}

Rules:
- The story_arc array MUST be exactly ["opener", "struggle", "solution", "outcome", "cta"]
- key_points: each point must be teachable in 5-10 seconds
- emotional_triggers: pick from: urgency, relief, curiosity, hope, belonging, control, safety, awe, joy, surprise
- primary_hook: must be <15 words, speak directly to the audience's pain, create curiosity
- core_message: must fit in one sentence, no jargon

Output ONLY valid JSON. No markdown, no explanations, no code fences."""

master_raw = call_llm("You are a content strategist. Output ONLY valid JSON.", master_prompt, max_tokens=2048, model="gpt-4o-mini")
master = json.loads(master_raw)
master["generated_at"] = datetime.now(timezone.utc).isoformat()
master_json = json.dumps(master, indent=2)

print(f"  Primary hook: {master.get('primary_hook', 'N/A')}")
print(f"  Core message: {master.get('core_message', 'N/A')}")
print(f"  Key points: {len(master.get('key_points', []))}")

# ── STEP 2: 7 Platform Derivations ──
print("\n" + "="*60)
print("  STEP 2/2: 7 Platform Packages")
print("="*60)

cta_text = brand["cta_defaults"]["text"]
cta_url = brand["cta_defaults"]["url"]

def build_cta(platform: str, medium: str = "social") -> dict:
    return {
        "text": cta_text,
        "url": cta_url,
        "utm": {
            "source": platform,
            "medium": medium,
            "campaign": "calm-mind-blueprint",
            "content": f"{platform}-{TECHNIQUE}",
        },
    }

PLATFORMS = {
    "pinterest": f"""Transform this Master Content into a Pinterest pin package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a pin that:
- Title: 40-100 chars, keyword-rich, benefit-driven
- Caption: 100-300 chars (hook → value → CTA). UTM: utm_source=pinterest&utm_medium=social
- Hook: scroll-stopping opener (same as primary_hook or tighter)
- CTA: text="{cta_text}", url="{cta_url}", UTM source=pinterest medium=social campaign=calm-mind-blueprint content=pinterest-{TECHNIQUE}
- Body: null
- Hashtags: 3-5 relevant (include #CalmMind style from brand defaults)
- Assets: 1 image, 2:3 ratio (600x900), scene matches a key point
- publishing_interface: mcp
- platform_specific: {{"board": "Anxiety Relief Techniques", "board_id": null}}

Output ONLY valid JSON matching the Platform Package schema. No markdown, no explanations.""",

    "instagram_carousel": f"""Transform this Master Content into an Instagram Carousel package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a carousel where:
- Title: benefit-driven headline
- Caption: 150-220 chars (hook → body → CTA). UTM: utm_source=instagram&utm_medium=social
- Hook: tight scroll-stopper (first line of caption)
- CTA: text="Link in bio — {cta_text}", url="{cta_url}", UTM source=instagram medium=social campaign=calm-mind-blueprint content=instagram-carousel-{TECHNIQUE}
- Body: null
- Hashtags: 5-8 relevant (include brand defaults)
- Assets: 3-5 images (one per carousel slide), 1:1 ratio (1080x1080), each mapped to a story arc step
- publishing_interface: mcp
- platform_specific: {{"post_type": "CAROUSEL", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "instagram_reel": f"""Transform this Master Content into an Instagram Reel package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a Reel (vertical video, 15-60s):
- Title: engaging headline
- Caption: 100-200 chars (hook → CTA). UTM: utm_source=instagram&utm_medium=social
- Hook: primary_hook — must land in first 2 seconds
- CTA: text="Link in bio — {cta_text}", url="{cta_url}", UTM source=instagram medium=social campaign=calm-mind-blueprint content=instagram-reel-{TECHNIQUE}
- Body: short text overlay breakdown (0-5s hook → 5-45s demonstration → 45-60s results + CTA)
- Hashtags: 3-5 (mix of brand + niche)
- Assets: 1 video, 9:16 (1080x1920), scene covers the full technique demonstration
- publishing_interface: mcp
- platform_specific: {{"post_type": "REEL", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "tiktok": f"""Transform this Master Content into a TikTok VIDEO package.

CRITICAL: VIDEO mode only — NO photo slideshows, NO carousels.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a single continuous video (15-60s max):
- Title: null (TikTok titles not used in posts)
- Caption: hook + body + CTA + hashtags in 200-400 chars. UTM: utm_source=tiktok&utm_medium=social
- Hook: first 3 seconds — must stop the scroll
- CTA: text="Link in bio — {cta_text}", url="{cta_url}", UTM source=tiktok medium=social campaign=calm-mind-blueprint content=tiktok-{TECHNIQUE}
- Body: timestamped scene breakdown (0-3s hook, 3-15s explain, 15-45s demonstrate, 45-60s CTA)
- Hashtags: 3-5
- Assets: 1 video, 9:16 (1080x1920), audio prompt for background music
- audio_asset: description of the sound/music to pair
- publishing_interface: mcp
- platform_specific: {{"post_type": "VIDEO", "privacy_level": "PUBLIC_TO_EVERYONE", "allow_comment": true, "allow_duet": false, "allow_stitch": false, "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "youtube_short": f"""Transform this Master Content into a YouTube Short package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a YouTube Short (vertical, under 60s):
- Title: 40-70 chars, clickable, SEO-optimized (include target keyword)
- Caption: 200-300 chars (hook → summary → CTA). UTM: utm_source=youtube&utm_medium=social
- Hook: primary_hook adapted for voiceover — must hook in first 2 seconds
- CTA: text="{cta_text} — link in description", url="{cta_url}", UTM source=youtube medium=social campaign=calm-mind-blueprint content=youtube-short-{TECHNIQUE}
- Body: scene-by-scene breakdown (0-2s hook, 2-30s rapid value, 30-55s demonstration, 55-60s CTA punch)
- Hashtags: 3-5
- Assets: 1 video, 9:16 (1080x1920), scene covers full technique
- publishing_interface: mcp
- platform_specific: {{"privacy": "public", "made_for_kids": false, "category": "Education", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "youtube_longform": f"""Transform this Master Content into a YouTube Long-form package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a long-form video (8-15 min):
- Title: 50-70 chars, SEO-optimized, curiosity-driving
- Caption/Description: 300-500 chars (what this video covers → timestamps → CTA). UTM: utm_source=youtube&utm_medium=social
- Hook: primary_hook expanded into a 30-second cold open
- CTA: text="{cta_text} — link in description", url="{cta_url}", UTM source=youtube medium=social campaign=calm-mind-blueprint content=youtube-longform-{TECHNIQUE}
- Body: full script with timestamps:
   0:00-1:30 — Hook + what you'll learn
  1:30-4:00 — Why this technique works (science/story)
  4:00-8:00 — Step-by-step walkthrough
  8:00-12:00 — Real application / demonstration
  12:00-14:00 — Results, transformation, social proof
  14:00-15:00 — Summary + CTA
- Hashtags: 5-10 relevant tags
- Assets: 1 video, 16:9 (1920x1080), 1 thumbnail image (1280x720)
- publishing_interface: mcp
- platform_specific: {{"privacy": "public", "made_for_kids": false, "category": "Education", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "email": f"""Transform this Master Content into an Email nurture package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a single educational email (not a sales pitch — value-first):
- Title: email subject line (40-60 chars, open-rate optimized)
- Caption: preheader text (90-120 chars)
- Hook: subject line (used as both hook and title for email)
- CTA: text="{cta_text}", url="{cta_url}", UTM source=email medium=email campaign=calm-mind-blueprint content=email-nurture-{TECHNIQUE}
- Body: full email HTML-friendly body:
  ─ Personal greeting
  ─ Hook / relatable opener
  ─ The technique explained step by step (with real application)
  ─ The transformation / benefit
  ─ Soft CTA to get the full guide
  ─ Signature + P.S.
- Hashtags: null (not used in email)
- Assets: 1 image (email header, 600x300, 2:1 ratio)
- publishing_interface: mcp
- platform_specific: {{"email_type": "nurture", "sequence_position": 3, "list_segment": "anxiety-relief"}}

Output ONLY valid JSON matching the Platform Package schema."""
}

# Generate output
date_str = datetime.now().strftime("%Y-%m-%d")
day_dir = ROOT / "Businesses" / "Digital-Products-Business" / "Queue" / f"DAY-CONTENT-{date_str}"
for p in PLATFORMS:
    (day_dir / p).mkdir(parents=True, exist_ok=True)

# Save master
master_file = day_dir / f"master-content_{TECHNIQUE}.json"
with open(master_file, "w") as f:
    json.dump(master, f, indent=2)
print(f"\n  [OK] Master content saved: {master_file}")

results = {}
for i, (platform, prompt) in enumerate(PLATFORMS.items(), 1):
    print(f"\n  [{i}/7] Deriving {platform}...", end=" ", flush=True)
    system = f"You are a {platform} content specialist. Output ONLY valid JSON. No markdown, no explanations."

    raw = call_llm(system, prompt, max_tokens=2048, model="gpt-4o-mini")

    try:
        pkg = json.loads(raw)
        pkg["platform"] = platform
        pkg["content_idea"] = CONTENT_IDEA
        pkg["technique"] = TECHNIQUE
        pkg["derived_from"] = master["generated_at"]

        # Override CTA with canonical
        medium = "email" if platform == "email" else "social"
        pkg.setdefault("content", {})["cta"] = build_cta(platform, medium)

        fpath = day_dir / platform / f"{TECHNIQUE}.json"
        with open(fpath, "w") as f:
            json.dump(pkg, f, indent=2)
        print(f"[OK] ({fpath.stat().st_size:,} bytes)")
        results[platform] = pkg
    except json.JSONDecodeError as e:
        print(f"[X] JSON parse: {e}")
        (day_dir / platform / f"{TECHNIQUE}_raw.txt").write_text(raw)
        results[platform] = None

# Save index
index = {
    "generated_at": master["generated_at"],
    "content_idea": CONTENT_IDEA,
    "technique": TECHNIQUE,
    "master_content": str(master_file.resolve()),
    "packages": {p: str((day_dir / p / f"{TECHNIQUE}.json").resolve()) for p in PLATFORMS if results.get(p)},
}
(day_dir / "generation-index.json").write_text(json.dumps(index, indent=2))

print(f"\n{'='*60}")
print(f"  COMPLETE - {sum(1 for v in results.values() if v)}/7 packages")
print(f"  Output: {day_dir}")
print(f"{'='*60}")

# Print side-by-side comparison
print("\n\n" + "="*80)
print("  SIDE-BY-SIDE COMPARISON OF GENERATED OUTPUTS")
print("="*80)

for platform, pkg in results.items():
    if not pkg:
        print(f"\n  [{platform}] FAILED TO GENERATE")
        continue

    content = pkg.get("content", {})
    title = content.get("title", "")
    caption = content.get("caption", "")
    hook_raw = content.get("hook", "")
    cta = content.get("cta", {})
    body = content.get("body", "")
    hashtags = content.get("hashtags", [])
    assets = pkg.get("assets", [])

    print(f"\n  {'='*76}")
    print(f"  [{platform.upper()}]")
    print(f"  {'='*76}")
    print(f"  Hook:          {str(hook_raw)[:100]}")
    print(f"  Title:         {str(title)[:100]}")
    print(f"  Caption:       {str(caption)[:120]}")
    print(f"  Body length:   {len(str(body))} chars")
    if isinstance(hashtags, list):
        print(f"  Hashtags:      {' '.join(hashtags[:5])}")
    print(f"  CTA text:      {str(cta.get('text', ''))[:80]}")
    print(f"  CTA url:       {str(cta.get('url', ''))[:80]}")
    utm = cta.get("utm", {})
    print(f"  UTM source:    {utm.get('source', 'N/A')}")
    print(f"  UTM content:   {utm.get('content', 'N/A')}")
    print(f"  Assets:        {len(assets)} file(s)")
    for a in assets[:2]:
        print(f"    - {a.get('type','?')} ({a.get('width','?')}x{a.get('height','?')})")
    if body:
        print(f"  Body preview:  {str(body)[:200]}")
    ps = pkg.get("platform_specific", {})
    if ps:
        print(f"  Platform spec: {json.dumps(ps)[:120]}")
