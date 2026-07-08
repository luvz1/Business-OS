"""MagicHour Production Manager — Multi-Account Video Production Engine.

Orchestrates:
  - Account rotation for multi-segment renders
  - Auto-retry failed jobs on different accounts
  - Job queuing and parallel rendering
  - Scene continuity across segments
  - Render logs and reports
  - Credit tracking

Usage:
    manager = MagicHourProductionManager()
    result = manager.render(
        scene_plan=scene_plan,
        topic="Nervous System Regulation",
        platform="tiktok",
    )
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, short_id, safe

from .account_pool import AccountPool


# ── API Config ─────────────────────────────────────────────────────────────────
BASE_URL = "https://api.magichour.ai/v1"
TEXT_TO_VIDEO_URL = f"{BASE_URL}/text-to-video"
VIDEO_PROJECT_URL = f"{BASE_URL}/video-projects"

POLL_INTERVAL = 5        # seconds between status checks
POLL_TIMEOUT = 600       # max seconds to wait per job
SEGMENT_DURATION = 4     # seconds per segment
MAX_RETRIES = 3          # max retries across different accounts

# Platform segment config
PLATFORM_CONFIG = {
    "tiktok":          {"segments": 2, "accounts": ["1", "2"], "total_s": 8},
    "instagram_reel":  {"segments": 2, "accounts": ["3", "4"], "total_s": 8},
    "youtube_short":   {"segments": 3, "accounts": ["5", "6", "7"], "total_s": 12},
    "pinterest":       {"segments": 2, "accounts": ["1", "8"], "total_s": 8},
}

SEGMENT_LABELS = ["Segment-A", "Segment-B", "Segment-C"]


class MagicHourProductionManager:
    """Production manager for MagicHour.ai video rendering.

    Handles account rotation, job queuing, retry logic, and
    multi-segment assembly for all platforms.
    """

    def __init__(self):
        self.id = short_id()
        self.account_pool = AccountPool()
        self.render_log: list[dict] = []
        self._segment_jobs: list[dict] = []  # Current session's segment jobs

    # ── Public API ──────────────────────────────────────────────────────────

    def render(
        self,
        scene_plan: dict,
        topic: str,
        platform: str = "tiktok",
        duration_s: Optional[int] = None,
    ) -> dict:
        """Render a scene plan into segments and merge to final video.

        Args:
            scene_plan: Full scene plan from Creative Director.
            topic: Content topic.
            platform: Target platform.
            duration_s: Target duration (auto-calculated if omitted).

        Returns:
            Dict with 'video_path', 'segments', 'success', 'reports'.
        """
        config = PLATFORM_CONFIG.get(platform, PLATFORM_CONFIG["tiktok"])
        n_segments = config["segments"]
        total_s = duration_s or config["total_s"]
        seg_duration_s = total_s // n_segments

        scenes = scene_plan.get("scenes", [])
        if not scenes:
            print(f"[MAGICHOUR PM] No scenes in plan — using topic as prompt")
            scenes = [{"prompts": {"text_to_video": topic}}]

        print(f"\n[MAGICHOUR PM] {'='*60}")
        print(f"[MAGICHOUR PM] Rendering {platform} — {n_segments} segments × {seg_duration_s}s")
        print(f"[MAGICHOUR PM] {'='*60}")

        # Phase 1: Create all segment jobs
        self._segment_jobs = []
        accounts = config["accounts"][:n_segments]
        used_accounts: list[str] = []

        for i in range(n_segments):
            scene = scenes[i] if i < len(scenes) else scenes[-1]
            label = SEGMENT_LABELS[i] if i < len(SEGMENT_LABELS) else f"Segment-{chr(65+i)}"
            account_id = accounts[i]
            used_accounts.append(account_id)

            # Build the text-to-video prompt from the scene
            prompt = self._extract_prompt(scene, topic)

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
            self._segment_jobs.append(job)

        # Phase 2: Execute all segment jobs (sequential to avoid concurrent API issues)
        for job in self._segment_jobs:
            self._execute_job(job)

        # Phase 3: Collect results
        clip_paths = []
        for job in self._segment_jobs:
            if job["status"] == "complete":
                clip = job.get("clip_path")
                if clip and Path(clip).exists():
                    clip_paths.append(Path(clip))

        if not clip_paths:
            print(f"[MAGICHOUR PM] All segments failed — cannot produce video")
            return {
                "video_path": "",
                "segments": self._segment_jobs,
                "success": False,
                "reason": "all_segments_failed",
                "reports": self._generate_reports(),
            }

        # Phase 4: Merge segments and upscale
        output_name = f"magichour_{platform}_{short_id()}.mp4"
        final_path = self._merge_and_upscale(clip_paths, output_name)

        result = {
            "video_path": str(final_path) if final_path and final_path.exists() else "",
            "segments": self._segment_jobs,
            "success": final_path is not None and final_path.exists(),
            "platform": platform,
            "n_segments": n_segments,
            "accounts_used": used_accounts,
            "reports": self._generate_reports(),
            "render_id": self.id,
        }

        # Log
        self.render_log.append(result)

        return result

    # ── Job Execution ──────────────────────────────────────────────────────

    def _execute_job(self, job: dict):
        """Execute a single segment job with retry across accounts."""
        print(f"\n[MAGICHOUR PM] Job: {job['label']}")

        while job["retries"] < job["max_retries"]:
            # Get account (try preferred first, then rotate)
            exclude = [] if job["retries"] == 0 else [job["account_id"]]
            account = self.account_pool.next_healthy(
                preferred_account=job["account_id"],
                exclude=exclude,
            )
            if not account:
                print(f"  [ERROR] No healthy accounts available for {job['label']}")
                job["status"] = "failed"
                job["error"] = "no_healthy_accounts"
                return

            account_id = str(account.get("account", ""))
            token = account.get("api_token", "")
            job["account_id"] = account_id

            print(f"  Using Account {account_id} (attempt {job['retries'] + 1})")

            # Submit text-to-video
            pid = self._submit_job(token, job["prompt"], job["label"],
                                    job["duration_s"])
            if not pid:
                self.account_pool.record_usage(
                    account_id, success=False, status_code=0,
                    error="submission_failed"
                )
                job["retries"] += 1
                print(f"  Retrying with different account...")
                continue

            job["project_id"] = pid

            # Poll for completion
            result_data = self._poll_job(token, pid, job["label"])
            if not result_data or result_data.get("status") != "complete":
                error_msg = result_data.get("error", {}).get("message", "poll_failed") if result_data else "poll_failed"
                job["error"] = str(error_msg)[:200]
                status_code = result_data.get("http_status", 0) if result_data else 0
                self.account_pool.record_usage(
                    account_id, success=False, status_code=status_code,
                    error=job["error"]
                )
                job["retries"] += 1
                print(f"  Retrying with different account...")
                continue

            # Download
            clip = self._download_result(result_data, pid, job["label"])
            if clip and clip.exists():
                job["status"] = "complete"
                job["clip_path"] = str(clip)
                job["result"] = result_data

                # Estimate credits: 4s at 24fps = 96 credits
                credits = job["duration_s"] * 24  # rough estimate
                self.account_pool.record_usage(
                    account_id, credits_used=credits, success=True
                )
                print(f"  ✅ {job['label']} complete")
                return
            else:
                job["error"] = "download_failed"
                self.account_pool.record_usage(
                    account_id, success=False, status_code=0,
                    error="download_failed"
                )
                job["retries"] += 1
                print(f"  Download failed, retrying...")

        job["status"] = "failed"
        print(f"  ❌ {job['label']} — all retries exhausted")

    def _submit_job(self, token: str, prompt: str, label: str,
                     duration_s: int) -> str:
        """Submit a text-to-video job. Returns project id or empty string."""
        payload = {
            "name": f"{label} - {datetime.now(timezone.utc).strftime('%H:%M')}",
            "end_seconds": duration_s,
            "style": {"prompt": prompt},
            "aspect_ratio": "9:16",
            "fps": 24,
            "resolution": "480p",
            "model": "default",
        }

        try:
            resp = requests.post(
                TEXT_TO_VIDEO_URL,
                headers=self._headers(token),
                json=payload,
                timeout=30,
            )
        except requests.RequestException as e:
            print(f"  [API] Connection error: {e}")
            return ""

        if resp.status_code not in (200, 201):
            print(f"  [API] {resp.status_code}: {resp.text[:200]}")
            return ""

        data = resp.json()
        pid = data.get("id", "")
        print(f"  [API] ✅ submitted id={pid[:12]}...")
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
                    print(f"  [POLL] {label}: project not found (404)")
                    return {}
                time.sleep(POLL_INTERVAL)
                continue

            data = resp.json()
            status = data.get("status", "unknown")

            if status != last_status:
                print(f"  [POLL] {label}: {safe(status)}")
                last_status = status

            if status == "complete":
                return data

            if status in ("error", "canceled"):
                err = data.get("error") or {}
                print(f"  [ERROR] {label}: {err.get('message', 'unknown error')}")
                data["http_status"] = 500
                return data

            time.sleep(POLL_INTERVAL)

        print(f"  [ERROR] {label}: timed out after {POLL_TIMEOUT}s")
        return {"status": "timeout", "http_status": 504}

    def _download_result(self, result: dict, project_id: str, label: str) -> Path:
        """Download the clip from a completed job."""
        downloads = result.get("downloads") or []
        if not downloads:
            print(f"  [DL] {label}: no download URLs")
            return Path()

        url = downloads[0].get("url", "")
        if not url:
            print(f"  [DL] {label}: no URL in download entry")
            return Path()

        out = OUTPUT_DIR / "magichour" / f"{label}_{project_id[:8]}.mp4"
        out.parent.mkdir(parents=True, exist_ok=True)

        print(f"  [DL] {label}: downloading...")
        try:
            resp = requests.get(url, timeout=120, stream=True)
            if resp.status_code != 200:
                print(f"  [DL] HTTP {resp.status_code}")
                return Path()
        except requests.RequestException as e:
            print(f"  [DL] Error: {e}")
            return Path()

        with open(out, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        mb = out.stat().st_size / (1024 * 1024)
        print(f"  [DL] ✅ {out.name} ({mb:.1f} MB)")
        return out

    def _merge_and_upscale(self, clip_paths: list[Path], output_name: str) -> Optional[Path]:
        """Merge segments with FFmpeg concat demuxer and upscale to 720×1280."""
        final = OUTPUT_DIR / "magichour" / output_name
        final.parent.mkdir(parents=True, exist_ok=True)

        # Write concat list
        list_file = OUTPUT_DIR / "magichour" / "_concat_list.txt"
        list_file.write_text(
            "\n".join(f"file '{p.name}'" for p in clip_paths if p.exists()) + "\n"
        )

        print(f"  🎞️  Merging {len(clip_paths)} segment(s) + 720p upscale...")

        cmd = [
            "ffmpeg", "-y",
            "-f", "concat",
            "-safe", "0",
            "-i", str(list_file),
            "-vf",
            "scale=720:1280:force_original_aspect_ratio=decrease,"
            "pad=720:1280:(ow-iw)/2:(oh-ih)/2:color=black",
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-c:a", "aac",
            "-b:a", "128k",
            "-pix_fmt", "yuv420p",
            "-r", "30",
            str(final),
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        except subprocess.TimeoutExpired:
            print("  [ERROR] FFmpeg timed out")
            return final

        # Cleanup
        list_file.unlink(missing_ok=True)

        if result.returncode != 0:
            print(f"  [ERROR] FFmpeg merge failed:\n{result.stderr[:200]}")
            return final

        mb = final.stat().st_size / (1024 * 1024)
        print(f"  ✅ Merged video: {final.name} ({mb:.1f} MB)")
        return final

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
            lines.append(
                f"  {entry.get('platform', '?')}: "
                f"{'✅' if entry.get('success') else '❌'} "
                f"{entry.get('video_path', 'no video')[:60]}"
            )
        if not self.render_log:
            lines.append("  No renders completed.")
        return "\n".join(lines)
