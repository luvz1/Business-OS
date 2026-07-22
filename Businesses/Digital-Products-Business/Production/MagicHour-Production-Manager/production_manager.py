"""MagicHour Production Manager — Single-Segment Video Production Engine.

Phase 1.9+ re-architecture:
  - Single-segment, single-account per render (no parallel segments)
  - Single account runs until credits exhausted, THEN fallback chain
  - 410p ltx2.3 render → FFmpeg upscale to 720p
  - New durations: tiktok 7s, instagram_reel 7s, youtube_short 10s
  - Retry logic across accounts on failure/exhaustion

Usage:
    manager = MagicHourProductionManager()
    result = manager.render(
        scene_plan=scene_plan,
        topic="Nervous System Regulation",
        platform="tiktok",
        dispatch_id="DSP-2026-07-08-ABCD1234",
    )
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

import requests

# Resolve config from Content-Factory
_FACTORY_DIR = Path(__file__).resolve().parent.parent / "Content-Factory"
sys.path.insert(0, str(_FACTORY_DIR))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))

from config import OUTPUT_DIR, now_iso, short_id, safe, get_logger

from .account_pool import AccountPool
from .api_rotation import PLATFORM_ROTATION, SEGMENT_LABELS, PlatformPoolManager

logger = get_logger("magichour")


# ── API Config ─────────────────────────────────────────────────────────────────
BASE_URL = "https://api.magichour.ai/v1"
TEXT_TO_VIDEO_URL = f"{BASE_URL}/text-to-video"
VIDEO_PROJECT_URL = f"{BASE_URL}/video-projects"

POLL_INTERVAL = 5        # seconds between status checks
POLL_TIMEOUT = 600       # max seconds to wait per job
MAX_RETRIES = 3          # max retries across different accounts


class MagicHourProductionManager:
    """Production manager for MagicHour.ai video rendering.

    Handles account rotation, job queuing, retry logic, and
    single-segment render + upscale for all platforms.

    Phase 1.9+: Single account per render (no parallel segments).
    Single account runs until credits exhausted, then fallback chain.
    """

    def __init__(self):
        self.id = short_id()
        self.account_pool = AccountPool()
        self.platform_pool = PlatformPoolManager(self.account_pool)
        self.render_log: list[dict] = []
        self._current_job: dict = {}  # Current session's single job
        self._last_dispatch_id: Optional[str] = None
        self._render_mode: str = "magichour"  # "magichour" or "moneyprinter"

    @property
    def last_dispatch_id(self) -> Optional[str]:
        return self._last_dispatch_id

    # ── Public API ──────────────────────────────────────────────────────────

    def render(
        self,
        scene_plan: dict,
        topic: str,
        platform: str = "tiktok",
        duration_s: Optional[int] = None,
        dispatch_id: str = "",
        quality_tracker: Any = None,
    ) -> dict:
        """Render a single-segment video from a scene plan.

        Phase 1.9+: Single segment, single account, straight render.
        No parallel execution, no multi-segment merge.

        Args:
            scene_plan: Full scene plan from Creative Director.
            topic: Content topic.
            platform: Target platform.
            duration_s: Target duration (from config if omitted).
            dispatch_id: Optional Decision Engine dispatch ID for audit trail.
            quality_tracker: Optional DecisionQualityTracker for scoring.

        Returns:
            Dict with 'video_path', 'video_download_path', 'success', 'reports'.
        """
        if dispatch_id:
            self._last_dispatch_id = dispatch_id

        # Use canonical config from api_rotation.py
        config = PLATFORM_ROTATION.get(platform, PLATFORM_ROTATION["tiktok"])
        total_s = duration_s or config["total_s"]
        pool_name = config.get("pool_name", platform.replace("_reel", "").replace("_v2", ""))
        render_mode = config.get("render_mode", "magichour")
        self._render_mode = render_mode

        scenes = scene_plan.get("scenes", [])
        if not scenes:
            logger.warning("No scenes in plan — using topic as prompt",
                           extra={"topic": topic})
            scenes = [{"prompts": {"text_to_video": topic}}]

        logger.info("Rendering started",
                     extra={"platform": platform, "duration_s": total_s,
                            "render_mode": render_mode, "dispatch_id": dispatch_id})

        # Route to V2 renderer for MoneyPrinter Turbo (YouTube V2)
        if render_mode == "moneyprinter" and platform == "youtube_v2":
            return self._render_v2(scene_plan, topic, total_s, config, pool_name, dispatch_id, quality_tracker)

        # Phase 1: Build single job
        prompt = self._extract_prompt(scenes[0], topic)

        # Get account from platform pool
        account = self.platform_pool.get_account(pool_name)
        account_id = str(account.get("account", "")) if account else str(config["accounts"][0])

        self._current_job = {
            "segment_index": 0,
            "label": "Video",
            "account_id": account_id,
            "prompt": prompt,
            "duration_s": total_s,
            "retries": 0,
            "max_retries": MAX_RETRIES,
            "status": "pending",
            "project_id": "",
            "downloaded_path": "",
            "result": {},
            "error": "",
        }

        # Phase 2: Execute the single job with retry across accounts
        self._execute_job(self._current_job, platform, pool_name)

        # Phase 3: Collect result
        clip_path = Path(self._current_job.get("downloaded_path", ""))
        job_complete = (
            self._current_job["status"] == "complete"
            and clip_path.exists()
        )

        if not job_complete:
            logger.error("Render failed — no video produced",
                         extra={"platform": platform})
            result = {
                "video_path": "",
                "video_download_path": "",
                "job": self._current_job,
                "success": False,
                "reason": "render_failed",
                "reports": self._generate_reports(),
                "dispatch_id": dispatch_id,
                "platform": platform,
                "account_used": self._current_job.get("account_id", ""),
                "render_id": self.id,
            }
        else:
            # Phase 4: Upscale single clip to 720p (no concat merge needed)
            output_name = f"magichour_{platform}_{short_id()}.mp4"
            final_path = self._upscale_video(clip_path, output_name)

            result = {
                "video_path": str(final_path) if final_path and final_path.exists() else "",
                "video_download_path": str(clip_path) if clip_path.exists() else "",
                "job": self._current_job,
                "success": final_path is not None and final_path.exists(),
                "platform": platform,
                "duration_s": total_s,
                "account_used": self._current_job.get("account_id", ""),
                "reports": self._generate_reports(),
                "render_id": self.id,
                "dispatch_id": dispatch_id,
            }

        # Log
        self.render_log.append(result)
        status = "OK" if result["success"] else "FAIL"
        logger.info(f"Render complete {status}",
                     extra={"platform": platform, "success": result["success"],
                            "video_path": result["video_path"][:60],
                            "dispatch_id": dispatch_id})

        # Create quality record (always — even on failure)
        self._record_quality(result, quality_tracker, dispatch_id)

        return result

    # ── Job Execution ──────────────────────────────────────────────────────

    def _execute_job(self, job: dict, platform: str = "tiktok", pool_name: str = "tiktok"):
        """Execute a single video job with retry across accounts.

        Args:
            job: Job dict with prompt, duration, retry state.
            platform: Target platform key.
            pool_name: Platform pool name for rotation tracking.
        """
        logger.debug("Executing render", extra={"label": job["label"],
                      "account": job["account_id"], "pool": pool_name})

        while job["retries"] < job["max_retries"]:
            # Get account (try preferred first, then rotate)
            exclude = [] if job["retries"] == 0 else [job["account_id"]]
            account = self.platform_pool.get_account(pool_name) if job["retries"] > 0 else (
                self.account_pool.next_healthy(
                    preferred_account=job["account_id"],
                    exclude=exclude,
                )
            )
            if not account:
                logger.error("No healthy accounts",
                              extra={"label": job["label"]})
                job["status"] = "failed"
                job["error"] = "no_healthy_accounts"
                return

            account_id = str(account.get("account", ""))
            token = account.get("api_token", "")
            job["account_id"] = account_id

            # Submit text-to-video
            pid = self._submit_job(token, job["prompt"], job["label"],
                                    job["duration_s"])
            if not pid:
                self.platform_pool.record_usage(
                    pool_name, account_id, success=False, status_code=0,
                    error="submission_failed"
                )
                job["retries"] += 1
                continue

            job["project_id"] = pid

            # Poll for completion
            result_data = self._poll_job(token, pid, job["label"])
            if not result_data or result_data.get("status") != "complete":
                error_msg = (
                    result_data.get("error", {}).get("message", "poll_failed")
                    if result_data else "poll_failed"
                )
                job["error"] = str(error_msg)[:200]
                status_code = result_data.get("http_status", 0) if result_data else 0
                self.platform_pool.record_usage(
                    pool_name, account_id, success=False, status_code=status_code,
                    error=job["error"]
                )
                job["retries"] += 1
                continue

            # Download
            clip = self._download_result(result_data, pid, job["label"])
            if clip and clip.exists():
                job["status"] = "complete"
                job["downloaded_path"] = str(clip)
                job["result"] = result_data

                credits = job["duration_s"] * 24  # rough estimate
                self.platform_pool.record_usage(
                    pool_name, account_id, credits_used=credits, success=True
                )
                logger.debug("Render complete",
                              extra={"label": job["label"], "account": account_id})
                return
            else:
                job["error"] = "download_failed"
                self.platform_pool.record_usage(
                    pool_name, account_id, success=False, status_code=0,
                    error="download_failed"
                )
                job["retries"] += 1

        job["status"] = "failed"
        logger.error("Render failed — all retries exhausted",
                      extra={"label": job["label"]})

    def _submit_job(self, token: str, prompt: str, label: str,
                     duration_s: int) -> str:
        """Submit a text-to-video job. Returns project id or empty string."""
        payload = {
            "name": f"{label} - {datetime.now(timezone.utc).strftime('%H:%M')}",
            "end_seconds": duration_s,
            "style": {"prompt": prompt},
            "aspect_ratio": "9:16",
            "fps": 24,
            "resolution": "410p",
            "model": "ltx2.3",
        }

        try:
            resp = requests.post(
                TEXT_TO_VIDEO_URL,
                headers=self._headers(token),
                json=payload,
                timeout=30,
            )
        except requests.RequestException as e:
            logger.error("API connection error", extra={"error": str(e)})
            return ""

        if resp.status_code not in (200, 201):
            logger.error("API submission failed",
                          extra={"status": resp.status_code, "text": resp.text[:200]})
            return ""

        data = resp.json()
        pid = data.get("id", "")
        logger.debug("Job submitted", extra={"id": pid[:12], "label": label})
        return pid

    def _poll_job(self, token: str, project_id: str, label: str) -> dict:
        """Poll GET /v1/video-projects/{id} until complete or error."""
        url = f"{VIDEO_PROJECT_URL}/{project_id}"
        deadline = time.monotonic() + POLL_TIMEOUT
        last_status = None

        while time.monotonic() < deadline:
            try:
                resp = requests.get(url, headers=self._headers(token), timeout=30)
            except requests.RequestException:
                time.sleep(POLL_INTERVAL)
                continue

            if resp.status_code != 200:
                if resp.status_code == 404:
                    logger.warning("Project not found",
                                    extra={"label": label, "project_id": project_id[:12]})
                    return {}
                time.sleep(POLL_INTERVAL)
                continue

            data = resp.json()
            status = data.get("status", "unknown")

            if status != last_status:
                logger.debug("Poll status", extra={"label": label, "status": status})
                last_status = status

            if status == "complete":
                return data

            if status in ("error", "canceled"):
                err = data.get("error") or {}
                logger.error("Poll error", extra={"label": label,
                              "error": err.get("message", "unknown")})
                data["http_status"] = 500
                return data

            time.sleep(POLL_INTERVAL)

        logger.error("Poll timeout", extra={"label": label, "timeout": POLL_TIMEOUT})
        return {"status": "timeout", "http_status": 504}

    def _download_result(self, result: dict, project_id: str, label: str) -> Path:
        """Download the clip from a completed job."""
        downloads = result.get("downloads") or []
        if not downloads:
            logger.warning("No download URLs", extra={"label": label})
            return Path()

        url = downloads[0].get("url", "")
        if not url:
            logger.warning("No URL in download entry", extra={"label": label})
            return Path()

        out = OUTPUT_DIR / "magichour" / f"{label}_{project_id[:8]}.mp4"
        out.parent.mkdir(parents=True, exist_ok=True)

        try:
            resp = requests.get(url, timeout=120, stream=True)
            if resp.status_code != 200:
                logger.error("Download HTTP error",
                              extra={"status": resp.status_code})
                return Path()
        except requests.RequestException as e:
            logger.error("Download error", extra={"error": str(e)})
            return Path()

        with open(out, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        mb = out.stat().st_size / (1024 * 1024)
        logger.debug("Downloaded clip", extra={"name": out.name, "mb": f"{mb:.1f}"})
        return out

    def _upscale_video(self, clip_path: Path, output_name: str) -> Optional[Path]:
        """Upscale a single clip from 410p to 720p (720×1280).

        Phase 1.9+: Single clip upscale — no concat merge needed.
        Uses FFmpeg scale with black-bar padding for consistent output.
        """
        final = OUTPUT_DIR / "magichour" / output_name
        final.parent.mkdir(parents=True, exist_ok=True)

        logger.info("Upscaling video", extra={"input": clip_path.name, "output": output_name})

        cmd = [
            "ffmpeg", "-y",
            "-i", str(clip_path),
            "-vf",
            "scale=720:1280:force_original_aspect_ratio=decrease,"
            "pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=black",
            "-c:v", "libx264",
            "-preset", "slow",
            "-crf", "18",
            "-c:a", "aac",
            "-b:a", "128k",
            "-pix_fmt", "yuv420p",
            "-r", "30",
            "-colorspace", "bt709",
            "-color_primaries", "bt709",
            "-color_trc", "bt709",
            "-movflags", "+faststart",
            str(final),
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            logger.error("FFmpeg timed out")
            return final

        if result.returncode != 0:
            logger.error("FFmpeg failed", extra={"stderr": result.stderr[-300:]})
            return final

        mb = final.stat().st_size / (1024 * 1024)
        logger.info("Upscale complete", extra={"name": final.name, "mb": f"{mb:.1f}"})
        return final

    # ── V2 Renderer: MoneyPrinter Turbo (YouTube V2, 20s, 16:9, 720p native) ──

    def _render_v2(
        self,
        scene_plan: dict,
        topic: str,
        total_s: int,
        config: dict,
        pool_name: str,
        dispatch_id: str = "",
        quality_tracker: Any = None,
    ) -> dict:
        """Render a YouTube V2 educational video via MoneyPrinter Turbo.

        20s duration, 16:9 landscape, 720p native (no upscale needed).
        Uses the YouTube pool (accounts 8-11).

        Args:
            scene_plan: Scene plan from Creative Director.
            topic: Content topic.
            total_s: Total duration (20s default).
            config: Platform rotation config for youtube_v2.
            pool_name: Platform pool name ("youtube").
            dispatch_id: Decision Engine dispatch ID for audit.
            quality_tracker: Optional DecisionQualityTracker.

        Returns:
            Dict with video_path, success, reports.
        """
        if dispatch_id:
            self._last_dispatch_id = dispatch_id

        scenes = scene_plan.get("scenes", [])
        prompt = self._extract_prompt(scenes[0], topic) if scenes else topic

        # Get account from YouTube pool
        account = self.platform_pool.get_account(pool_name)
        account_id = str(account.get("account", "")) if account else str(config["accounts"][0])
        token = self.account_pool.get_token(account_id)

        logger.info("V2 render started",
                     extra={"platform": "youtube_v2", "duration_s": total_s,
                            "account": account_id, "dispatch_id": dispatch_id})

        # MoneyPrinter Turbo API endpoint (separate from MagicHour V1)
        aspect_ratio = config.get("aspect_ratio", "16:9")
        resolution = config.get("resolution", "720p")

        # Build job
        job = {
            "segment_index": 0,
            "label": "Educational Video",
            "account_id": account_id,
            "prompt": prompt,
            "duration_s": total_s,
            "retries": 0,
            "max_retries": MAX_RETRIES,
            "status": "pending",
            "project_id": "",
            "downloaded_path": "",
            "result": {},
            "error": "",
        }
        self._current_job = job

        # Submit to V2 API (MoneyPrinter Turbo)
        v2_url = "https://api.magichour.ai/v1/video-projects"
        payload = {
            "name": f"Educational - {datetime.now(timezone.utc).strftime('%H:%M')}",
            "end_seconds": total_s,
            "style": {"prompt": prompt},
            "aspect_ratio": aspect_ratio,
            "fps": 24,
            "resolution": resolution,
            "model": "moneyprinter-turbo",
        }

        try:
            resp = requests.post(
                v2_url,
                headers=self._headers(token),
                json=payload,
                timeout=30,
            )
        except requests.RequestException as e:
            logger.error("V2 API connection error", extra={"error": str(e)})
            return self._v2_fail_result(job, topic, total_s, pool_name, account_id,
                                        f"api_error: {e}", dispatch_id)

        if resp.status_code not in (200, 201):
            logger.error("V2 API submission failed",
                          extra={"status": resp.status_code, "text": resp.text[:200]})
            self.platform_pool.record_usage(
                pool_name, account_id, success=False,
                status_code=resp.status_code, error=resp.text[:200],
            )
            return self._v2_fail_result(job, topic, total_s, pool_name, account_id,
                                        f"submission_failed: {resp.status_code}", dispatch_id)

        data = resp.json()
        pid = data.get("id", "")
        job["project_id"] = pid

        # Poll for completion
        result_data = self._poll_job(token, pid, "V2 Educational")
        if not result_data or result_data.get("status") != "complete":
            error = (result_data.get("error", {}).get("message", "poll_failed")
                     if result_data else "poll_failed")
            logger.error("V2 render poll failed", extra={"error": error})
            self.platform_pool.record_usage(
                pool_name, account_id, success=False, error=str(error),
            )
            return self._v2_fail_result(job, topic, total_s, pool_name, account_id,
                                        f"poll_failed: {error}", dispatch_id)

        # Download the result
        clip = self._download_result(result_data, pid, "V2_Educational")
        if not clip or not clip.exists():
            self.platform_pool.record_usage(
                pool_name, account_id, success=False, error="download_failed",
            )
            return self._v2_fail_result(job, topic, total_s, pool_name, account_id,
                                        "download_failed", dispatch_id)

        # V2 renders at native 720p — no upscale needed, just rename
        output_name = f"moneyprinter_youtube_{short_id()}.mp4"
        final_path = OUTPUT_DIR / "magichour" / output_name
        final_path.parent.mkdir(parents=True, exist_ok=True)

        import shutil
        shutil.copy2(str(clip), str(final_path))

        credits = total_s * 24
        self.platform_pool.record_usage(
            pool_name, account_id, credits_used=credits, success=True,
        )

        job["status"] = "complete"
        job["downloaded_path"] = str(clip)

        result = {
            "video_path": str(final_path) if final_path.exists() else "",
            "video_download_path": str(clip) if clip.exists() else "",
            "job": job,
            "success": final_path.exists(),
            "platform": "youtube_v2",
            "duration_s": total_s,
            "account_used": account_id,
            "reports": self._generate_reports(),
            "render_id": self.id,
            "dispatch_id": dispatch_id,
            "render_mode": "moneyprinter",
        }

        self.render_log.append(result)
        logger.info("V2 render complete OK",
                     extra={"video": result["video_path"][:60], "dispatch_id": dispatch_id})
        self._record_quality(result, quality_tracker, dispatch_id)
        return result

    def _v2_fail_result(
        self, job: dict, topic: str, total_s: int,
        pool_name: str, account_id: str, reason: str, dispatch_id: str,
    ) -> dict:
        """Build a failure result for V2 renders."""
        job["status"] = "failed"
        job["error"] = reason
        result = {
            "video_path": "",
            "video_download_path": "",
            "job": job,
            "success": False,
            "reason": reason,
            "reports": self._generate_reports(),
            "dispatch_id": dispatch_id,
            "platform": "youtube_v2",
            "account_used": account_id,
            "render_id": self.id,
            "render_mode": "moneyprinter",
        }
        self.render_log.append(result)
        logger.error("V2 render failed", extra={"reason": reason, "dispatch_id": dispatch_id})
        return result

    # ── Quality Tracking ────────────────────────────────────────────────────

    def _record_quality(self, result: dict, quality_tracker: Any,
                         dispatch_id: str):
        """Create a quality record post-render if tracker available."""
        if not quality_tracker or not dispatch_id:
            return
        try:
            quality_tracker.score_dispatch(dispatch_id)
            logger.debug("Quality record created", extra={"dispatch_id": dispatch_id})
        except Exception as e:
            logger.warning("Quality scoring failed", extra={"error": str(e)})

    # ── Helpers ────────────────────────────────────────────────────────────

    @staticmethod
    def _extract_prompt(scene: dict, topic: str) -> str:
        """Extract the best available prompt from a scene."""
        prompts = scene.get("prompts", {})
        if prompts.get("text_to_video"):
            return prompts["text_to_video"]
        if prompts.get("image_to_video"):
            return prompts["image_to_video"]

        # Fallback: build from scene fields
        parts = []
        if scene.get("dialogue"):
            parts.append(scene["dialogue"][:120])
        if scene.get("scene_objective"):
            parts.append(scene["scene_objective"][:120])
        env = scene.get("environment", {})
        if env.get("location"):
            parts.append(f"Location: {env['location']}")
        if scene.get("mood"):
            parts.append(f"Mood: {scene['mood']}")

        return ". ".join(parts) if parts else f"A cinematic scene about {topic}"

    @staticmethod
    def _headers(token: str) -> dict:
        return {
            "Authorization": f"Bearer {token}",
            "accept": "application/json",
            "content-type": "application/json",
        }

    # ── Reports ────────────────────────────────────────────────────────────

    def _generate_reports(self) -> dict:
        """Generate all production reports for this session."""
        return {
            "magic_hour_report": self._build_magic_hour_report(),
            "api_rotation_report": self._build_rotation_report(),
            "credit_usage_report": self._build_credit_report(),
        }

    def _build_magic_hour_report(self) -> dict:
        job = self._current_job
        return {
            "render_id": self.id,
            "timestamp": now_iso(),
            "total_jobs": 1,
            "completed": 1 if job.get("status") == "complete" else 0,
            "failed": 1 if job.get("status") == "failed" else 0,
            "jobs": [
                {
                    "label": job.get("label"),
                    "account": job.get("account_id"),
                    "status": job.get("status"),
                    "retries": job.get("retries", 0),
                    "error": job.get("error", ""),
                }
            ],
            "account_health": self.account_pool.get_health_report(),
        }

    def _build_rotation_report(self) -> dict:
        job = self._current_job
        return {
            "timestamp": now_iso(),
            "rotation_sequence": [
                {
                    "segment_index": 0,
                    "label": job.get("label"),
                    "account_id": job.get("account_id"),
                    "status": job.get("status"),
                }
            ],
            "total_accounts_used": 1 if job.get("account_id") else 0,
        }

    def _build_credit_report(self) -> dict:
        job = self._current_job
        account_state = self.account_pool.state.get(job.get("account_id", ""), {})
        return {
            "timestamp": now_iso(),
            "estimated_credits_consumed": account_state.get("total_credits_used", 0),
            "per_account": {
                aid: {
                    "credits": s.get("total_credits_used", 0),
                    "calls": s.get("total_calls", 0),
                    "exhausted": s.get("exhausted", False),
                }
                for aid, s in self.account_pool.state.items()
                if s.get("total_calls", 0) > 0
            },
        }

    def get_session_summary(self) -> str:
        """Return a human-readable summary of all renders in this session."""
        lines = ["=== MagicHour Production Manager ==="]
        for entry in self.render_log:
            icon = "OK" if entry.get("success") else "FAIL"
            lines.append(
                f"  {entry.get('platform', '?'):20s} {icon} "
                f"{entry.get('video_path', 'no video')[:60]}"
            )
        if not self.render_log:
            lines.append("  No renders completed.")
        return "\n".join(lines)
