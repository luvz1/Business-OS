"""
media_planner.py — Read PlatformPackages and produce a media plan

Reads the MasterContent / PlatformPackage output from the Content Agent,
extracts media requirements and prompts, checks the media cache, and
produces a structured media plan ready for the generator.

**Contracts consumed:** PlatformPackage bundles (from Content Agent)
**Contracts produced:** media-plan.json (list of MediaRequest items)
"""

import hashlib
import json
import logging
from dataclasses import dataclass, field, asdict
from pathlib import Path
from typing import Any, Optional

from .size_specs import get_spec, infer_asset_type_from_bundle

logger = logging.getLogger(__name__)


@dataclass
class MediaRequest:
    """One item in the media plan — a single asset to generate."""

    request_id: str
    platform: str
    topic: str
    asset_type: str  # "image" | "video" | "thumb"
    prompt: str
    width: int
    height: int
    aspect_ratio: str
    format: str
    max_duration_s: Optional[int] = None
    content_hash: str = ""
    cache_hit: bool = False
    cached_path: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def build_media_plan(
    bundles_dir: Path,
    cache_dir: Optional[Path] = None,
) -> list[MediaRequest]:
    """Read PlatformPackage bundles and produce a media plan.

    Args:
        bundles_dir: Directory containing PlatformPackage JSON files
                     (from Content Agent / Content/<day>/bundles/).
        cache_dir: Optional directory for media cache lookup.

    Returns:
        List of MediaRequest items — one per asset to generate.
    """
    if not bundles_dir.exists():
        logger.warning("Bundles directory not found: %s", bundles_dir)
        return []

    # Discover all bundle files
    bundle_files = sorted(bundles_dir.glob("*.json"))
    if not bundle_files:
        logger.warning("No bundle JSON files found in %s", bundles_dir)
        return []

    requests: list[MediaRequest] = []
    for bf in bundle_files:
        try:
            with open(bf, "r", encoding="utf-8") as f:
                bundle = json.load(f)
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("Failed to read bundle %s: %s", bf.name, exc)
            continue

        requests.extend(_bundle_to_requests(bundle, cache_dir))

    # Dedup by content hash (same prompt + platform = one asset)
    seen_hashes: set[str] = set()
    deduped: list[MediaRequest] = []
    for req in requests:
        if req.content_hash in seen_hashes:
            logger.debug("Deduped request %s (hash %s)", req.request_id, req.content_hash)
            continue
        seen_hashes.add(req.content_hash)
        deduped.append(req)

    logger.info("Media plan: %d unique assets from %d bundles", len(deduped), len(bundle_files))
    return deduped


def _bundle_to_requests(
    bundle: dict,
    cache_dir: Optional[Path],
) -> list[MediaRequest]:
    """Convert one PlatformPackage bundle into zero or more MediaRequests."""
    platform = bundle.get("platform", "")
    topic = bundle.get("source_topic", "")
    media_req = bundle.get("media_requirements", {})

    if not media_req.get("media_required", False):
        return []

    asset_type = media_req.get("asset_type", "none")
    if asset_type == "none":
        return []

    prompt = media_req.get("prompt", "")
    if not prompt:
        logger.warning("No media prompt for %s / %s — using generic prompt", platform, topic)
        prompt = f"Visual content for {platform} post about {topic}"

    # Resolve dimensions from size_specs
    spec = get_spec(platform, asset_type)
    if spec:
        width = spec.width
        height = spec.height
        aspect_ratio = spec.aspect_ratio
        fmt = spec.format
        max_duration = spec.max_duration_s
    else:
        # Fallback defaults
        width, height = 1080, 1080
        aspect_ratio = "1:1"
        fmt = "jpeg"
        max_duration = None
        logger.warning("No spec for %s/%s — using 1080x1080 default", platform, asset_type)

    # Content hash for caching
    hash_input = f"{platform}|{prompt}|{width}|{height}|{fmt}"
    content_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:16]

    # Check cache
    cached_path = ""
    cache_hit = False
    if cache_dir:
        cached_file = cache_dir / f"{content_hash}.json"
        if cached_file.exists():
            try:
                cached = json.loads(cached_file.read_text(encoding="utf-8"))
                cached_path = cached.get("asset_path", "")
                cache_hit = True
                logger.info("Cache HIT for %s/%s (hash=%s)", platform, topic, content_hash)
            except (json.JSONDecodeError, OSError):
                pass

    request_id = f"{platform}-{asset_type}-{content_hash}"

    return [
        MediaRequest(
            request_id=request_id,
            platform=platform,
            topic=topic,
            asset_type=asset_type,
            prompt=prompt,
            width=width,
            height=height,
            aspect_ratio=aspect_ratio,
            format=fmt,
            max_duration_s=max_duration,
            content_hash=content_hash,
            cache_hit=cache_hit,
            cached_path=cached_path,
            metadata={
                "bundle_source": bundle.get("content_type", ""),
                "category": bundle.get("category", ""),
            },
        )
    ]


def write_media_plan(requests: list[MediaRequest], output_path: Path) -> None:
    """Write the media plan to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "generated_at": __import__("datetime").datetime.now().isoformat(),
        "total_requests": len(requests),
        "cache_hits": sum(1 for r in requests if r.cache_hit),
        "platforms": list({r.platform for r in requests}),
        "requests": [r.to_dict() for r in requests],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    logger.info("Wrote media plan to %s (%d requests)", output_path, len(requests))


def read_media_plan(plan_path: Path) -> list[dict]:
    """Read a media plan JSON file back."""
    if not plan_path.exists():
        logger.error("Media plan not found: %s", plan_path)
        return []
    with open(plan_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("requests", [])
