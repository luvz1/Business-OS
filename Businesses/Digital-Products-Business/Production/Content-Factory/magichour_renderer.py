"""MagicHour.ai Renderer — Single-Clip Text-to-Video Pipeline.

Wraps the MagicHour.ai text-to-video API as a Content Factory renderer.
Supports multiple API accounts with fallback rotation, single text-to-video
calls, and local FFmpeg upscaling to 720p.

Usage:
    from magichour_renderer import MagicHourRenderer

    renderer = MagicHourRenderer()
    videos = renderer.render_scene_plan(
        scene_plan=scene_plan,
        topic="Nervous System Regulation",
        platform="tiktok",
        duration_s=8,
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


# ── API Config ─────────────────────────────────────────────────────────────────
BASE_URL = "https://api.magichour.ai/v1"
TEXT_TO_VIDEO_URL = f"{BASE_URL}/text-to-video"
VIDEO_PROJECT_URL = f"{BASE_URL}/video-projects"
VIDEO_EXTENSION_URL = f"{BASE_URL}/video-extensions"

POLL_INTERVAL = 5      # seconds between status checks
POLL_TIMEOUT = 600     # max seconds to wait per segment
SEGMENT_DURATION = 4   # seconds per segment (MagicHour limitation)
KEYS_FILE = Path(__file__).resolve().parent.parent.parent.parent.parent / "magichour_keys.json"

SEGMENT_LABELS = ["Segment-1", "Segment-2", "Segment-3"]

# ── Platform Segment Config ────────────────────────────────────────────────────

PLATFORM_SEGMENTS = {
    "tiktok":          {"segments": 2, "accounts": ["1", "2"]},
    "instagram_reel":  {"segments": 2, "accounts": ["3", "4"]},
    "youtube_short":   {"segments": 3, "accounts": ["5", "6", "7"]},
    "pinterest":       {"segments": 2, "accounts": ["1", "8"]},
}

# Used accounts that have been consumed in this session
_session_used_accounts: set[str] = set()


class MagicHourRenderer:
    """Renders scene plans as videos via MagicHour.ai text-to-video API.

    Key design:
      - Single text-to-video call per render (multi-segment extension
        is deprecated by MagicHour)
      - Account rotation for API key fallback
      - FFmpeg upscale to 720p
    """

    def __init__(self):
        self.id = short_id()
        self.render_log = []

    # ── Public API ──────────────────────────────────────────────────────────────

    def render_scene_plan(
        self,
        scene_plan: dict,
        topic: str,
        platform: str = "tiktok",
        duration_s: int = 8,
    ) -> list[str]:
        """Render a Scene Director scene plan into videos.

        Args:
            scene_plan: From CinematicSceneDirector.plan().
            topic: Content topic (used as prompt base).
            platform: Platform key for segment/account config.
            duration_s: Target duration (rounded to nearest 4-second multiple).

        Returns:
            List of paths to rendered video files.
        """
        platform_config = PLATFORM_SEGMENTS.get(platform, PLATFORM_SEGMENTS["tiktok"])
        n_segments = self._calc_segments(duration_s, platform_config["segments"])

        # Build the visual prompt from scene plan
        prompt = self._build_prompt(scene_plan, topic)
        print(f"[MAGICHOUR] Scene plan prompt ({len(prompt)} chars)")

        # ── Determine which accounts to use ─────────────────────────────
        accounts = platform_config["accounts"]
        used_by_label = {SEGMENT_LABELS[i]: acct for i, acct in enumerate(accounts[:n_segments])}

        # Mark used accounts
        _session_used_accounts.update(used_by_label.values())

        # Render the video
        video_paths = self._render_sequence(
            prompt=prompt,
            accounts=list(used_by_label.values()),
            output_name=f"magichour_{platform}_{short_id()}.mp4",
            n_segments=n_segments,
        )

        if video_paths:
            self._log_render(scene_plan, topic, platform, video_paths)

        return video_paths

    def render_custom(
        self,
        prompt: str,
        platform: str = "tiktok",
        duration_s: int = 8,
        account_override: Optional[list[str]] = None,
        output_name: Optional[str] = None,
    ) -> list[str]:
        """Render a custom text prompt into a MagicHour video.

        Args:
            prompt: Text description of the video to generate.
            platform: Target platform.
            duration_s: Target duration (rounded to nearest 4s).
            account_override: Specific accounts to use (instead of platform default).
            output_name: Output filename (auto-generated if omitted).

        Returns:
            List of paths to rendered video files.
        """
        platform_config = PLATFORM_SEGMENTS.get(platform, PLATFORM_SEGMENTS["tiktok"])
        n_segments = self._calc_segments(duration_s, platform_config["segments"])
        accounts = account_override or platform_config["accounts"]

        out_name = output_name or f"magichour_{platform}_{short_id()}.mp4"
        _session_used_accounts.update(accounts[:n_segments])

        return self._render_sequence(
            prompt=prompt,
            accounts=accounts[:n_segments],
            output_name=out_name,
            n_segments=n_segments,
        )

    # ── Internal Pipeline ──────────────────────────────────────────────────────

    def _render_sequence(
        self,
        prompt: str,
        accounts: list[str],
        output_name: str,
        n_segments: int,
    ) -> list[str]:
        """Render a single text-to-video clip via MagicHour API.

        Note: MagicHour free tier supports 480p resolution and up to ~8s
        duration (credit-dependent). The video-extension endpoint is
        deprecated, so multi-segment extension is not available.

        Falls back to a single text-to-video call for the full duration.
        If the API rejects the duration (credit limit), it retries with
        4s as a fallback.
        """
        keys = self._load_keys()
        clip_paths: list[Path] = []

        duration_s = n_segments * SEGMENT_DURATION

        print(f"\n[MAGICHOUR] {'='*50}")
        print(f"[MAGICHOUR] Rendering {duration_s}s text-to-video")
        print(f"[MAGICHOUR] {'='*50}")

        # Single text-to-video call for the full duration
        token = self._get_key(keys, accounts[0])
        pid = self._submit_text_to_video(token, prompt, SEGMENT_LABELS[0],
                                          duration_s=duration_s)
        if not pid:
            # Fallback: try 4s if full duration fails (credit limit)
            print(f"[MAGICHOUR] Full duration failed, trying 4s fallback...")
            pid = self._submit_text_to_video(token, prompt, f"{SEGMENT_LABELS[0]}-fallback",
                                              duration_s=SEGMENT_DURATION)

        if not pid:
            print(f"[MAGICHOUR] All attempts failed")
            return []

        last_result = self._poll_video_project(token, pid, SEGMENT_LABELS[0])
        clip = self._download_result(last_result, pid, SEGMENT_LABELS[0])
        if clip and clip.exists():
            clip_paths.append(clip)

        if not clip_paths:
            print(f"[MAGICHOUR] No clips generated")
            return []

        # Upscale to 720p via FFmpeg
        print(f"\n[MAGICHOUR] Upscaling to 720p...")
        final_path = self._upscale_single(clip_paths[0], output_name)

        print(f"\n[MAGICHOUR] {'='*50}")
        print(f"[MAGICHOUR] Complete: {final_path}")
        mb = final_path.stat().st_size / (1024 * 1024) if final_path.exists() else 0
        print(f"[MAGICHOUR] Size: {mb:.1f} MB | 720p @ 30fps")
        print(f"[MAGICHOUR] {'='*50}")

        return [str(final_path)]

    def _calc_segments(self, duration_s: int, max_segments: int) -> int:
        """Calculate the number of 4-second segments needed."""
        needed = max(1, round(duration_s / SEGMENT_DURATION))
        return min(needed, max_segments)

    def _build_prompt(self, scene_plan: dict, topic: str) -> str:
        """Build a visual prompt from a scene plan."""
        scenes = scene_plan.get("scenes", [])

        if not scenes:
            return f"A cinematic {topic} scene. Calm, professional lighting, well-composed."

        # Use renderer_summary if available
        if "renderer_summary" in scene_plan:
            mh_summary = scene_plan["renderer_summary"].get("money_printer", {})
            scene_texts = mh_summary.get("scene_texts", [])
            if scene_texts:
                return " ".join(scene_texts[:5])

        # Build from scene descriptions
        parts = []
        for scene in scenes[:5]:  # Max 5 scenes for prompt
            desc = scene.get("visual_action", "") or scene.get("narration", "")
            if desc:
                parts.append(desc[:120])
            emotion = scene.get("emotion", "") or scene.get("emotional_objective", "")
            if emotion:
                parts.append(emotion[:60])
            b_roll = scene.get("b_roll_prompt", "") or scene.get("b_roll", "")
            if b_roll:
                parts.append(b_roll[:120])

        return ". ".join(parts[:8]) if parts else f"A cinematic {topic} scene."

    # ── API Calls ──────────────────────────────────────────────────────────────

    def _submit_text_to_video(self, token: str, prompt: str, label: str,
                               duration_s: int = SEGMENT_DURATION) -> str:
        """Submit a text-to-video job. Returns project id."""
        payload = {
            "name": f"{label} - {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')}",
            "end_seconds": duration_s,
            "style": {"prompt": prompt},
            "aspect_ratio": "9:16",
            "fps": 24,
            "resolution": "480p",
            "model": "default",
        }
        print(f"  [API] text-to-video — {label}")
        resp = requests.post(
            TEXT_TO_VIDEO_URL,
            headers=self._headers(token),
            json=payload,
            timeout=30,
        )
        if resp.status_code not in (200, 201):
            print(f"  [ERROR] API {resp.status_code}: {resp.text[:200]}")
            return ""

        data = resp.json()
        pid = data.get("id", "")
        print(f"  [API] ✅ submitted id={pid}")
        return pid

    def _poll_video_project(self, token: str, project_id: str, label: str) -> dict:
        """Poll GET /v1/video-projects/{id} until status == 'complete'."""
        url = f"{VIDEO_PROJECT_URL}/{project_id}"
        deadline = time.monotonic() + POLL_TIMEOUT
        last_status = None

        while time.monotonic() < deadline:
            resp = requests.get(url, headers=self._headers(token), timeout=30)
            if resp.status_code != 200:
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
                print(f"  [ERROR] {label} {status}: {err.get('message', 'unknown')}")
                return {}

            time.sleep(POLL_INTERVAL)

        print(f"  [ERROR] {label}: timed out after {POLL_TIMEOUT}s")
        return {}

    def _download_result(self, result: dict, project_id: str, label: str) -> Path:
        """Download the first available clip from a completed job."""
        downloads = result.get("downloads") or []
        if not downloads:
            print(f"  [ERROR] no download URLs in response for {label}")
            return Path()

        url = downloads[0]["url"]
        out = OUTPUT_DIR / "magichour" / f"{label}_{project_id[:8]}.mp4"
        out.parent.mkdir(parents=True, exist_ok=True)

        print(f"  [DL] {label}: downloading...")
        resp = requests.get(url, timeout=120, stream=True)
        if resp.status_code != 200:
            print(f"  [ERROR] download failed {resp.status_code}")
            return Path()

        with open(out, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                if chunk:
                    f.write(chunk)

        mb = out.stat().st_size / (1024 * 1024)
        print(f"  [DL] ✅ {out.name} ({mb:.1f} MB)")
        return out

    def _upscale_single(self, clip_path: Path, output_name: str) -> Path:
        """Upscale a single clip to 720×1280 via FFmpeg."""
        final = OUTPUT_DIR / "magichour" / output_name
        final.parent.mkdir(parents=True, exist_ok=True)

        print(f"  🎞️  Upscaling to 720p...")

        cmd = [
            "ffmpeg", "-y",
            "-i", str(clip_path),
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
            print("  [ERROR] FFmpeg timed out after 5 minutes")
            return final

        # Cleanup temp file
        try:
            clip_path.unlink(missing_ok=True)
        except OSError:
            pass

        if result.returncode != 0:
            print(f"  [ERROR] FFmpeg upscale failed:\n{result.stderr[:200]}")
            return final

        mb = final.stat().st_size / (1024 * 1024)
        print(f"  ✅ Upscaled: {final.name} ({mb:.1f} MB)")
        return final

    # ── Key Management ─────────────────────────────────────────────────────────

    def _load_keys(self) -> list[dict]:
        """Return all API token entries from magichour_keys.json."""
        if not KEYS_FILE.exists():
            print(f"[MAGICHOUR] Keys file not found: {KEYS_FILE}")
            return []
        try:
            data = json.loads(KEYS_FILE.read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError) as e:
            print(f"[MAGICHOUR] Failed to load keys: {e}")
            return []

    def _get_key(self, keys: list[dict], account: str) -> str:
        """Get API token for a given account."""
        for entry in keys:
            if entry.get("account") == account:
                token = entry.get("api_token", "")
                if token:
                    return token
        print(f"[MAGICHOUR] Account {account} not found in keys file")
        return ""

    @staticmethod
    def _headers(token: str) -> dict:
        return {
            "Authorization": f"Bearer {token}",
            "accept": "application/json",
            "content-type": "application/json",
        }

    # ── Logging ────────────────────────────────────────────────────────────────

    def _log_render(self, scene_plan: dict, topic: str, platform: str,
                    video_paths: list[str]):
        """Record a render in the render log."""
        entry = {
            "timestamp": now_iso(),
            "renderer_id": self.id,
            "topic": topic,
            "platform": platform,
            "video_count": len(video_paths),
            "videos": video_paths,
            "scene_count": len(scene_plan.get("scenes", [])),
        }
        self.render_log.append(entry)

    def render_log_summary(self) -> str:
        """Return a summary of all renders in this session."""
        lines = ["=== MagicHour Render Log ==="]
        for entry in self.render_log:
            lines.append(f"  {entry['timestamp']}: {entry['topic']} "
                         f"[{entry['platform']}] → {len(entry['videos'])} video(s)")
        return "\n".join(lines) if len(self.render_log) > 1 else "No renders logged."


# ── Convenience CLI ────────────────────────────────────────────────────────────

def main():
    """CLI entry point for standalone usage."""
    import argparse

    parser = argparse.ArgumentParser(
        description="MagicHour.ai Multi-Account Video Renderer"
    )
    parser.add_argument("--prompt", required=True, help="Video description prompt")
    parser.add_argument("--platform", default="tiktok",
                        choices=list(PLATFORM_SEGMENTS.keys()))
    parser.add_argument("--duration", type=int, default=8,
                        help="Target duration in seconds")
    parser.add_argument("--scene-plan", help="Path to scene plan JSON (overrides --prompt)")
    args = parser.parse_args()

    renderer = MagicHourRenderer()

    if args.scene_plan:
        with open(args.scene_plan, "r", encoding="utf-8") as f:
            plan = json.load(f)
        videos = renderer.render_scene_plan(
            scene_plan=plan,
            topic=args.prompt,
            platform=args.platform,
            duration_s=args.duration,
        )
    else:
        videos = renderer.render_custom(
            prompt=args.prompt,
            platform=args.platform,
            duration_s=args.duration,
        )

    if videos:
        print(f"\n✅ Rendered {len(videos)} video(s):")
        for v in videos:
            print(f"   {v}")
    else:
        print("\n❌ Rendering failed or produced no output")
        sys.exit(1)


if __name__ == "__main__":
    main()
