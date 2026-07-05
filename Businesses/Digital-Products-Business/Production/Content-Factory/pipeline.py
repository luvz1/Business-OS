"""Production Integration Pipeline — 12-Step Revenue-First Flow.

End-to-end autonomous pipeline following the spec:
  1. Research
  2. Content Strategy / Market Validation
  3. Hook Director
  4. Viral Script Writer
  5. Offer Injection
  6. Scene Director
  7. Renderer Router (MPT / MagicHour / ViMax / KiE)
  8. Quality Gate
  9. Platform Optimizer
 10. Publishing Bridge (WoopSocial)
 11. Analytics Consumer
 12. Cleanup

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
from scene_director import CinematicSceneDirector as SceneDirector
from viral_script_writer import ViralScriptWriter
from offer_injection import OfferInjector
from quality_gate import QualityGate
from cleanup_agent import CleanupAgent
from renderer_router import RendererRouter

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
        self.renderer_router = RendererRouter()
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
            hook: str = "", duration_s: int = 30,
            content_type: str = "educational",
            generate_video: bool = True,
            mpt_script_override: str = "",
            publish: bool = False,
            schedule: Optional[str] = None) -> dict:
        """Run the full 12-step pipeline for one topic + platform.

        Args:
            topic: Content topic.
            platform: Target platform key.
            audience: Target audience description.
            hook: Pre-defined hook (auto-generated if empty).
            duration_s: Target video duration in seconds.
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
        print(f"\n{'='*60}")
        print(f"CONTENT FACTORY PIPELINE 2.0 — RUN {run_id}")
        print(f"{'='*60}")
        print(f"Topic:     {topic}")
        print(f"Platform:  {platform}")
        print(f"Audience:  {audience}")
        print(f"Duration:  {duration_s}s")
        print(f"Generate:  {'Full video' if generate_video else 'Script only'}")
        print(f"Publish:   {'Yes' if publish else 'No'}")
        print(f"{'='*60}\n")

        # ── Step 1: Research ─────────────────────────────────────────────
        print("\n[STEP 1/12] Research — enriching topic context...")
        research = self._research(topic, platform, audience)
        print(f"  Research: {len(research.get('insights', []))} insights")

        # ── Step 2: Content Strategy / Market Validation ─────────────────
        print("\n[STEP 2/12] Content Strategy — defining angle & validating...")
        strategy = self._strategy(topic, platform, audience, content_type, research)
        print(f"  Core angle: {safe(strategy.get('core_angle', 'N/A')[:80])}")

        # ── Step 3: Hook Director ────────────────────────────────────────
        print("\n[STEP 3/12] Hook Director — generating scroll-stopping hooks...")
        if not hook:
            hook_result = self._generate_hook(topic, platform, audience, strategy, content_type)
            hook = hook_result.get("hook", "")
            hook_type = hook_result.get("hook_type", "curiosity")
        else:
            hook_type = "user_provided"
        print(f"  Hook ({hook_type}): {safe(hook[:80])}")

        # ── Step 4: Viral Script Writer ──────────────────────────────────
        print("\n[STEP 4/12] Viral Script Writer — building high-retention script...")
        script = self.script_writer.write(
            topic=topic, platform=platform, audience=audience,
            hook=hook, duration_s=duration_s
        )
        script_path = self.script_writer.write_script(script)
        print(f"  Script: {script_path}")

        # ── Step 5: Offer Injection ──────────────────────────────────────
        print("\n[STEP 5/12] Offer Injection — injecting platform-appropriate CTA...")
        script = self.offer_injector.inject(script, platform, content_type, audience)
        cta = script.get("injected_cta", script.get("cta", ""))
        offer_info = script.get("offer", {})
        print(f"  CTA: {safe(cta[:80])}")

        # ── Step 6: Scene Director ───────────────────────────────────────
        print("\n[STEP 6/12] Scene Director — creating scene-by-scene video plan...")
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

        # ── Step 7: Renderer Router — Intelligent Renderer Selection ────
        video_paths = []
        rendering_result = {}
        if generate_video:
            print("\n[STEP 7/12] Renderer Router — dispatching to optimal renderer...")
            rendering_result = self._route_and_render(
                topic=topic,
                script=script,
                scene_plan=scene_plan,
                platform=platform,
                duration_s=duration_s,
                content_type=content_type,
            )
            video_paths = rendering_result.get("videos", [])
            selected = rendering_result.get("selected_renderer", "none")

            for vp in video_paths:
                print(f"  [OK] Video ({selected}): {vp}")
                # Copy to factory output
                dest = VIDEOS_DIR / Path(vp).name
                try:
                    shutil.copy2(vp, str(dest))
                    print(f"     Copied to: {dest}")
                except Exception as e:
                    print(f"     Copy skipped: {e}")
        else:
            print("\n[STEP 7/12] Skipped (script-only mode)")

        # ── Step 8: Quality Gate ─────────────────────────────────────────
        print("\n[STEP 8/12] Quality Gate — scoring & verifying...")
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

        # ── Step 9: Platform Optimizer ───────────────────────────────────
        print("\n[STEP 9/12] Platform Optimizer — adapting per-platform...")
        optimized = self._optimize_for_platform(
            hook=hook,
            script=script,
            platform=platform,
            content_type=content_type,
            topic=topic,
        )
        print(f"  Hashtags:    {len(optimized.get('hashtags', []))}")
        print(f"  Best time:   {optimized.get('recommended_time', '?')}")
        print(f"  Caption:     {len(optimized.get('formatted_caption', ''))} chars")

        # ── Step 10: Publishing Bridge ───────────────────────────────────
        published = {}
        if publish:
            print("\n[STEP 10/12] Publishing Bridge — scheduling to platform...")
            published = self._publish_content(
                video_path=video_paths[0] if video_paths else None,
                optimized=optimized,
                platform=platform,
                schedule=schedule,
            )
            pub_status = published.get("status", "failed")
            print(f"  Status: {pub_status}")
        else:
            print("\n[STEP 10/12] Publishing — skipped (use --publish to enable)")

        # ── Step 11: Analytics Consumer ──────────────────────────────────
        print("\n[STEP 11/12] Analytics Consumer — logging results...")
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

        # ── Step 12: Cleanup ─────────────────────────────────────────────
        print("\n[STEP 12/12] Cleanup — removing temp artifacts...")
        cleanup_result = {}
        try:
            cleanup_result = self.cleanup_agent.run()
            print(f"  Cleanup: {len(cleanup_result.get('action_summary', []))} actions")
        except Exception as exc:
            print(f"  Cleanup error: {exc}")

        # ── Compile Results ──────────────────────────────────────────────
        result = {
            "run_id": run_id,
            "pipeline_id": self.id,
            "pipeline_version": "2.0",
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
                "videos": video_paths,
                "routed": rendering_result.get("routed", False),
            },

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
        """Use RendererRouter to select and invoke the optimal video renderer.

        Supports: MoneyPrinter Turbo, MagicHour.ai, ViMax, KiE.ai
        """
        # Get the renderer summary from the scene plan
        renderer_summary = {}
        if hasattr(self.scene_director, "renderer_summary"):
            try:
                renderer_summary = self.scene_director.renderer_summary(scene_plan)
            except Exception:
                pass

        full_script = script.get("full_script", "")

        # ── Step A: Route via RendererRouter ─────────────────────────────
        route = self.renderer_router.route(
            topic=topic,
            platform=platform,
            content_type=content_type,
            scene_plan=scene_plan,
            renderer_summary=renderer_summary,
        )
        selected = route.get("selected_renderer", "money_printer_turbo")
        fallback = route.get("fallback_renderer", "")
        reason = route.get("reason", "")

        print(f"  Router decision: {selected}")
        print(f"  Reason: {reason}")
        if fallback:
            print(f"  Fallback: {fallback}")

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
            video_paths = self._invoke_renderer(
                renderer=fallback,
                topic=topic,
                script=full_script,
                scene_plan=scene_plan,
                platform=platform,
                duration_s=duration_s,
                content_type=content_type,
            )

        # ── Step C: Ultimate fallback — MPT ─────────────────────────────
        if not video_paths and selected != "money_printer_turbo":
            print(f"\n  [!] Fallback also failed. Trying MPT as ultimate fallback.")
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
        """Invoke a specific renderer by name."""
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

        elif renderer == "vimax":
            return self._run_vimax(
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
            return video_paths

        except subprocess.TimeoutExpired:
            print("  [MPT] Timed out after 10 minutes")
            return []
        except Exception as exc:
            print(f"  [MPT] Error: {exc}")
            return []

    # ── Renderer: MagicHour.ai ────────────────────────────────────────────────
    def _run_magichour(self, scene_plan: dict, topic: str,
                        platform: str, duration_s: int) -> list[str]:
        """Render via MagicHour.ai multi-account renderer."""
        try:
            from magichour_renderer import MagicHourRenderer
            renderer = MagicHourRenderer()
            print(f"  [MAGICHOUR] Rendering via MagicHour.ai...")
            videos = renderer.render_scene_plan(
                scene_plan=scene_plan,
                topic=topic,
                platform=platform,
                duration_s=duration_s,
            )
            return videos
        except ImportError as exc:
            print(f"  [MAGICHOUR] Import error: {exc}")
            return []
        except Exception as exc:
            print(f"  [MAGICHOUR] Render error: {exc}")
            return []

    # ── Renderer: ViMax ────────────────────────────────────────────────────────
    def _run_vimax(self, scene_plan: dict, topic: str,
                    platform: str, duration_s: int) -> list[str]:
        """Render via HKUDS ViMax bridge."""
        try:
            from vimax_bridge import VimaxBridge
            bridge = VimaxBridge()
            print(f"  [ViMax] Rendering via HKUDS ViMax...")
            videos = bridge.render_from_scene_plan(
                scene_plan=scene_plan,
                topic=topic,
                platform=platform,
                duration=duration_s,
            )
            # Normalize to list if single path returned
            if isinstance(videos, str):
                videos = [videos]
            elif not isinstance(videos, list):
                videos = []
            if videos:
                print(f"  [ViMax] [OK] {len(videos)} video(s)")
            return videos
        except ImportError as exc:
            print(f"  [ViMax] Import error: {exc}")
            return []
        except Exception as exc:
            print(f"  [ViMax] Render error: {exc}")
            return []

    # ── Renderer: KiE.ai ───────────────────────────────────────────────────────
    def _run_kie_ai(self, script: str, topic: str,
                     platform: str, duration_s: int) -> list[str]:
        """Render via KiE.ai API (if key available)."""
        api_key = __import__('os').getenv("KIE_API_KEY", "")
        if not api_key:
            print(f"  [KiE] Skipped — KIE_API_KEY not set")
            return []
        try:
            import requests
            print(f"  [KiE] Rendering via KiE.ai...")
            # KiE API call — adapt to actual KiE endpoint
            resp = requests.post(
                "https://api.kie.ai/v1/videos",
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
                json={
                    "script": script[:3000],
                    "topic": topic,
                    "duration": min(duration_s, 120),
                    "aspect_ratio": "9:16" if platform in ("tiktok", "instagram_reel", "youtube_short") else "16:9",
                },
                timeout=300,
            )
            if resp.status_code == 200:
                data = resp.json()
                video_url = data.get("video_url", "")
                if video_url:
                    # Download video
                    video_resp = requests.get(video_url, timeout=120)
                    if video_resp.status_code == 200:
                        out_path = VIDEOS_DIR / f"kieai_{short_id()}.mp4"
                        with open(out_path, "wb") as f:
                            f.write(video_resp.content)
                        print(f"  [KiE] [OK] Video saved: {out_path}")
                        return [str(out_path)]
            print(f"  [KiE] API returned {resp.status_code}: {resp.text[:200]}")
            return []
        except Exception as exc:
            print(f"  [KiE] Error: {exc}")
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
            return {"hashtags": [], "formatted_caption": hook, "recommended_time": ""}
        except Exception as exc:
            print(f"  [OPTIMIZER] Error: {exc}")
            return {"hashtags": [], "formatted_caption": hook, "recommended_time": ""}

    # ── Step 10: Publishing Bridge ────────────────────────────────────────────
    def _publish_content(self, video_path: Optional[str], optimized: dict,
                          platform: str, schedule: Optional[str] = None) -> dict:
        """Publish content via PublishingBridge."""
        if platform not in WOOP_PLATFORMS:
            print(f"  Publishing not supported for {platform} via WoopSocial")
            return {"status": "unsupported_platform", "platform": platform}

        if self.dry_run_publish:
            print(f"  [DRY RUN] Would publish to {platform}")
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
            return {"status": "error", "error": str(exc)}
        except Exception as exc:
            print(f"  [PUBLISH] Error: {exc}")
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
            return {"logged": False, "error": str(exc)}
        except Exception as exc:
            print(f"  [ANALYTICS] Error: {exc}")
            return {"logged": False, "error": str(exc)}

    # ══════════════════════════════════════════════════════════════════════════
    # MULTI-PLATFORM & UTILITY
    # ══════════════════════════════════════════════════════════════════════════

    def run_multi_platform(self, topic: str, platforms: list, audience: str = "",
                           duration_s: int = 30, content_type: str = "educational",
                           generate_video: bool = True,
                           publish: bool = False) -> dict:
        """Run pipeline across multiple platforms sequentially."""
        results = {}
        for platform in platforms:
            print(f"\n{'#'*60}")
            print(f"# PLATFORM: {platform.upper()}")
            print(f"{'#'*60}")
            results[platform] = self.run(
                topic=topic, platform=platform, audience=audience,
                duration_s=duration_s, content_type=content_type,
                generate_video=generate_video, publish=publish,
            )
        return results

    def cleanup(self) -> dict:
        """Run the cleanup agent after pipeline execution."""
        print("\n" + "=" * 60)
        print("POST-PIPELINE CLEANUP")
        print("=" * 60)
        return self.cleanup_agent.run()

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
                        choices=["tiktok", "youtube_short", "instagram_reel", "pinterest"])
    parser.add_argument("--audience", default="", help="Target audience")
    parser.add_argument("--hook", default="", help="Custom hook (optional)")
    parser.add_argument("--duration", type=int, default=30, help="Video duration in seconds")
    parser.add_argument("--content-type", default="educational",
                        choices=["educational", "product", "awareness", "sales"])
    parser.add_argument("--script-only", action="store_true", help="Generate script only, no video")
    parser.add_argument("--publish", action="store_true", help="Publish after generation")
    parser.add_argument("--schedule", default="", help="ISO 8601 schedule for publishing")
    parser.add_argument("--dry-run-publish", action="store_true", help="Validate publish without sending")
    parser.add_argument("--multi-platform", nargs="*",
                        choices=["tiktok", "youtube_short", "instagram_reel", "pinterest"],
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
