#!/usr/bin/env python3
"""Platform-Specific Content Engine — Master Content Object + 7 Platform Derivations.

Architecture:
  1. One PydanticAI call → Master Content Object (full content intelligence)
  2. Seven derivation passes (same model, shorter prompts) → one JSON package per platform
  3. No media generation — outputs structured asset prompts for downstream MCP tools
  4. brand_style.json is read at startup and referenced in every package

Output:
  Queue/<YYYY-MM-DD>/
    master-content_<technique>.json
    pinterest/<technique>.json
    instagram_carousel/<technique>.json
    instagram_reel/<technique>.json
    tiktok/<technique>.json
    youtube_short/<technique>.json
    youtube_longform/<technique>.json
    email/<technique>.json

Usage:
  python Scripts/generate_platform_packages.py \\
    --idea "Progressive Muscle Relaxation for sleep" \\
    --technique "progressive-muscle-relaxation"
"""

import argparse
import asyncio
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from Agents.Shared.env import load_env, status_banner


# ─── Platform derivation prompts (compact — just restructure + platform flourishes) ───

PLATFORM_DERIVATION = {
    "pinterest": """Transform this Master Content into a Pinterest pin package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a pin that:
- Title: 40-100 chars, keyword-rich, benefit-driven
- Caption: 100-300 chars (hook → value → CTA). UTM: utm_source=pinterest&utm_medium=social
- Hook: scroll-stopping opener (same as primary_hook or tighter)
- CTA: text="{cta_text}", url="{cta_url}", UTM source=pinterest medium=social campaign=calm-mind-blueprint content=pinterest-{technique}
- Body: null
- Hashtags: 3-5 relevant (include #CalmMind style from brand defaults)
- Assets: 1 image, 2:3 ratio (600×900), scene matches a key point
- publishing_interface: mcp
- platform_specific: {{"board": "Anxiety Relief Techniques", "board_id": null}}

Output ONLY valid JSON matching the Platform Package schema. No markdown, no explanations.""",

    "instagram_carousel": """Transform this Master Content into an Instagram Carousel package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a carousel where:
- Title: benefit-driven headline
- Caption: 150-220 chars (hook → body → CTA). UTM: utm_source=instagram&utm_medium=social
- Hook: tight scroll-stopper (first line of caption)
- CTA: text="Link in bio — {cta_text}" (Instagram doesn't allow linked CTAs in captions), url="{cta_url}", UTM source=instagram medium=social campaign=calm-mind-blueprint content=instagram-carousel-{technique}
- Body: null
- Hashtags: 5-8 relevant (include brand defaults)
- Assets: 3-5 images (one per carousel slide), 1:1 ratio (1080×1080), each mapped to a story arc step
- publishing_interface: mcp
- platform_specific: {{"post_type": "CAROUSEL", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "instagram_reel": """Transform this Master Content into an Instagram Reel package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a Reel (vertical video, 15-60s):
- Title: engaging headline
- Caption: 100-200 chars (hook → CTA). UTM: utm_source=instagram&utm_medium=social
- Hook: primary_hook — must land in first 2 seconds
- CTA: text="Link in bio — {cta_text}", url="{cta_url}", UTM source=instagram medium=social campaign=calm-mind-blueprint content=instagram-reel-{technique}
- Body: short text overlay breakdown (0-5s hook → 5-45s demonstration → 45-60s results + CTA)
- Hashtags: 3-5 (mix of brand + niche)
- Assets: 1 video, 9:16 (1080×1920), scene covers the full technique demonstration
- publishing_interface: mcp
- platform_specific: {{"post_type": "REEL", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "tiktok": """Transform this Master Content into a TikTok VIDEO package.

CRITICAL: VIDEO mode only — NO photo slideshows, NO carousels.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a single continuous video (15-60s max):
- Title: null (TikTok titles not used in posts)
- Caption: hook + body + CTA + hashtags in 200-400 chars. UTM: utm_source=tiktok&utm_medium=social
- Hook: first 3 seconds — must stop the scroll
- CTA: text="Link in bio — {cta_text}", url="{cta_url}", UTM source=tiktok medium=social campaign=calm-mind-blueprint content=tiktok-{technique}
- Body: timestamped scene breakdown (0-3s hook, 3-15s explain, 15-45s demonstrate, 45-60s CTA)
- Hashtags: 3-5
- Assets: 1 video, 9:16 (1080×1920), audio prompt for background music
- audio_asset: description of the sound/music to pair
- publishing_interface: mcp
- platform_specific: {{"post_type": "VIDEO", "privacy_level": "PUBLIC_TO_EVERYONE", "allow_comment": true, "allow_duet": false, "allow_stitch": false, "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "youtube_short": """Transform this Master Content into a YouTube Short package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a YouTube Short (vertical, under 60s):
- Title: 40-70 chars, clickable, SEO-optimized (include target keyword)
- Caption: 200-300 chars (hook → summary → CTA). UTM: utm_source=youtube&utm_medium=social
- Hook: primary_hook adapted for voiceover — must hook in first 2 seconds
- CTA: text="{cta_text} — link in description", url="{cta_url}", UTM source=youtube medium=social campaign=calm-mind-blueprint content=youtube-short-{technique}
- Body: scene-by-scene breakdown (0-2s hook, 2-30s rapid value, 30-55s demonstration, 55-60s CTA punch)
- Hashtags: 3-5
- Assets: 1 video, 9:16 (1080×1920), scene covers full technique
- publishing_interface: mcp
- platform_specific: {{"privacy": "public", "made_for_kids": false, "category": "Education", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "youtube_longform": """Transform this Master Content into a YouTube Long-form package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a long-form video (8-15 min):
- Title: 50-70 chars, SEO-optimized, curiosity-driving
- Caption/Description: 300-500 chars (what this video covers → timestamps → CTA). UTM: utm_source=youtube&utm_medium=social
- Hook: primary_hook expanded into a 30-second cold open
- CTA: text="{cta_text} — link in description", url="{cta_url}", UTM source=youtube medium=social campaign=calm-mind-blueprint content=youtube-longform-{technique}
- Body: full script with timestamps:
   0:00-1:30 — Hook + what you'll learn
  1:30-4:00 — Why this technique works (science/story)
  4:00-8:00 — Step-by-step walkthrough
  8:00-12:00 — Real application / demonstration
  12:00-14:00 — Results, transformation, social proof
  14:00-15:00 — Summary + CTA
- Hashtags: 5-10 relevant tags
- Assets: 1 video, 16:9 (1920×1080), 1 thumbnail image (1280×720)
- publishing_interface: mcp
- platform_specific: {{"privacy": "public", "made_for_kids": false, "category": "Education", "account_id": null}}

Output ONLY valid JSON matching the Platform Package schema.""",

    "email": """Transform this Master Content into an Email nurture package.

MASTER CONTENT:
{master_json}

BRAND STYLE:
{brand_json}

Produce a single educational email (not a sales pitch — value-first):
- Title: email subject line (40-60 chars, open-rate optimized)
- Caption: preheader text (90-120 chars)
- Hook: subject line (used as both hook and title for email)
- CTA: text="{cta_text}", url="{cta_url}", UTM source=email medium=email campaign=calm-mind-blueprint content=email-nurture-{technique}
- Body: full email HTML-friendly body:
  ─ Personal greeting
  ─ Hook / relatable opener
  ─ The technique explained step by step (with real application)
  ─ The transformation / benefit
  ─ Soft CTA to get the full guide
  ─ Signature + P.S.
- Hashtags: null (not used in email)
- Assets: 1 image (email header, 600×300, 2:1 ratio)
- publishing_interface: mcp
- platform_specific: {{"email_type": "nurture", "sequence_position": 3, "list_segment": "anxiety-relief"}}

Output ONLY valid JSON matching the Platform Package schema."""
}


# ─── Master content generation prompt ───

MASTER_PROMPT = """You are a world-class content strategist specializing in anxiety-relief and mental wellness content.

Generate a comprehensive Master Content Object for the following content idea and technique.

Content Idea: {content_idea}
Technique: {technique_name}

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
  "target_audience": "string — who this is for (e.g., 'professionals with racing thoughts at bedtime')",
  "brand_ref": "{brand_path}",
  "generated_at": "ISO-8601 timestamp"
}}

Rules:
- The story_arc array MUST be exactly ["opener", "struggle", "solution", "outcome", "cta"] — each is a label only.
- key_points: each point must be teachable in 5-10 seconds (for short-form video adaptation).
- emotional_triggers: pick from: urgency, relief, curiosity, hope, belonging, control, safety, awe, joy, surprise.
- primary_hook: must be <15 words, speak directly to the audience's pain, create curiosity.
- core_message: must fit in one sentence, no jargon.
- target_audience: be specific enough that someone would say "that's me."

Output ONLY valid JSON. No markdown, no explanations, no code fences.
"""


def load_brand_style(brand_path: Path) -> dict:
    """Load and validate brand_style.json."""
    if not brand_path.exists():
        print(f"ERROR: brand_style.json not found at {brand_path}")
        print("Create it first: see Businesses/Digital-Products-Business/brand_style.json")
        sys.exit(1)
    with open(brand_path) as f:
        brand = json.load(f)
    required = ["brand_name", "colors", "cta_defaults", "utm_template",
                 "hashtag_defaults", "dimensions"]
    missing = [k for k in required if k not in brand]
    if missing:
        print(f"ERROR: brand_style.json missing required keys: {missing}")
        sys.exit(1)
    return brand


def validate_against_schema(package: dict, schema_path: Path) -> list:
    """Validate a package JSON against its schema. Return list of errors."""
    try:
        import jsonschema
        with open(schema_path) as f:
            schema = json.load(f)
        validator = jsonschema.Draft7Validator(schema)
        errors = list(validator.iter_errors(package))
        return [f"{'.'.join(str(p) for p in e.path)}: {e.message}" for e in errors]
    except ImportError:
        # jsonschema not installed — skip validation
        return []
    except Exception as e:
        return [f"validation error: {e}"]


def build_cta(brand: dict, platform: str, technique: str, medium: str = "social") -> dict:
    """Build a CTA dict with enforced UTM parameters from brand_style."""
    defaults = brand["cta_defaults"]
    return {
        "text": defaults["text"],
        "url": defaults["url"],
        "utm": {
            "source": platform,
            "medium": medium,
            "campaign": "calm-mind-blueprint",
            "content": f"{platform}-{technique}" if technique else platform,
        },
    }


def build_output_dir(base: Path, date_str: str, technique: str) -> Path:
    """Create and return the day output directory. Creates platform subdirs."""
    day_dir = base / f"DAY-CONTENT-{date_str}"
    for p in [
        "pinterest", "instagram_carousel", "instagram_reel",
        "tiktok", "youtube_short", "youtube_longform", "email",
    ]:
        (day_dir / p).mkdir(parents=True, exist_ok=True)
    return day_dir


async def main():
    parser = argparse.ArgumentParser(
        description="Platform-Specific Content Engine — Master + 7 Platform Derivations"
    )
    parser.add_argument("--idea", required=True,
                        help="Content idea (e.g., 'Progressive Muscle Relaxation for sleep')")
    parser.add_argument("--technique", required=True,
                        help="Technique slug (e.g., 'progressive-muscle-relaxation')")
    parser.add_argument("--brand", default=None,
                        help="Path to brand_style.json (default: Businesses/Digital-Products-Business/brand_style.json)")
    parser.add_argument("--output", default=None,
                        help="Output base directory (default: Queue/)")
    parser.add_argument("--no-validate", action="store_true",
                        help="Skip JSON schema validation")
    args = parser.parse_args()

    keys = load_env("Content-Agent")
    status_banner(keys, f"Platform Content Engine — {args.idea}")

    if not keys.get("openai") and not keys.get("openrouter"):
        print("ERROR: No API key found. Set OPENAI_API_KEY or OPENROUTER_API_KEY.")
        sys.exit(1)

    # ── Paths ──
    project_root = Path(keys.get("project_root", "."))
    brand_path = Path(args.brand) if args.brand else project_root / "Businesses" / "Digital-Products-Business" / "brand_style.json"
    output_base = Path(args.output) if args.output else project_root / "Businesses" / "Digital-Products-Business" / "Queue"
    schema_dir = project_root / "Businesses" / "Digital-Products-Business" / "Queue" / "schemas"

    brand = load_brand_style(brand_path)
    date_str = datetime.now().strftime("%Y-%m-%d")
    day_dir = build_output_dir(output_base, date_str, args.technique)
    technique_slug = args.technique.lower().replace(" ", "-")[:40]

    # ── API key setup ──
    os.environ.pop("OPENAI_API_KEY", None)
    if keys.get("openrouter"):
        os.environ["OPENAI_API_KEY"] = keys["openrouter"]
    elif keys.get("openai"):
        os.environ["OPENAI_API_KEY"] = keys["openai"]

    try:
        from pydantic_ai import Agent
        from pydantic_ai.models.openai import OpenAIChatModel
        from pydantic_ai.providers.openai import OpenAIProvider

        if keys.get("openrouter"):
            model = OpenAIChatModel(
                "gpt-4o",
                provider=OpenAIProvider(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=keys["openrouter"],
                ),
            )
        else:
            model = OpenAIChatModel("gpt-4o")

        # ── Step 1: Generate Master Content Object ──
        print(f"\n{'='*60}")
        print(f"  STEP 1/2: Generating Master Content Object")
        print(f"  Idea: {args.idea}")
        print(f"  Technique: {args.technique}")
        print(f"{'='*60}\n")

        brand_json_str = json.dumps(brand, indent=2)
        master_prompt = MASTER_PROMPT.format(
            content_idea=args.idea,
            technique_name=args.technique,
            brand_json=brand_json_str,
            brand_path=str(brand_path.resolve()),
        )

        master_agent = Agent(
            model,
            system_prompt="You are a content strategist. Output ONLY valid JSON. No markdown, no explanations.",
            result_type="json",  # hint to pydantic_ai
        )

        master_result = await master_agent.run(master_prompt)
        raw = str(master_result.data if hasattr(master_result, 'data') else master_result)

        # Parse — handle possible markdown fences from the model
        if "```json" in raw:
            raw = raw.split("```json")[1].split("```")[0].strip()
        elif "```" in raw:
            raw = raw.split("```")[1].split("```")[0].strip()
        master = json.loads(raw)
        master["generated_at"] = datetime.now(timezone.utc).isoformat()
        master["brand_ref"] = str(brand_path.resolve())

        # Validate master against schema
        master_schema = schema_dir / "master-content.json"
        if master_schema.exists() and not args.no_validate:
            errors = validate_against_schema(master, master_schema)
            if errors:
                print(f"  ⚠  Master content schema errors ({len(errors)}):")
                for e in errors[:5]:
                    print(f"      - {e}")
                print("  Continuing anyway...\n")

        # Save master content
        master_file = day_dir / f"master-content_{technique_slug}.json"
        with open(master_file, "w") as f:
            json.dump(master, f, indent=2)
        print(f"  ✓ Master content saved: {master_file}")
        print(f"    Primary hook: {master.get('primary_hook', 'N/A')}")
        print(f"    Core message: {master.get('core_message', 'N/A')}")
        print(f"    Key points: {len(master.get('key_points', []))}")
        print()

        # ── Step 2: Derive 7 Platform Packages ──
        print(f"{'='*60}")
        print(f"  STEP 2/2: Deriving 7 Platform Packages")
        print(f"{'='*60}\n")

        master_json = json.dumps(master, indent=2)
        cta_defaults = brand["cta_defaults"]
        cta_text = cta_defaults.get("display", cta_defaults["text"])

        platforms = [
            "pinterest", "instagram_carousel", "instagram_reel",
            "tiktok", "youtube_short", "youtube_longform", "email",
        ]

        package_schema = schema_dir / "platform-package.json"
        platform_to_medium = {
            "email": "email",
        }

        for i, platform in enumerate(platforms, 1):
            print(f"  [{i}/7] Deriving {platform}...", end=" ", flush=True)

            prompt_template = PLATFORM_DERIVATION[platform]
            medium = platform_to_medium.get(platform, "social")
            cta = build_cta(brand, platform, technique_slug, medium)
            cta_url = cta["url"]

            prompt = prompt_template.format(
                master_json=master_json,
                brand_json=brand_json_str,
                technique=technique_slug,
                cta_text=cta_text,
                cta_url=cta_url,
            )

            derivation_agent = Agent(
                model,
                system_prompt=f"You are a {platform} content specialist. Output ONLY valid JSON. No markdown, no explanations.",
                result_type="json",
            )

            try:
                result = await derivation_agent.run(prompt)
                raw_pkg = str(result.data if hasattr(result, 'data') else result)

                # Parse — handle markdown fences
                if "```json" in raw_pkg:
                    raw_pkg = raw_pkg.split("```json")[1].split("```")[0].strip()
                elif "```" in raw_pkg:
                    raw_pkg = raw_pkg.split("```")[1].split("```")[0].strip()
                package = json.loads(raw_pkg)

                # Override canonical fields
                package["platform"] = platform
                package["content_idea"] = args.idea
                package["technique"] = args.technique
                package["derived_from"] = master["generated_at"]
                if "content" in package and "cta" in package["content"]:
                    package["content"]["cta"] = cta

                # Save
                platform_dir = day_dir / platform
                pkg_file = platform_dir / f"{technique_slug}.json"
                with open(pkg_file, "w") as f:
                    json.dump(package, f, indent=2)
                print(f"✓ ({pkg_file.stat().st_size:,} bytes)")

                # Validate against schema
                if package_schema.exists() and not args.no_validate:
                    errors = validate_against_schema(package, package_schema)
                    if errors:
                        print(f"        ⚠  Schema errors ({len(errors)}):")
                        for e in errors[:3]:
                            print(f"          - {e}")

            except json.JSONDecodeError as e:
                print(f"✗ JSON parse error: {e}")
                # Save raw output for debugging
                debug_file = day_dir / platform / f"{technique_slug}_raw.txt"
                with open(debug_file, "w") as f:
                    f.write(raw_pkg)
                print(f"        Raw output saved to {debug_file}")
            except Exception as e:
                print(f"✗ Error: {e}")

        # ── Generate index ──
        index = {
            "generated_at": master["generated_at"],
            "content_idea": args.idea,
            "technique": args.technique,
            "master_content": str(master_file.resolve()),
            "packages": {},
        }
        for platform in platforms:
            pkg_file = day_dir / platform / f"{technique_slug}.json"
            if pkg_file.exists():
                with open(pkg_file) as f:
                    pkg = json.load(f)
                ref = pkg.get("content", {}).get("cta", {}).get("utm", {})
                index["packages"][platform] = {
                    "path": str(pkg_file.resolve()),
                    "size_bytes": pkg_file.stat().st_size,
                    "has_utm": ref.get("source") == platform,
                }

        index_file = day_dir / "generation-index.json"
        with open(index_file, "w") as f:
            json.dump(index, f, indent=2)

        print(f"\n{'='*60}")
        print(f"  GENERATION COMPLETE")
        print(f"  Output: {day_dir}")
        print(f"  Master hook: {master.get('primary_hook', 'N/A')}")
        print(f"  Packages generated: {sum(1 for p in platforms if (day_dir / p / f'{technique_slug}.json').exists())}/7")
        print(f"  Index: {index_file}")
        print(f"{'='*60}\n")

    except ImportError as e:
        print(f"\nERROR: Missing package: {e}")
        print("Install dependencies:")
        print("  pip install pydantic-ai jsonschema")
        sys.exit(1)
    except json.JSONDecodeError as e:
        print(f"\nERROR: Failed to parse master content JSON: {e}")
        print("Raw output may have been saved. Check the console output above for markdown fences.")
        sys.exit(1)
    except Exception as e:
        print(f"\nERROR: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
