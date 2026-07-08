"""Upscaler Agent — Automatic Video Resolution Enhancement.

Automatically detects input resolution and upscales:

  480p  (854×480)   → 720p  (1280×720)  [minimum target]
  720p  (1280×720)  → 1080p (1920×1080) [when source quality allows]
  1080p (1920×1080) → 2160p (3840×2160) [4K for high-quality sources]

Uses FFmpeg's high-quality scaling:
  - Lanczos resampling for sharpness
  - H.264 encoding at CRF 18 (visually lossless)
  - Maintains aspect ratio with black bar padding
  - Preserves audio quality

RENDERER-SPECIFIC RULES:
  - MagicHour output (480p) → minimum 720p
  - MPT output (up to 1080p) → use original if ≥720p
  - ViMax output → use original resolution
  - KiE.ai output → minimum 720p

Usage:
    from upscaler import UpscalerAgent

    upscaler = UpscalerAgent()
    result = upscaler.upscale("input.mp4", target_resolution="720p")
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Optional

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, short_id


# Renderer resolution capabilities
RENDERER_RESOLUTIONS = {
    "magichour": {"native": "480p", "min": "720p"},
    "money_printer_turbo": {"native": "1080p", "min": "720p"},
    "vimax": {"native": "1080p", "min": "720p"},
    "kie_ai": {"native": "720p", "min": "720p"},
}

RESOLUTION_MAP = {
    "480p": (854, 480),
    "720p": (1280, 720),
    "1080p": (1920, 1080),
    "1440p": (2560, 1440),
    "2160p": (3840, 2160),
}

OUTPUT_TARGETS = {
    "480p": "720p",    # Minimum upscale
    "720p": "720p",    # Keep
    "1080p": "1080p",  # Keep
    "2160p": "2160p",  # Keep
}


class UpscalerAgent:
    """Automatic video upscaling with quality preservation."""

    def __init__(self):
        self.id = short_id()
        self.output_dir = OUTPUT_DIR / "upscaled"
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.upscale_log: list[dict] = []

    def upscale(
        self,
        input_path: str | Path,
        renderer: str = "",
        target_resolution: Optional[str] = None,
        output_name: Optional[str] = None,
    ) -> dict:
        """Upscale a video file to the target resolution.

        Args:
            input_path: Path to the input video.
            renderer: Renderer name (for auto-resolution).
            target_resolution: Override auto-detection (e.g. "720p", "1080p").
            output_name: Output filename (auto-generated if omitted).

        Returns:
            Dict with 'path', 'resolution', 'success', 'report'.
        """
        input_path = Path(input_path)
        if not input_path.exists():
            return {"path": "", "success": False, "reason": "file_not_found"}

        # Detect input resolution
        input_res = self._detect_resolution(input_path)

        if not target_resolution:
            target_resolution = self._determine_target(renderer, input_res)

        target_dims = RESOLUTION_MAP.get(target_resolution, (1280, 720))

        output_name = output_name or f"upscaled_{short_id()}.mp4"
        final_path = self.output_dir / output_name

        w, h = target_dims

        print(f"\n[UPSCALER] {input_path.name}")
        print(f"  Input: {input_res or 'unknown'}")
        print(f"  Target: {target_resolution} ({w}×{h})")

        # Check if already at or above target
        if input_res and target_resolution:
            in_w, in_h = RESOLUTION_MAP.get(input_res, (0, 0))
            if in_w >= w and in_h >= h:
                print(f"  Already at {input_res} — copying without re-encode")
                cmd = [
                    "ffmpeg", "-y",
                    "-i", str(input_path),
                    "-c", "copy",
                    str(final_path),
                ]
            else:
                cmd = self._build_upscale_cmd(input_path, final_path, w, h)
        else:
            cmd = self._build_upscale_cmd(input_path, final_path, w, h)

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        except subprocess.TimeoutExpired:
            print(f"  [ERROR] Upscale timed out")
            return {"path": str(final_path), "success": False, "reason": "timeout"}

        if result.returncode != 0:
            print(f"  [ERROR] Upscale failed:\n{result.stderr[:200]}")
            return {"path": str(final_path), "success": False, "reason": "ffmpeg_error"}

        mb = final_path.stat().st_size / (1024 * 1024) if final_path.exists() else 0

        report = {
            "upscaler_id": self.id,
            "timestamp": now_iso(),
            "input_path": str(input_path),
            "input_resolution": input_res,
            "output_path": str(final_path),
            "output_resolution": target_resolution,
            "output_dimensions": {"width": w, "height": h},
            "file_size_mb": round(mb, 1),
            "renderer": renderer,
            "success": True,
        }

        self.upscale_log.append(report)

        print(f"  ✅ Upscaled: {final_path.name} ({mb:.1f} MB, {w}×{h})")
        return {"path": str(final_path), "success": True, "report": report}

    def upscale_segments(
        self,
        segments: list[str | Path],
        renderer: str = "",
        target_resolution: Optional[str] = None,
    ) -> list[str]:
        """Upscale all segments in a list."""
        upscaled = []
        for s in segments:
            result = self.upscale(s, renderer=renderer, target_resolution=target_resolution)
            if result.get("success") and result.get("path"):
                upscaled.append(result["path"])
        return upscaled

    def _detect_resolution(self, video_path: Path) -> Optional[str]:
        """Detect video resolution using FFprobe."""
        try:
            result = subprocess.run(
                [
                    "ffprobe", "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "stream=width,height",
                    "-of", "csv=p=0",
                    str(video_path),
                ],
                capture_output=True, text=True, timeout=30,
            )
            parts = result.stdout.strip().split(",")
            if len(parts) == 2:
                width = int(parts[0])
                height = int(parts[1])

                # Map to nearest known resolution
                if height <= 480 or width <= 854:
                    return "480p"
                elif height <= 720 or width <= 1280:
                    return "720p"
                elif height <= 1080 or width <= 1920:
                    return "1080p"
                elif height <= 1440 or width <= 2560:
                    return "1440p"
                else:
                    return "2160p"
        except (ValueError, subprocess.TimeoutExpired, OSError):
            pass
        return None

    def _determine_target(self, renderer: str, input_res: Optional[str]) -> str:
        """Determine target resolution based on renderer and input."""
        # If we know the input resolution
        if input_res:
            target = OUTPUT_TARGETS.get(input_res, "720p")
            return target

        # Fall back to renderer defaults
        res_config = RENDERER_RESOLUTIONS.get(renderer, {})
        return res_config.get("min", "720p")

    @staticmethod
    def _build_upscale_cmd(
        input_path: Path, output_path: Path, target_w: int, target_h: int
    ) -> list[str]:
        """Build FFmpeg upscale command with Lanczos resampling."""
        return [
            "ffmpeg", "-y",
            "-i", str(input_path),
            "-vf",
            f"scale={target_w}:{target_h}:flags=lanczos:"
            f"force_original_aspect_ratio=decrease,"
            f"pad={target_w}:{target_h}:(ow-iw)/2:(oh-ih)/2:color=black",
            "-c:v", "libx264",
            "-preset", "slow",      # Better quality for final output
            "-crf", "16",           # Very high quality (lower = better)
            "-c:a", "aac",
            "-b:a", "192k",         # Higher audio bitrate
            "-pix_fmt", "yuv420p",
            "-r", "30",
            str(output_path),
        ]

    def get_upscale_summary(self) -> str:
        """Return summary of all upscale operations."""
        lines = ["=== Upscaler Agent ==="]
        for entry in self.upscale_log:
            lines.append(
                f"  {entry.get('input_resolution', '?')} → "
                f"{entry.get('output_resolution', '?')}: "
                f"{'✅' if entry.get('success') else '❌'} "
                f"{entry.get('output_path', '')[:50]}"
            )
        return "\n".join(lines)
