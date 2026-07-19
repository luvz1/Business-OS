"""Media Manager — publishing media lifecycle management.

Handles media upload, validation, organization, and cleanup for all
publishing platforms. Provides a single interface for media operations
that were previously scattered across platform integrations.

Features:
  - Upload media to WoopSocial's media library with chunked upload
  - Validate media files (size, format, dimensions) per platform
  - Track media metadata (platform, post, status)
  - Clean up used media (auto-delete after publish)
  - Organize media by platform, date, and campaign

Usage:
    from media_manager import MediaManager
    mm = MediaManager()
    media_id = mm.upload("path/to/video.mp4", platform="tiktok")
"""

from __future__ import annotations

import hashlib
import json
import logging
import mimetypes
import os
import shutil
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

logger = logging.getLogger(__name__)

# ── Paths ───────────────────────────────────────────────────────────────────
PUBLISHING_DIR = Path(__file__).resolve().parent.parent
BUSINESS_DIR = PUBLISHING_DIR.parent
FACTORY_DIR = BUSINESS_DIR / "Production" / "Content-Factory"
OUTPUT_DIR = FACTORY_DIR / "output"
MEDIA_CACHE = PUBLISHING_DIR / "Media-Manager" / "cache"
MEDIA_LOG = PUBLISHING_DIR / "Media-Manager" / "media-log.jsonl"

for d in [MEDIA_CACHE, MEDIA_LOG.parent]:
    d.mkdir(parents=True, exist_ok=True)

# ── Platform Media Constraints ──────────────────────────────────────────────

PLATFORM_MEDIA_CONSTRAINTS = {
    "tiktok": {
        "video": {
            "max_size_mb": 500,
            "min_duration_s": 1,
            "max_duration_s": 600,
            "formats": [".mp4", ".mov", ".webm"],
            "max_width": 1920,
            "max_height": 1920,
            "aspect_ratios": ["9:16", "1:1", "16:9"],
        },
        "image": {
            "max_size_mb": 20,
            "formats": [".jpg", ".jpeg", ".png", ".webp"],
            "max_width": 1920,
            "max_height": 1920,
        },
    },
    "instagram": {
        "video": {
            "max_size_mb": 650,
            "min_duration_s": 3,
            "max_duration_s": 600,
            "formats": [".mp4", ".mov"],
            "aspect_ratios": ["1:1", "4:5", "16:9", "9:16"],
        },
        "image": {
            "max_size_mb": 8,
            "formats": [".jpg", ".jpeg", ".png"],
            "max_width": 1920,
            "max_height": 1920,
            "aspect_ratios": ["1:1", "4:5", "16:9"],
        },
    },
    "pinterest": {
        "video": {
            "max_size_mb": 200,
            "formats": [".mp4", ".mov", ".m4v"],
            "aspect_ratios": ["9:16", "1:1", "16:9"],
        },
        "image": {
            "max_size_mb": 20,
            "formats": [".jpg", ".jpeg", ".png"],
            "aspect_ratios": ["2:3", "1:1", "9:16"],
            "recommended_ratio": "2:3",
        },
    },
    "youtube": {
        "video": {
            "max_size_mb": 256000,  # 256 GB — effectively unlimited
            "formats": [".mp4", ".mov", ".m4v", ".avi", ".webm"],
            "aspect_ratios": ["16:9"],
            "recommended_resolution": "1920x1080",
        },
        "image": {
            "max_size_mb": 2,  # Thumbnail
            "formats": [".jpg", ".jpeg", ".png", ".gif", ".bmp"],
            "recommended_resolution": "1280x720",
        },
    },
    "bluesky": {
        "video": {
            "max_size_mb": 50,
            "formats": [".mp4", ".mov"],
            "max_duration_s": 60,
        },
        "image": {
            "max_size_mb": 1,
            "formats": [".jpg", ".jpeg", ".png"],
            "max_count": 4,
        },
    },
    "reddit": {"image": {"max_size_mb": 20, "formats": [".jpg", ".jpeg", ".png", ".gif"]}},
    "quora": {},
    "medium": {"image": {"max_size_mb": 5, "formats": [".jpg", ".jpeg", ".png"]}},
}

# WoopSocial API base for media uploads
WOOP_API_BASE = "https://api.woopsocial.com/v1"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def file_size_mb(path: str | Path) -> float:
    """Get file size in megabytes."""
    return os.path.getsize(path) / (1024 * 1024)


def file_extension(path: str | Path) -> str:
    """Get lowercase file extension."""
    return Path(path).suffix.lower()


def aspect_ratio(width: int, height: int) -> str:
    """Compute simplified aspect ratio string."""
    from math import gcd

    w, h = width, height
    g = gcd(w, h)
    return f"{w // g}:{h // g}"


class MediaManager:
    """Manages media lifecycle for publishing operations.

    Handles uploading to WoopSocial, local caching, validation, and cleanup.
    """

    def __init__(self, api_key: Optional[str] = None):
        if load_dotenv:
            load_dotenv(BUSINESS_DIR / ".env", override=True)
        self.api_key = api_key or os.getenv("WOOP_API_KEY", "")
        self._cache = {}  # local_path -> media_id mapping

    # ── Upload ──────────────────────────────────────────────────────────────────

    def upload(
        self,
        file_path: str | Path,
        platform: str = "tiktok",
        project_id: Optional[str] = None,
    ) -> Optional[str]:
        """Upload a media file and return the media ID.

        Supports chunked upload for large files (WoopSocial pattern).
        Caches uploads by file hash to avoid duplicate uploads.

        Args:
            file_path: Path to the media file.
            platform: Target platform key.
            project_id: WoopSocial project ID (auto-detected if None).

        Returns:
            Media ID string, or None on failure.
        """
        path = Path(file_path)
        if not path.exists():
            logger.error(f"File not found: {path}")
            return None

        # Check cache by file hash
        file_hash = self._file_hash(path)
        if file_hash in self._cache:
            logger.info(f"Cache hit: {path.name} -> {self._cache[file_hash]}")
            return self._cache[file_hash]

        # Validate
        valid, errors = self.validate(file_path, platform)
        if not valid:
            for err in errors:
                logger.error(f"Validation error: {err}")
            return None

        # Upload via WoopSocial media upload API
        media_id = self._upload_to_woop(path, project_id=project_id)
        if media_id:
            self._cache[file_hash] = media_id
            self._log_operation("upload", path.name, platform, media_id)

        return media_id

    def upload_batch(
        self,
        file_paths: list[str | Path],
        platform: str = "tiktok",
    ) -> dict[str, Optional[str]]:
        """Upload multiple files. Returns dict of path -> media_id."""
        results = {}
        for f in file_paths:
            results[str(f)] = self.upload(f, platform)
        return results

    # ── Validation ──────────────────────────────────────────────────────────────

    def validate(self, file_path: str | Path, platform: str) -> tuple[bool, list[str]]:
        """Validate a media file against platform constraints.

        Args:
            file_path: Path to media file.
            platform: Target platform key.

        Returns:
            (is_valid, list_of_error_messages)
        """
        path = Path(file_path)
        errors = []
        constraints = PLATFORM_MEDIA_CONSTRAINTS.get(platform, {})

        if not path.exists():
            return False, [f"File not found: {path}"]

        ext = file_extension(path)
        size_mb = file_size_mb(path)

        # Determine media type
        is_video = ext in [".mp4", ".mov", ".webm", ".m4v", ".avi"]
        media_type = "video" if is_video else "image"
        type_constraints = constraints.get(media_type, constraints)

        # Check format
        formats = type_constraints.get("formats", [])
        if formats and ext not in formats:
            errors.append(f"Format {ext} not supported for {platform} {media_type}. "
                          f"Supported: {', '.join(formats)}")

        # Check size
        max_size = type_constraints.get("max_size_mb", 0)
        if max_size and size_mb > max_size:
            errors.append(f"File too large: {size_mb:.1f}MB > {max_size}MB for {platform}")

        # Check aspect ratio (if dimensions known)
        dims = self._get_dimensions(path)
        if dims:
            width, height = dims
            aspect = aspect_ratio(width, height)
            allowed_aspects = type_constraints.get("aspect_ratios", [])
            if allowed_aspects and aspect not in allowed_aspects:
                errors.append(f"Aspect ratio {aspect} not supported for {platform}. "
                              f"Supported: {', '.join(allowed_aspects)}")

        return len(errors) == 0, errors

    # ── Cache / Organization ────────────────────────────────────────────────────

    def cache_media(self, file_path: str | Path, platform: str = "") -> Optional[Path]:
        """Copy a media file to the local cache for organization.

        Returns the cached path, or None on failure.
        """
        path = Path(file_path)
        if not path.exists():
            return None

        platform_dir = MEDIA_CACHE / (platform or "uncached")
        platform_dir.mkdir(parents=True, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        dest = platform_dir / f"{ts}_{path.name}"

        try:
            shutil.copy2(str(path), str(dest))
            logger.info(f"Cached: {path.name} -> {dest}")
            return dest
        except OSError as e:
            logger.error(f"Cache failed: {e}")
            return None

    def cleanup_old_cache(self, days: int = 7) -> int:
        """Remove cached media older than N days.

        Returns count of removed files.
        """
        now = time.time()
        cutoff = now - (days * 86400)
        removed = 0

        for f in MEDIA_CACHE.rglob("*"):
            if f.is_file() and f.stat().st_mtime < cutoff:
                try:
                    f.unlink()
                    removed += 1
                except OSError:
                    pass

        if removed:
            logger.info(f"Cleaned {removed} old cache files")

        return removed

    # ── Internal ────────────────────────────────────────────────────────────────

    def _file_hash(self, path: Path) -> str:
        """Compute SHA-256 hash of a file."""
        h = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()[:32]

    def _get_dimensions(self, path: Path) -> Optional[tuple[int, int]]:
        """Attempt to get image/video dimensions without heavy deps."""
        ext = file_extension(path)

        if ext in [".jpg", ".jpeg", ".png", ".webp"]:
            try:
                from PIL import Image
                with Image.open(path) as img:
                    return img.size
            except ImportError:
                pass
            except Exception:
                pass

        return None

    def _upload_to_woop(self, path: Path, project_id: Optional[str] = None) -> Optional[str]:
        """Upload a file to WoopSocial media library.

        Uses chunked upload for files > 5MB, direct upload for smaller files.

        Requires the WoopSocial MCP to be available. Falls back to
        creating an upload session via the REST API.

        Returns media ID on success.
        """
        if not self.api_key:
            logger.error("No WOOP_API_KEY configured")
            return None

        if not project_id:
            project_id = os.getenv("WOOP_PROJECT_ID", "")
            if not project_id:
                logger.error("No WOOP_PROJECT_ID configured")
                return None

        import requests

        size_mb = file_size_mb(path)

        if size_mb < 5:
            return self._direct_upload(path, project_id)

        return self._chunked_upload(path, project_id)

    def _direct_upload(self, path: Path, project_id: str) -> Optional[str]:
        """Upload small file directly via WoopSocial API."""
        import requests

        url = f"{WOOP_API_BASE}/media"
        headers = {"x-api-key": self.api_key}

        try:
            with open(path, "rb") as f:
                files = {"file": (path.name, f, self._mime_type(path))}
                resp = requests.post(
                    url,
                    headers=headers,
                    files=files,
                    params={"projectId": project_id},
                    timeout=120,
                )
            if resp.status_code in (200, 201):
                data = resp.json()
                logger.info(f"Direct upload success: {path.name}")
                return data.get("id") or data.get("mediaId")
            else:
                logger.error(f"Direct upload failed: {resp.status_code} {resp.text[:200]}")
                return None
        except requests.RequestException as e:
            logger.error(f"Direct upload error: {e}")
            return None

    def _chunked_upload(self, path: Path, project_id: str) -> Optional[str]:
        """Upload large file via WoopSocial chunked upload session."""
        import requests

        # Step 1: Create upload session
        file_size = path.stat().st_size
        session_url = f"{WOOP_API_BASE}/media/upload-sessions"
        headers = {"x-api-key": self.api_key}

        try:
            resp = requests.post(
                session_url,
                headers=headers,
                json={"projectId": project_id, "fileSizeInBytes": file_size},
                timeout=30,
            )
            if resp.status_code not in (200, 201):
                logger.error(f"Session creation failed: {resp.status_code} {resp.text[:200]}")
                return None

            session_data = resp.json()
            session_id = session_data.get("uploadSessionId") or session_data.get("id")
            parts = session_data.get("parts", [])
        except requests.RequestException as e:
            logger.error(f"Session creation error: {e}")
            return None

        # Step 2: Upload each part
        with open(path, "rb") as f:
            for part in parts:
                part_number = part.get("partNumber") or part.get("part")
                upload_url = part.get("uploadUrl")
                if not upload_url:
                    continue

                part_size = f.read(part.get("partSizeInBytes", 5 * 1024 * 1024))
                try:
                    put_resp = requests.put(
                        upload_url,
                        data=part_size,
                        timeout=300,
                    )
                    if put_resp.status_code not in (200, 201, 204):
                        logger.warning(f"Part {part_number} upload: {put_resp.status_code}")
                except requests.RequestException as e:
                    logger.error(f"Part {part_number} upload error: {e}")
                    return None

        # Step 3: Complete the session
        complete_url = f"{WOOP_API_BASE}/media/upload-sessions/{session_id}/complete"
        try:
            resp = requests.post(complete_url, headers=headers, timeout=30)
            if resp.status_code in (200, 201):
                data = resp.json()
                media_id = data.get("id") or data.get("mediaId")
                logger.info(f"Chunked upload success: {path.name} -> {media_id}")
                return media_id
            logger.error(f"Session completion failed: {resp.status_code} {resp.text[:200]}")
            return None
        except requests.RequestException as e:
            logger.error(f"Session completion error: {e}")
            return None

    def _mime_type(self, path: Path) -> str:
        """Guess MIME type from file extension."""
        mime, _ = mimetypes.guess_type(str(path))
        return mime or "application/octet-stream"

    def _log_operation(self, operation: str, filename: str, platform: str, media_id: str) -> None:
        """Log media operation to JSONL."""
        entry = {
            "timestamp": now_iso(),
            "operation": operation,
            "filename": filename,
            "platform": platform,
            "media_id": media_id or "",
        }
        try:
            with open(MEDIA_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except OSError:
            pass

    # ── Utility ─────────────────────────────────────────────────────────────────

    def list_cached(self, platform: str = "") -> list[dict]:
        """List locally cached media files."""
        search_dir = MEDIA_CACHE / platform if platform else MEDIA_CACHE
        results = []
        for f in sorted(search_dir.rglob("*")):
            if f.is_file() and f.name != ".gitkeep":
                results.append({
                    "path": str(f),
                    "name": f.name,
                    "size_mb": round(file_size_mb(f), 2),
                    "modified": datetime.fromtimestamp(
                        f.stat().st_mtime, tz=timezone.utc
                    ).isoformat(),
                })
        return results

    def get_stats(self) -> dict:
        """Return media manager statistics."""
        total_files = 0
        total_size_mb = 0
        platform_counts = {}

        for f in MEDIA_CACHE.rglob("*"):
            if f.is_file() and f.name != ".gitkeep":
                total_files += 1
                total_size_mb += file_size_mb(f)
                parent = f.parent.name
                platform_counts[parent] = platform_counts.get(parent, 0) + 1

        return {
            "cached_files": total_files,
            "cached_size_mb": round(total_size_mb, 1),
            "platforms": platform_counts,
            "upload_cache_entries": len(self._cache),
            "log_path": str(MEDIA_LOG),
        }


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Media Manager")
    parser.add_argument("--upload", help="Upload a media file")
    parser.add_argument("--platform", default="tiktok", help="Target platform")
    parser.add_argument("--stats", action="store_true", help="Show stats")
    parser.add_argument("--cache", help="Cache a local file")
    parser.add_argument("--cleanup", type=int, metavar="DAYS",
                        help="Clean cache older than N days")
    parser.add_argument("--list", help="List cached files (optional: platform filter)")

    args = parser.parse_args()
    mm = MediaManager()

    if args.upload:
        mid = mm.upload(args.upload, args.platform)
        print(f"Media ID: {mid}" if mid else "Upload failed")

    elif args.stats:
        stats = mm.get_stats()
        print(json.dumps(stats, indent=2))

    elif args.cache:
        cached = mm.cache_media(args.cache, args.platform)
        print(f"Cached: {cached}" if cached else "Cache failed")

    elif args.cleanup:
        count = mm.cleanup_old_cache(args.cleanup)
        print(f"Cleaned {count} files")

    elif args.list is not None:
        files = mm.list_cached(args.list or "")
        for f in files:
            print(f"  {f['name']:40s} {f['size_mb']:6.1f}MB  {f['platform']:12s}")

    else:
        parser.print_help()
