"""Content Factory ? Executive Directive Execution.
Processes pending Content-Factory inbox directives, generates requested content
via the pipeline or LLM, responds with structured results, and archives.

Usage:
    python execute_directives.py                  # Process all pending directives
    python execute_directives.py --list           # List pending directives
    python execute_directives.py --publish        # Include publishing step
"""

import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# ?? Paths ??????????????????????????????????????????????????????????????????
BUSINESS_DIR = Path(__file__).resolve().parent.parent.parent
ROOT_DIR = BUSINESS_DIR.parent.parent
FACTORY_DIR = Path(__file__).resolve().parent
COMMS_DIR = BUSINESS_DIR / "Department-Communication"

# Ensure all modules are importable
sys.path.insert(0, str(ROOT_DIR))  # Business-OS root
sys.path.insert(0, str(FACTORY_DIR))
sys.path.insert(0, str(COMMS_DIR))  # Department-Communication for department_receiver

# ?? Imports ????????????????????????????????????????????????????????????????
from config import call_llm, call_llm_json, now_iso, short_id, safe, OUTPUT_DIR
from department_receiver import DepartmentReceiver
from pipeline import ContentPipeline

# Lazy import for learning loop (avoids circular dependency on config)
_learning_loop = None


def generate_product_description(
    product_name: str,
    product_type: str = "digital_product",
    target_audience: str = "",
) -> dict:
    """Generate a comprehensive product description and sales copy."""
    print(f"\n  Generating product content for: {product_name}")

    prompt = f"""You are a conversion copywriter for Blueprint Studios (mental wellness brand).
Write a compelling Gumroad product listing for:

PRODUCT: {product_name}
TYPE: {product_type}
AUDIENCE: {target_audience or 'People struggling with anxiety, stress, and overthinking'}
BRAND: Blueprint Studios ? warm, authoritative, science-backed, compassionate

Generate in JSON format (no markdown):
{{
  "title": "Optimized product title (max 80 chars)",
  "tagline": "One-line value proposition (max 120 chars)",
  "description_short": "2-3 sentence product summary for metadata/social (max 280 chars)",
  "description_long": "Full product description with bullet features, benefits, and social proof (markdown format, 200-500 words)",
  "bullet_features": ["Feature 1: benefit", "Feature 2: benefit", "Feature 3: benefit"],
  "target_audience": "Who this is for (1 sentence)",
  "pain_points_addressed": ["Pain point 1", "Pain point 2"],
  "outcome_promise": "The transformation the buyer experiences",
  "seo_keywords": ["keyword1", "keyword2", "keyword3"],
  "cta_text": "Buy Now / Get Started call-to-action",
  "price_suggestion": "Suggested pricing tier"
}}"""

    result = call_llm_json(prompt, task="strategy", temperature=0.6, max_tokens=4096)
    if result:
        print(f"  ? Generated: {safe(result.get('title', '')[:60])}")
        return result

    # Fallback
    return {
        "title": product_name,
        "description_short": f"A comprehensive {product_type.lower()} to help you manage anxiety.",
        "description_long": f"# {product_name}\n\nA practical, science-backed resource.",
        "bullet_features": ["Evidence-based techniques", "Practical exercises", "Instant download"],
        "seo_keywords": [product_name.lower(), "anxiety relief", "mental wellness"],
    }


def generate_social_content_for_product(
    product_name: str,
    platform: str = "tiktok",
    topic: str = "",
) -> dict:
    """Run the ContentPipeline in script-only mode to generate social content."""
    pipeline = ContentPipeline(dry_run_cleanup=True)

    # Derive a content topic from the product
    content_topic = topic or f"How {product_name} Transforms Your Daily Routine"

    print(f"\n  Running pipeline for: {content_topic} [{platform}]")
    result = pipeline.run(
        topic=content_topic,
        platform=platform,
        audience="adults managing anxiety and stress",
        duration_s=30,
        content_type="educational",
        generate_video=False,
        publish=False,
    )

    status = "completed"
    score = result.get("quality_score", 0)
    print(f"  Pipeline result: score={score}/10, status={status}")

    return {
        "product": product_name,
        "platform": platform,
        "topic": content_topic,
        "hook": result.get("hook", ""),
        "quality_score": score,
        "full_script": result.get("script", {}).get("full_script", ""),
        "optimized_caption": result.get("optimized", {}).get("formatted_caption", ""),
        "hashtags": result.get("optimized", {}).get("hashtags", []),
        "pipeline_run_id": result.get("run_id", ""),
        "status": status,
    }


def generate_gumroad_listing(
    product_name: str,
    product_description: dict,
) -> str:
    """Generate a complete Gumroad product listing page in markdown."""
    title = product_description.get("title", product_name)
    tagline = product_description.get("tagline", "")
    short_desc = product_description.get("description_short", "")
    long_desc = product_description.get("description_long", "")
    features = product_description.get("bullet_features", [])
    audience = product_description.get("target_audience", "")
    pain_points = product_description.get("pain_points_addressed", [])
    outcome = product_description.get("outcome_promise", "")
    keywords = product_description.get("seo_keywords", [])
    cta = product_description.get("cta_text", "Get Instant Access")

    listing = f"""# {title}

{tagline}

---

{short_desc}

---

## What You'll Get

{long_desc}

---

## What's Inside

"""
    for f in features:
        listing += f"? **{f}**\n"

    listing += f"""
---

## Who Is This For?

{audience}

**This is perfect if you struggle with:**
"""
    for p in pain_points:
        listing += f"- {p}\n"

    listing += f"""
---

## The Transformation

> {outcome}

---

## {cta}

[Get Instant Access ?](https://blueprintstudios.gumroad.com/)

---

*SEO Keywords: {', '.join(keywords)}*
"""
    return listing


def process_directive_standard(directive: dict, pipeline_mode: bool = False) -> dict:
    """Process a standard Content-Factory directive ? acknowledge + generate output.

    Args:
        directive: Directive dict from inbox.
        pipeline_mode: If True, also run the ContentPipeline for social content.

    Returns:
        Processing result with status, output, message.
    """
    action = directive.get("action", "")
    directive_id = directive.get("directive_id", "")
    product_name = ""
    target_audience = ""

    # Extract product name from action text (try multiple strategies)
    meta = directive.get("metadata", {})

    # Strategy 1: Use product_title from metadata
    product_name = meta.get("product_title", "")

    if not product_name:
        # Strategy 2: Extract text between single quotes
        import re
        quoted = re.findall(r"'(.*?)'", action)
        if quoted:
            product_name = quoted[0].strip()

    if not product_name:
        # Strategy 3: Extract text after "for:" or "for :"
        for prefix in ["for:", "for :", "Create Gumroad"]:
            if prefix in action:
                parts = action.split(prefix, 1)
                if len(parts) > 1:
                    candidate = parts[1].strip().rstrip(".")
                    # Take only up to a sentence-ending period followed by space + capital or end
                    s = re.split(r'\.\s+[A-Z]', candidate)
                    product_name = s[0].strip()
                    break

    if not product_name:
        # Strategy 4: Fall back to source_decision_id
        product_name = directive.get("source_decision_id", "")

    print(f"\n{'='*60}")
    print(f"Processing directive: {directive_id}")
    print(f"Product: {product_name or '(not specified)'}")
    print(f"{'='*60}")

    # Step 1: Acknowledge (handled by DepartmentReceiver.process_inbox)

    # Step 2: Generate product content
    product_content = generate_product_description(
        product_name=product_name or "Mental Wellness Product",
        target_audience=target_audience,
    )

    # Step 3: Generate Gumroad listing
    gumroad_listing = generate_gumroad_listing(
        product_name=product_name or "Mental Wellness Product",
        product_description=product_content,
    )

    # Step 4: Save outputs
    output_dir = OUTPUT_DIR / "product-content"
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_name = product_name.lower().replace(" ", "-").replace(":", "")[:40] or "product"
    output_file = output_dir / f"{safe_name}-{short_id()}.json"

    output = {
        "directive_id": directive_id,
        "product_name": product_name,
        "product_content": product_content,
        "gumroad_listing": gumroad_listing,
        "generated_at": now_iso(),
    }

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n  ? Product content saved: {output_file}")
    print(f"  ? Gumroad listing: {len(gumroad_listing)} chars")

    # Step 5: Optionally run pipeline for social content
    social_results = []
    if pipeline_mode and product_name:
        for platform in ["tiktok", "instagram", "pinterest"]:
            try:
                social = generate_social_content_for_product(
                    product_name=product_name,
                    platform=platform,
                )
                social_results.append(social)
                print(f"  ? Social content [{platform}]: quality {social.get('quality_score',0):.1f}/10")
            except Exception as exc:
                print(f"  ? Pipeline failed for {platform}: {exc}")
                social_results.append({"platform": platform, "status": "failed", "error": str(exc)})
    else:
        print(f"  - Pipeline mode disabled (use --pipeline to enable)")

    output["social_content"] = social_results
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    return {
        "status": "completed",
        "output": {
            "output_file": str(output_file),
            "product_content": product_content,
            "social_results": social_results,
            "has_gumroad_listing": bool(gumroad_listing),
        },
        "message": (
            f"Content-Factory processed directive {directive_id} for "
            f"{product_name or 'product'}. "
            f"Product content generated, Gumroad listing created, "
            f"{len(social_results)} social content pieces generated."
        ),
    }


def process_cover_directive(directive: dict) -> dict:
    """Process a cover/design directive ? marketing creatives from design specs.

    This directive has design assets already available and needs social
    graphics / marketing creatives using those specs.
    """
    action = directive.get("action", "")
    directive_id = directive.get("directive_id", "")
    meta = directive.get("metadata", {})
    product_title = meta.get("product_title", "Product")
    brief_type = meta.get("brief_type", "product_cover")

    print(f"\n{'='*60}")
    print(f"Processing COVER directive: {directive_id}")
    print(f"Product: {product_title}")
    print(f"{'='*60}")

    # Generate social content for this product
    content_output = {}

    # Run pipeline for social content
    for platform in ["tiktok", "instagram", "pinterest"]:
        topic = f"This {brief_type.replace('_', ' ')} for {product_title}"

        # Generate hooks and social copy via LLM instead of full pipeline
        prompt = f"""Create a short-form video hook and caption for {product_title}
on {platform} (Blueprint Studios brand ? mental wellness, science-backed, compassionate).

Product: {product_title}
Type: {brief_type.replace('_', ' ')}

Generate in JSON (no markdown):
{{
  "hook": "Scroll-stopping open (max 10 words)",
  "caption": "Engaging caption with value prop (max 150 chars)",
  "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3"],
  "visual_direction": "What the visual should show",
  "call_to_action": "What to do next"
}}"""

        result = call_llm_json(prompt, task="strategy", temperature=0.7, max_tokens=2048)
        if result:
            content_output[platform] = result
            print(f"  ? Marketing content [{platform}]: {safe(result.get('hook','')[:50])}")

    # Generate graphics brief
    graphics_brief_prompt = f"""Generate a social graphics specification for {product_title}.

The design assets are 850x1100px already created. Describe how to use them
across these formats:
1. Instagram Story (1080x1920)
2. TikTok/Reels background image (1080x1920)
3. Pinterest Pin (1000x1500)
4. Facebook/LinkedIn post (1200x630)

Provide in JSON (no markdown):
{{
  "instagram_story": {{
    "layout": "How to arrange the cover art",
    "text_overlay": "Suggested text to overlay",
    "notes": "Additional guidance"
  }},
  "social_post": {{
    "layout": "How to arrange for square/landscape",
    "text_overlay": "Suggested text overlay",
    "notes": "Additional guidance"
  }},
  "pinterest_pin": {{
    "design": "Pin design spec",
    "title": "Pin title",
    "description": "Pin description"
  }}
}}"""

    graphics_brief = call_llm_json(graphics_brief_prompt, task="strategy", temperature=0.6, max_tokens=3072)
    if graphics_brief:
        print(f"  ? Graphics brief generated")

    # Save everything
    output_dir = OUTPUT_DIR / "product-content"
    output_dir.mkdir(parents=True, exist_ok=True)
    safe_name = product_title.lower().replace(" ", "-").replace(":", "")[:40]
    output_file = output_dir / f"{safe_name}-cover-{short_id()}.json"

    output = {
        "directive_id": directive_id,
        "product_title": product_title,
        "brief_type": brief_type,
        "design_dimensions": meta.get("dimensions", ""),
        "marketing_content": content_output,
        "graphics_brief": graphics_brief or {},
        "generated_at": now_iso(),
    }

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"\n  ? Complete output: {output_file}")

    return {
        "status": "completed",
        "output": {
            "output_file": str(output_file),
            "platforms_covered": list(content_output.keys()),
            "has_graphics_brief": bool(graphics_brief),
        },
        "message": (
            f"Content-Factory processed cover directive {directive_id} for "
            f"{product_title}. Marketing content generated for "
            f"{len(content_output)} platforms, graphics brief created."
        ),
    }


def process_directive_by_type(directive: dict, pipeline_mode: bool = False) -> dict:
    """Route a directive to the correct processor based on its content."""
    action = directive.get("action", "").lower()
    directive_id = directive.get("directive_id", "")

    # Cover/design directives have COVER in the ID
    if "DIR-COVER" in directive.get("directive_id", ""):
        return process_cover_directive(directive)
    if "cover" in action or "design asset" in action:
        return process_cover_directive(directive)

    # Standard product content directives
    return process_directive_standard(directive, pipeline_mode=pipeline_mode)


def process_all_directives(pipeline_mode: bool = False, publish: bool = False) -> list[dict]:
    """Process all pending Content-Factory inbox directives."""
    print(f"\n{'#'*60}")
    print(f"# CONTENT FACTORY ? EXECUTIVE DIRECTIVE PROCESSOR")
    print(f"# Pipeline mode: {pipeline_mode}")
    print(f"# Publish mode: {publish}")
    print(f"{'#'*60}\n")

    receiver = DepartmentReceiver("Content-Factory")
    pending = receiver.list_pending()

    if not pending:
        print("No pending directives in Content-Factory inbox.")
        return []

    print(f"Found {len(pending)} pending directives:\n")
    for p in pending:
        print(f"  [{p['priority'].upper()}] {p['directive_id']}")
        print(f"    -> {p['action'][:120]}")
    print()

    # Define the processing function
    def process_func(directive: dict) -> dict:
        return process_directive_by_type(directive, pipeline_mode=pipeline_mode)

    # Process all directives
    results = receiver.process_inbox(process_func=process_func)

    print(f"\n{'='*60}")
    print(f"PROCESSING COMPLETE ? {len(results)} directives processed")
    print(f"{'='*60}")
    for r in results:
        status = r.get("status", "?")
        did = r.get("directive_id", "?")
        msg = r.get("message", "")[:100]
        print(f"  [{status.upper()}] {did}: {msg}")
    print()

    return results


# ??????????????????????????????????????????????????????????????????????????????
# CLI
# ??????????????????????????????????????????????????????????????????????????????
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Content Factory ? Executive Directive Executor"
    )
    parser.add_argument("--list", action="store_true",
                        help="List pending directives")
    parser.add_argument("--pipeline", action="store_true",
                        help="Also run ContentPipeline for social content")
    parser.add_argument("--publish", action="store_true",
                        help="Include publishing step (requires --pipeline)")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    if args.list:
        receiver = DepartmentReceiver("Content-Factory")
        pending = receiver.list_pending()
        if args.json:
            print(json.dumps(pending, indent=2))
        else:
            print(f"\nPending Content-Factory directives: {len(pending)}")
            for p in pending:
                print(f"\n  [{p['priority'].upper()}] {p['directive_id']}")
                print(f"    Action: {p['action'][:120]}")
                print(f"    Issued: {p.get('issued_at', '?')}")
                print(f"    File: {p['path']}")
            if not pending:
                print("  (none -- inbox is empty)")
        sys.exit(0)

    results = process_all_directives(
        pipeline_mode=args.pipeline,
        publish=args.publish,
    )

    # Post-processing: learning loop
    if results:
        print(f"\n{'='*60}")
        print("LEARNING LOOP -- Analyzing results, updating strategy memory")
        print(f"{'='*60}")
        try:
            import importlib.util
            ll_path = Path(__file__).resolve().parent / "learning_loop.py"
            spec = importlib.util.spec_from_file_location("learning_loop", ll_path)
            ll_mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(ll_mod)
            ll_mod.run_learning_cycle()
        except Exception as exc:
            print(f"  [!] Learning loop skipped: {exc}")

    if args.json:
        print(json.dumps(results, indent=2, default=str))
