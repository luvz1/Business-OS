"""
uploader.py — Upload generated media assets to WoopSocial media library

Reads generated assets from the asset manifest and uploads them to
WoopSocial via the media upload API. Produces an upload manifest
that maps assets to their WoopSocial media IDs.

**Contracts consumed:** MediaAsset records (from generator)
**Contracts produced:** upload-result.json (asset → media_id mapping)
"""

import json
import logging
from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)


@dataclass
class UploadRecord:
    """Record of one media upload attempt."""

    request_id: str
    platform: str
    topic: str
    asset_type: str
    local_path: str
    file_size_bytes: int
    status: str  # "uploaded" | "failed" | "skipped"
    media_id: str = ""
    error: str = ""
    uploaded_at: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        if not result["uploaded_at"]:
            result["uploaded_at"] = datetime.now().isoformat()
        return result


def upload_assets(
    assets: list[dict],
    output_dir: Path,
    project_id: str = "",
) -> list[UploadRecord]:
    """Upload generated media assets to WoopSocial.

    Args:
        assets: List of MediaAsset dicts (from asset manifest).
        output_dir: Directory to write upload manifest.
        project_id: WoopSocial project ID for the uploads.
                    If empty, uses a placeholder for manual assignment.

    Returns:
        List of UploadRecords.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    records: list[UploadRecord] = []

    for asset in assets:
        request_id = asset.get("request_id", "")
        platform = asset.get("platform", "")
        topic = asset.get("topic", "")
        asset_type = asset.get("asset_type", "")
        local_path = asset.get("file_path", "")
        status = asset.get("status", "")

        # Skip non-generated assets
        if status in ("skipped", "pending"):
            logger.info("Skipping upload for %s (status=%s)", request_id, status)
            records.append(UploadRecord(
                request_id=request_id,
                platform=platform,
                topic=topic,
                asset_type=asset_type,
                local_path=local_path,
                file_size_bytes=0,
                status="skipped",
                error=f"Asset status is '{status}'",
            ))
            continue

        if not local_path or not Path(local_path).exists():
            logger.warning("Asset file not found: %s", local_path)
            records.append(UploadRecord(
                request_id=request_id,
                platform=platform,
                topic=topic,
                asset_type=asset_type,
                local_path=local_path,
                file_size_bytes=0,
                status="failed",
                error=f"File not found: {local_path}",
            ))
            continue

        file_path = Path(local_path)
        file_size = file_path.stat().st_size
        logger.info("Uploading %s (%d bytes) for %s / %s", file_path.name, file_size, platform, topic)

        # ── WoopSocial Upload Session ────────────────────────────────────
        # The actual MCP call to `media_uploads_create_session` is handled
        # by the orchestrator. We produce a call spec for each upload.
        call_spec = {
            "request_id": request_id,
            "platform": platform,
            "file_path": local_path,
            "file_size_bytes": file_size,
            "project_id": project_id or "${WOOP_PROJECT_ID}",
        }
        spec_path = output_dir / f"upload-{request_id}.spec.json"
        try:
            with open(spec_path, "w", encoding="utf-8") as f:
                json.dump(call_spec, f, indent=2)
        except OSError as exc:
            logger.warning("Failed to write upload spec: %s", exc)

        # For v1, record as pending upload — orchestrator completes via MCP
        records.append(UploadRecord(
            request_id=request_id,
            platform=platform,
            topic=topic,
            asset_type=asset_type,
            local_path=local_path,
            file_size_bytes=file_size,
            status="pending",  # pending = WoopSocial MCP call not yet made
            media_id="",
            metadata={"call_spec": str(spec_path)},
        ))

    return records


def write_upload_manifest(records: list[UploadRecord], output_path: Path) -> None:
    """Write the upload manifest to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "generated_at": datetime.now().isoformat(),
        "total_uploads": len(records),
        "uploaded": sum(1 for r in records if r.status == "uploaded"),
        "pending": sum(1 for r in records if r.status == "pending"),
        "failed": sum(1 for r in records if r.status == "failed"),
        "skipped": sum(1 for r in records if r.status == "skipped"),
        "media_ids": {
            r.request_id: r.media_id
            for r in records if r.media_id
        },
        "records": [r.to_dict() for r in records],
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    logger.info("Wrote upload manifest to %s", output_path)


def read_upload_manifest(manifest_path: Path) -> list[dict]:
    """Read an upload manifest JSON file back."""
    if not manifest_path.exists():
        logger.error("Upload manifest not found: %s", manifest_path)
        return []
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("records", [])
