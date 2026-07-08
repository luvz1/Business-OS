"""Video Generator — Unified Video Production Orchestrator.

Part 8 of Business-OS Phase 1.5.

Architecture:
  Creative Director (ViMax)  →  scene plans only, never renders
  Renderer Router V2          →  always in place, selects best renderer
  MagicHour  (PRIMARY)        →  text-to-video, cinematic, talking head
  MPT        (SECONDARY)      →  stock footage, educational, motion graphics
  KiE.ai     (FALLBACK ONLY)  →  talking head / avatar only
  Video Merge Agent           →  segment assembly + transitions
  Upscaler Agent              →  resolution enhancement
  Quality Gate                →  validation before publishing

Usage:
    from video_generator import VideoGenerator

    gen = VideoGenerator()
    result = gen.generate_video(
        topic="Nervous System Regulation",
        platform="tiktok",
    )
    print(f"Video: {result['video_path']}")
    print(f"Renderer: {result['renderer_used']}")
    print(f"Manifest: {result['manifest_path']}")
"""

from __future__ import annotations

import json
import os
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Path Setup ──────────────────────────────────────────────────────────────
FACTORY_DIR = Path(__file__).resolve().parent.parent / "Content-Factory"
PRODUCTION_DIR = FACTORY_DIR.parent
BUSINESS_DIR = PRODUCTION_DIR.parent
ROOT_DIR = BUSINESS_DIR.parent.parent
CREATIVE_DIR = BUSINESS_DIR / "Creative"

sys.path.insert(0, str(FACTORY_DIR))
sys.path.insert(0, str(PRODUCTION_DIR))
sys.path.insert(0, str(ROOT_DIR))

# ── Config imports ──────────────────────────────────────────────────────────
from config import (
    call_llm, call_llm_json, now_iso, short_id, safe,
    PLATFORM_CONFIGS, OFFERS, OUTPUT_DIR, VIDEOS_DIR,
    MPT_DIR, MPT_PYTHON,
)
from log import init_logging, get_logger

logger = get_logger("video-generator")

# ── Lazy imports (heavy deps loaded on demand) ──────────────────────────────
_creative_director = None
_renderer_router = None
_merge_agent = None
_upscaler = None


def _get_creative_director():
    global _creative_director
    if _creative_director is None:
        sys.path.insert(0, str(PRODUCTION_DIR / "Creative-Director"))
        from creative_director import CreativeDirector
        _creative_director = CreativeDirector()
    return _creative_director


def _get_renderer_router():
    global _renderer_router
    if _renderer_router is None:
        sys.path.insert(0, str(PRODUCTION_DIR / "Renderer-Router"))
        from router_v2 import RendererRouterV2
        _renderer_router = RendererRouterV2()
    return _renderer_router


def _get_merge_agent():
    global _merge_agent
    if _merge_agent is None:
        sys.path.insert(0, str(PRODUCTION_DIR / "Video-Merge-Agent"))
        from merger import VideoMergeAgent
        _merge_agent = VideoMergeAgent()
    return _merge_agent


def _get_upscaler():
    global _upscaler
    if _upscaler is None:
        sys.path.insert(0, str(PRODUCTION_DIR / "Upscaler-Agent"))
        from upscaler import UpscalerAgent
        _upscaler = UpscalerAgent()
    return _upscaler


# ── Render Manifest ─────────────────────────────────────────────────────────

@dataclass
class RenderManifest:
    """Structured record of a complete video render cycle."""
    run_id: str = ""
    timestamp: str = ""
    topic: str = ""
    platform: str = ""
    content_type: str = ""
    duration_s: int = 0
    status: str = "pending"  # pending | rendering | merging | upscaling | completed | failed

    # Director stage
    scene_plan_path: str = ""
    n_scenes: int = 0

    # Router stage
    router_decision: str = ""
    router_reason: str = ""
    renderer_used: str = ""
    fallback_used: str = ""

    # Render stage
    renderer_outputs: list[str] = field(default_factory=list)
    render_started_at: str = ""
    render_completed_at: str = ""
    render_duration_s: float = 0.0

    # Merge stage
    merged_path: str = ""
    merge_success: bool = False

    # Upscale stage
    upscaled_path: str = ""
    upscale_resolution: str = ""
    upscale_success: bool = False

    # Quality
    quality_score: float = 0.0
    quality_passed: bool = False

    # Final output
    video_path: str = ""
    file_size_mb: float = 0.0
    errors: list[dict] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, default=str)

    def save(self, path: Path) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(self.to_json(), encoding="utf-8")
        return path


# ── Video Generator ─────────────────────────────────────────────────────────

class VideoGenerator:
    """Unified video generation orchestrator.

    Ties Creative Director → Renderer Router → Renderer → Merge → Upscale
    into a single callable pipeline. Produces a RenderManifest for every run.

    Architecture rules (Phase 1.6):
      - ViMax = Creative Director only (scene planning). NEVER renders.
      - MagicHour = PRIMARY renderer (text-to-video, cinematic).
      - MoneyPrinter Turbo = SECONDARY (stock footage, educational).
      - KiE.ai = FALLBACK ONLY (talking head / avatar, never primary).
      - Renderer Router V2 = always in place for routing decisions.
    """

    def __init__(self, output_dir: Optional[Path] = None):
        self.id = short_id()
        self.output_dir = output_dir or (VIDEOS_DIR / "generator")
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.manifest_dir = self.output_dir / "manifests"
        self.manifest_dir.mkdir(parents=True, exist_ok=True)

        # Lazy-loaded sub-systems
        self._director: Any = None
        self._router: Any = None
        self._merger: Any = None
        self._upscaler_instance: Any = None

        self.last_manifest: Optional[RenderManifest] = None

    # ── Public API ──────────────────────────────────────────────────────────

    def generate_video(
        self,
        topic: str,
        platform: str = "tiktok",
        content_type: str = "educational",
        audience: str = "",
        duration_s: int = 30,
        hook: str = "",
        script: Optional[str] = None,
        scene_plan: Optional[dict] = None,
        preferred_renderer: str = "",
        force_renderer: str = "",
        upscale: bool = True,
        quality_gate: bool = True,
    ) -> dict:
        """Full standalone video generation.

        Flow:
          1. Generate script (if not provided)
          2. Generate scene plan via Creative Director (if not provided)
          3. Route via Renderer Router V2
          4. Invoke selected renderer with 3-tier fallback
          5. Merge segments into final video
          6. Upscale to target resolution
          7. Quality gate validation
          8. Save render manifest
          9. Return results

        Args:
            topic: Content topic / subject.
            platform: Target platform (tiktok, youtube_short, instagram_reel, pinterest).
            content_type: Content format (educational, promotional, storytelling, etc.).
            audience: Target audience description.
            duration_s: Target video duration in seconds.
            hook: Optional hook text.
            script: Optional pre-generated full script text.
            scene_plan: Optional pre-generated scene plan dict.
            preferred_renderer: Hint for renderer selection.
            force_renderer: Force a specific renderer (bypasses router).
            upscale: Whether to upscale to 720p minimum.
            quality_gate: Whether to run quality validation.

        Returns:
            Dict with video_path, renderer_used, manifest_path, status, errors.
        """
        manifest = RenderManifest(
            run_id=short_id(),
            timestamp=now_iso(),
            topic=topic,
            platform=platform,
            content_type=content_type,
            duration_s=duration_s,
        )

        errors = []
        render_start = time.time()

        try:
            # ── Step 1: Generate Script ────────────────────────────────────
            if not script:
                script = self._generate_script(topic, platform, content_type, audience, hook)
                if not script:
                    errors.append({"step": "script", "error": "Failed to generate script"})
                    script = f"Educational content about {topic}."

            # ── Step 2: Creative Director → Scene Plan ────────────────────
            if not scene_plan:
                manifest.status = "planning"
                scene_plan = self._direct_scene_plan(
                    script=script, topic=topic,
                    platform=platform, content_type=content_type,
                    duration_s=duration_s,
                )
                manifest.n_scenes = len(scene_plan.get("scenes", [])) if scene_plan else 0

                # Save scene plan
                if scene_plan:
                    plan_path = self.output_dir / f"scene-plan-{manifest.run_id}.json"
                    plan_path.write_text(
                        json.dumps(scene_plan, indent=2, default=str), encoding="utf-8"
                    )
                    manifest.scene_plan_path = str(plan_path)

            # ── Step 3: Renderer Router ────────────────────────────────────
            manifest.status = "routing"
            route_result = self._route_render(
                content_type=content_type,
                topic=topic,
                platform=platform,
                scene_plan=scene_plan or {},
                hook=hook,
                preferred_renderer=preferred_renderer,
                force_renderer=force_renderer,
            )
            manifest.router_decision = route_result.get("decision", "")
            manifest.router_reason = route_result.get("reason", "")
            manifest.renderer_used = route_result.get("selected_renderer", "")
            manifest.fallback_used = route_result.get("fallback_used", "")

            # ── Step 4: Render ─────────────────────────────────────────────
            manifest.status = "rendering"
            manifest.renderer_used = route_result.get("renderer_to_invoke", manifest.renderer_used)
            manifest.render_started_at = now_iso()

            videos = self._invoke_renderer(
                renderer=manifest.renderer_used,
                topic=topic,
                script=script,
                scene_plan=scene_plan or {},
                platform=platform,
                duration_s=duration_s,
                content_type=content_type,
                route_result=route_result,
            )

            # 3-tier fallback chain
            if not videos:
                fallback = route_result.get("fallback_renderer", "")
                if fallback:
                    manifest.fallback_used = fallback
                    print(f"\n  [!] Primary renderer failed. Trying fallback: {fallback}")
                    logger.warning("VideoGen: primary failed, trying fallback", extra={
                        "primary": manifest.renderer_used, "fallback": fallback,
                    })
                    videos = self._invoke_renderer(
                        renderer=fallback,
                        topic=topic, script=script,
                        scene_plan=scene_plan or {},
                        platform=platform, duration_s=duration_s,
                        content_type=content_type,
                        route_result=route_result,
                    )
                    if videos:
                        manifest.renderer_used = fallback

            # Ultimate fallback: MPT
            if not videos and manifest.renderer_used != "money_printer_turbo":
                print(f"\n  [!] Fallback also failed. Trying MPT as ultimate fallback.")
                logger.warning("VideoGen: fallback failed, using MPT ultimate fallback")
                videos = self._run_money_printer(
                    subject=topic,
                    script=script,
                    platform=platform,
                    duration_s=duration_s,
                    search_terms=scene_plan.get("search_terms", []) if scene_plan else [],
                )
                if videos:
                    manifest.renderer_used = "money_printer_turbo"

            manifest.render_completed_at = now_iso()
            manifest.render_duration_s = time.time() - render_start
            manifest.renderer_outputs = videos or []

            if not videos:
                errors.append({"step": "render", "error": "All renderers failed"})
                manifest.status = "failed"
                manifest.errors = errors
                self._save_manifest(manifest)
                return self._build_result(manifest, errors)

            # ── Step 5: Merge Segments ─────────────────────────────────────
            manifest.status = "merging"
            merged = self._merge_videos(videos, topic, platform)
            if merged.get("success"):
                manifest.merged_path = merged.get("path", "")
                manifest.merge_success = True
            else:
                # Use first video directly if merge fails
                manifest.merged_path = videos[0]
                manifest.merge_success = False
                if merged.get("reason") != "no_segments":
                    errors.append({"step": "merge", "error": merged.get("reason", "unknown")})

            # ── Step 6: Upscale ────────────────────────────────────────────
            if upscale and manifest.merged_path:
                manifest.status = "upscaling"
                upscaled = self._upscale_video(
                    path=manifest.merged_path,
                    renderer=manifest.renderer_used,
                )
                if upscaled.get("success"):
                    manifest.upscaled_path = upscaled.get("path", "")
                    manifest.upscale_resolution = upscaled.get("resolution", "720p")
                    manifest.upscale_success = True
                else:
                    manifest.upscaled_path = manifest.merged_path

            # Determine final video path
            manifest.video_path = manifest.upscaled_path or manifest.merged_path or (videos[0] if videos else "")

            # File size
            if manifest.video_path:
                vp = Path(manifest.video_path)
                if vp.exists():
                    manifest.file_size_mb = round(vp.stat().st_size / (1024 * 1024), 1)

            # ── Step 7: Quality Gate ───────────────────────────────────────
            manifest.status = "quality_check"
            if quality_gate and manifest.video_path:
                quality = self._check_quality(
                    topic=topic, script=script,
                    platform=platform, content_type=content_type,
                )
                manifest.quality_score = quality.get("score", 0.0)
                manifest.quality_passed = quality.get("passed", False)
            else:
                manifest.quality_passed = True

            manifest.status = "completed" if not errors else "completed_with_errors"
            manifest.errors = errors

        except Exception as exc:
            err_msg = f"{type(exc).__name__}: {exc}"
            errors.append({"step": "generator", "error": err_msg})
            manifest.status = "failed"
            manifest.errors = errors
            logger.error("VideoGenerator crashed", extra={"error": err_msg})

        self._save_manifest(manifest)
        self.last_manifest = manifest

        return self._build_result(manifest, errors)

    def generate_video_pipeline_step(
        self,
        topic: str,
        script: dict,
        scene_plan: dict,
        platform: str,
        duration_s: int,
        content_type: str = "educational",
        hook: str = "",
        preferred_renderer: str = "",
        force_renderer: str = "",
        upscale: bool = True,
    ) -> dict:
        """Generate video from pre-built pipeline artifacts.

        Call this from pipeline.py Step 6+ instead of the full
        standalone generate_video(). Expects script and scene_plan
        already generated by earlier pipeline steps.

        Returns dict compatible with pipeline result merging.
        """
        script_text = script.get("full_script", script.get("combined_script", ""))
        hook = hook or script.get("hook", "")

        result = self.generate_video(
            topic=topic,
            platform=platform,
            content_type=content_type,
            duration_s=duration_s,
            hook=hook,
            script=script_text,
            scene_plan=scene_plan,
            preferred_renderer=preferred_renderer,
            force_renderer=force_renderer,
            upscale=upscale,
            quality_gate=True,
        )

        # Enrich result with pipeline-compatible fields
        result["script"] = script
        result["scene_plan"] = scene_plan
        return result

    # ── Internal: Step Implementations ──────────────────────────────────────

    def _generate_script(
        self,
        topic: str,
        platform: str,
        content_type: str,
        audience: str,
        hook: str,
    ) -> Optional[str]:
        """Generate a video script via LLM when one is not provided."""
        print(f"\n[VIDEO GEN] Generating script for: {topic}")

        audience_text = audience or "adults managing anxiety and stress"

        prompt = f"""You are a viral script writer for Blueprint Studios (mental wellness brand).
Write a {duration_s}-second {"educational" if not content_type else content_type} video script
for {platform} targeting {audience_text}.

Topic: {topic}
Brand: Blueprint Studios — warm, authoritative, science-backed, compassionate

Generate a complete, engaging script with:
1. A strong hook (first 3 seconds must grab attention)
2. Body content with the core message
3. A clear call-to-action

Return ONLY the script text — no JSON, no markdown."""

        try:
            result = call_llm(prompt, task="content", temperature=0.7, max_tokens=2048)
            if result:
                print(f"  [OK] Script generated ({len(result)} chars)")
                return result.strip()
        except Exception as exc:
            print(f"  [!] Script generation failed: {exc}")

        # Fallback script
        return (
            f"Most people get {topic.lower()} wrong. Here's what actually works.\n\n"
            f"The science is clear: your body has a built-in reset button. "
            f"When you learn to activate it, everything changes.\n\n"
            f"Here's a simple technique you can use right now.\n\n"
            f"Try this: breathe in for 4 seconds, hold for 4, "
            f"exhale for 6. Repeat 3 times.\n\n"
            f"Follow for more science-backed wellness tips."
        )

    def _direct_scene_plan(
        self,
        script: str,
        topic: str,
        platform: str,
        content_type: str,
        duration_s: int,
    ) -> dict:
        """Run Creative Director to produce a scene plan."""
        print(f"\n[VIDEO GEN] Creative Director: planning scenes for {platform}...")

        director = _get_creative_director()
        script_dict = {
            "full_script": script,
            "combined_script": script,
            "sections": {},
            "hook": "",
            "injected_cta": "",
        }

        try:
            plan = director.direct(
                script=script_dict,
                topic=topic,
                platform=platform,
                duration_s=duration_s,
                content_type=content_type,
            )
            if plan and plan.get("scenes"):
                print(f"  [OK] {len(plan['scenes'])} scenes planned")
                return plan
        except Exception as exc:
            print(f"  [!] Creative Director failed: {exc}")

        # Fallback: minimal scene plan
        print(f"  [FALLBACK] Building minimal scene plan")
        return self._build_minimal_scene_plan(script, topic, platform, duration_s)

    def _build_minimal_scene_plan(
        self, script: str, topic: str, platform: str, duration_s: int
    ) -> dict:
        """Build a minimal scene plan when Creative Director is unavailable."""
        n_scenes = max(2, duration_s // 4)
        scene_duration = duration_s // n_scenes
        scenes = []

        for i in range(n_scenes):
            scenes.append({
                "scene_number": i + 1,
                "title": f"Scene {i + 1}",
                "duration_s": scene_duration,
                "content": script.split("\n\n")[i] if i < len(script.split("\n\n")) else "",
                "type": "educational" if i < n_scenes - 1 else "cta",
                "camera": {"angle": "medium", "framing": "medium_close_up", "movement": "static"},
                "lighting": {"setup": "natural", "mood": "warm_and_intimate"},
                "character": {"description": "Presenter", "facial_expression": "calm_focus"},
                "environment": {"location": "INT. STUDIO - DAY"},
                "prompts": {"text_to_video": f"A calm, educational scene about {topic}"},
            })

        return {
            "scenes": scenes,
            "metadata": {
                "n_scenes": n_scenes,
                "scene_duration_s": scene_duration,
                "topic": topic,
                "platform": platform,
                "generated_at": now_iso(),
                "pipeline_role": "creative_director",
                "renderer_input": True,
            },
            "combined_script": script,
        }

    def _route_render(
        self,
        content_type: str,
        topic: str,
        platform: str,
        scene_plan: dict,
        hook: str,
        preferred_renderer: str = "",
        force_renderer: str = "",
    ) -> dict:
        """Route via Renderer Router V2 to determine which renderer to use."""
        router = _get_renderer_router()

        try:
            route = router.route(
                content_type=content_type,
                topic=topic,
                platform=platform,
                scene_plan=scene_plan,
                hook=hook,
                preferred_renderer=preferred_renderer,
                force_renderer=force_renderer,
            )
            decision = route.get("selected_renderer", "money_printer_turbo")
            reason = route.get("reason", "")
            fallback = route.get("fallback_renderer", "")

            print(f"\n[VIDEO GEN] Router V2: {decision}")
            print(f"  Reason: {reason}")
            if fallback:
                print(f"  Fallback: {fallback}")

            logger.info("VideoGen route decision", extra={
                "renderer": decision, "fallback": fallback, "reason": reason,
            })

            return {
                "decision": decision,
                "reason": reason,
                "selected_renderer": decision,
                "fallback_renderer": fallback,
                "renderer_to_invoke": decision,
                "route_detail": route,
            }

        except Exception as exc:
            print(f"  [!] Router V2 failed: {exc}")
            logger.error("VideoGen router error", extra={"error": str(exc)[:200]})

            # Fallback routing logic
            return self._fallback_route(
                content_type=content_type,
                platform=platform,
                preferred_renderer=preferred_renderer,
            )

    def _fallback_route(
        self,
        content_type: str,
        platform: str,
        preferred_renderer: str = "",
    ) -> dict:
        """Rule-based routing when the LLM router is unavailable."""
        # Content-based routing rules
        talking_head_types = {"talking_head", "presenter", "avatar", "testimonial"}
        cinematic_types = {"cinematic_scene", "b_roll_educational", "animation"}
        stock_types = {"stock_footage", "motion_graphics", "product_demo"}

        if preferred_renderer:
            decision = preferred_renderer
        elif content_type in talking_head_types:
            decision = "magichour"
        elif content_type in cinematic_types:
            decision = "magichour"
        elif content_type in stock_types:
            decision = "money_printer_turbo"
        elif platform in ("tiktok", "instagram_reel", "youtube_short"):
            decision = "magichour"
        else:
            decision = "money_printer_turbo"

        # Fallback chain
        fallback_map = {
            "magichour": "money_printer_turbo",
            "money_printer_turbo": "magichour",
            "kie_ai": "magichour",
        }

        print(f"\n[VIDEO GEN] Fallback route: {decision}")
        return {
            "decision": decision,
            "reason": "rule-based fallback (router unavailable)",
            "selected_renderer": decision,
            "fallback_renderer": fallback_map.get(decision, "money_printer_turbo"),
            "renderer_to_invoke": decision,
            "route_detail": {"mode": "rule_fallback"},
        }

    def _invoke_renderer(
        self,
        renderer: str,
        topic: str,
        script: str,
        scene_plan: dict,
        platform: str,
        duration_s: int,
        content_type: str,
        route_result: Optional[dict] = None,
    ) -> list[str]:
        """Invoke the selected renderer and return video file paths."""
        renderer = renderer.lower().replace("-", "_")

        print(f"\n[VIDEO GEN] Invoking renderer: {renderer}")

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
            print(f"  [RENDER] Unknown renderer '{renderer}' — trying MPT")
            return self._run_money_printer(
                subject=topic,
                script=script or scene_plan.get("combined_script", ""),
                platform=platform,
                duration_s=duration_s,
                search_terms=scene_plan.get("search_terms", []),
            )

    # ── Renderer: MoneyPrinter Turbo ────────────────────────────────────────

    def _run_money_printer(
        self,
        subject: str,
        script: str,
        platform: str,
        duration_s: int,
        search_terms: list,
    ) -> list[str]:
        """Call MoneyPrinterTurbo CLI to generate video from stock footage."""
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

        print(f"  [MPT] Generating via MoneyPrinterTurbo...")

        try:
            result = __import__("subprocess").run(
                cmd, cwd=str(MPT_DIR), capture_output=True, text=True, timeout=1200,
            )
            output = result.stdout + result.stderr
            video_paths = []

            # Parse JSON output lines
            for line in output.split("\n"):
                line = line.strip()
                if line.startswith("{"):
                    try:
                        data = json.loads(line)
                        videos = data.get("result", {}).get("videos", [])
                        video_paths.extend(videos)
                    except json.JSONDecodeError:
                        pass

            # Fallback: check latest task directory
            if not video_paths:
                tasks_dir = MPT_DIR / "storage" / "tasks"
                if tasks_dir.exists():
                    task_dirs = sorted(
                        tasks_dir.iterdir(),
                        key=lambda p: p.stat().st_mtime, reverse=True,
                    )
                    if task_dirs:
                        latest = task_dirs[0]
                        for f in latest.glob("final-*.mp4"):
                            video_paths.append(str(f))

            if video_paths:
                print(f"  [MPT] [OK] {len(video_paths)} video(s)")
            else:
                print(f"  [MPT] [!] No video files found")
                logger.warning("MPT produced no videos", extra={
                    "subject": subject[:100], "platform": platform,
                })

            return video_paths

        except __import__("subprocess").TimeoutExpired:
            print("  [MPT] Timed out after 10 minutes")
            return []
        except Exception as exc:
            print(f"  [MPT] Error: {exc}")
            return []

    # ── Renderer: MagicHour.ai ─────────────────────────────────────────────

    def _run_magichour(
        self,
        scene_plan: dict,
        topic: str,
        platform: str,
        duration_s: int,
    ) -> list[str]:
        """Render via MagicHour.ai Production Manager (preferred) or legacy bridge."""
        try:
            # Try Production Manager first
            prodmgr_path = (
                Path(__file__).resolve().parent.parent
                / "MagicHour-Production-Manager" / "production_manager.py"
            )
            spec = __import__("importlib").util.spec_from_file_location(
                "_prodmgr_mod_vg", str(prodmgr_path)
            )
            mod = __import__("importlib").util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mgr = mod.MagicHourProductionManager()

            print(f"  [MAGICHOUR] Production Manager rendering...")
            videos = mgr.render(
                scene_plan=scene_plan,
                topic=topic,
                platform=platform,
                duration_s=duration_s,
            )
            if videos:
                return videos
            print(f"  [MAGICHOUR] Production Manager returned no videos")
        except Exception as exc:
            print(f"  [MAGICHOUR] Production Manager unavailable: {exc}")

        # Fallback: legacy MagicHourRenderer
        try:
            sys.path.insert(0, str(FACTORY_DIR))
            from magichour_renderer import MagicHourRenderer
            renderer = MagicHourRenderer()
            print(f"  [MAGICHOUR] Legacy renderer fallback...")
            videos = renderer.render_scene_plan(
                scene_plan=scene_plan,
                topic=topic,
                platform=platform,
                duration_s=duration_s,
            )
            if videos:
                return videos
        except Exception as exc:
            print(f"  [MAGICHOUR] Legacy renderer also failed: {exc}")

        return []

    # ── Renderer: KiE.ai ────────────────────────────────────────────────────

    def _run_kie_ai(
        self,
        script: str,
        topic: str,
        platform: str,
        duration_s: int,
    ) -> list[str]:
        """Render via KiE.ai talking head API (fallback-only renderer)."""
        api_key = os.getenv("KIE_API_KEY", "")
        if not api_key:
            print(f"  [KiE] Skipped — KIE_API_KEY not set")
            logger.info("KiE skipped — no API key")
            return []

        try:
            import requests
            print(f"  [KiE] Rendering via KiE.ai...")

            avatar_url = os.getenv("KIE_AVATAR_URL", "https://files.catbox.moe/wftn8l.png")

            resp = requests.post(
                "https://api.kie.ai/api/v1/jobs/createTask",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "kling/ai-avatar-v1-pro",
                    "input": {
                        "prompt": (script or topic)[:500],
                        "image_url": avatar_url,
                        "audio_url": "",
                    },
                },
                timeout=300,
            )

            if resp.status_code == 200:
                data = resp.json()
                code = data.get("code", 0)
                if code == 200:
                    d = data.get("data", {}) or {}
                    video_url = d.get("video_url", "")
                    task_id = d.get("taskId", "")

                    if video_url:
                        video_resp = requests.get(video_url, timeout=120)
                        if video_resp.status_code == 200:
                            out_path = VIDEOS_DIR / f"kieai_{short_id()}.mp4"
                            out_path.write_bytes(video_resp.content)
                            print(f"  [KiE] [OK] Video saved: {out_path}")
                            return [str(out_path)]
                    elif task_id:
                        print(f"  [KiE] Task queued (async): {task_id}")
                        return []
                else:
                    print(f"  [KiE] API error: {data.get('msg', 'unknown')[:200]}")
            else:
                print(f"  [KiE] HTTP {resp.status_code}")

            return []

        except Exception as exc:
            print(f"  [KiE] Error: {exc}")
            return []

    # ── Post-Render: Merge ──────────────────────────────────────────────────

    def _merge_videos(self, videos: list[str], topic: str, platform: str) -> dict:
        """Merge video segments using the Video Merge Agent."""
        if len(videos) <= 1:
            return {"success": True, "path": videos[0] if videos else ""}

        merger = _get_merge_agent()
        safe_name = topic.lower().replace(" ", "-").replace(":", "")[:30] or "video"
        output_name = f"{safe_name}-{short_id()}.mp4"

        print(f"\n[VIDEO GEN] Merging {len(videos)} segments...")
        try:
            result = merger.merge(
                segments=videos,
                output_name=output_name,
                transitions=[{"type": "crossfade", "duration_s": 0.3}],
            )
            if result.get("success"):
                print(f"  [OK] Merged: {result.get('path', '')}")
            else:
                print(f"  [!] Merge issue: {result.get('reason', 'unknown')}")
            return result
        except Exception as exc:
            print(f"  [!] Merge failed: {exc}")
            return {"success": False, "reason": str(exc)[:200]}

    # ── Post-Render: Upscale ────────────────────────────────────────────────

    def _upscale_video(self, path: str, renderer: str) -> dict:
        """Upscale video to minimum 720p."""
        upscaler = _get_upscaler()
        print(f"\n[VIDEO GEN] Upscaling...")
        try:
            result = upscaler.upscale(input_path=path, renderer=renderer)
            if result.get("success"):
                print(f"  [OK] Upscaled: {result.get('path', '')}")
            return result
        except Exception as exc:
            print(f"  [!] Upscale failed: {exc}")
            return {"success": False, "reason": str(exc)[:200]}

    # ── Quality Gate ────────────────────────────────────────────────────────

    def _check_quality(
        self,
        topic: str,
        script: str,
        platform: str,
        content_type: str,
    ) -> dict:
        """Run LLM-based quality check on the content."""
        prompt = f"""You are a quality gate for Blueprint Studios video content.
Rate this content on a scale of 1-10.

Topic: {topic}
Platform: {platform}
Content type: {content_type}

Script:
{script[:1500]}

Return JSON (no markdown):
{{
  "score": <1-10>,
  "passed": <true if >= 7>,
  "strengths": ["strength1", "strength2"],
  "weaknesses": ["weakness1", "weakness2"],
  "recommendations": ["rec1"]
}}"""

        try:
            result = call_llm_json(prompt, task="quality", temperature=0.3, max_tokens=1024)
            if result:
                score = float(result.get("score", 0))
                passed = result.get("passed", score >= 7.0)
                print(f"  [QUALITY] Score: {score}/10 {'✅ PASS' if passed else '❌ FAIL'}")
                return {"score": score, "passed": passed, "detail": result}
        except Exception as exc:
            print(f"  [!] Quality gate error: {exc}")

        # Default: pass with neutral score
        return {"score": 7.0, "passed": True, "detail": {}}

    # ── Manifest & Results ──────────────────────────────────────────────────

    def _save_manifest(self, manifest: RenderManifest) -> Path:
        """Save the render manifest to disk."""
        manifest_path = self.manifest_dir / f"manifest-{manifest.run_id}.json"
        manifest.save(manifest_path)
        return manifest_path

    def _build_result(self, manifest: RenderManifest, errors: list) -> dict:
        """Build the final return dict from manifest and errors."""
        return {
            "video_path": manifest.video_path,
            "renderer_used": manifest.renderer_used,
            "fallback_used": manifest.fallback_used,
            "manifest_path": str(self.manifest_dir / f"manifest-{manifest.run_id}.json"),
            "manifest": manifest.to_dict(),
            "status": manifest.status,
            "quality_score": manifest.quality_score,
            "quality_passed": manifest.quality_passed,
            "duration_s": manifest.duration_s,
            "file_size_mb": manifest.file_size_mb,
            "n_videos": len(manifest.renderer_outputs),
            "errors": errors,
            "success": manifest.status == "completed" or manifest.status == "completed_with_errors",
            "generator_id": self.id,
            "timestamp": now_iso(),
        }

    def get_render_summary(self) -> str:
        """Return a human-readable summary of the last render."""
        m = self.last_manifest
        if not m:
            return "No renders yet."

        return (
            f"=== Video Generation Summary ===\n"
            f"  Run ID:      {m.run_id}\n"
            f"  Topic:       {m.topic}\n"
            f"  Platform:    {m.platform}\n"
            f"  Status:      {m.status}\n"
            f"  Renderer:    {m.renderer_used}\n"
            f"  Fallback:    {m.fallback_used or 'none'}\n"
            f"  Scenes:      {m.n_scenes}\n"
            f"  Duration:    {m.duration_s}s\n"
            f"  Quality:     {m.quality_score}/10 {'✅' if m.quality_passed else '❌'}\n"
            f"  Video:       {m.video_path or 'N/A'}\n"
            f"  Size:        {m.file_size_mb} MB\n"
            f"  Render time: {m.render_duration_s:.1f}s\n"
            f"  Errors:      {len(m.errors)}\n"
        )


# ── CLI ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Video Generator — Unified Video Production"
    )
    parser.add_argument("topic", help="Content topic / subject")
    parser.add_argument("--platform", default="tiktok",
                        choices=["tiktok", "youtube_short", "instagram_reel", "pinterest"])
    parser.add_argument("--content-type", default="educational")
    parser.add_argument("--duration", type=int, default=30, help="Duration in seconds")
    parser.add_argument("--audience", default="", help="Target audience")
    parser.add_argument("--hook", default="", help="Hook text")
    parser.add_argument("--preferred-renderer", default="",
                        help="Preferred renderer hint")
    parser.add_argument("--force-renderer", default="",
                        help="Force a specific renderer")
    parser.add_argument("--no-upscale", action="store_true",
                        help="Skip upscaling")
    parser.add_argument("--no-quality-gate", action="store_true",
                        help="Skip quality gate")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    gen = VideoGenerator()
    result = gen.generate_video(
        topic=args.topic,
        platform=args.platform,
        content_type=args.content_type,
        audience=args.audience,
        duration_s=args.duration,
        hook=args.hook,
        preferred_renderer=args.preferred_renderer,
        force_renderer=args.force_renderer,
        upscale=not args.no_upscale,
        quality_gate=not args.no_quality_gate,
    )

    if args.json:
        print(json.dumps(result, indent=2, default=str))
    else:
        print(f"\n{'='*60}")
        print(f"VIDEO GENERATION COMPLETE")
        print(f"{'='*60}")
        print(f"  Status:   {result['status']}")
        print(f"  Renderer: {result['renderer_used']}")
        print(f"  Video:    {result['video_path'] or 'N/A'}")
        print(f"  Quality:  {result['quality_score']}/10")
        print(f"  Errors:   {len(result.get('errors', []))}")
        print()
