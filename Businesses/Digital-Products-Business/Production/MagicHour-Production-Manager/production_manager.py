"""MagicHour Production Manager — Multi-Account Video Production Engine.

Orchestrates:
  - Account rotation for multi-segment renders
  - Auto-retry failed jobs on different accounts (parallel execution)
  - Job queuing and concurrent rendering via ThreadPoolExecutor
  - Scene continuity across segments
  - Render logs and reports
  - Credit tracking

Part 13 upgrade:
  - Import platform rotation config from api_rotation.py (single source of truth)
  - Parallel segment execution via ThreadPoolExecutor
  - dispatch_id for Decision Engine traceability
  - Quality tracking integration
  - Structured logging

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
from concurrent.futures import ThreadPoolExecutor, as_completed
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
# Part 13: Import config from api_rotation (single source of truth)
from .api_rotation import PLATFORM_ROTATION, SEGMENT_LABELS

logger = get_logger("magichour")


# ── API Config ─────────────────────────────────────────────────────────────────
BASE_URL = "https://api.magichour.ai/v1"
TEXT_TO_VIDEO_URL = f"{BASE_URL}/text-to-video"
VIDEO_PROJECT_URL = f"{BASE_URL}/video-projects"

POLL_INTERVAL = 5        # seconds between status checks
POLL_TIMEOUT = 600       # max seconds to wait per job
SEGMENT_DURATION = 4     # default seconds per segment
MAX_RETRIES = 3          # max retries across different accounts

# Part 13: Concurrency — max parallel segment renders
MAX_WORKERS = 4


class MagicHourProductionManager:
    """Production manager for MagicHour.ai video rendering.

    Handles account rotation, job queuing, retry logic, and
    multi-segment assembly for all platforms.

    Part 13: Now runs segments in parallel, accepts dispatch_id,
    and creates quality records post-render.
    """

    def __init__(self):
        self.id = short_id()
        self.account_pool = AccountPool()
        self.render_log: list[dict] = []
        self._segment_jobs: list[dict] = []  # Current session's segment jobs
        self._last_dispatch_id: Optional[str] = None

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
        """Render a scene plan into segments and merge to final video.

        Args:
            scene_plan: Full scene plan from Creative Director.
            topic: Content topic.
            platform: Target platform.
            duration_s: Target duration (auto-calculated if omitted).
            dispatch_id: Optional Decision Engine dispatch ID for audit trail.
            quality_tracker: Optional DecisionQualityTracker for scoring.

        Returns:
            Dict with 'video_path', 'segments', 'success', 'reports'.
        """
        if dispatch_id:
            self._last_dispatch_id = dispatch_id

        # Part 13: Use canonical config from api_rotation.py
        config = PLATFORM_ROTATION.get(platform, PLATFORM_ROTATION["tiktok"])
        n_segments = config["segments"]
        total_s = duration_s or config["total_s"]
        seg_duration_s = total_s // n_segments

        scenes = scene_plan.get("scenes", [])
        if not scenes:
            logger.warning("No scenes in plan — using topic as prompt",
                           extra={"topic": topic})
            scenes = [{"prompts": {"text_to_video": topic}}]

        logger.info("Rendering started",
                     extra={"platform": platform, "segments": n_segments,
                            "seg_duration": seg_duration_s, "dispatch_id": dispatch_id})

        # Phase 1: Create all segment jobs
        self._segment_jobs = self._build_jobs(scenes, platform, n_segments,
                                               seg_duration_s)

        # Phase 2: Execute all segment jobs IN PARALLEL (Part 13)
        self._execute_all_jobs()

        # Phase 3: Collect results
        clip_paths = []
        for job in self._segment_jobs:
            if job["status"] == "complete":
                clip = job.get("clip_path")
                if clip and Path(clip).exists():
                    clip_paths.append(Path(clip))

        if not clip_paths:
            logger.error("All segments failed — cannot produce video",
                         extra={"platform": platform, "n_segments": n_segments})
            result = {
                "video_path": "",
                "segments": self._segment_jobs,
                "success": False,
                "reason": "all_segments_failed",
                "reports": self._generate_reports(),
                "dispatch_id": dispatch_id,
                "platform": platform,
                "n_segments": n_segments,
                "accounts_used": [],
                "render_id": self.id,
            }
        else:
            # Phase 4: Merge segments and upscale
            output_name = f"magichour_{platform}_{short_id()}.mp4"
            final_path = self._merge_and_upscale(clip_paths, output_name)

            result = {
                "video_path": str(final_path) if final_path and final_path.exists() else "",
                "segments": self._segment_jobs,
                "success": final_path is not None and final_path.exists(),
                "platform": platform,
                "n_segments": n_segments,
                "accounts_used": list(set(
                    j["account_id"] for j in self._segment_jobs if j.get("account_id")
                )),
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

        # Part 13: Create quality record (always — even on failure)
        self._record_quality(result, quality_tracker, dispatch_id)

        return result

    # ── Job Building ────────────────────────────────────────────────────────

    def _build_jobs(self, scenes: list, platform: str, n_segments: int,
                     seg_duration_s: int) -> list[dict]:
        """Build segment job definitions from the scene plan."""
        jobs = []

        # Use canonical account config from api_rotation.py
        config = PLATFORM_ROTATION.get(platform, PLATFORM_ROTATION["tiktok"])
        accounts = config["accounts"][:n_segments]

        for i in range(n_segments):
            scene = scenes[i] if i < len(scenes) else scenes[-1]
            label = SEGMENT_LABELS[i] if i < len(SEGMENT_LABELS) else f"Segment-{chr(65 + i)}"
            account_id = accounts[i]

            prompt = self._extract_prompt(scene, topic="")

            job = {
                "segment_index": i,
                "label": label,
                "account_id": account_id,
                "prompt": prompt,
                "duration_s": seg_duration_s,
                "retries": 0,
                "max_retries": MAX_RETRIES,
                "status": "pending",
                "project_id": "",
                "result": {},
                "error": "",
            }
            jobs.append(job)

        return jobs

    def _execute_all_jobs(self):
        """Execute all segment jobs IN PARALLEL using ThreadPoolExecutor.

        Part 13: Was previously sequential (one-at-a-time). Now runs
        all segments concurrently up to MAX_WORKERS.
        """
        if not self._segment_jobs:
            return

        logger.info("Executing segments in parallel",
                     extra={"count": len(self._segment_jobs), "max_workers": MAX_WORKERS})

        with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            future_map = {
                executor.submit(self._execute_job, job): job
                for job in self._segment_jobs
            }

            for future in as_completed(future_map):
                job = future_map[future]
                try:
                    future.result()
                except Exception as e:
                    logger.error("Unhandled segment exception",
                                 extra={"label": job["label"], "error": str(e)})
                    job["status"] = "failed"
                    job["error"] = f"unhandled_exception: {str(e)[:200]}"

    # ── Job Execution ──────────────────────────────────────────────────────

    def _execute_job(self, job: dict):
        """Execute a single segment job with retry across accounts."""
        logger.debug("Executing segment", extra={"label": job["label"],
                      "account": job["account_id"]})

        while job["retries"] < job["max_retries"]:
            # Get account (try preferred first, then rotate)
            exclude = [] if job["retries"] == 0 else [job["account_id"]]
            account = self.account_pool.next_healthy(
                preferred_account=job["account_id"],
                exclude=exclude,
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
                self.account_pool.record_usage(
                    account_id, success=False, status_code=0,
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
                self.account_pool.record_usage(
                    account_id, success=False, status_code=status_code,
                    error=job["error"]
                )
                job["retries"] += 1
                continue

            # Download
            clip = self._download_result(result_data, pid, job["label"])
            if clip and clip.exists():
                job["status"] = "complete"
                job["clip_path"] = str(clip)
                job["result"] = result_data

                credits = job["duration_s"] * 24  # rough estimate
                self.account_pool.record_usage(
                    account_id, credits_used=credits, success=True
                )
                logger.debug("Segment complete",
                              extra={"label": job["label"], "account": account_id})
                return
            else:
                job["error"] = "download_failed"
                self.account_pool.record_usage(
                    account_id, success=False, status_code=0,
                    error="download_failed"
                )
                job["retries"] += 1

        job["status"] = "failed"
        logger.error("Segment failed — all retries exhausted",
                      extra={"label": job["label"]})

    def _submit_job(self, token: str, prompt: str, label: str,
                     duration_s: int) -> str:
        """Submit a text-to-video job. Returns project id or empty string."""
        # ── Per-account 4-second clip generation (410p ltx2.3) ──
        # Each account generates 4s. The merge step concatenates N clips,
        # upscales to 720p via FFmpeg, and outputs at 30fps.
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

    def _merge_and_upscale(self, clip_paths: list[Path], output_name: str) -> Optional[Path]:
        """Merge segments with FFmpeg concat demuxer and upscale to 720×1280.

        Each segment is 4s (410p, ltx2.3) from separate accounts. This method:
          1. Concatenates all clips frame-accurately (one continuous stream)
          2. Upscales to 720p (720×1280 vertical) with black-bar padding
          3. Re-encodes at consistent settings so output looks like 1 video, not 2–3 stitched clips
        """
        final = OUTPUT_DIR / "magichour" / output_name
        final.parent.mkdir(parents=True, exist_ok=True)

        # Write concat list with ABSOLUTE paths so FFmpeg finds clips regardless of CWD
        list_file = OUTPUT_DIR / "magichour" / "_concat_list.txt"
        list_file.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in clip_paths if p.exists()) + "\n"
        )

        logger.info("Merging segments", extra={"count": len(clip_paths), "output": output_name})

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(list_file),
            "-vf",
            "scale=720:1280:force_original_aspect_ratio=decrease,"
            "pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=black",
            "-c:v", "libx264",
            "-preset", "slow",       # better quality for merged output
            "-crf", "18",
            "-c:a", "aac",
            "-b:a", "128k",
            "-pix_fmt", "yuv420p",
            "-r", "30",
            "-colorspace", "bt709",  # consistent color across all segments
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

        # Cleanup
        list_file.unlink(missing_ok=True)

        if result.returncode != 0:
            logger.error("FFmpeg failed", extra={"stderr": result.stderr[-300:]})
            return final

        mb = final.stat().st_size / (1024 * 1024)
        logger.info("Merge complete", extra={"name": final.name, "mb": f"{mb:.1f}"})
        return final

    # ── Quality Tracking (Part 13) ──────────────────────────────────────────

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
        return {
            "render_id": self.id,
            "timestamp": now_iso(),
            "total_jobs": len(self._segment_jobs),
            "completed": sum(1 for j in self._segment_jobs if j["status"] == "complete"),
            "failed": sum(1 for j in self._segment_jobs if j["status"] == "failed"),
            "jobs": [
                {
                    "label": j["label"],
                    "account": j["account_id"],
                    "status": j["status"],
                    "retries": j["retries"],
                    "error": j.get("error", ""),
                }
                for j in self._segment_jobs
            ],
            "account_health": self.account_pool.get_health_report(),
        }

    def _build_rotation_report(self) -> dict:
        return {
            "timestamp": now_iso(),
            "rotation_sequence": [
                {
                    "segment_index": j["segment_index"],
                    "label": j["label"],
                    "account_id": j["account_id"],
                    "status": j["status"],
                }
                for j in self._segment_jobs
            ],
            "total_accounts_used": len(set(j["account_id"] for j in self._segment_jobs)),
        }

    def _build_credit_report(self) -> dict:
        total_credits = sum(
            self.account_pool.state.get(j["account_id"], {}).get("total_credits_used", 0)
            for j in self._segment_jobs
        )
        return {
            "timestamp": now_iso(),
            "estimated_credits_consumed": total_credits,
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
