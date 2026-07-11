"""Content-Type Router — Generates ALL content types through the Pipeline.

Supports every content format the business needs:
  - Video:    tiktok, youtube_short, instagram_reel, pinterest (existing pipeline)
  - Text:     blog, email, twitter_thread, linkedin_post,
              instagram_carousel, medium_article,
              youtube_description, caption_set, bluesky_post

Architecture:
  The router wraps the existing ContentPipeline. Steps 1-5 (Research, Strategy,
  Hook, Script, Offer) are shared by all types. For video types, steps 6-15
  (Creative Director → Render → Merge → Upscale → Quality Gate → Platform
  Optimizer → Publish → Analytics → Report → Cleanup) run in full. For text
  types, steps 6-9 (video rendering) are skipped — the text content goes
  directly to Quality Gate, then to Publishing Bridge.

  All content types MUST pass the Quality Gate (threshold: 8.5/10) and are
  auto-published on pass.

Usage:
    from content_type_router import ContentTypeRouter

    router = ContentTypeRouter()
    result = router.produce("Nervous System Regulation", "tiktok")
    result = router.produce("5 Anxiety Hacks", "blog", publish=True)
    result = router.produce_batch("Stress Management", publish=True)
"""

import json
import sys
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))

from config import (
    call_llm, call_llm_json, now_iso, short_id, safe,
    PLATFORM_CONFIGS, OFFERS, MONETIZATION, OUTPUT_DIR,
    WOOP_PLATFORMS, PUBLISH_THRESHOLD,
)
from pipeline import ContentPipeline
from quality_gate import QualityGate
from log import get_logger

from content_image_bridge import generate_content_image, generate_batch_images

logger = get_logger("content_type_router")

# ── Content-Type Definitions ──────────────────────────────────────────────────────

CONTENT_TYPES = {
    # ── Video Types (full pipeline) ──────────────────────────────────────────────
    "tiktok": {
        "category": "video",
        "description": "Short-form vertical video (60s max)",
        "platform_key": "tiktok",
        "auto_publish": True,
    },
    "youtube_short": {
        "category": "video",
        "description": "YouTube Short (60s max)",
        "platform_key": "youtube_short",
        "auto_publish": True,
    },
    "instagram_reel": {
        "category": "video",
        "description": "Instagram Reel (60s max)",
        "platform_key": "instagram_reel",
        "auto_publish": True,
    },
    "pinterest": {
        "category": "video",
        "description": "Pinterest video pin (30s max)",
        "platform_key": "pinterest",
        "auto_publish": True,
    },
    # ── Text Types (script-only, skip rendering) ─────────────────────────────────
    "blog": {
        "category": "text",
        "description": "Blog post (800-1500 words)",
        "platform_key": "blog",
        "auto_publish": False,  # saved to disk for site deployment
    },
    "email": {
        "category": "text",
        "description": "Email newsletter (300-500 words)",
        "platform_key": "email",
        "auto_publish": False,  # saved to email outbox
    },
    "twitter_thread": {
        "category": "text",
        "description": "Twitter/X thread (3-10 tweets)",
        "platform_key": "twitter",
        "auto_publish": True,
    },
    "linkedin_post": {
        "category": "text",
        "description": "LinkedIn post (200-500 words)",
        "platform_key": "linkedin",
        "auto_publish": True,
    },
    "instagram_carousel": {
        "category": "text",
        "description": "Instagram carousel (5-10 slides)",
        "platform_key": "instagram",
        "auto_publish": True,
    },
    "medium_article": {
        "category": "text",
        "description": "Medium article (800-1200 words)",
        "platform_key": "medium",
        "auto_publish": False,  # saved to disk for manual publish
    },
    "youtube_description": {
        "category": "text",
        "description": "YouTube video description with timestamps & links",
        "platform_key": "youtube",
        "auto_publish": True,
    },
    "caption_set": {
        "category": "text",
        "description": "Multi-platform caption pack (TikTok/IG/Pin/LinkedIn/X)",
        "platform_key": "caption_set",
        "auto_publish": False,
    },
    "bluesky_post": {
        "category": "text",
        "description": "Bluesky short post (300 chars max)",
        "platform_key": "bluesky",
        "auto_publish": True,
    },
}


class ContentTypeRouter:
    """Routes content generation by type through the Content Pipeline.

    For video types, delegates to ContentPipeline.run().
    For text types, runs steps 1-5 and 10-15 (skipping video rendering),
    then auto-publishes via the Publishing Bridge.
    """

    def __init__(self, dry_run_cleanup: bool = False, dry_run_publish: bool = False):
        self.id = short_id()
        self.pipeline = ContentPipeline(
            dry_run_cleanup=dry_run_cleanup,
            dry_run_publish=dry_run_publish,
        )
        self.quality_gate = QualityGate()
        self.production_log = []
        self.dry_run_publish = dry_run_publish

    # ══════════════════════════════════════════════════════════════════════════
    # PUBLIC API
    # ══════════════════════════════════════════════════════════════════════════

    def produce(self, topic: str, content_type: str = "tiktok",
                audience: str = "", hook: str = "", duration_s: int = 30,
                publish: bool = True, schedule: Optional[str] = None) -> dict:
        """Generate content for any type.

        Args:
            topic: Content topic.
            content_type: One of CONTENT_TYPES keys.
            audience: Target audience description.
            hook: Pre-defined hook (auto-generated if empty).
            duration_s: Target duration (video types only).
            publish: If True, auto-publish after quality gate pass.
            schedule: ISO 8601 schedule time.

        Returns:
            Comprehensive result dict with all pipeline stages + generated text.
        """
        ct_def = CONTENT_TYPES.get(content_type)
        if not ct_def:
            return {"status": "error", "error": f"Unknown content type: {content_type}"}

        print(f"\n{'='*60}")
        print(f"CONTENT TYPE ROUTER — {content_type.upper()} ({ct_def['category']})")
        print(f"{'='*60}")
        print(f"Topic:     {topic}")
        print(f"Audience:  {audience}")
        print(f"Publish:   {'Yes' if publish else 'No'}")
        print(f"{'='*60}")

        if ct_def["category"] == "video":
            return self._produce_video(
                topic=topic,
                content_type=content_type,
                platform=ct_def["platform_key"],
                audience=audience,
                hook=hook,
                duration_s=duration_s,
                publish=publish,
                schedule=schedule,
            )
        else:
            return self._produce_text(
                topic=topic,
                content_type=content_type,
                platform=ct_def["platform_key"],
                audience=audience,
                hook=hook,
                publish=publish,
                schedule=schedule,
            )

    def produce_batch(self, topic: str, content_types: Optional[list[str]] = None,
                      audience: str = "", publish: bool = True) -> dict:
        """Generate ALL or selected content types for a single topic.

        Args:
            topic: Content topic.
            content_types: List of content types to generate (None = all).
            audience: Target audience description.
            publish: If True, auto-publish on pass.

        Returns:
            Dict mapping content_type -> result for each generation.
        """
        types_to_run = content_types or list(CONTENT_TYPES.keys())
        results = {}
        for ct in types_to_run:
            print(f"\n{'#'*60}")
            print(f"# BATCH: {ct.upper()} — {topic}")
            print(f"{'#'*60}")
            results[ct] = self.produce(
                topic=topic,
                content_type=ct,
                audience=audience,
                publish=publish,
            )
        return results

    # ══════════════════════════════════════════════════════════════════════════
    # VIDEO PRODUCTION
    # ══════════════════════════════════════════════════════════════════════════

    def _produce_video(self, topic: str, content_type: str, platform: str,
                       audience: str, hook: str, duration_s: int,
                       publish: bool, schedule: Optional[str]) -> dict:
        """Produce video content through the full pipeline."""
        result = self.pipeline.run(
            topic=topic,
            platform=platform,
            audience=audience,
            hook=hook,
            duration_s=duration_s,
            content_type=content_type,
            generate_video=True,
            publish=publish,
            schedule=schedule,
        )
        result["content_type"] = content_type
        result["content_category"] = "video"
        self.production_log.append(result)
        return result

    # ══════════════════════════════════════════════════════════════════════════
    # TEXT PRODUCTION
    # ══════════════════════════════════════════════════════════════════════════

    def _produce_text(self, topic: str, content_type: str, platform: str,
                      audience: str, hook: str,
                      publish: bool, schedule: Optional[str]) -> dict:
        """Produce text-only content. Runs steps 1-5, then 10-15."""
        run_id = short_id()
        start_time = now_iso()

        # ── Step 1: Research ─────────────────────────────────────────────────
        print("\n[STEP 1/15] Research — enriching topic context...")
        research = self.pipeline._research(topic, platform, audience)
        n_insights = len(research.get("insights", []))
        print(f"  Research: {n_insights} insights")

        # ── Step 2: Content Strategy ─────────────────────────────────────────
        print("\n[STEP 2/15] Content Strategy — defining angle & validating...")
        strategy = self.pipeline._strategy(topic, platform, audience, content_type, research)
        core_angle = strategy.get("core_angle", "N/A")
        print(f"  Core angle: {safe(core_angle[:80])}")

        # ── Step 3: Hook Director ────────────────────────────────────────────
        print("\n[STEP 3/15] Hook Director — generating hooks...")
        if not hook:
            hook_result = self.pipeline._generate_hook(topic, platform, audience, strategy)
            hook = hook_result.get("hook", "")
            hook_type = hook_result.get("hook_type", "curiosity")
        else:
            hook_type = "user_provided"
        print(f"  Hook ({hook_type}): {safe(hook[:80])}")

        # ── Step 4: Content-Type-Specific Generator ──────────────────────────
        print(f"\n[STEP 4/15] {content_type.replace('_', ' ').title()} Generator — "
              f"building content...")
        generated = self._generate_text_content(
            topic=topic,
            content_type=content_type,
            platform=platform,
            audience=audience,
            hook=hook,
            strategy=strategy,
        )
        body = generated.get("body", "")
        body_preview = body[:120].replace("\n", " ")
        print(f"  Body: {len(body)} chars — \"{safe(body_preview)}...\"")
        print(f"  SEO Title: {generated.get('seo_title', '')}")
        print(f"  SEO Desc:  {generated.get('seo_description', '')[:80]}")

        # ── Step 5: Offer Injection ──────────────────────────────────────────
        print("\n[STEP 5/15] Offer Injection — injecting platform-appropriate CTA...")
        cta = self._inject_cta(content_type, platform, topic)
        print(f"  CTA: {safe(cta[:80])}")

        # ── Steps 6-9: SKIP for text types ───────────────────────────────────
        print("\n[STEP 6/15 → 9/15] Skipped — text content, no video rendering")

        # ── Step 10: Quality Gate ────────────────────────────────────────────
        print("\n[STEP 10/15] Quality Gate — scoring & verifying...")
        quality_result = self.quality_gate.verify_and_rewrite(
            hook=hook,
            body=body,
            cta=cta,
            platform=platform,
            topic=topic,
            content_id=f"{run_id}",
        )
        q_score = quality_result.get("composite_score", 0)
        q_pass = quality_result.get("pass_threshold", False)
        print(f"  Score: {q_score:.2f}/10  Verdict: {'[PASS]' if q_pass else '[FAIL]'}")

        dims = quality_result.get("dimension_scores", {})
        for d, weight in [
            ("hook_strength", 0.20), ("curiosity", 0.10), ("retention", 0.15),
            ("emotional_impact", 0.10), ("shareability", 0.10), ("purchase_intent", 0.10),
            ("authority", 0.10), ("product_relevance", 0.05), ("conversion_potential", 0.10),
        ]:
            s = dims.get(d, {})
            score = s.get("score", 0) if isinstance(s, dict) else 0
            bars = "#" * int(score) + "." * (10 - int(score))
            print(f"    {d:22s} [{bars}] {score}/10")

        # ── Step 11: Platform Optimizer ─────────────────────────────────────
        print("\n[STEP 11/15] Platform Optimizer — adapting per-platform...")
        optimized = self._optimize_text_for_platform(
            hook=hook, body=body, cta=cta,
            content_type=content_type, platform=platform, topic=topic,
        )
        n_hashtags = len(optimized.get("hashtags", []))
        caption_len = len(optimized.get("formatted_caption", ""))
        print(f"  Hashtags: {n_hashtags}")
        print(f"  Caption:  {caption_len} chars")

        # ── Step 11.5: Content Image Generation (Pollinations AI) ────────────
        generated_image = None
        if q_pass:
            try:
                print("\n[STEP 11.5/15] Content Image — generating on-brand image...")
                generated_image = generate_content_image(
                    topic=topic,
                    content_type=content_type,
                    platform=platform,
                    hook=hook,
                    body=body,
                )
                if generated_image:
                    print(f"  Image: {generated_image.get('filename', 'N/A')}  "
                          f"({generated_image.get('width', '?')}x"
                          f"{generated_image.get('height', '?')})  "
                          f"[{generated_image.get('size_formatted', 'N/A')}]")
                else:
                    print("  No image generated (no config for this content type, "
                          "or generator unavailable)")
            except Exception as exc:
                print(f"  Image generation error (non-fatal): {exc}")
        else:
            print("\n[STEP 11.5/15] Content Image — skipped (Quality Gate FAILED)")

        # ── Step 12: Publishing Bridge ───────────────────────────────────────
        published = {}
        if publish and q_pass:
            print("\n[STEP 12/15] Publishing Bridge — auto-publishing...")
            image_path = None
            if generated_image:
                image_path = generated_image.get("path")
            published = self._publish_text_content(
                generated=generated,
                optimized=optimized,
                content_type=content_type,
                platform=platform,
                schedule=schedule,
                image_path=image_path,
            )
            pub_status = published.get("status", "failed")
            print(f"  Status: {pub_status}")
        elif publish and not q_pass:
            print(f"\n[STEP 12/15] Publishing skipped — Quality Gate FAILED "
                  f"({q_score:.1f}/{PUBLISH_THRESHOLD})")
        else:
            print("\n[STEP 12/15] Publishing skipped (not requested)")

        # ── Step 13: Analytics Consumer ─────────────────────────────────────
        print("\n[STEP 13/15] Analytics Consumer — logging results...")
        analysis = self.pipeline._log_analytics({
            "run_id": run_id,
            "topic": topic,
            "platform": platform,
            "content_type": content_type,
            "hook": hook,
            "hook_type": hook_type,
            "strategy": strategy,
            "quality": quality_result,
            "published": published,
            "optimized": optimized,
        })
        print(f"  Logged to analytics")

        # ── Step 14: Production Reporting ───────────────────────────────────
        print("\n[STEP 14/15] Production Reporter — generating reports...")
        production_report = {}
        if q_pass:
            production_report = self._save_report(
                run_id=run_id, topic=topic, content_type=content_type,
                platform=platform, quality=quality_result,
                published=published,
            )
        print(f"  Report saved")

        # ── Step 15: Cleanup ────────────────────────────────────────────────
        print("\n[STEP 15/15] Cleanup — removing temp artifacts...")
        cleanup_result = {}
        try:
            cleanup_result = self.pipeline.cleanup_agent.run()
            n_cleanup = len(cleanup_result.get("action_summary", []))
            print(f"  Cleanup: {n_cleanup} actions")
        except Exception as exc:
            print(f"  Cleanup error: {exc}")

        # ── Compile Results ──────────────────────────────────────────────────
        result = {
            "run_id": run_id,
            "router_id": self.id,
            "timestamp": start_time,
            "topic": topic,
            "content_type": content_type,
            "content_category": "text",
            "platform": platform,
            "audience": audience,

            "research": research,
            "strategy": strategy,
            "hook": hook,
            "hook_type": hook_type,

            "generated": generated,
            "cta": cta,

            "quality": quality_result,
            "quality_pass": q_pass,
            "quality_score": q_score,

            "optimized": optimized,
            "generated_image": generated_image,
            "published": published,
            "analysis": analysis,
            "production_report": production_report,
            "cleanup": cleanup_result,
            "pipeline_complete": True,
        }

        # Save result to disk
        result_path = OUTPUT_DIR / f"content-{content_type}-{run_id}.json"
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False, default=str)
        print(f"\n{'='*60}")
        print(f"Production complete: {result_path}")
        print(f"{'='*60}")

        self.production_log.append(result)
        logger.info("Text content production complete", extra={
            "run_id": run_id, "topic": topic,
            "content_type": content_type,
            "quality_score": q_score, "quality_pass": q_pass,
        })
        return result

    # ══════════════════════════════════════════════════════════════════════════
    # CONTENT-TYPE-SPECIFIC GENERATORS
    # ══════════════════════════════════════════════════════════════════════════

    def _generate_text_content(self, topic: str, content_type: str,
                                platform: str, audience: str,
                                hook: str, strategy: dict) -> dict:
        """Generate text body for the given content type."""
        generator_map = {
            "blog": self._generate_blog,
            "email": self._generate_email,
            "twitter_thread": self._generate_thread,
            "linkedin_post": self._generate_linkedin,
            "instagram_carousel": self._generate_carousel,
            "medium_article": self._generate_medium,
            "youtube_description": self._generate_yt_description,
            "caption_set": self._generate_caption_set,
            "bluesky_post": self._generate_bluesky,
        }
        generator = generator_map.get(content_type, self._generate_blog)
        return generator(topic, platform, audience, hook, strategy)

    def _generate_blog(self, topic: str, platform: str, audience: str,
                       hook: str, strategy: dict) -> dict:
        """Generate an SEO-optimized blog post (800-1500 words)."""
        audience_str = audience or "people interested in stress management"
        prompt = f"""Write a blog post on this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- 800-1500 words
- SEO-optimized with clear H2/H3 structure
- Grade 6-8 reading level
- Evidence-based claims where possible
- Include a clear CTA section that feels natural
- Opening paragraph MUST use the hook above

Output JSON (no markdown):
{{
  "body": "Full blog post with markdown formatting",
  "seo_title": "SEO-optimized title (40-60 chars)",
  "seo_description": "Meta description (120-160 chars)",
  "key_points": ["point 1", "point 2", "point 3"],
  "reading_time_minutes": 5,
  "internal_links": [],
  "cta_section": "Natural CTA paragraph"
}}"""
        result = call_llm_json(prompt, task="blog", temperature=0.7, max_tokens=4096)
        return result or {
            "body": f"# {hook}\n\n[Content about {topic}]",
            "seo_title": topic[:60],
            "seo_description": f"Learn about {topic.lower()} and how it affects your wellbeing.",
            "key_points": [topic],
            "reading_time_minutes": 5,
            "internal_links": [],
            "cta_section": "",
        }

    def _generate_email(self, topic: str, platform: str, audience: str,
                        hook: str, strategy: dict) -> dict:
        """Generate an email newsletter (300-500 words)."""
        audience_str = audience or "subscribers interested in wellness"
        prompt = f"""Write an email newsletter on this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- 300-500 words
- Subject line that boosts open rates
- Friendly, conversational tone
- One clear actionable takeaway
- Natural CTA integration
- Preheader text included

Output JSON (no markdown):
{{
  "body": "Full email body with greeting and sign-off",
  "subject_line": "Email subject line (40-60 chars)",
  "preheader": "Preheader text (90-120 chars)",
  "key_takeaway": "One actionable takeaway",
  "cta_text": "Button/link CTA text"
}}"""
        result = call_llm_json(prompt, task="email", temperature=0.7, max_tokens=2048)
        return result or {
            "body": f"Hi there,\n\n{hook}\n\n[Content about {topic}]\n\nBest,\nThe Calm Mindz",
            "subject_line": topic[:60],
            "preheader": f"Learn about {topic.lower()} today.",
            "key_takeaway": "One simple practice from this article.",
            "cta_text": "Learn More",
        }

    def _generate_thread(self, topic: str, platform: str, audience: str,
                         hook: str, strategy: dict) -> dict:
        """Generate a Twitter/X thread (3-10 tweets)."""
        audience_str = audience or "people interested in mental health"
        prompt = f"""Write a Twitter/X thread on this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- 3-8 tweets
- Each tweet under 280 characters
- Thread builds curiosity with each tweet
- Last tweet has a clear CTA
- Hook is the first tweet
- Use line breaks for readability

Output JSON (no markdown):
{{
  "body": "Full thread with numbered tweets separated by blank lines",
  "tweet_count": 5,
  "tweets": ["tweet 1 text", "tweet 2 text", "tweet 3 text"],
  "cta_tweet": "The final tweet with CTA"
}}"""
        result = call_llm_json(prompt, task="thread", temperature=0.8, max_tokens=2048)
        return result or {
            "body": f"1/ {hook}\n\n2/ [Thread content about {topic}]\n\n3/ [Final CTA]",
            "tweet_count": 3,
            "tweets": [hook, f"Thread content about {topic}", "Final CTA"],
            "cta_tweet": "Final CTA",
        }

    def _generate_linkedin(self, topic: str, platform: str, audience: str,
                           hook: str, strategy: dict) -> dict:
        """Generate a LinkedIn post (200-500 words)."""
        audience_str = audience or "professionals interested in productivity and wellbeing"
        prompt = f"""Write a LinkedIn post on this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- 200-500 words
- Professional but accessible tone
- Personal opening (story or observation)
- 2-3 bullet points for readability
- Question at end to drive engagement
- 3-5 relevant hashtags
- Include line breaks for scannability

Output JSON (no markdown):
{{
  "body": "Full LinkedIn post text",
  "engagement_question": "Question to drive comments",
  "hashtags": ["#hashtag1", "#hashtag2", "#hashtag3"],
  "best_posting_time": "Best time to post"
}}"""
        result = call_llm_json(prompt, task="linkedin", temperature=0.7, max_tokens=2048)
        return result or {
            "body": f"{hook}\n\n[Content about {topic} for professionals]\n\nWhat's your experience?",
            "engagement_question": "What's your experience?",
            "hashtags": ["#wellbeing", "#productivity"],
            "best_posting_time": "8:00 AM",
        }

    def _generate_carousel(self, topic: str, platform: str, audience: str,
                           hook: str, strategy: dict) -> dict:
        """Generate an Instagram carousel (5-10 slides)."""
        audience_str = audience or "people interested in self-improvement"
        prompt = f"""Design an Instagram carousel on this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- 5-10 slides
- Each slide has: headline (1 line) + body text (2-3 sentences max)
- Slide 1: Hook / title slide
- Slide 2-8: Core content (one idea per slide)
- Last slide: CTA with link
- Each slide body under 150 characters for readability
- Simple language, grade 5 level

Output JSON (no markdown):
{{
  "body": "Slides concatenated with slide numbers for reference",
  "slide_count": 7,
  "slides": [
    {{"headline": "Title", "body": "Body text", "visual_note": "What image/graphic to use"}},
    {{"headline": "...", "body": "...", "visual_note": "..."}}
  ],
  "caption": "Full caption for the carousel post",
  "hashtags": ["#hashtag1", "#hashtag2"]
}}"""
        result = call_llm_json(prompt, task="carousel", temperature=0.7, max_tokens=3072)
        return result or {
            "body": f"Slide 1: {hook}\nSlide 2: [Content about {topic}]",
            "slide_count": 5,
            "slides": [{"headline": hook, "body": f"About {topic}", "visual_note": "Brand graphic"}],
            "caption": f"{hook}\n\n#wellness",
            "hashtags": ["#wellness"],
        }

    def _generate_medium(self, topic: str, platform: str, audience: str,
                         hook: str, strategy: dict) -> dict:
        """Generate a Medium article (800-1200 words)."""
        audience_str = audience or "Medium readers interested in personal development"
        prompt = f"""Write a Medium article on this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- 800-1200 words
- Story-driven opening
- Educational middle section with evidence
- Clear subtitle
- 3-5 topic-relevant tags
- CTA at the end
- Medium-friendly formatting (short paragraphs)

Output JSON (no markdown):
{{
  "body": "Full article with markdown formatting",
  "title": "Compelling Medium title",
  "subtitle": "Supporting subtitle (1 sentence)",
  "tags": ["tag1", "tag2", "tag3", "tag4", "tag5"],
  "reading_time": 5
}}"""
        result = call_llm_json(prompt, task="medium", temperature=0.7, max_tokens=4096)
        return result or {
            "body": f"# {hook}\n\n[Article about {topic}]",
            "title": topic[:100],
            "subtitle": f"Understanding {topic.lower()}",
            "tags": ["wellness", "mental-health"],
            "reading_time": 5,
        }

    def _generate_yt_description(self, topic: str, platform: str, audience: str,
                                 hook: str, strategy: dict) -> dict:
        """Generate a YouTube video description with timestamps and links."""
        audience_str = audience or "people looking for practical advice"
        prompt = f"""Write a YouTube video description for this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- First 2 lines = hook + CTA (above the fold)
- 2-3 paragraph description expanding on the topic
- Timestamp placeholders for common video sections (0:00-0:30, 0:30-2:00, etc.)
- Link section: lead magnet, website, social links
- 10-15 relevant hashtags
- 500-1500 chars total

Output JSON (no markdown):
{{
  "body": "Full description text",
  "above_fold": "First 2 lines seen without clicking 'show more'",
  "timestamps": [
    {{"time": "0:00", "label": "Hook / Intro"}},
    {{"time": "0:30", "label": "Section"}}
  ],
  "links": [{{"label": "Free Guide", "url": "blueprintstudios.site/free-toolkit"}}],
  "hashtags": ["#hashtag1"]
}}"""
        result = call_llm_json(prompt, task="yt_description", temperature=0.6, max_tokens=2048)
        return result or {
            "body": f"{hook}\nGet the free toolkit: blueprintstudios.site/free-toolkit\n\n[Description about {topic}]",
            "above_fold": f"{hook}\nGrab the free toolkit below!",
            "timestamps": [{"time": "0:00", "label": "Hook"}, {"time": "0:30", "label": "Content"}],
            "links": [{"label": "Free Toolkit", "url": "blueprintstudios.site/free-toolkit"}],
            "hashtags": ["#anxietyrelief"],
        }

    def _generate_caption_set(self, topic: str, platform: str, audience: str,
                              hook: str, strategy: dict) -> dict:
        """Generate a multi-platform caption pack."""
        audience_str = audience or "general wellness audience"
        prompt = f"""Generate a multi-platform caption pack for this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Write 1 caption for each platform:
  - TikTok (under 150 chars, viral tone)
  - Instagram (under 300 chars, community tone)
  - Pinterest (under 200 chars, descriptive)
  - LinkedIn (under 400 chars, professional)
  - X/Twitter (under 280 chars, punchy)

Output JSON (no markdown):
{{
  "body": "Multi-platform caption reference",
  "captions": {{
    "tiktok": "TikTok caption text",
    "instagram": "Instagram caption text",
    "pinterest": "Pinterest description text",
    "linkedin": "LinkedIn post text",
    "twitter": "X/Twitter post text"
  }},
  "hashtags_by_platform": {{
    "tiktok": ["#tag1", "#tag2"],
    "instagram": ["#tag1", "#tag2", "#tag3"],
    "pinterest": ["#tag1"],
    "linkedin": ["#tag1"],
    "twitter": ["#tag1"]
  }}
}}"""
        result = call_llm_json(prompt, task="caption_set", temperature=0.7, max_tokens=3072)
        return result or {
            "body": f"Multi-platform captions for: {topic}",
            "captions": {
                "tiktok": hook,
                "instagram": hook,
                "pinterest": hook,
                "linkedin": hook,
                "twitter": hook,
            },
            "hashtags_by_platform": {
                "tiktok": ["#wellness"],
                "instagram": ["#wellness"],
                "pinterest": ["#wellness"],
                "linkedin": ["#wellness"],
                "twitter": ["#wellness"],
            },
        }

    def _generate_bluesky(self, topic: str, platform: str, audience: str,
                          hook: str, strategy: dict) -> dict:
        """Generate a Bluesky post (300 chars max)."""
        audience_str = audience or "people interested in mental wellness"
        prompt = f"""Write a Bluesky post on this topic.

TOPIC: {topic}
AUDIENCE: {audience_str}
HOOK: {hook}
ANGLE: {strategy.get('core_angle', '')}

Requirements:
- MAX 280 characters
- Conversational, authentic tone
- 1-2 line breaks for readability
- 1-2 relevant hashtags maximum
- Link for lead magnet or blog if applicable

Output JSON (no markdown):
{{
  "body": "Bluesky post text (max 280 chars)",
  "hashtags": ["#tag1", "#tag2"],
  "link": "URL if applicable"
}}"""
        result = call_llm_json(prompt, task="bluesky", temperature=0.7, max_tokens=1024)
        return result or {
            "body": hook[:280],
            "hashtags": ["#wellness"],
            "link": "",
        }

    # ══════════════════════════════════════════════════════════════════════════
    # OFFER INJECTION
    # ══════════════════════════════════════════════════════════════════════════

    def _inject_cta(self, content_type: str, platform: str, topic: str) -> str:
        """Choose a platform-appropriate CTA from available offers."""
        # Map content types to their best offer types
        cta_map = {
            "blog": "lead_magnet_cta",
            "email": "newsletter_cta",
            "twitter_thread": "lead_magnet_cta",
            "linkedin_post": "lead_magnet_cta",
            "instagram_carousel": "lead_magnet_cta",
            "medium_article": "newsletter_cta",
            "youtube_description": "lead_magnet_cta",
            "caption_set": "lead_magnet_cta",
            "bluesky_post": "lead_magnet_cta",
        }
        offer_key = cta_map.get(content_type, "lead_magnet_cta")
        offer = OFFERS.get(offer_key, {})
        return offer.get("text", f"Get the free Nervous System Regulation Toolkit -> blueprintstudios.site/free-toolkit")

    # ══════════════════════════════════════════════════════════════════════════
    # PLATFORM OPTIMIZER
    # ══════════════════════════════════════════════════════════════════════════

    def _optimize_text_for_platform(self, hook: str, body: str, cta: str,
                                     content_type: str, platform: str,
                                     topic: str) -> dict:
        """Apply per-platform optimizations for text content."""
        # Generate hashtags via LLM
        prompt = f"""Generate relevant hashtags for this {content_type} on {platform}.

TOPIC: {topic}
HOOK: {hook}

Platform-friendly hashtag requirements:
- 3-10 hashtags depending on platform:
  - TikTok: 3-5 (trendy, broad reach)
  - Instagram: 5-10 (mix broad + niche)
  - LinkedIn: 3-5 (professional)
  - Twitter/X: 1-2
  - Medium: 3-5
  - Blog: 0 (SEO handles it)
  - Email: 0

Output JSON (no markdown):
{{
  "hashtags": ["#tag1", "#tag2", "#tag3"],
  "formatted_caption": "Caption with hook, body excerpt, and CTA (max 300 chars)",
  "recommended_time": "Best posting time"
}}"""
        result = call_llm_json(prompt, task="optimizer", temperature=0.5, max_tokens=1024)
        base = result or {
            "hashtags": ["#anxietyrelief", "#nervoussystemregulation"],
            "formatted_caption": hook,
            "recommended_time": "9:00 AM",
        }

        # Build a full caption
        body_excerpt = body[:200].replace("\n", " ") if body else ""
        caption = f"{hook}\n\n{body_excerpt}\n\n{cta}"
        if base.get("hashtags"):
            caption += "\n\n" + " ".join(base["hashtags"])
        base["formatted_caption"] = caption
        return base

    # ══════════════════════════════════════════════════════════════════════════
    # PUBLISHING
    # ══════════════════════════════════════════════════════════════════════════

    def _publish_text_content(self, generated: dict, optimized: dict,
                               content_type: str, platform: str,
                               schedule: Optional[str] = None,
                               image_path: Optional[str] = None) -> dict:
        """Publish text content via the Publishing Bridge."""
        if self.dry_run_publish:
            print(f"  [DRY RUN] Would publish {content_type} to {platform}")
            return {"status": "dry_run", "platform": platform}

        try:
            from publishing_bridge import PublishingBridge
            bridge = PublishingBridge()

            # Decide how to publish based on platform
            woop_platforms = {"instagram", "twitter", "linkedin"}
            buffer_platforms = {"youtube", "bluesky"}
            manual_platforms = {"blog", "email", "medium", "caption_set"}

            # Determine post_type for platform-specific formatting
            content_post_type = None
            if content_type == "instagram_carousel":
                content_post_type = "CAROUSEL"
            elif content_type == "linkedin_post":
                pass  # LinkedIn has no post_type concept

            pub_content = {
                "hook": optimized.get("formatted_caption", ""),
                "caption": generated.get("body", ""),
                "hashtags": optimized.get("hashtags", []),
                "title": generated.get("seo_title", generated.get("title", "")),
                "post_type": content_post_type,
            }

            if image_path:
                pub_content["image_path"] = image_path

            if content_type in ("twitter_thread",):
                # Threads are published tweet-by-tweet
                tweets = generated.get("tweets", [])
                body = "\n\n".join(f"{i+1}/ {t}" for i, t in enumerate(tweets))
                pub_content["caption"] = body

            if content_type in ("linkedin_post",):
                pub_content["caption"] = generated.get("body", "")

            if content_type in ("email",):
                return self._save_email_outbox(generated, schedule)

            if content_type in ("blog", "medium_article"):
                image_path = pub_content.get("image_path")
                return self._save_article_outbox(
                    generated=generated,
                    content_type=content_type,
                    platform=platform,
                    schedule=schedule,
                    image_path=image_path,
                )

            if content_type in ("caption_set",):
                return self._save_caption_set(generated, schedule)

            if platform in manual_platforms:
                return bridge._save_for_manual_publish(
                    file_path="",
                    content=pub_content,
                    platform=platform,
                )

            # Map to WoopSocial platform key
            woop_key = platform
            if platform == "twitter":
                return bridge._save_for_manual_publish(
                    file_path="",
                    content=pub_content,
                    platform="twitter",
                )

            if platform == "linkedin":
                # LinkedIn not yet available via WoopSocial — save for manual
                return bridge._save_for_manual_publish(
                    file_path="",
                    content=pub_content,
                    platform="linkedin",
                )

            if platform in woop_platforms:
                return bridge.publish(
                    video_path=None,
                    content=pub_content,
                    platform=woop_key,
                    schedule=schedule,
                )

            if platform in buffer_platforms:
                return bridge.publish(
                    video_path=None,
                    content=pub_content,
                    platform=platform,
                    schedule=schedule,
                )

            # Catch-all: save for manual
            return bridge._save_for_manual_publish(
                file_path="",
                content=pub_content,
                platform=platform,
            )

        except ImportError as exc:
            print(f"  [PUBLISH] Import error: {exc}")
            return {"status": "error", "error": str(exc)}
        except Exception as exc:
            print(f"  [PUBLISH] Error: {exc}")
            return {"status": "error", "error": str(exc)}

    def _save_email_outbox(self, generated: dict,
                           schedule: Optional[str] = None) -> dict:
        """Save email content to the email outbox."""
        email_dir = OUTPUT_DIR / "email-outbox"
        email_dir.mkdir(parents=True, exist_ok=True)

        entry = {
            "type": "email",
            "subject_line": generated.get("subject_line", generated.get("seo_title", "")),
            "preheader": generated.get("preheader", ""),
            "body": generated.get("body", ""),
            "cta_text": generated.get("cta_text", ""),
            "created_at": now_iso(),
            "schedule": schedule or "",
            "status": "pending",
        }
        path = email_dir / f"email-{short_id()}.json"
        path.write_text(json.dumps(entry, indent=2), encoding="utf-8")
        print(f"  [EMAIL] Saved to outbox: {path}")
        return {"status": "saved_to_outbox", "path": str(path), **entry}

    def _save_article_outbox(self, generated: dict, content_type: str,
                              platform: str,
                              schedule: Optional[str] = None,
                              image_path: Optional[str] = None) -> dict:
        """Save blog/article content for site deployment or Medium publish."""
        article_dir = OUTPUT_DIR / "pending-articles" / content_type
        article_dir.mkdir(parents=True, exist_ok=True)

        entry = {
            "type": content_type,
            "platform": platform,
            "title": generated.get("seo_title", generated.get("title", "")),
            "seo_description": generated.get("seo_description", generated.get("subtitle", "")),
            "body": generated.get("body", ""),
            "tags": generated.get("tags", generated.get("key_points", [])),
            "image_path": image_path or "",
            "created_at": now_iso(),
            "schedule": schedule or "",
            "status": "pending",
        }
        path = article_dir / f"{content_type}-{short_id()}.json"
        path.write_text(json.dumps(entry, indent=2), encoding="utf-8")
        print(f"  [ARTICLE] Saved to outbox: {path}")
        return {"status": "saved_to_outbox", "path": str(path), **entry}

    def _save_caption_set(self, generated: dict,
                          schedule: Optional[str] = None) -> dict:
        """Save multi-platform caption set."""
        cap_dir = OUTPUT_DIR / "pending-captions"
        cap_dir.mkdir(parents=True, exist_ok=True)

        entry = {
            "type": "caption_set",
            "captions": generated.get("captions", {}),
            "hashtags_by_platform": generated.get("hashtags_by_platform", {}),
            "created_at": now_iso(),
            "schedule": schedule or "",
            "status": "pending",
        }
        path = cap_dir / f"captions-{short_id()}.json"
        path.write_text(json.dumps(entry, indent=2), encoding="utf-8")
        print(f"  [CAPTIONS] Saved to outbox: {path}")
        return {"status": "saved_to_outbox", "path": str(path), **entry}

    # ══════════════════════════════════════════════════════════════════════════
    # REPORTING
    # ══════════════════════════════════════════════════════════════════════════

    def _save_report(self, run_id: str, topic: str, content_type: str,
                      platform: str, quality: dict, published: dict) -> dict:
        """Save a production report to disk."""
        from config import REPORTS_DIR
        report = {
            "run_id": run_id,
            "timestamp": now_iso(),
            "topic": topic,
            "content_type": content_type,
            "platform": platform,
            "quality_score": quality.get("composite_score", 0),
            "quality_pass": quality.get("pass_threshold", False),
            "published": published.get("status", "not_published"),
            "post_id": published.get("post_id", ""),
        }
        report_dir = REPORTS_DIR / "content-reports"
        report_dir.mkdir(parents=True, exist_ok=True)
        path = report_dir / f"report-{content_type}-{run_id}.json"
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return report

    # ══════════════════════════════════════════════════════════════════════════
    # UTILITY
    # ══════════════════════════════════════════════════════════════════════════

    def summary(self) -> str:
        """Return a human-readable summary of all productions this session."""
        lines = ["=== Content Type Router — Production Log ==="]
        for entry in self.production_log:
            q = entry.get("quality", {})
            score = q.get("composite_score", 0)
            passed = q.get("pass_threshold", False)
            pub = entry.get("published", {})
            pub_status = pub.get("status", "not published")
            lines.append(
                f"  [{entry.get('content_type', '?')}] "
                f"\"{entry.get('topic', '?')[:50]}...\" | "
                f"Q={score:.1f}/10 {'PASS' if passed else 'FAIL'} | "
                f"Pub={pub_status}"
            )
        return "\n".join(lines) if self.production_log else "No productions yet."


# ══════════════════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════════════════

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Content-Type Router — Generate all content types")
    parser.add_argument("--topic", required=True, help="Content topic")
    parser.add_argument("--content-type", default="tiktok",
                        choices=list(CONTENT_TYPES.keys()),
                        help="Content type to generate")
    parser.add_argument("--audience", default="", help="Target audience")
    parser.add_argument("--hook", default="", help="Custom hook")
    parser.add_argument("--duration", type=int, default=30,
                        help="Video duration (video types only)")
    parser.add_argument("--no-publish", action="store_true",
                        help="Skip auto-publish")
    parser.add_argument("--schedule", default="",
                        help="ISO 8601 publish schedule")
    parser.add_argument("--batch", nargs="*",
                        choices=list(CONTENT_TYPES.keys()),
                        help="Generate multiple content types at once")
    parser.add_argument("--dry-run-publish", action="store_true",
                        help="Validate without sending")
    parser.add_argument("--dry-run-cleanup", action="store_true",
                        help="Preview cleanup without deleting")

    args = parser.parse_args()

    router = ContentTypeRouter(
        dry_run_cleanup=args.dry_run_cleanup,
        dry_run_publish=args.dry_run_publish,
    )
    schedule = args.schedule if args.schedule else None

    if args.batch:
        results = router.produce_batch(
            topic=args.topic,
            content_types=args.batch,
            audience=args.audience,
            publish=not args.no_publish,
        )
        print(f"\n{'='*60}")
        print("BATCH PRODUCTION SUMMARY")
        print(f"{'='*60}")
        for ct, res in results.items():
            q = res.get("quality", {})
            score = q.get("composite_score", 0)
            passed = q.get("pass_threshold", False)
            pub = res.get("published", {})
            pub_st = pub.get("status", "skipped")
            mark = "PASS" if passed else "FAIL"
            print(f"  {ct:20s}  Q={score:.1f}  |  {mark}  |  Pub={pub_st}")
    else:
        result = router.produce(
            topic=args.topic,
            content_type=args.content_type,
            audience=args.audience,
            hook=args.hook,
            duration_s=args.duration,
            publish=not args.no_publish,
            schedule=schedule,
        )
        q = result.get("quality", {})
        score = q.get("composite_score", 0)
        passed = q.get("pass_threshold", False)
        pub = result.get("published", {})
        print(f"\n{'='*60}")
        print(f"PRODUCTION COMPLETE — {args.content_type.upper()}")
        print(f"{'='*60}")
        print(f"  Quality: {score:.1f}/10  {'[PASS]' if passed else '[FAIL]'}")
        print(f"  Publish: {pub.get('status', 'skipped')}")
        if pub.get("post_id"):
            print(f"  Post ID: {pub['post_id']}")


if __name__ == "__main__":
    main()
