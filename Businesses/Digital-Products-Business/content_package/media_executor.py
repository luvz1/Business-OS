"""
Media Executor — Generates media files from MediaAssetPrompt specs.

This is the execution layer that reads structured media prompts
from PlatformPackage.media_requirements and produces actual media files
using available MCP servers (Higgsfield, Remotion) or falls back gracefully.

Key design rules:
  - Media is always optional — content publishes without generated assets
  - Returns status+"mock" when no MCP is available (never raises)
  - Output files go to Assets/Creatives/{platform}/{topic-timestamp}/
  - Media failures never block content publishing

Usage:
    from content_package.media_executor import MediaExecutor

    executor = MediaExecutor()
    results = executor.execute_package(package)
    for r in results:
        print(f"  {r.status}: {r.prompt.purpose}")
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Optional

from .schema import MediaAssetPrompt, PlatformPackage

# Import the local video renderer (always available — no MCP needed)
try:
    from .renderer import render_asset as _render_video_asset
    _HAS_RENDERER = True
except ImportError:
    _HAS_RENDERER = False


# ── Media Result ─────────────────────────────────────────────────


@dataclass
class MediaResult:
    """Outcome of executing a single MediaAssetPrompt."""

    prompt: MediaAssetPrompt
    status: str = "mock"  # "generated" | "mock" | "failed"
    asset_path: Optional[Path] = None
    asset_url: Optional[str] = None
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    executed_at: str = ""

    def __post_init__(self):
        if not self.executed_at:
            self.executed_at = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "platform": self.prompt.platform,
            "purpose": self.prompt.purpose,
            "asset_type": self.prompt.asset_type,
            "asset_path": str(self.asset_path) if self.asset_path else None,
            "asset_url": self.asset_url,
            "error": self.error,
            "executed_at": self.executed_at,
            "metadata": self.metadata,
        }


# ── Media Executor ───────────────────────────────────────────────


class MediaExecutor:
    """Executes MediaAssetPrompt specs to produce actual media files.

    Detects available MCP servers and routes to the appropriate
    generator. Falls back to mock mode when no MCP is available.
    """

    def __init__(self, output_dir: Path | str = "Assets/Creatives"):
        self.output_dir = Path(output_dir)
        self._available_mcps: list[str] | None = None

    # ── Public API ──────────────────────────────────────────────

    def execute_package(self, package: PlatformPackage) -> list[MediaResult]:
        """Execute ALL media prompts in a platform package.

        Returns a result for every prompt. Media failures are captured
        as MediaResult(status="failed") — never raises.
        """
        results: list[MediaResult] = []
        for prompt in package.media_requirements:
            try:
                result = self.execute_prompt(prompt, package)
            except Exception as e:
                result = MediaResult(
                    prompt=prompt,
                    status="failed",
                    error=f"Unexpected error: {e}",
                )
            results.append(result)
            self._log_media_result(package.platform, result)
        return results

    def execute_prompt(self, prompt: MediaAssetPrompt, package: PlatformPackage | None = None) -> MediaResult:
        """Execute a single MediaAssetPrompt.

        Route by asset_type and available MCPs.
        For tiktok/instagram video, use the local renderer first.
        """
        # Local renderer takes priority for supported platforms
        if _HAS_RENDERER and (getattr(package, "platform", None) in ("tiktok", "instagram") if package else False):
            return self._generate_video(prompt, package)

        available = self._check_available_mcps()

        if prompt.asset_type == "video":
            if any("higgsfield" in mcp.lower() or "remotion" in mcp.lower() for mcp in available):
                return self._generate_video(prompt, package)
            return self._mock_result(prompt, "No video-generation MCP (Higgsfield/Remotion) available")

        elif prompt.asset_type in ("image", "carousel_slide", "thumbnail"):
            if any("higgsfield" in mcp.lower() or "dalle" in mcp.lower() for mcp in available):
                return self._generate_image(prompt)
            return self._mock_result(prompt, f"No image-generation MCP available for {prompt.asset_type}")

        elif prompt.asset_type == "animation":
            if any("remotion" in mcp.lower() for mcp in available):
                return self._generate_video(prompt)
            return self._mock_result(prompt, "No animation MCP (Remotion) available")

        elif prompt.asset_type == "talking_head":
            return self._mock_result(prompt, "Talking-head video requires manual recording or Higgsfield MCP")

        # Unknown asset type
        return self._mock_result(prompt, f"Unknown asset_type '{prompt.asset_type}' — no generator available")

    # ── Generator Implementations ──────────────────────────────

    def _generate_video(self, prompt: MediaAssetPrompt, package: PlatformPackage | None = None) -> MediaResult:
        """Generate a video asset — uses local renderer for tiktok/instagram, MCP otherwise."""
        platform = prompt.platform
        if package:
            platform = getattr(package, "platform", platform)

        # ── Local renderer path (tiktok / instagram) ────────────
        if _HAS_RENDERER and platform in ("tiktok", "instagram"):
            try:
                # Build a script dict from the package content
                if package:
                    items = []
                    for item in getattr(package, "content_items", []) or []:
                        items.append({
                            "type": getattr(item, "content_type", "body"),
                            "text": getattr(item, "text", ""),
                            "duration_seconds": 5,
                        })
                    # Fallback: build a minimal bundle from the prompt text
                    if not items:
                        body_text = ""
                        if hasattr(package, "body_text") and package.body_text:
                            body_text = package.body_text
                        elif hasattr(package, "body") and package.body:
                            body_text = package.body
                        if not body_text:
                            body_text = prompt.prompt_text
                        script_data = {
                            "hook": getattr(package, "hook", "") or "Discover the science behind nervous system regulation",
                            "body": body_text,
                            "cta": getattr(package, "cta", "") or "Subscribe for more science-backed wellness insights",
                            "hashtags": getattr(package, "hashtags", []),
                            "content_type": getattr(package, "content_type", "video"),
                            "platform": platform,
                        }
                else:
                    script_data = {
                        "hook": "Discover the science behind nervous system regulation",
                        "body": prompt.prompt_text,
                        "cta": "Subscribe for more science-backed wellness insights",
                        "hashtags": [],
                        "content_type": "video",
                        "platform": platform,
                    }

                platform_dir = self.output_dir / platform
                platform_dir.mkdir(parents=True, exist_ok=True)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                safe_name = prompt.purpose.replace(" ", "_")[:40]
                output_path = platform_dir / f"{safe_name}-{timestamp}.mp4"

                # Write script JSON for the renderer
                script_path = platform_dir / f"{safe_name}-{timestamp}.json"
                with open(script_path, "w") as f:
                    json.dump(script_data, f)

                # Call renderer
                rendered = _render_video_asset(script_path)
                if rendered and rendered.exists():
                    return MediaResult(
                        prompt=prompt,
                        status="generated",
                        asset_path=rendered,
                        metadata={
                            "renderer": "local",
                            "platform": platform,
                            "source_script": str(script_path),
                        },
                    )

                # Try direct script render if asset-level render failed
                from .renderer import render_from_script
                rendered = render_from_script(script_data, output_path, platform)
                if rendered and rendered.exists():
                    return MediaResult(
                        prompt=prompt,
                        status="generated",
                        asset_path=rendered,
                        metadata={
                            "renderer": "local",
                            "platform": platform,
                        },
                    )

                return self._mock_result(prompt, "Renderer produced no output file")
            except Exception as e:
                import logging
                logging.getLogger(__name__).exception("Local video renderer failed")
                return self._mock_result(prompt, f"Local renderer error: {e}")

        # ── MCP Path (Higgsfield / external) ────────────────────
        platform_dir = self.output_dir / platform
        platform_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = prompt.purpose.replace(" ", "_")[:40]
        output_path = platform_dir / f"{safe_name}-{timestamp}.mp4"

        try:
            result = subprocess.run(
                [
                    sys.executable, "-m", "higgsfield_mcp", "generate-video",
                    "--prompt", prompt.prompt_text,
                    "--output", str(output_path),
                ],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode == 0 and output_path.exists():
                return MediaResult(
                    prompt=prompt,
                    status="generated",
                    asset_path=output_path,
                    metadata={"command": "higgsfield", "duration_seconds": prompt.duration_seconds},
                )
            error_detail = result.stderr[:200] if result.stderr else "unknown error"
            return self._mock_result(prompt, f"Higgsfield MCP failed: {error_detail}")

        except FileNotFoundError:
            return self._mock_result(prompt, "Higgsfield MCP not installed")
        except subprocess.TimeoutExpired:
            return self._mock_result(prompt, "Higgsfield MCP timed out after 120s")
        except Exception as e:
            return self._mock_result(prompt, f"Higgsfield MCP error: {e}")

    def _generate_image(self, prompt: MediaAssetPrompt) -> MediaResult:
        """Generate an image asset."""
        platform_dir = self.output_dir / prompt.platform
        platform_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_name = prompt.purpose.replace(" ", "_")[:40]
        output_path = platform_dir / f"{safe_name}-{timestamp}.png"

        try:
            result = subprocess.run(
                [
                    sys.executable, "-m", "higgsfield_mcp", "generate-image",
                    "--prompt", prompt.prompt_text,
                    "--output", str(output_path),
                ],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if result.returncode == 0 and output_path.exists():
                return MediaResult(
                    prompt=prompt,
                    status="generated",
                    asset_path=output_path,
                    metadata={"command": "higgsfield", "dimensions": prompt.dimensions},
                )
            error_detail = result.stderr[:200] if result.stderr else "unknown error"
            return self._mock_result(prompt, f"Higgsfield image generation failed: {error_detail}")

        except FileNotFoundError:
            return self._mock_result(prompt, "Higgsfield MCP not installed")
        except subprocess.TimeoutExpired:
            return self._mock_result(prompt, "Higgsfield MCP timed out after 120s")
        except Exception as e:
            return self._mock_result(prompt, f"Higgsfield image error: {e}")

    def _mock_result(self, prompt: MediaAssetPrompt, reason: str) -> MediaResult:
        """Return a mock result — content can publish without media."""
        return MediaResult(
            prompt=prompt,
            status="mock",
            error=reason,
            metadata={
                "note": "Media not generated — content can still publish",
                "prompt_text": prompt.prompt_text,
            },
        )

    # ── MCP Detection ──────────────────────────────────────────

    def _check_available_mcps(self) -> list[str]:
        """Detect available media-generation MCP servers.

        Checks if Higgsfield, Remotion, or DALL-E MCPs are installed.
        Results are cached for the lifetime of the executor.
        """
        if self._available_mcps is not None:
            return self._available_mcps

        available: list[str] = []

        # Check for Higgsfield MCP
        try:
            result = subprocess.run(
                [sys.executable, "-m", "higgsfield_mcp", "--help"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            if result.returncode == 0:
                available.append("higgsfield_mcp")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        # Check for Remotion MCP
        try:
            result = subprocess.run(
                ["npx", "--yes", "remotion", "--version"],
                capture_output=True,
                text=True,
                timeout=15,
            )
            if result.returncode == 0:
                available.append("remotion_mcp")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            pass

        self._available_mcps = available
        return available

    # ── Logging ────────────────────────────────────────────────

    def _log_media_result(self, platform: str, result: MediaResult):
        """Append to a local JSONL log."""
        log_dir = Path("Analytics") / "media-logs"
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / f"media-log-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
        entry = result.to_dict()
        entry["platform"] = platform
        with open(log_file, "a") as f:
            f.write(json.dumps(entry) + "\n")
