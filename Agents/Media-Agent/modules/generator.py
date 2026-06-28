"""
generator.py — AI media generation dispatch engine

Dispatches to KIE-AI MCP tools (Flux 2, Seedream, Kling, Veo3) for
image and video generation. Uses a two-tier fallback: primary model first,
then fallback model.

**Important:** This module defines the interface. The actual MCP tool calls
must be handled by the orchestrator or calling environment that has access
to the MCP server tools. This module prepares the parameters and parses
the results.

**Contracts consumed:** MediaRequest (from media_planner)
**Contracts produced:** MediaAsset records (written to disk)
"""

import json
import logging
import subprocess
import sys
from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

from .size_specs import get_spec

logger = logging.getLogger(__name__)


@dataclass
class MediaAsset:
    """Record of a generated media asset."""

    request_id: str
    platform: str
    topic: str
    asset_type: str
    file_path: str  # Local path to the generated file
    file_size_bytes: int
    width: int
    height: int
    format: str
    model_used: str
    status: str  # "generated" | "fallback" | "template" | "skipped"
    prompt: str
    error: str = ""
    generated_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        if not result["generated_at"]:
            result["generated_at"] = datetime.now().isoformat()
        return result


# ── Model configuration ─────────────────────────────────────────────────────

MODEL_CONFIG: dict[str, dict[str, Any]] = {
    "flux2_image": {
        "tool": "flux2_image",
        "asset_type": "image",
        "provider": "kie-ai",
        "params": {
            "aspect_ratio": None,  # resolved per request
            "resolution": "1K",
        },
    },
    "seedream_image": {
        "tool": "seedream_image",
        "asset_type": "image",
        "provider": "kie-ai",
        "params": {
            "image_size": "square_hd",
        },
    },
    "kling_video": {
        "tool": "kling_video",
        "asset_type": "video",
        "provider": "kie-ai",
        "params": {
            "duration": "5",
            "mode": "std",
        },
    },
    "veo3_generate_video": {
        "tool": "veo3_generate_video",
        "asset_type": "video",
        "provider": "kie-ai",
        "params": {
            "aspect_ratio": "16:9",
        },
    },
}


def generate_assets(
    requests: list[dict],
    output_dir: Path,
    model_preferences: Optional[dict] = None,
) -> list[MediaAsset]:
    """Generate media assets from a media plan.

    Args:
        requests: List of MediaRequest dicts (from media plan JSON).
        output_dir: Directory to write generated assets.
        model_preferences: Optional override dict, e.g.
            {"image": {"primary": "flux2_image", "fallback": "seedream_image"}}.

    Returns:
        List of MediaAsset records (generated, fallback, or skipped).
    """
    if model_preferences is None:
        model_preferences = {
            "image": {"primary": "flux2_image", "fallback": "seedream_image"},
            "video": {"primary": "kling_video", "fallback": "veo3_generate_video"},
        }

    output_dir.mkdir(parents=True, exist_ok=True)
    assets: list[MediaAsset] = []

    for req in requests:
        request_id = req.get("request_id", "")
        platform = req.get("platform", "")
        topic = req.get("topic", "")
        asset_type = req.get("asset_type", "image")
        prompt = req.get("prompt", "")
        width = req.get("width", 1080)
        height = req.get("height", 1080)
        fmt = req.get("format", "jpeg")

        logger.info("Generating %s for %s / %s", asset_type, platform, topic)

        # Check cache hit
        if req.get("cache_hit") and req.get("cached_path"):
            cached = req["cached_path"]
            cached_path = Path(cached)
            if cached_path.exists():
                assets.append(MediaAsset(
                    request_id=request_id,
                    platform=platform,
                    topic=topic,
                    asset_type=asset_type,
                    file_path=str(cached_path),
                    file_size_bytes=cached_path.stat().st_size,
                    width=width,
                    height=height,
                    format=fmt,
                    model_used="cache",
                    status="generated",
                    prompt=prompt,
                    generated_at=datetime.now().isoformat(),
                ))
                logger.info("  → Cache hit: %s", cached_path)
                continue
            else:
                logger.debug("Cache entry stale — regenerating: %s", cached)

        # Determine asset category for model selection
        cat = "video" if asset_type in ("video", "reel") else "image"
        pref = model_preferences.get(cat, {})

        # Primary model attempt
        asset = _try_generate(
            request_id=request_id,
            platform=platform,
            topic=topic,
            asset_type=asset_type,
            prompt=prompt,
            width=width,
            height=height,
            fmt=fmt,
            model_name=pref.get("primary", "flux2_image"),
            output_dir=output_dir,
            attempt=1,
        )
        if asset:
            assets.append(asset)
            continue

        # Fallback model attempt
        asset = _try_generate(
            request_id=request_id,
            platform=platform,
            topic=topic,
            asset_type=asset_type,
            prompt=prompt,
            width=width,
            height=height,
            fmt=fmt,
            model_name=pref.get("fallback", "seedream_image"),
            output_dir=output_dir,
            attempt=2,
        )
        if asset:
            asset.status = "fallback"
            assets.append(asset)
            continue

        # All attempts failed — mark as skipped
        logger.warning("All generation attempts failed for %s / %s", platform, topic)
        assets.append(MediaAsset(
            request_id=request_id,
            platform=platform,
            topic=topic,
            asset_type=asset_type,
            file_path="",
            file_size_bytes=0,
            width=width,
            height=height,
            format=fmt,
            model_used="none",
            status="skipped",
            prompt=prompt,
            error="All generation models failed",
            generated_at=datetime.now().isoformat(),
        ))

    return assets


def _try_generate(
    request_id: str,
    platform: str,
    topic: str,
    asset_type: str,
    prompt: str,
    width: int,
    height: int,
    fmt: str,
    model_name: str,
    output_dir: Path,
    attempt: int,
) -> Optional[MediaAsset]:
    """Attempt to generate with one model. Returns MediaAsset or None."""
    model_cfg = MODEL_CONFIG.get(model_name)
    if not model_cfg:
        logger.warning("Unknown model: %s", model_name)
        return None

    logger.info("  Attempt %d: %s", attempt, model_name)

    # Build output filename
    ext = fmt if fmt in ("mp4", "png", "jpeg", "jpg") else "jpeg"
    if ext == "jpeg":
        ext = "jpg"
    output_filename = f"{request_id}.{ext}"
    output_path = output_dir / output_filename

    # ── Resolve model parameters ─────────────────────────────────────────
    # Note: Actual MCP tool calls must be made from the orchestrator level
    # (which has MCP server access). This module prepares the call spec
    # and handles the result. The orchestrator is responsible for invoking
    # the MCP tools and passing back the result.

    # For now, we generate a call spec that the orchestrator can execute.
    params = dict(model_cfg.get("params", {}))

    if model_name == "flux2_image":
        # Map aspect ratio from width/height
        if width > height:
            params["aspect_ratio"] = "16:9"
        elif height > width:
            params["aspect_ratio"] = "9:16"
        else:
            params["aspect_ratio"] = "1:1"
        params["prompt"] = prompt

    elif model_name == "seedream_image":
        # Map to Seedream image_size
        if width == height:
            params["image_size"] = "square_hd"
        elif height > width:
            params["image_size"] = "portrait_4_3"
        else:
            params["image_size"] = "landscape_4_3"
        params["prompt"] = prompt

    elif model_name == "kling_video":
        aspect = "16:9" if width > height else "9:16" if height > width else "1:1"
        params["aspect_ratio"] = aspect
        params["prompt"] = prompt

    elif model_name == "veo3_generate_video":
        aspect = "16:9" if width > height else "9:16" if height > width else "16:9"
        params["aspect_ratio"] = aspect
        params["prompt"] = prompt

    # Write the call spec so the orchestrator can dispatch via MCP
    spec_path = output_dir / f"{request_id}.call-spec.json"
    call_spec = {
        "request_id": request_id,
        "model": model_name,
        "provider": model_cfg.get("provider", ""),
        "params": params,
        "output_path": str(output_path),
    }
    try:
        with open(spec_path, "w", encoding="utf-8") as f:
            json.dump(call_spec, f, indent=2)
    except OSError as exc:
        logger.warning("Failed to write call spec: %s", exc)

    # For v1, we return a placeholder — the orchestrator will populate
    # the actual result after MCP dispatch. The schema allows this.
    logger.info("  Call spec written to %s (orchestrator dispatches via MCP)", spec_path)

    return MediaAsset(
        request_id=request_id,
        platform=platform,
        topic=topic,
        asset_type=asset_type,
        file_path=str(output_path),
        file_size_bytes=0,
        width=width,
        height=height,
        format=fmt,
        model_used=model_name,
        status="pending",  # pending = MCP dispatch not yet completed
        prompt=prompt,
        generated_at=datetime.now().isoformat(),
        metadata={"call_spec": str(spec_path)},
    )


def write_asset_manifest(assets: list[MediaAsset], output_path: Path) -> None:
    """Write the asset manifest to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "generated_at": datetime.now().isoformat(),
        "total_assets": len(assets),
        "generated": sum(1 for a in assets if a.status == "generated"),
        "fallback": sum(1 for a in assets if a.status == "fallback"),
        "pending": sum(1 for a in assets if a.status == "pending"),
        "skipped": sum(1 for a in assets if a.status == "skipped"),
        "platforms": list({a.platform for a in assets}),
        "assets": [a.to_dict() for a in assets],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    logger.info("Wrote asset manifest to %s", output_path)


def read_asset_manifest(manifest_path: Path) -> list[dict]:
    """Read an asset manifest JSON file back."""
    if not manifest_path.exists():
        logger.error("Asset manifest not found: %s", manifest_path)
        return []
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("assets", [])
