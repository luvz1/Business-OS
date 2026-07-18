"""Production Integration Pipeline — Phase 1.6 (15-Step Revenue-First Flow).

End-to-end autonomous pipeline following the Phase 1.6 spec:
  1. Research
  2. Content Strategy / Market Validation
  3. Hook Director
  4. Viral Script Writer
  5. Offer Injection
  6. Scene Director / Creative Director (ViMax → scene plans)
  7. Renderer Router V2 (MagicHour PRIMARY / MPT SECONDARY / KiE FALLBACK)
  8. Video Merge Agent (crossfade segment assembly)
  9. Upscaler Agent (Lanczos, 480p→720p)
 10. Quality Gate
 11. Platform Optimizer
 12. Publishing Bridge (WoopSocial)
 13. Analytics Consumer
 14. Production Reporting
 15. Cleanup

Phase 1.6 changes:
  - ViMax is NOT a renderer — now the Creative Director (scene plan generation)
  - MagicHour is PRIMARY renderer (text-to-video, talking head, cinematic)
  - MoneyPrinter Turbo is SECONDARY (stock footage, motion graphics)
  - KiE.ai is FALLBACK ONLY (never primary)
  - Router V2 never routes to ViMax
  - New: Video Merge Agent, Upscaler Agent, Production Reporter

Usage:
    from pipeline import ContentPipeline
    pipeline = ContentPipeline()
    result = pipeline.run(topic="Nervous System Regulation", platform="tiktok")
"""

import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

# Ensure Creative/provider.py is importable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))

from config import (
    call_llm, call_llm_json, now_iso, short_id, safe,
    PLATFORM_CONFIGS, OFFERS, MONETIZATION, MPT_DIR, MPT_PYTHON,
    OUTPUT_DIR, SCENES_DIR, SCRIPTS_DIR, VIDEOS_DIR, REPORTS_DIR,
    WOOP_PROJECT_ID, WOOP_ACCOUNTS, MAGICHOUR_KEYS_FILE,
    PERFORMANCE_CSV, LIVE_METRICS_JSON, WOOP_PLATFORMS,
)
from creative_director import ViMaxCreativeDirector as SceneDirector
from viral_script_writer import ViralScriptWriter
from offer_injection import OfferInjector
from quality_gate import QualityGate
from cleanup_agent import CleanupAgent
# Phase 1.6: Import V2 components with V1 backward compat
from renderer_router import RendererRouter as RendererRouterV1

# Phase 1.6: New renderer router
import sys as _sys
_router_path = str(Path(__file__).resolve().parent.parent / "Renderer-Router")
if _router_path not in _sys.path:
    _sys.path.insert(0, _router_path)
from router_v2 import RendererRouterV2

# Phase 1.6: New production components
_creative_path = str(Path(__file__).resolve().parent.parent / "Creative-Director")
if _creative_path not in _sys.path:
    _sys.path.insert(0, _creative_path)

_merge_path = str(Path(__file__).resolve().parent.parent / "Video-Merge-Agent")
if _merge_path not in _sys.path:
    _sys.path.insert(0, _merge_path)

_upscale_path = str(Path(__file__).resolve().parent.parent / "Upscaler-Agent")
if _upscale_path not in _sys.path:
    _sys.path.insert(0, _upscale_path)

_report_path = str(Path(__file__).resolve().parent.parent / "Production-Reporting")
if _report_path not in _sys.path:
    _sys.path.insert(0, _report_path)

# Structured logging
from log import get_logger
logger = get_logger("pipeline")

# ── Lazy Imports for optional/new modules ─────────────────────────────────────
_HookDirectorModule = None

def _get_hook_director():
    """Lazy import hook_director module functions from Creative."""
    global _HookDirectorModule
    if _HookDirectorModule is not None:
        return _HookDirectorModule
    try:
        creative_dir = Path(__file__).resolve().parent.parent.parent / "Creative"
        sys.path.insert(0, str(creative_dir))
        import hook_director
        _HookDirectorModule = hook_director
        return hook_director
    except Exception as exc:
        print(f"[PIPELINE] HookDirector unavailable (using inline): {exc}")
        return None


class ContentPipeline:
    """End-to-end 12-step content factory pipeline."""

    def __init__(self, dry_run_cleanup: bool = False, dry_run_publish: bool = False):
        self.id = short_id()
        self.scene_director = SceneDirector()
        self.script_writer = ViralScriptWriter()
        self.offer_injector = OfferInjector()
        self.quality_gate = QualityGate()
        self.renderer_router = RendererRouterV2()
        self.cleanup_agent = CleanupAgent(dry_run=dry_run_cleanup)

        # Platform optimizer — imported lazily to avoid circular issues
        self.platform_optimizer = None
        self.publishing_bridge = None  # created per-publish with api_key
        self.analytics_consumer = None
        self.dry_run_publish = dry_run_publish

        self.pipeline_log = []

    # ══════════════════════════════════════════════════════════════════════════
    # PUBLIC ENTRY POINT
    # ══════════════════════════════════════════════════════════════════════════

    def run(self, topic: str, platform: str, audience: str = "",
            hook: str = "", duration_s: int = 0,
            content_type: str = "educational",
            generate_video: bool = True,
            mpt_script_override: str = "",
            publish: bool = False,
            schedule: Optional[str] = None) -> dict:
        """Run the full 15-step Phase 1.6 pipeline for one topic + platform.

        Args:
            topic: Content topic.
            platform: Target platform key.
            audience: Target audience description.
            hook: Pre-defined hook (auto-generated if empty).
            duration_s: Target video duration in seconds (0 = use platform default).
            content_type: Content type (educational, product, awareness, sales).
            generate_video: If True, render video via RendererRouter.
            mpt_script_override: Override script for MPT.
            publish: If True, publish via PublishingBridge after generation.
            schedule: ISO 8601 schedule time (None = publish now).

        Returns:
            Comprehensive result dict with all pipeline stages.
        """
        run_id = short_id()
        start_time = now_iso()

        # Resolve platform-specific default duration (Phase 1.9+)
        platform_cfg = PLATFORM_CONFIGS.get(platform, {})
        if duration_s == 0:
            duration_s = platform_cfg.get("default_duration_s", 10)

        # Auto-detect non-video platforms — skip video rendering
        if platform_cfg.get("format") in ("text", "article", "image"):
            generate_video = False
            media_type = "image" if platform_cfg.get("format") == "image" else "text"
            print(f"  [INFO] {media_type}-only platform ({platform}) — video rendering skipped")

        print(f"\n{'='*60}")
        print(f"CONTENT FACTORY PIPELINE 2.0 — Phase 1.6 — RUN {run_id}")
        print(f"{'='*60}")
        print(f"Topic:     {topic}")
        print(f"Platform:  {platform}")
        print(f"Audience:  {audience}")
        print(f"Duration:  {duration_s}s")
        print(f"Generate:  {'Full video' if generate_video else 'Script only'}")
        print(f"Publish:   {'Yes' if publish else 'No'}")
        print(f"{'='*60}\n")
        logger.info("Pipeline run started", extra={
            "run_id": run_id, "topic": topic, "platform": platform,
            "audience": audience, "duration_s": duration_s,
            "generate_video": generate_video, "publish": publish,
        })

        # ── Step 1: Research ─────────────────────────────────────────────
        print("\n[STEP 1/16] Research — enriching topic context...")
        research = self._research(topic, platform, audience)
        n_insights = len(research.get("insights", []))
        print(f"  Research: {n_insights} insights")
        logger.info("Step 1/16 Research complete", extra={
            "run_id": run_id, "step": 1, "n_insights": n_insights,
        })

        # ── Step 2: Content Strategy / Market Validation ─────────────────
        print("\n[STEP 2/16] Content Strategy — defining angle & validating...")
        strategy = self._strategy(topic, platform, audience, content_type, research)
        core_angle = strategy.get("core_angle", "N/A")
        print(f"  Core angle: {safe(core_angle[:80])}")
        logger.info("Step 2/16 Strategy complete", extra={
            "run_id": run_id, "step": 2, "core_angle": core_angle[:120],
        })

        # ── Step 3: Hook Director ────────────────────────────────────────
        print("\n[STEP 3/16] Hook Director — generating scroll-stopping hooks...")
        if not hook:
            hook_result = self._generate_hook(topic, platform, audience, strategy, content_type)
            hook = hook_result.get("hook", "")
            hook_type = hook_result.get("hook_type", "curiosity")
        else:
            hook_type = "user_provided"
        print(f"  Hook ({hook_type}): {safe(hook[:80])}")
        logger.info("Step 3/16 Hook complete", extra={
            "run_id": run_id, "step": 3, "hook_type": hook_type,
            "hook_preview": hook[:100],
        })

        # ── Step 4: Viral Script Writer ──────────────────────────────────
        print("\n[STEP 4/16] Viral Script Writer — building high-retention script...")
        script = self.script_writer.write(
            topic=topic, platform=platform, audience=audience,
            hook=hook, duration_s=duration_s
        )
        script_path = self.script_writer.write_script(script)
        print(f"  Script: {script_path}")
        logger.info("Step 4/16 Script written", extra={
            "run_id": run_id, "step": 4, "script_path": str(script_path),
        })

        # ── Step 5: Offer Injection ──────────────────────────────────────
        print("\n[STEP 5/16] Offer Injection — injecting platform-appropriate CTA...")
        script = self.offer_injector.inject(script, platform, content_type, audience)
        cta = script.get("injected_cta", script.get("cta", ""))
        offer_info = script.get("offer", {})
        print(f"  CTA: {safe(cta[:80])}")
        logger.info("Step 5/16 Offer injection complete", extra={
            "run_id": run_id, "step": 5, "cta": cta[:120],
        })

        # ── Step 6: ViMax Creative Director ──────────────────────────────
        print("\n[STEP 6/16] ViMax Creative Director — creating scene-by-scene production brief...")
        scene_plan = self.scene_director.plan(
            topic=topic, platform=platform, audience=audience,
            hook=hook, script_body=script.get("full_script", ""),
            cta=cta, duration_s=duration_s
        )
        plan_path = self.scene_director.write_plan(scene_plan)
        n_scenes = len(scene_plan.get("scenes", []))
        print(f"  Scene plan: {n_scenes} scenes -> {plan_path}")

        for s in scene_plan.get("scenes", []):
            print(f"    [{s.get('timestamp','0:00')}] {safe(s.get('emotion',''))}: "
                  f"{safe(s.get('narration','')[:60])}...")

        # Generate renderer prompts from the scene plan
        renderer_prompts = self.scene_director.generate_all_renderer_prompts(scene_plan)
        for r_name, r_data in renderer_prompts.items():
            n_prompts = len(r_data.get("prompts", r_data.get("scene_terms", [])))
            print(f"  Renderer prompts [{r_name}]: {n_prompts} prompts ready")
        scene_plan["renderer_prompts"] = renderer_prompts

        logger.info("Step 6/16 ViMax Creative Director complete", extra={
            "run_id": run_id, "step": 6, "n_scenes": n_scenes,
            "plan_path": str(plan_path), "renderers": list(renderer_prompts.keys()),
        })

        # ── Step 7: Renderer Router — Intelligent Renderer Selection ────
        video_paths = []
        rendering_result = {}
        if generate_video:
            print("\n[STEP 7/16] Renderer Router — dispatching to optimal renderer...")
            rendering_result = self._route_and_render(
                topic=topic,
                script=script,
                scene_plan=scene_plan,
                platform=platform,
                duration_s=duration_s,
                content_type=content_type,
            )
            raw_video_paths = rendering_result.get("videos", [])
            selected = rendering_result.get("selected_renderer", "none")

            for vp in raw_video_paths:
                print(f"  [OK] Video ({selected}): {vp}")
                # Copy to factory output
                dest = VIDEOS_DIR / Path(vp).name
                try:
                    shutil.copy2(vp, str(dest))
                    print(f"     Copied to: {dest}")
                except Exception as e:
                    print(f"     Copy skipped: {e}")
            logger.info("Step 7/16 Render complete", extra={
                "run_id": run_id, "step": 7,
                "selected_renderer": selected,
                "n_videos": len(raw_video_paths),
            })
        else:
            print("\n[STEP 7/16] Skipped (script-only mode)")
            raw_video_paths = []
            selected = "none"

        # ── Step 8: Video Merge Agent ─────────────────────────────────────
        merged_video_path = None
        if generate_video and len(raw_video_paths) > 1:
            print("\n[STEP 8/16] Video Merge Agent — crossfade segment assembly...")
            try:
                import importlib.util
                _merge_path = str(Path(__file__).resolve().parent.parent / "Video-Merge-Agent" / "merger.py")
                _merge_spec = importlib.util.spec_from_file_location("_merge_mod", _merge_path)
                _merge_mod = importlib.util.module_from_spec(_merge_spec)
                _merge_spec.loader.exec_module(_merge_mod)
                merger = _merge_mod.VideoMergeAgent()
                merged_result = merger.merge(
                    segments=raw_video_paths,
                    output_name=f"{run_id}_merged.mp4",
                    transitions=[{"type": "crossfade", "duration_s": 0.3}],
                )
                if merged_result.get("success") and merged_result.get("path"):
                    merged_video_path = merged_result["path"]
                    print(f"  Merged: {merged_video_path}")
                    dest = VIDEOS_DIR / Path(merged_video_path).name
                    shutil.copy2(merged_video_path, str(dest))
                else:
                    print(f"  Merge returned: {merged_result}")
                    merged_video_path = None
                logger.info("Step 8/16 Merge complete", extra={
                    "run_id": run_id, "step": 8,
                    "n_segments": len(raw_video_paths),
                    "merged": bool(merged_video_path),
                })
            except ImportError:
                print(f"  VideoMergeAgent not available — using first segment")
                merged_video_path = raw_video_paths[0] if raw_video_paths else None
            except Exception as exc:
                print(f"  Merge error: {exc}")
                merged_video_path = raw_video_paths[0] if raw_video_paths else None
        else:
            merged_video_path = raw_video_paths[0] if raw_video_paths else None
            if generate_video and raw_video_paths:
                print(f"\n[STEP 8/16] Merge skipped (single segment)")

        # ── Step 9: Upscaler Agent ────────────────────────────────────────
        final_video_path = None
        if generate_video and merged_video_path:
            print("\n[STEP 9/16] Upscaler Agent — Lanczos resampling...")
            try:
                import importlib.util
                _upscale_path = str(Path(__file__).resolve().parent.parent / "Upscaler-Agent" / "upscaler.py")
                _upscale_spec = importlib.util.spec_from_file_location("_upscale_mod", _upscale_path)
                _upscale_mod = importlib.util.module_from_spec(_upscale_spec)
                _upscale_spec.loader.exec_module(_upscale_mod)
                upscaler = _upscale_mod.UpscalerAgent()
                upscale_result = upscaler.upscale(
                    input_path=merged_video_path,
                    output_name=f"{run_id}_final.mp4",
                    renderer=selected,
                )
                if upscale_result.get("success") and upscale_result.get("path"):
                    final_video_path = upscale_result["path"]
                    print(f"  Upscaled: {final_video_path}")
                    dest = VIDEOS_DIR / Path(final_video_path).name
                    shutil.copy2(final_video_path, str(dest))
                else:
                    print(f"  Upscale returned: {upscale_result}")
                    final_video_path = None
                logger.info("Step 9/16 Upscale complete", extra={
                    "run_id": run_id, "step": 9,
                    "source": selected,
                    "upscaled": bool(final_video_path),
                })
            except ImportError:
                print(f"  UpscalerAgent not available — using merged video")
                final_video_path = merged_video_path
            except Exception as exc:
                print(f"  Upscale error: {exc}")
                final_video_path = merged_video_path
        else:
            final_video_path = merged_video_path
            if not generate_video:
                print("\n[STEP 9/16] Upscale skipped (script-only mode)")

        # Build the video list for downstream
        video_paths = [final_video_path] if final_video_path else (raw_video_paths[:1] if raw_video_paths else [])

        # ── Step 10: Quality Gate ────────────────────────────────────────
        print("\n[STEP 10/16] Quality Gate — scoring & verifying...")
        quality_result = self.quality_gate.verify_and_rewrite(
            hook=hook,
            body=script.get("full_script", ""),
            cta=cta,
            platform=platform,
            topic=topic,
            content_id=f"{run_id}",
        )
        q_score = quality_result.get("composite_score", 0)
        q_pass = quality_result.get("pass_threshold", False)
        print(f"  Score: {q_score:.2f}/10  Verdict: {'[PASS]' if q_pass else '[FAIL]'}")
        logger.info("Step 10/16 Quality gate complete", extra={
            "run_id": run_id, "step": 10, "composite_score": q_score,
            "pass_threshold": q_pass,
        })

        # Print dimension breakdown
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

        # ── Step 11: Platform Optimizer ──────────────────────────────────
        print("\n[STEP 11/16] Platform Optimizer — adapting per-platform...")
        optimized = self._optimize_for_platform(
            hook=hook,
            script=script,
            platform=platform,
            content_type=content_type,
            topic=topic,
        )
        n_hashtags = len(optimized.get("hashtags", []))
        caption_len = len(optimized.get("formatted_caption", ""))
        print(f"  Hashtags:    {n_hashtags}")
        print(f"  Best time:   {optimized.get('recommended_time', '?')}")
        print(f"  Caption:     {caption_len} chars")
        logger.info("Step 11/16 Platform optimizer complete", extra={
            "run_id": run_id, "step": 11, "n_hashtags": n_hashtags,
            "caption_len": caption_len,
        })

        # ── Step 12: Publishing Bridge ───────────────────────────────────
        published = {}
        if publish:
            print("\n[STEP 12/16] Publishing Bridge — scheduling to platform...")
            published = self._publish_content(
                video_path=video_paths[0] if video_paths else None,
                optimized=optimized,
                platform=platform,
                schedule=schedule,
            )
            pub_status = published.get("status", "failed")
            print(f"  Status: {pub_status}")
            logger.info("Step 12/16 Publishing complete", extra={
                "run_id": run_id, "step": 12, "status": pub_status,
            })
        else:
            print("\n[STEP 12/16] Publishing — skipped (use --publish to enable)")

        # ── Step 13: Analytics Consumer ──────────────────────────────────
        print("\n[STEP 13/16] Analytics Consumer — logging results...")
        analysis = self._log_analytics({
            "run_id": run_id,
            "topic": topic,
            "platform": platform,
            "content_type": content_type,
            "hook": hook,
            "hook_type": hook_type,
            "strategy": strategy,
            "quality": quality_result,
            "videos": video_paths,
            "published": published,
            "optimized": optimized,
        })
        print(f"  Logged to analytics")
        logger.info("Step 13/16 Analytics complete", extra={
            "run_id": run_id, "step": 13,
        })

        # Embed offer metadata into published dict so lead gen can use it
        if offer_info:
            published["offer_info"] = offer_info

        # ── Step 14: Email / Lead Gen ────────────────────────────────────
        print("\n[STEP 14/16] Email & Lead Gen — processing sequences...")
        email_leadgen = self._handle_email_leadgen(
            published=published,
            platform=platform,
            topic=topic,
            hook=hook,
        )
        n_sent = email_leadgen.get("emails_sent", 0)
        n_seq = email_leadgen.get("sequences_processed", 0)
        print(f"  Sequences: {n_seq} steps, {n_sent} emails sent")
        logger.info("Step 14/16 Email & lead gen complete", extra={
            "run_id": run_id, "step": 14, "emails_sent": n_sent,
            "sequences_processed": n_seq,
        })

        # ── Step 15: Production Reporting ────────────────────────────────
        print("\n[STEP 15/16] Production Reporter — generating reports...")
        production_report = {}
        try:
            import importlib.util
            _reporter_path = str(Path(__file__).resolve().parent.parent / "Production-Reporting" / "reporter.py")
            _reporter_spec = importlib.util.spec_from_file_location("_reporter_mod", _reporter_path)
            _reporter_mod = importlib.util.module_from_spec(_reporter_spec)
            _reporter_spec.loader.exec_module(_reporter_mod)
            ProductionReporter = _reporter_mod.ProductionReporter
            reporter = ProductionReporter()
            reporter.add_pipeline_event("pipeline_start", {"run_id": run_id, "topic": topic})
            reporter.add_pipeline_event("render_complete", {
                "renderer": selected,
                "n_videos": len(video_paths),
            })
            reporter.add_pipeline_event("quality_gate", {
                "score": q_score,
                "pass": q_pass,
            })
            production_report = reporter.generate_all()
            logger.info("Step 15/16 Production reporting complete", extra={
                "run_id": run_id, "step": 15,
            })
        except ImportError:
            print(f"  ProductionReporter not available — skipping")
        except Exception as exc:
            print(f"  Reporting error: {exc}")
            logger.error("Production reporting error", extra={"error": str(exc)[:200]})

        # ── Step 16: Cleanup ─────────────────────────────────────────────
        print("\n[STEP 16/16] Cleanup — removing temp artifacts...")
        cleanup_result = {}
        try:
            cleanup_result = self.cleanup_agent.run()
            n_cleanup = len(cleanup_result.get("action_summary", []))
            print(f"  Cleanup: {n_cleanup} actions")
            logger.info("Step 16/16 Cleanup complete", extra={
                "run_id": run_id, "step": 16, "n_actions": n_cleanup,
            })
        except Exception as exc:
            print(f"  Cleanup error: {exc}")
            logger.error("Step 16/16 Cleanup failed", extra={
                "run_id": run_id, "step": 16, "error": str(exc),
            })

        # ── Compile Results ──────────────────────────────────────────────
        result = {
            "run_id": run_id,
            "pipeline_id": self.id,
            "pipeline_version": "2.0-phase-1.6",
            "timestamp": start_time,
            "topic": topic,
            "platform": platform,
            "audience": audience,
            "duration_s": duration_s,
            "content_type": content_type,

            "research": research,
            "strategy": strategy,
            "hook": hook,
            "hook_type": hook_type,

            "script": {
                "sections": script,
                "full_script": script.get("full_script", ""),
                "path": script_path,
            },

            "offer": offer_info,
            "cta": cta,

            "scene_plan": {
                "scenes": scene_plan.get("scenes", []),
                "search_terms": scene_plan.get("search_terms", []),
                "path": plan_path,
            },

            "rendering": {
                "selected_renderer": rendering_result.get("selected_renderer", "none"),
                "renderer_reason": rendering_result.get("renderer_reason", ""),
                "raw_videos": raw_video_paths,
                "videos": video_paths,
                "routed": rendering_result.get("routed", False),
            },

            "post_processing": {
                "merged_video": merged_video_path,
                "final_video": final_video_path,
                "merge_applied": len(raw_video_paths) > 1 and bool(merged_video_path),
                "upscale_applied": final_video_path and final_video_path != merged_video_path,
            },

            "production_report": production_report,

            "quality": quality_result,
            "quality_pass": q_pass,
            "quality_score": q_score,

            "optimized": optimized,
            "published": published,
            "analysis": analysis,

            "cleanup": cleanup_result,
            "pipeline_complete": True,
        }

        self.pipeline_log.append(result)

        # Save pipeline result
        result_path = OUTPUT_DIR / f"pipeline-result-{run_id}.json"
        with open(result_path, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False, default=str)
        print(f"\n{'='*60}")
        print(f"Pipeline 2.0 complete: {result_path}")
        print(f"{'='*60}")
        logger.info("Pipeline run complete", extra={
            "run_id": run_id, "topic": topic, "platform": platform,
            "quality_score": q_score, "quality_pass": q_pass,
            "n_videos": len(video_paths), "published": bool(published),
            "result_path": str(result_path),
        })

        return result

    # ══════════════════════════════════════════════════════════════════════════
    # STEP METHODS
    # ══════════════════════════════════════════════════════════════════════════

    # ── Step 1: Research ──────────────────────────────────────────────────────
    def _research(self, topic: str, platform: str, audience: str) -> dict:
        """Quick topic research — enrich with context."""
        prompt = f"""Research this topic for a {platform} video targeting {audience or 'general audience'}.

TOPIC: {topic}

Provide 3-5 quick insights:
1. What makes this topic timely/trending
2. Common misconceptions
3. The emotional hook
4. What the target audience already knows (or thinks they know)
5. One counterintuitive angle

Output JSON (no markdown):
{{
  "insights": [
    {{"point": "...", "evidence": "..."}}
  ],
  "timeliness": "Why now?",
  "emotional_hook": "The emotion to target",
  "counterintuitive_angle": "What surprises them"
}}"""
        result = call_llm_json(prompt, task="research", temperature=0.5, max_tokens=2048)
        return result or {"insights": [], "timeliness": "", "emotional_hook": "", "counterintuitive_angle": ""}

    # ── Step 2: Content Strategy ───────────────────────────────────────────────
    def _strategy(self, topic: str, platform: str, audience: str,
                  content_type: str, research: dict) -> dict:
        """Define content strategy."""
        prompt = f"""Define a content strategy for this video.

TOPIC: {topic}
PLATFORM: {platform}
AUDIENCE: {audience or 'general'}
CONTENT TYPE: {content_type}
RESEARCH INSIGHT: {research.get('counterintuitive_angle', '')}

Output JSON (no markdown):
{{
  "core_angle": "The single most compelling angle (1 sentence)",
  "hook_direction": "What the hook should say",
  "target_emotion_arc": ["emotion1", "emotion2", "emotion3"],
  "key_message": "The one thing the viewer must remember",
  "platform_best_practices": "2-3 platform-specific tips"
}}"""
        result = call_llm_json(prompt, task="strategy", temperature=0.6, max_tokens=2048)
        return result or {
            "core_angle": f"How {topic} works and why it matters",
            "hook_direction": topic,
            "target_emotion_arc": ["curiosity", "urgency", "relief"],
            "key_message": topic,
            "platform_best_practices": "Keep it short and actionable",
        }

    # ── Step 3: Hook Director ─────────────────────────────────────────────────
    def _generate_hook(self, topic: str, platform: str, audience: str,
                       strategy: dict, content_type: str = "educational") -> dict:
        """Generate hooks using HookDirector from Creative, fallback to inline."""
        hd = _get_hook_director()
        if hd:
            try:
                report = hd.generate_hook_report(
                    topic=topic, platform=platform,
                    audience=audience,
                )
                top = report.get("top_hook", {})
            except Exception:
                # Fallback to scored hooks
                try:
                    hooks = hd.generate_hooks(topic, platform, audience)
                    scored = hd.score_hooks(hooks, topic, platform)
                    top = scored[0] if scored else {}
                except Exception:
                    top = {}
            if top and top.get("hook"):
                hook_type = top.get("hook_type", top.get("type", top.get("category", "curiosity")))
                score = top.get("composite_score", top.get("score", 7))
                return {
                    "hook": top["hook"],
                    "hook_type": hook_type,
                    "hook_strength_estimate": str(score),
                    "source": "hook_director",
                }

        # Inline fallback
        prompt = f"""Write ONE scroll-stopping hook for a {platform} video.

TOPIC: {topic}
AUDIENCE: {audience or 'general'}
ANGLE: {strategy.get('core_angle', topic)}

Requirements:
- Max 12 words
- Specific number or counterintuitive claim
- Creates curiosity gap
- Grade 5 reading level

Output JSON (no markdown):
{{
  "hook": "The hook sentence",
  "hook_type": "curiosity|counterintuitive|authority|relatable|urgent",
  "hook_strength_estimate": "7-10"
}}"""
        result = call_llm_json(prompt, task="hooks", temperature=0.8, max_tokens=1024)
        return result or {
            "hook": f"Most people get {topic.lower()} wrong. Here's why.",
            "hook_type": "curiosity", "hook_strength_estimate": "7",
        }

    # ── Step 7: Renderer Router ───────────────────────────────────────────────
    def _route_and_render(self, topic: str, script: dict, scene_plan: dict,
                          platform: str, duration_s: int,
                          content_type: str) -> dict:
        """Use RendererRouterV2 to select and invoke the optimal renderer.

        Phase 1.6:
          MagicHour (PRIMARY) — talking head, cinematic, text-to-video
          MoneyPrinter Turbo  — stock footage, educational, motion graphics
          KiE.ai (FALLBACK)   — fallback only, never primary

        ViMax is NOT a renderer — no routing to it.
        """
        full_script = script.get("full_script", "")

        # ── Step A: Route via RendererRouterV2 ──────────────────────────
        route = self.renderer_router.route(
            content_type=content_type,
            topic=topic,
            platform=platform,
            scene_plan=scene_plan,
            hook=script.get("hook", ""),
        )
        selected = route.get("selected_renderer", "money_printer_turbo")
        fallback = route.get("fallback_renderer", "")
        reason = route.get("reason", "")

        print(f"  Router decision: {selected}")
        print(f"  Reason: {reason}")
        if fallback:
            print(f"  Fallback: {fallback}")
        logger.info("Router decision", extra={
            "selected_renderer": selected, "fallback": fallback,
            "reason": reason,
        })

        # ── Step B: Try selected, fall back on failure ───────────────────
        video_paths = self._invoke_renderer(
            renderer=selected,
            topic=topic,
            script=full_script,
            scene_plan=scene_plan,
            platform=platform,
            duration_s=duration_s,
            content_type=content_type,
        )

        if not video_paths and fallback:
            print(f"\n  [!] {selected} failed. Trying fallback: {fallback}")
            logger.warning("Primary renderer failed, using fallback", extra={
                "primary": selected, "fallback": fallback,
            })
            video_paths = self._invoke_renderer(
                renderer=fallback,
                topic=topic,
                script=full_script,
                scene_plan=scene_plan,
                platform=platform,
                duration_s=duration_s,
                content_type=content_type,
            )

        # ── Step C: YouTube Dual Render ────────────────────────────────
        # YouTube gets 2 videos per day: MagicHour 10s + MPT 20s.
        # After the primary render, run the second renderer for YouTube.
        youtube_videos = list(video_paths) if video_paths else []
        if platform == "youtube_short":
            if selected == "magichour":
                # Already ran MagicHour — now also run MPT for YouTube
                print(f"\n  [YOUTUBE DUAL] Running MPT second render (20s)...")
                mpt_videos = self._run_money_printer(
                    subject=topic,
                    script=full_script or scene_plan.get("combined_script", ""),
                    platform=platform,
                    duration_s=20,
                    search_terms=scene_plan.get("search_terms", []),
                )
                youtube_videos.extend(mpt_videos or [])
            elif selected == "money_printer_turbo":
                # Already ran MPT — now also run MagicHour for YouTube
                print(f"\n  [YOUTUBE DUAL] Running MagicHour second render (10s)...")
                mh_videos = self._run_magichour(
                    scene_plan=scene_plan,
                    topic=topic,
                    platform=platform,
                    duration_s=10,
                )
                youtube_videos.extend(mh_videos or [])
            else:
                # Neither ran — try both with correct durations
                print(f"\n  [YOUTUBE DUAL] No primary render — running MagicHour 10s + MPT 20s...")
                mh_videos = self._run_magichour(
                    scene_plan=scene_plan,
                    topic=topic,
                    platform=platform,
                    duration_s=10,
                )
                mpt_videos = self._run_money_printer(
                    subject=topic,
                    script=full_script or scene_plan.get("combined_script", ""),
                    platform=platform,
                    duration_s=20,
                    search_terms=scene_plan.get("search_terms", []),
                )
                youtube_videos = (mh_videos or []) + (mpt_videos or [])

            if youtube_videos:
                print(f"  [YOUTUBE DUAL] Produced {len(youtube_videos)} video(s)")
            else:
                print(f"  [YOUTUBE DUAL] No videos produced")
            video_paths = youtube_videos

        # ── Step D: Ultimate fallback — MPT ───────────────────────────
        if not video_paths and selected != "money_printer_turbo":
            print(f"\n  [!] Fallback also failed. Trying MPT as ultimate fallback.")
            logger.warning("Fallback renderer failed, using MPT ultimate fallback", extra={
                "selected": selected, "fallback": fallback,
            })
            video_paths = self._run_money_printer(
                subject=topic,
                script=full_script or scene_plan.get("combined_script", ""),
                platform=platform,
                duration_s=duration_s,
                search_terms=scene_plan.get("search_terms", []),
            )

        return {
            "selected_renderer": selected,
            "fallback_used": fallback if (fallback and not video_paths) else None,
            "videos": video_paths,
            "route": route,
            "routed": True,
        }

    def _invoke_renderer(self, renderer: str, topic: str, script: str,
                          scene_plan: dict, platform: str, duration_s: int,
                          content_type: str) -> list[str]:
        """Invoke a specific renderer by name.

        Phase 1.6:
        - ViMax is NOT a renderer — now the Creative Director (scene plan generation).
          The RouterV2 excludes ViMax from its registry.
        - MagicHour is PRIMARY for text-to-video/talking-head/cinematic.
        - MPT is SECONDARY for stock footage/motion-graphics.
        - KiE.ai is FALLBACK ONLY (never primary).
        """
        if renderer == "money_printer_turbo":
            return self._run_money_printer(
                subject=topic,
                script=script or scene_plan.get("combined_script", ""),
                platform=platform,
                duration_s=duration_s,
                search_terms=scene_plan.get("search_terms", []),
            )

        elif renderer == "magichour":
            return self._run_magichour(
                scene_plan=scene_plan,
                topic=topic,
                platform=platform,
                duration_s=duration_s,
            )

        elif renderer == "kie_ai":
            return self._run_kie_ai(
                script=script,
                topic=topic,
                platform=platform,
                duration_s=duration_s,
            )

        else:
            print(f"  [RENDER] Unknown renderer '{renderer}' — skipping")
            return []

    # ── Renderer: MoneyPrinter Turbo ──────────────────────────────────────────
    def _run_money_printer(self, subject: str, script: str, platform: str,
                           duration_s: int, search_terms: list) -> list:
        """Call MoneyPrinterTurbo CLI to generate the video."""
        config = PLATFORM_CONFIGS.get(platform, PLATFORM_CONFIGS["tiktok"])

        cmd = [
            str(MPT_PYTHON), "cli.py",
            "--video-subject", subject,
            "--video-script", script[:2000],
            "--video-source", "pixabay",
            "--voice-name", config.get("voice_name", "en-US-JennyNeural"),
            "--video-aspect", config.get("aspect", "9:16"),
            "--video-language", "en",
            "--subtitle-enabled",
            "--video-concat-mode", config.get("concat_mode", "sequential"),
            "--video-clip-duration", str(config.get("clip_duration", 5)),
            "--stop-at", "video",
        ]

        if search_terms:
            cmd.extend(["--video-terms", ",".join(search_terms[:10])])

        print(f"  [MPT] Generating video via MoneyPrinterTurbo...")
        print(f"  [MPT] Command: python cli.py --video-subject \"{subject[:50]}...\"")

        try:
            result = subprocess.run(
                cmd, cwd=str(MPT_DIR), capture_output=True, text=True, timeout=1200,
            )
            output = result.stdout + result.stderr
            video_paths = []

            for line in output.split("\n"):
                line = line.strip()
                if line.startswith("{"):
                    try:
                        data = json.loads(line)
                        videos = data.get("result", {}).get("videos", [])
                        video_paths.extend(videos)
                    except json.JSONDecodeError:
                        pass

            if not video_paths:
                tasks_dir = MPT_DIR / "storage" / "tasks"
                if tasks_dir.exists():
                    task_dirs = sorted(tasks_dir.iterdir(),
                                       key=lambda p: p.stat().st_mtime, reverse=True)
                    if task_dirs:
                        latest = task_dirs[0]
                        for f in latest.glob("final-*.mp4"):
                            video_paths.append(str(f))

            if video_paths:
                print(f"  [MPT] [OK] {len(video_paths)} video(s)")
            else:
                print(f"  [MPT] [!] No video files found in output")
                logger.warning("MPT produced no videos", extra={
                    "subject": subject[:100], "platform": platform,
                })
            return video_paths

        except subprocess.TimeoutExpired:
            print("  [MPT] Timed out after 10 minutes")
            logger.error("MPT timed out", extra={"subject": subject[:100]})
            return []
        except Exception as exc:
            print(f"  [MPT] Error: {exc}")
            logger.error("MPT error", extra={"error": str(exc)[:200]})
            return []

    # ── Renderer: MagicHour.ai ────────────────────────────────────────────────
    def _run_magichour(self, scene_plan: dict, topic: str,
                        platform: str, duration_s: int) -> list[str]:
        """Render via MagicHour.ai — Phase 1.6 Production Manager."""
        try:
            import importlib.util
            _prodmgr_path = str(Path(__file__).resolve().parent.parent / "MagicHour-Production-Manager" / "production_manager.py")
            _prodmgr_spec = importlib.util.spec_from_file_location("_prodmgr_mod", _prodmgr_path)
            _prodmgr_mod = importlib.util.module_from_spec(_prodmgr_spec)
            _prodmgr_spec.loader.exec_module(_prodmgr_mod)
            MagicHourProductionManager = _prodmgr_mod.MagicHourProductionManager
            mgr = MagicHourProductionManager()
            print(f"  [MAGICHOUR] Segment rendering via Production Manager...")
            videos = mgr.render(
                scene_plan=scene_plan,
                topic=topic,
                platform=platform,
                duration_s=duration_s,
            )
            return videos
        except ImportError:
            # Fall back to legacy MagicHour bridge
            try:
                from magichour_renderer import MagicHourRenderer
                renderer = MagicHourRenderer()
                print(f"  [MAGICHOUR] Rendering via legacy MagicHour.ai bridge...")
                videos = renderer.render_scene_plan(
                    scene_plan=scene_plan,
                    topic=topic,
                    platform=platform,
                    duration_s=duration_s,
                )
                return videos
            except ImportError:
                print(f"  [MAGICHOUR] Neither ProductionManager nor legacy importer available")
                logger.warning("MagicHour unavailable — no renderer module found")
                return []
        except Exception as exc:
            print(f"  [MAGICHOUR] Render error: {exc}")
            logger.error("MagicHour render error", extra={"error": str(exc)[:200]})
            return []

    # ── Renderer: KiE.ai ───────────────────────────────────────────────────────
    def _run_kie_ai(self, script: str, topic: str,
                     platform: str, duration_s: int) -> list[str]:
        """Render via KiE.ai API (if key available)."""
        api_key = __import__('os').getenv("KIE_API_KEY", "")
        if not api_key:
            print(f"  [KiE] Skipped — KIE_API_KEY not set")
            logger.info("KiE skipped — no API key", extra={"topic": topic[:100]})
            return []
        try:
            import requests
            print(f"  [KiE] Rendering via KiE.ai...")
            # KiE talking head API: requires hosted image + audio URLs
            # Reference image is hosted at the URL from kie_reference_avatar.png.url.txt
            avatar_url = "https://files.catbox.moe/wftn8l.png"
            resp = requests.post(
                "https://api.kie.ai/api/v1/jobs/createTask",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "model": "kling/ai-avatar-v1-pro",
                    "input": {
                        "prompt": (script or topic)[:500],
                        "image_url": avatar_url,
                        "audio_url": "",  # Set a hosted audio URL when audio is available
                    },
                },
                timeout=300,
            )
            if resp.status_code == 200:
                data = resp.json()
                code = data.get("code", 0)
                msg = data.get("msg", "")
                if code == 200:
                    d = data.get("data", {}) or {}
                    video_url = d.get("video_url", "")
                    task_id = d.get("taskId", "")
                    if video_url:
                        # Download video
                        video_resp = requests.get(video_url, timeout=120)
                        if video_resp.status_code == 200:
                            out_path = VIDEOS_DIR / f"kieai_{short_id()}.mp4"
                            with open(out_path, "wb") as f:
                                f.write(video_resp.content)
                            print(f"  [KiE] [OK] Video saved: {out_path}")
                            return [str(out_path)]
                    elif task_id:
                        print(f"  [KiE] Task queued (async): {task_id}")
                        return []
                    else:
                        logger.warning("KiE returned no video/task", extra={"data": str(data)[:200]})
                else:
                    print(f"  [KiE] API returned code={code}: {msg[:200]}")
                    logger.warning("KiE API business error", extra={"code": code, "msg": msg})
            else:
                print(f"  [KiE] HTTP {resp.status_code}: {resp.text[:200]}")
                logger.error("KiE HTTP error", extra={
                    "status": resp.status_code, "detail": resp.text[:200],
                })
            return []
        except Exception as exc:
            print(f"  [KiE] Error: {exc}")
            logger.error("KiE error", extra={"error": str(exc)[:200]})
            return []

    # ── Step 9: Platform Optimizer ────────────────────────────────────────────
    def _optimize_for_platform(self, hook: str, script: dict,
                                platform: str, content_type: str,
                                topic: str) -> dict:
        """Apply per-platform optimizations."""
        try:
            from platform_optimizer import PlatformOptimizer
            optimizer = PlatformOptimizer()
            self.platform_optimizer = optimizer
            content = {
                "hook": hook,
                "body": script.get("full_script", ""),
                "cta": script.get("injected_cta", script.get("cta", "")),
            }
            return optimizer.optimize(
                content=content,
                platform=platform,
                content_type=content_type,
                topic=topic,
            )
        except ImportError as exc:
            print(f"  [OPTIMIZER] Import error: {exc}")
            logger.warning("Platform optimizer unavailable", extra={"error": str(exc)[:200]})
            return {"hashtags": [], "formatted_caption": hook, "recommended_time": ""}
        except Exception as exc:
            print(f"  [OPTIMIZER] Error: {exc}")
            logger.error("Platform optimizer error", extra={"error": str(exc)[:200]})
            return {"hashtags": [], "formatted_caption": hook, "recommended_time": ""}

    # ── Step 10: Publishing Bridge ────────────────────────────────────────────
    def _publish_content(self, video_path: Optional[str], optimized: dict,
                          platform: str, schedule: Optional[str] = None) -> dict:
        """Publish content via PublishingBridge.

        Routes through the bridge which handles all platforms:
          - WoopSocial (REST API): tiktok, instagram_reel, pinterest
          - Buffer (MCP HTTP JSON-RPC):  youtube_short, bluesky
          - Disk save (manual):    reddit, quora, medium
        """
        if self.dry_run_publish:
            print(f"  [DRY RUN] Would publish to {platform}")
            logger.info("Dry run — publish skipped",
                         extra={"platform": platform})
            return {"status": "dry_run", "platform": platform}

        try:
            from publishing_bridge import PublishingBridge
            bridge = PublishingBridge()
            self.publishing_bridge = bridge
            return bridge.publish(
                video_path=video_path,
                content=optimized,
                platform=platform,
                schedule=schedule,
                dry_run=False,
            )
        except ImportError as exc:
            print(f"  [PUBLISH] Import error: {exc}")
            logger.error("Publishing bridge import error", extra={"error": str(exc)[:200]})
            return {"status": "error", "error": str(exc)}
        except Exception as exc:
            print(f"  [PUBLISH] Error: {exc}")
            logger.error("Publishing bridge error", extra={"error": str(exc)[:200]})
            return {"status": "error", "error": str(exc)}

    # ── Step 11: Analytics Consumer ───────────────────────────────────────────
    def _log_analytics(self, data: dict) -> dict:
        """Log pipeline results to analytics system."""
        try:
            from analytics_consumer import AnalyticsConsumer
            consumer = AnalyticsConsumer()
            self.analytics_consumer = consumer
            return consumer.log_publish({
                "platform": data.get("platform", "unknown"),
                "content_type": data.get("content_type", "educational"),
                "hook": data.get("hook", ""),
                "hook_type": data.get("hook_type", ""),
                "technique": data.get("strategy", {}).get("hook_direction", ""),
                "goal": data.get("strategy", {}).get("core_angle", ""),
                "pain": data.get("strategy", {}).get("target_emotion_arc", [""])[0] if data.get("strategy", {}).get("target_emotion_arc") else "",
                "outcome": data.get("strategy", {}).get("key_message", ""),
                "status": "processed",
                "post_id": data.get("published", {}).get("post_id", f"pipeline-{data.get('run_id', 'N/A')}"),
                "topic": data.get("topic", ""),
            })
        except ImportError as exc:
            print(f"  [ANALYTICS] Import error: {exc}")
            logger.warning("Analytics consumer unavailable", extra={"error": str(exc)[:200]})
            return {"logged": False, "error": str(exc)}
        except Exception as exc:
            print(f"  [ANALYTICS] Error: {exc}")
            logger.error("Analytics consumer error", extra={"error": str(exc)[:200]})
            return {"logged": False, "error": str(exc)}

    # ── Step 12: Email / Lead Gen ──────────────────────────────────────────
    def _handle_email_leadgen(self, published: dict, platform: str,
                               topic: str, hook: str = "") -> dict:
        """Process email sequences and capture leads after successful publish.

        Called after _publish_content() succeeds. Gracefully degrades if
        the Email-Sales-Pipeline modules aren't available (no hard dependency).

        Args:
            published: Result dict from _publish_content().
            platform: Platform key that was published to.
            topic: Content topic (used for lead source tagging).
            hook: Content hook (optional).

        Returns:
            Dict with email/leadgen results.
        """
        result: dict[str, Any] = {
            "email_processed": False,
            "leads_processed": False,
            "sequences_processed": 0,
            "emails_sent": 0,
        }

        # Only process if publishing actually ran (not dry-run / skipped)
        if not published or published.get("status") in ("dry_run", "skipped", "error"):
            logger.debug("Email/leadgen skipped — publish status is %s",
                         published.get("status", "unknown") if published else "empty")
            return result

        email_dir = Path(__file__).resolve().parent.parent / "Email-Sales-Pipeline"
        if not email_dir.is_dir():
            logger.info("Email-Sales-Pipeline directory not found — skipping email/leadgen")
            return result

        # ── Process due email sequences (sends scheduled emails) ──────────
        try:
            sys.path.insert(0, str(email_dir))
            from email_sequences import SequenceEngine

            engine = SequenceEngine()
            sent_results = engine.process_due_steps()
            n_sent = sum(1 for r in sent_results if r.get("status") == "sent")
            result["sequences_processed"] = len(sent_results)
            result["emails_sent"] = n_sent
            result["email_processed"] = True
            if n_sent:
                print(f"  [EMAIL] Sent {n_sent} due sequence emails")
            elif sent_results:
                print(f"  [EMAIL] Processed {len(sent_results)} steps (0 sent)")
            else:
                print(f"  [EMAIL] No due sequence steps")

            # ── Log lead opportunities from this publish event ─────────────
            # The content pipeline shows offers (newsletter, lead magnet, toolkit)
            # to the audience, but cannot capture email addresses inline without
            # an external landing page / form integration.
            #
            # When such an integration exists (e.g. a `/subscribe` endpoint or
            # third-party form), wire the captured email here using LeadManager.
            #
            # For now we log the opportunity for analytics tracking.
            offer_info = published.get("offer_info", {})
            offer_type = offer_info.get("type", "")

            LEAD_CAPTURE_TYPES = {"newsletter_cta", "lead_magnet_cta", "toolkit_cta"}
            if offer_type in LEAD_CAPTURE_TYPES:
                # Log the lead opportunity — no email captured inline yet
                result["leads_opportunity"] = {
                    "offer_type": offer_type,
                    "platform": platform,
                    "topic": topic,
                    "gumroad_link": offer_info.get("gumroad_link", ""),
                }
                print(f"  [LEADS] Offer '{offer_type}' shown — lead capture requires "
                      "landing page integration")
                logger.info("Lead opportunity from content publish", extra={
                    "platform": platform, "topic": topic,
                    "offer_type": offer_type,
                })

            elif offer_type:
                # Non-capture offer (e.g. gumroad_cta) — log that it was shown
                logger.info("Offer displayed (non-capture)", extra={
                    "platform": platform, "topic": topic,
                    "offer_type": offer_type,
                })

        except ImportError as exc:
            logger.info("Email/leadgen modules not available: %s", exc)
            print(f"  [EMAIL/LEADGEN] Import skipped: {exc}")
        except Exception as exc:
            logger.error("Email/leadgen error", extra={"error": str(exc)[:300]})
            print(f"  [EMAIL/LEADGEN] Error: {exc}")
        finally:
            if str(email_dir) in sys.path:
                sys.path.remove(str(email_dir))

        return result

    # ══════════════════════════════════════════════════════════════════════════
    # MULTI-PLATFORM & UTILITY
    # ══════════════════════════════════════════════════════════════════════════

    def run_multi_platform(self, topic: str, platforms: list, audience: str = "",
                           duration_s: int = 0, content_type: str = "educational",
                           generate_video: bool = True,
                           publish: bool = False) -> dict:
        """Run pipeline across multiple platforms sequentially.

        Phase 1.9+: Each platform uses its own default_duration_s from
        PLATFORM_CONFIGS unless a global duration_s is explicitly provided.
        """
        results = {}
        for platform in platforms:
            cfg = PLATFORM_CONFIGS.get(platform, {})
            plat_duration = duration_s or cfg.get("default_duration_s", 10)
            print(f"\n{'#'*60}")
            print(f"# PLATFORM: {platform.upper()} ({plat_duration}s)")
            print(f"{'#'*60}")
            results[platform] = self.run(
                topic=topic, platform=platform, audience=audience,
                duration_s=plat_duration, content_type=content_type,
                generate_video=generate_video, publish=publish,
            )
        return results

    def cleanup(self) -> dict:
        """Run the cleanup agent after pipeline execution."""
        print("\n" + "=" * 60)
        print("POST-PIPELINE CLEANUP")
        print("=" * 60)
        result = self.cleanup_agent.run()
        logger.info("Pipeline cleanup completed", extra={"result": str(result)[:200]})
        return result

    def generate_report(self, results: Optional[list] = None) -> str:
        """Generate a comprehensive pipeline report."""
        runs = results or self.pipeline_log
        lines = []
        lines.append("=" * 70)
        lines.append("CONTENT FACTORY — PRODUCTION REPORT v2.0")
        lines.append(f"Generated: {now_iso()}")
        lines.append(f"Pipeline:  {self.id}")
        lines.append("=" * 70)

        for i, r in enumerate(runs):
            lines.append(f"\n--- Run {i+1}: {r.get('topic', 'N/A')} [{r.get('platform', 'N/A')}] ---")
            lines.append(f"  Hook:      {r.get('hook', '')[:80]}")
            lines.append(f"  CTA:       {r.get('cta', '')[:80]}")
            q = r.get("quality", {})
            lines.append(f"  Quality:   {q.get('composite_score', 0):.2f}/10 "
                         f"{'[PASS]' if q.get('pass_threshold') else '[FAIL]'}")
            rend = r.get("rendering", {})
            lines.append(f"  Renderer:  {rend.get('selected_renderer', 'N/A')}")
            videos = rend.get("videos", [])
            if videos:
                for v in videos:
                    p = Path(v)
                    size_mb = p.stat().st_size / 1024 / 1024 if p.exists() else 0
                    lines.append(f"  Video:     {v} ({size_mb:.1f} MB)")
            pub = r.get("published", {})
            if pub:
                lines.append(f"  Publish:   {pub.get('status', 'N/A')} (id={pub.get('post_id', 'N/A')})")
            scenes = r.get("scene_plan", {}).get("scenes", [])
            lines.append(f"  Scenes:    {len(scenes)}")
            opt = r.get("optimized", {})
            lines.append(f"  Hashtags:  {len(opt.get('hashtags', []))} | "
                         f"Caption: {len(opt.get('formatted_caption', ''))} chars")

        report_path = REPORTS_DIR / f"pipeline-report-{self.id}.md"
        text = "\n".join(lines)
        with open(report_path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"\nPipeline report written to {report_path}")
        logger.info("Pipeline report generated", extra={
            "path": str(report_path), "run_count": len(runs),
        })
        return text


# ══════════════════════════════════════════════════════════════════════════════
# CLI ENTRY POINT
# ══════════════════════════════════════════════════════════════════════════════

def main():
    # Ensure UTF-8 output on Windows consoles
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

    import argparse
    parser = argparse.ArgumentParser(description="Revenue-First Content Factory Pipeline 2.0")
    parser.add_argument("--topic", required=True, help="Video topic")
    parser.add_argument("--platform", default="tiktok",
                        choices=list(PLATFORM_CONFIGS.keys()))
    parser.add_argument("--audience", default="", help="Target audience")
    parser.add_argument("--hook", default="", help="Custom hook (optional)")
    parser.add_argument("--duration", type=int, default=0, help="Video duration in seconds (0 = platform default)")
    parser.add_argument("--content-type", default="educational",
                        choices=["educational", "product", "awareness", "sales"])
    parser.add_argument("--script-only", action="store_true", help="Generate script only, no video")
    parser.add_argument("--publish", action="store_true", help="Publish after generation")
    parser.add_argument("--schedule", default="", help="ISO 8601 schedule for publishing")
    parser.add_argument("--dry-run-publish", action="store_true", help="Validate publish without sending")
    parser.add_argument("--multi-platform", nargs="*",
                        choices=list(PLATFORM_CONFIGS.keys()),
                        help="Run across multiple platforms")
    parser.add_argument("--cleanup", action="store_true", help="Run cleanup after generation")
    parser.add_argument("--dry-run-cleanup", action="store_true", help="Show what cleanup would delete")

    args = parser.parse_args()

    pipeline = ContentPipeline(
        dry_run_cleanup=args.dry_run_cleanup,
        dry_run_publish=args.dry_run_publish,
    )

    schedule = args.schedule if args.schedule else None

    if args.multi_platform:
        platforms = args.multi_platform
        print(f"\nMulti-platform run: {', '.join(p.upper() for p in platforms)}")
        results = pipeline.run_multi_platform(
            topic=args.topic,
            platforms=platforms,
            audience=args.audience,
            duration_s=args.duration,
            content_type=args.content_type,
            generate_video=not args.script_only,
            publish=args.publish,
        )
        for plat, res in results.items():
            q = res.get("quality", {})
            rend = res.get("rendering", {})
            print(f"  {plat}: Q={q.get('composite_score', 0):.1f} | "
                  f"Renderer={rend.get('selected_renderer', 'N/A')} | "
                  f"Videos={len(rend.get('videos', []))}")
    else:
        result = pipeline.run(
            topic=args.topic,
            platform=args.platform,
            audience=args.audience,
            hook=args.hook,
            duration_s=args.duration,
            content_type=args.content_type,
            generate_video=not args.script_only,
            publish=args.publish,
            schedule=schedule,
        )

        if args.publish:
            pub = result.get("published", {})
            print(f"\nPublish status: {pub.get('status', 'N/A')}")
            if pub.get("post_id"):
                print(f"Post ID:      {pub['post_id']}")

    if args.cleanup:
        pipeline.cleanup()

    # Generate report
    pipeline.generate_report()


if __name__ == "__main__":
    main()
