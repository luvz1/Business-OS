#!/usr/bin/env python3
"""
Cloudinary Upload — Uploads media files to Cloudinary for public URL hosting.

Used by the publishing pipeline to give YouTube videos a publicly accessible URL
that Buffer can use for posting.

Usage:
    # Upload a video and print the URL
    python Scripts/posting/cloudinary_upload.py --file path/to/video.mp4

    # Upload and update a buffer-outbox JSON with the resulting URL
    python Scripts/posting/cloudinary_upload.py --file path/to/video.mp4 --update-outbox outbox.json

    # As a module
    from cloudinary_upload import upload_to_cloudinary
    url = upload_to_cloudinary("path/to/video.mp4")
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Optional

try:
    from dotenv import load_dotenv
except ImportError:
    pass

import cloudinary
import cloudinary.uploader
import cloudinary.api


# ── Paths ──────────────────────────────────────────────────────────────────

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
DPB_ENV = ROOT / "Businesses" / "Digital-Products-Business" / ".env"


def _load_config():
    """Load Cloudinary credentials from DPB .env."""
    if DPB_ENV.exists():
        load_dotenv(DPB_ENV)

    cloud_name = os.getenv("CLOUDINARY_CLOUD_NAME")
    api_key = os.getenv("CLOUDINARY_API_KEY")
    api_secret = os.getenv("CLOUDINARY_API_SECRET")

    if not all([cloud_name, api_key, api_secret]):
        print("[CLOUDINARY] ERROR: Missing Cloudinary credentials in DPB .env")
        print(f"[CLOUDINARY]   CLOUD_NAME={'set' if cloud_name else 'MISSING'}")
        print(f"[CLOUDINARY]   API_KEY={'set' if api_key else 'MISSING'}")
        print(f"[CLOUDINARY]   API_SECRET={'set' if api_secret else 'MISSING'}")
        sys.exit(1)

    cloudinary.config(
        cloud_name=cloud_name,
        api_key=api_key,
        api_secret=api_secret,
    )


def upload_to_cloudinary(
    file_path: str,
    public_id: Optional[str] = None,
    resource_type: str = "video",
    folder: str = "youtube-shorts",
    overwrite: bool = True,
) -> Optional[str]:
    """Upload a file to Cloudinary and return its public URL.

    Args:
        file_path: Absolute or relative path to the file on disk.
        public_id: Optional custom public ID (default: auto-generated).
        resource_type: 'video', 'image', or 'raw'.
        folder: Cloudinary folder to place the file in.
        overwrite: Whether to overwrite an existing file with the same ID.

    Returns:
        The full public URL (https://res.cloudinary.com/...), or None on failure.
    """
    _load_config()

    file_path = str(Path(file_path).resolve())
    if not os.path.isfile(file_path):
        print(f"[CLOUDINARY] ERROR: File not found: {file_path}")
        return None

    file_size = os.path.getsize(file_path)
    print(f"[CLOUDINARY] Uploading: {file_path} ({file_size / 1024 / 1024:.1f} MB)")

    try:
        result = cloudinary.uploader.upload(
            file_path,
            resource_type=resource_type,
            public_id=public_id,
            folder=folder,
            overwrite=overwrite,
        )
        url = result.get("secure_url") or result.get("url")
        if url:
            print(f"[CLOUDINARY] ✅ Uploaded: {url}")
            return url
        else:
            print(f"[CLOUDINARY] ERROR: Upload succeeded but no URL returned")
            print(f"[CLOUDINARY]   Result keys: {list(result.keys())}")
            return None

    except Exception as e:
        print(f"[CLOUDINARY] ERROR: Upload failed: {e}")
        return None


def update_outbox(outbox_path: str, video_url: str) -> bool:
    """Update a buffer-outbox JSON with the Cloudinary URL.

    Sets:
        media.public_url = video_url
        media.needs_upload = False
        buffer_mcp.assets[0].video.url = video_url  (if assets exist)
        buffer_mcp.assets = [{"video": {"url": video_url}}]  (if no assets)

    Args:
        outbox_path: Path to the buffer-outbox JSON file.
        video_url: The public Cloudinary URL.

    Returns:
        True if updated, False on error.
    """
    path = Path(outbox_path)
    if not path.exists():
        print(f"[CLOUDINARY] ERROR: Outbox not found: {outbox_path}")
        return False

    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except json.JSONDecodeError as e:
        print(f"[CLOUDINARY] ERROR: Invalid JSON in outbox: {e}")
        return False

    # Set media.public_url
    if "media" not in data:
        data["media"] = {}
    data["media"]["public_url"] = video_url
    data["media"]["needs_upload"] = False

    # Set buffer_mcp.assets[0].video.url
    if "buffer_mcp" not in data:
        data["buffer_mcp"] = {}

    bmcp = data["buffer_mcp"]
    assets = bmcp.get("assets")
    if assets and len(assets) > 0:
        if "video" not in assets[0]:
            assets[0]["video"] = {}
        assets[0]["video"]["url"] = video_url
    else:
        bmcp["assets"] = [{"video": {"url": video_url}}]

    # Write back
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    print(f"[CLOUDINARY] ✅ Updated outbox: {path.name}")
    return True


def main():
    parser = argparse.ArgumentParser(
        description="Upload media to Cloudinary for public URL hosting"
    )
    parser.add_argument(
        "--file", "-f",
        required=True,
        help="Path to the file to upload",
    )
    parser.add_argument(
        "--folder",
        default="youtube-shorts",
        help="Cloudinary folder (default: youtube-shorts)",
    )
    parser.add_argument(
        "--public-id",
        help="Optional custom public ID",
    )
    parser.add_argument(
        "--resource-type",
        default="video",
        choices=["video", "image", "raw"],
        help="Resource type (default: video)",
    )
    parser.add_argument(
        "--update-outbox",
        help="Path to buffer-outbox JSON to update with the uploaded URL",
    )
    args = parser.parse_args()

    # Upload
    url = upload_to_cloudinary(
        file_path=args.file,
        public_id=args.public_id,
        resource_type=args.resource_type,
        folder=args.folder,
    )

    if not url:
        sys.exit(1)

    # Update outbox if requested
    if args.update_outbox:
        if not update_outbox(args.update_outbox, url):
            sys.exit(1)

    # Print URL for piping / capture
    print(url)


if __name__ == "__main__":
    main()
