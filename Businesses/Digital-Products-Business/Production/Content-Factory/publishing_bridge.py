"""Publishing Bridge — Multi-Platform Publishing with Persistent Logging.

Routes content to the correct publishing channel:
  - WoopSocial (REST API): TikTok, Instagram, Pinterest
  - Buffer (MCP outbox): YouTube Shorts, Bluesky
  - Disk save (manual): Reddit, Quora, Medium

Buffer-routed platforms save structured JSON to a buffer-outbox/ directory.
Claude Code picks up outbox items and pushes them through the Buffer MCP.

Every publish action is logged persistently to `Analytics/publishing-log.json`
so the full history survives session restarts.

Usage:
    from publishing_bridge import PublishingBridge

    bridge = PublishingBridge()
    result = bridge.publish(
        video_path="renders/video.mp4",
        content={"caption": "...", "hashtags": [...]},
        platform="tiktok",
        schedule="2026-07-05T10:00:00Z",
    )
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, short_id, safe

# ── Persistent Publish Log Path ────────────────────────────────────────────────
PUBLISH_LOG_PATH = (
    Path(__file__).resolve().parent.parent.parent / "Analytics" / "publishing-log.json"
)

# ── WoopSocial API Config ──────────────────────────────────────────────────────
WOOP_BASE_URL = "https://api.woopsocial.com/v1"
WOOP_MEDIA_SESSIONS_URL = f"{WOOP_BASE_URL}/media/upload-sessions"
WOOP_MEDIA_URL = f"{WOOP_BASE_URL}/media"
WOOP_POSTS_URL = f"{WOOP_BASE_URL}/posts"
WOOP_SOCIAL_ACCOUNTS_URL = f"{WOOP_BASE_URL}/social-accounts"
WOOP_PROJECTS_URL = f"{WOOP_BASE_URL}/projects"

# Project and account IDs (from WoopSocial MCP discovery)
WOOP_PROJECT_ID = "137078984872558592"
WOOP_ACCOUNTS = {
    "tiktok":      "141093572425285632",   # thecalmmindz (verified live 2026-07-06)
    "instagram":   "141831129308069888",   # dcalmmind (verified live 2026-07-06)
    "pinterest":   "141088766566596608",   # thecalmmindz (verified live 2026-07-06)
}

# Media size limits per platform
MEDIA_MAX_SIZE = {
    "tiktok":       500 * 1024 * 1024,  # 500 MB
    "instagram":    250 * 1024 * 1024,  # 250 MB
    "pinterest":    100 * 1024 * 1024,  # 100 MB
}

SUPPORTED_WOOP_PLATFORMS = {"tiktok", "instagram", "pinterest"}

# Buffer-routed platforms (content saved to outbox for MCP publishing)
BUFFER_ROUTED_PLATFORMS = {"youtube", "bluesky"}
BUFFER_OUTBOX_DIR = OUTPUT_DIR / "buffer-outbox"

# ── Platform-Specific Publishing Config ────────────────────────────────────────

PLATFORM_CONFIG = {
    "tiktok": {
        "post_type": "VIDEO",
        "privacy_level": "PUBLIC_TO_EVERYONE",
        "allow_comment": True,
        "allow_duet": True,
        "allow_stitch": True,
        "is_branded_content": False,
        "is_your_brand": True,
        "auto_add_music": False,
    },
    "instagram": {
        "post_type": "POST",       # Default: POST (single image). Override: REEL (video), CAROUSEL (multi-image)
    },
    "pinterest": {
        "board_id": "thecalmmindz/nervous-system-regulation",
    },
    "youtube": {
        "title_prefix": "YouTube Shorts",
        "privacy": "public",
        "category": "22",  # People & Blogs
        "tags": ["mindfulness", "anxiety relief", "nervous system"],
    },
    "bluesky": {
        "max_chars": 300,
        "max_hashtags": 3,
        "link_support": "yes",
    },
    "reddit": {
        "subreddit": "r/AnxietyHelp",
        "flair": "Resource",
    },
}


class PublishingBridge:
    """Publishes optimized content to social platforms via WoopSocial API.

    Handles:
      - Media upload (chunked for large files)
      - Post creation with platform-specific payloads
      - Scheduling
      - Fallback save for non-WoopSocial platforms
    """

    def __init__(self, project_id: str = WOOP_PROJECT_ID):
        self.id = short_id()
        self.project_id = project_id
        self.api_key = os.getenv("WOOP_API_KEY", "")
        self.publish_log = []
        self._log_path = PUBLISH_LOG_PATH

        # Load persistent publish log from disk
        self._load_persistent_log()

        if not self.api_key:
            print("[PUBLISH] WARNING: WOOP_API_KEY not set — "
                  "publishing will save to disk instead.")

    # ── Persistent Logging ──────────────────────────────────────────────────────

    def _load_persistent_log(self) -> None:
        """Load publish log from disk into self.publish_log."""
        try:
            if self._log_path.exists():
                raw = self._log_path.read_text(encoding="utf-8").strip()
                if raw:
                    data = json.loads(raw)
                    if isinstance(data, list):
                        self.publish_log = data
                        print(f"[PUBLISH] Loaded {len(data)} entries from "
                              f"publish log: {self._log_path.name}")
        except (json.JSONDecodeError, OSError) as exc:
            print(f"[PUBLISH] Could not load publish log ({exc}) — "
                  f"starting fresh")

    def _save_persistent_log(self) -> None:
        """Write the entire publish log to disk atomically."""
        try:
            self._log_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._log_path.with_suffix(".tmp")
            tmp.write_text(
                json.dumps(self.publish_log, indent=2, default=str),
                encoding="utf-8",
            )
            tmp.replace(self._log_path)
        except OSError as exc:
            print(f"[PUBLISH] Could not save publish log: {exc}")

    def get_publish_history(
        self,
        platform: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict]:
        """Return filtered publish history from the persistent log.

        Args:
            platform: Optional filter by platform key (e.g. 'tiktok').
            limit: Max entries to return (newest first).

        Returns:
            List of publish log entries, newest first.
        """
        entries = list(reversed(self.publish_log))
        if platform:
            entries = [e for e in entries if e.get("platform") == platform]
        return entries[:limit]

    # ── Public API ──────────────────────────────────────────────────────────────

    def publish(
        self,
        video_path: Optional[str] = None,
        image_path: Optional[str] = None,
        content: Optional[dict] = None,
        platform: str = "tiktok",
        schedule: Optional[str] = None,
        dry_run: bool = False,
        post_type: Optional[str] = None,
    ) -> dict:
        """Publish content to a social platform.

        Routes by platform:
          - WoopSocial (REST API):  tiktok, instagram, pinterest
          - Buffer (MCP outbox):    youtube, bluesky
          - Disk save (manual):     reddit, quora, medium

        Args:
            video_path: Path to video file (for video platforms).
            image_path: Path to image file (for image-only platforms).
            content: Dict with caption, hashtags, title, link, etc.
            platform: Target platform key.
            schedule: ISO 8601 datetime for scheduled posting (None = publish now).
            dry_run: If True, validate only — don't actually publish.
            post_type: Override platform post type. Auto-detected from file when omitted:
                       Instagram: image->POST, video->REEL, multi-image->CAROUSEL
                       TikTok:    image->PHOTO, video->VIDEO

        Returns:
            Dict with publish result: status, post_id, platform, url, errors.
        """
        content = content or {}
        # Fall back to image_path from content dict when not passed as parameter
        content_image = content.get("image_path")
        payload_path = video_path or image_path or content_image or ""

        # Auto-detect post_type from file extension if not specified
        if not post_type and payload_path and platform in ("instagram", "tiktok"):
            ext = payload_path.lower()
            if platform == "instagram":
                if ext.endswith((".mp4", ".mov", ".avi", ".webm", ".gif")):
                    post_type = "REEL"
                elif content and content.get("image_paths") and len(content["image_paths"]) > 1:
                    post_type = "CAROUSEL"
                else:
                    post_type = "POST"  # single image
            elif platform == "tiktok":
                if ext.endswith((".mp4", ".mov", ".avi", ".webm")):
                    post_type = "VIDEO"
                else:
                    post_type = "PHOTO"  # image post

        # Store post_type in content for downstream use
        if post_type:
            content["post_type"] = post_type

        print(f"\n[PUBLISH] {'='*50}")
        print(f"[PUBLISH] Publishing to {platform.upper()}")
        print(f"[PUBLISH] {'='*50}")

        # ── WoopSocial platforms ──────────────────────────────────────────
        if platform in SUPPORTED_WOOP_PLATFORMS and self.api_key:
            return self._publish_via_woop(
                file_path=payload_path,
                content=content,
                platform=platform,
                schedule=schedule,
                dry_run=dry_run,
                post_type=content.get("post_type"),
            )
        # ── Buffer-routed platforms (MCP outbox) ──────────────────────────
        if platform in BUFFER_ROUTED_PLATFORMS:
            return self._save_for_buffer_publish(
                file_path=payload_path,
                content=content,
                platform=platform,
                schedule=schedule,
                dry_run=dry_run,
            )

        # ── Fallback for manual-publish platforms ─────────────────────────
        return self._save_for_manual_publish(
            file_path=payload_path,
            content=content,
            platform=platform,
            dry_run=dry_run,
        )

    def publish_batch(
        self,
        items: list[dict],
        dry_run: bool = False,
    ) -> list[dict]:
        """Publish multiple items across platforms sequentially.

        Each item: {video_path, content, platform, schedule}
        """
        results = []
        for item in items:
            result = self.publish(
                video_path=item.get("video_path"),
                image_path=item.get("image_path"),
                content=item.get("content"),
                platform=item.get("platform", "tiktok"),
                schedule=item.get("schedule"),
                dry_run=dry_run,
            )
            results.append(result)
            # Small delay between publishes to avoid rate limits
            time.sleep(1)
        return results

    def validate(self, content: dict, platform: str) -> dict:
        """Validate content for a platform without publishing."""
        return self.publish(
            content=content,
            platform=platform,
            dry_run=True,
        )

    # ── WoopSocial Publishing ─────────────────────────────────────────────────

    def _publish_via_woop(
        self,
        file_path: str,
        content: dict,
        platform: str,
        schedule: Optional[str] = None,
        dry_run: bool = False,
        post_type: Optional[str] = None,
    ) -> dict:
        """Publish via WoopSocial REST API."""
        social_account_id = WOOP_ACCOUNTS.get(platform)
        if not social_account_id:
            return {
                "status": "error",
                "platform": platform,
                "error": f"No WoopSocial account configured for {platform}",
            }

        media_id = None

        # Step 1: Upload media if file exists
        if file_path and os.path.isfile(file_path) and not dry_run:
            media_id = self._upload_media(file_path, platform)
            if not media_id:
                return {
                    "status": "error",
                    "platform": platform,
                    "error": f"Media upload failed for {file_path}",
                }
            print(f"[PUBLISH] Media uploaded: {media_id}")

        # Step 2: Validate post
        post_payload = self._build_post_payload(
            media_id=media_id,
            content=content,
            platform=platform,
            social_account_id=social_account_id,
            schedule=schedule,
            post_type=content.get("post_type"),
        )

        if dry_run:
            print(f"[PUBLISH] DRY RUN — Validating post for {platform}")
            validation = self._call_woop_api("POST", f"{WOOP_POSTS_URL}/validate",
                                               post_payload)
            return {
                "status": "validated" if validation else "validation_failed",
                "platform": platform,
                "validation": validation,
                "dry_run": True,
            }

        # Step 3: Create post
        result = self._call_woop_api("POST", WOOP_POSTS_URL, post_payload)
        if result:
            post_id = result.get("id", "")
            print(f"[PUBLISH] Post created: {post_id}")
            entry = {
                "timestamp": now_iso(),
                "bridger_id": self.id,
                "platform": platform,
                "post_id": post_id,
                "media_id": media_id,
                "scheduled": schedule or "now",
                "action": "woopsocial_publish",
            }
            self.publish_log.append(entry)
            self._save_persistent_log()
            return {"status": "published", "post_id": post_id, **entry}
        else:
            return {
                "status": "error",
                "platform": platform,
                "error": "WoopSocial API call failed",
            }

    def _upload_media(self, file_path: str, platform: str) -> Optional[str]:
        """Upload a file to WoopSocial media library via chunked upload.

        Returns media_id on success, None on failure.
        """
        max_size = MEDIA_MAX_SIZE.get(platform, 100 * 1024 * 1024)
        file_size = os.path.getsize(file_path)

        if file_size > max_size:
            print(f"[PUBLISH] File too large for {platform}: "
                  f"{file_size} > {max_size}")
            return None

        # Step 1: Create upload session
        session_data = self._call_woop_api(
            "POST", WOOP_MEDIA_SESSIONS_URL,
            {"fileSizeInBytes": file_size, "projectId": self.project_id},
        )
        if not session_data:
            return None

        upload_session_id = session_data.get("uploadSessionId", "")
        parts = session_data.get("parts", [])

        if not upload_session_id or not parts:
            print("[PUBLISH] Upload session creation returned no parts")
            return None

        # Step 2: Upload each chunk
        with open(file_path, "rb") as f:
            for part in parts:
                part_number = part.get("partNumber", 0)
                upload_url = part.get("uploadUrl", "")
                if not upload_url:
                    continue

                # Read the chunk
                chunk_size = part.get("sizeInBytes", 4 * 1024 * 1024)
                chunk_data = f.read(chunk_size)
                if not chunk_data and part_number > 0:
                    continue

                # Upload chunk
                try:
                    resp = requests.put(upload_url, data=chunk_data, timeout=120)
                    if resp.status_code not in (200, 201):
                        print(f"[PUBLISH] Chunk {part_number} upload "
                              f"failed: {resp.status_code}")
                        return None
                    print(f"[PUBLISH] Chunk {part_number + 1}/{len(parts)} uploaded")
                except requests.RequestException as e:
                    print(f"[PUBLISH] Chunk {part_number} error: {e}")
                    return None

        # Step 3: Complete session
        complete_data = self._call_woop_api(
            "POST",
            f"{WOOP_MEDIA_SESSIONS_URL}/{upload_session_id}/complete",
            {"uploadSessionId": upload_session_id},
        )
        if not complete_data:
            return None

        return complete_data.get("mediaId", "")

    def _build_post_payload(
        self,
        media_id: Optional[str],
        content: dict,
        platform: str,
        social_account_id: str,
        schedule: Optional[str] = None,
        post_type: Optional[str] = None,
    ) -> dict:
        """Build the WoopSocial post creation payload."""
        caption = content.get("formatted_caption", "") or content.get("caption", "")
        text = content.get("hook", "") + "\n\n" + caption if content.get("hook") else caption

        # Determine effective post_type: explicit > content-specified > config default
        effective_post_type = post_type or content.get("post_type") or ""

        # Build platform-specific payload
        if platform == "tiktok":
            cfg = PLATFORM_CONFIG["tiktok"]
            pt = effective_post_type or cfg["post_type"]
            social_account = {
                "platform": "TIKTOK",
                "socialAccountId": social_account_id,
                "postType": pt,
                "privacyLevel": cfg["privacy_level"],
                "allowComment": cfg["allow_comment"],
                "allowDuet": cfg["allow_duet"],
                "allowStitch": cfg["allow_stitch"],
                "isBrandedContent": cfg["is_branded_content"],
                "isYourBrand": cfg["is_your_brand"],
                "autoAddMusic": cfg["auto_add_music"],
            }
            if media_id:
                social_account["contentOverride"] = [
                    {"text": text, "media": [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]}
                ]

        elif platform == "instagram":
            cfg = PLATFORM_CONFIG["instagram"]
            pt = effective_post_type or cfg["post_type"]

            # Validate: REEL requires contentOverride with media, POST/STORY do too
            social_account = {
                "platform": "INSTAGRAM",
                "socialAccountId": social_account_id,
                "postType": pt,
            }

            # For CAROUSEL, pass multiple media IDs if available
            if pt == "CAROUSEL":
                media_ids = content.get("media_ids", [media_id] if media_id else [])
                if media_ids:
                    social_account["contentOverride"] = [{
                        "text": text,
                        "media": [{"type": "MEDIA_LIBRARY", "mediaId": mid} for mid in media_ids if mid],
                    }]
            elif media_id:
                social_account["contentOverride"] = [
                    {"text": text, "media": [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]}
                ]

        elif platform == "pinterest":
            board_id_str = PLATFORM_CONFIG["pinterest"]["board_id"]
            social_account = {
                "platform": "PINTEREST",
                "socialAccountId": social_account_id,
                "pinterestBoardId": board_id_str,
                "title": content.get("title", "") or content.get("hook", ""),
            }
            if media_id:
                social_account["contentOverride"] = [
                    {"text": text, "media": [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]}
                ]

        else:
            return {}

        # Build the post payload
        payload: dict = {
            "content": [
                {"text": text},
            ],
            "socialAccounts": [social_account],
        }

        # Schedule
        if schedule:
            payload["schedule"] = {
                "type": "SCHEDULE_FOR_LATER",
                "scheduledFor": schedule,
            }
        else:
            payload["schedule"] = {"type": "PUBLISH_NOW"}

        return payload

    # ── API Helper ─────────────────────────────────────────────────────────────

    def _call_woop_api(
        self, method: str, url: str, data: Optional[dict] = None
    ) -> Optional[dict]:
        """Make an authenticated call to the WoopSocial API."""
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "accept": "application/json",
            "content-type": "application/json",
        }

        try:
            if method == "POST":
                resp = requests.post(url, headers=headers, json=data, timeout=60)
            elif method == "GET":
                resp = requests.get(url, headers=headers, params=data, timeout=60)
            else:
                return None

            if resp.status_code in (200, 201):
                return resp.json()
            else:
                print(f"[WOOPAPI] Error {resp.status_code}: {resp.text[:300]}")
                return None

        except requests.RequestException as e:
            print(f"[WOOPAPI] Request failed: {e}")
            return None

    # ── Fallback Publishing (non-WoopSocial platforms) ─────────────────────────

    def _save_for_manual_publish(
        self,
        file_path: str,
        content: dict,
        platform: str,
        dry_run: bool = False,
    ) -> dict:
        """Save publish-ready content to disk for manual or Playwright posting."""
        publish_dir = OUTPUT_DIR / "pending-publishes" / platform
        publish_dir.mkdir(parents=True, exist_ok=True)

        timestamp = now_iso().replace(":", "-")
        filename = f"{platform}_{self.id}_{timestamp}"

        # Save content as JSON
        publish_data = {
            "platform": platform,
            "timestamp": timestamp,
            "bridger_id": self.id,
            "content": content,
            "file_path": file_path,
            "dry_run": dry_run,
        }

        json_path = publish_dir / f"{filename}.json"
        json_path.write_text(json.dumps(publish_data, indent=2), encoding="utf-8")
        print(f"[PUBLISH] Saved publish-ready bundle: {json_path}")

        # Copy file if present
        if file_path and os.path.isfile(file_path):
            import shutil
            ext = Path(file_path).suffix
            dest = publish_dir / f"{filename}{ext}"
            shutil.copy2(file_path, dest)
            print(f"[PUBLISH] Copied media: {dest}")

        entry = {
            "timestamp": timestamp,
            "platform": platform,
            "saved_to": str(json_path),
            "action": "manual_save",
        }
        self.publish_log.append(entry)
        self._save_persistent_log()

        return {"status": "saved_for_manual", "path": str(json_path), **entry}

    # ── Buffer MCP Publishing ─────────────────────────────────────────────────

    def _save_for_buffer_publish(
        self,
        file_path: str,
        content: dict,
        platform: str,
        schedule: Optional[str] = None,
        dry_run: bool = False,
    ) -> dict:
        """Save content for Buffer MCP publishing.

        Writes a structured JSON file to buffer-outbox/ that Claude Code
        picks up and publishes via the Buffer MCP tools.

        Buffer MCP createPost parameters per platform:
          - YouTube: channelId, text, assets=[{video: {url}}],
                     metadata={youtube: {title, categoryId, privacy}}
          - Bluesky: channelId, text, schedulingType, mode
        """
        buffer_outbox_dir = OUTPUT_DIR / "buffer-outbox"
        buffer_outbox_dir.mkdir(parents=True, exist_ok=True)

        timestamp = now_iso().replace(":", "-")
        filename = f"{platform}_{self.id}_{timestamp}.json"

        # Build common fields
        caption = content.get("formatted_caption", "") or content.get("caption", "")
        text = content.get("hook", "") + "\n\n" + caption if content.get("hook") else caption
        hashtags = content.get("hashtags", [])
        tag_text = " ".join(f"#{t}" for t in hashtags) if hashtags else ""
        if tag_text:
            text = text + "\n\n" + tag_text

        outbox_entry = {
            "platform": platform,
            "timestamp": timestamp,
            "bridger_id": self.id,
            "dry_run": dry_run,
            "content": {
                "text": text,
                "hashtags": hashtags,
            },
            "media": {},
        }

        # ── Public URL support (for Buffer MCP) ───────────────────────────
        # If the caller supplies a public_media_url (e.g. from Pollinations),
        # use it in the outbox so the consumer script can post without uploading.
        public_url = content.get("public_media_url", "")
        file_path_is_valid = file_path and os.path.isfile(file_path)

        # ── YouTube-specific ──────────────────────────────────────────────
        if platform == "youtube":
            cfg = PLATFORM_CONFIG.get("youtube", {})
            title = content.get("title", "") or content.get("hook", "")
            outbox_entry["content"]["title"] = title
            outbox_entry["content"]["privacy"] = cfg.get("privacy", "public")
            outbox_entry["content"]["category"] = cfg.get("category", "22")
            outbox_entry["content"]["tags"] = cfg.get("tags", []) + hashtags
            outbox_entry["content"]["description"] = text

            if public_url:
                # Public URL provided — no upload needed
                outbox_entry["media"]["video_path"] = file_path or ""
                outbox_entry["media"]["public_url"] = public_url
                outbox_entry["media"]["needs_upload"] = False
                outbox_entry["buffer_mcp"] = {
                    "action": "createPost",
                    "assets": [{"video": {"url": public_url}}],
                    "hint": "Use Buffer MCP createPost with video asset.",
                }
            elif file_path_is_valid:
                outbox_entry["media"]["video_path"] = file_path
                # Buffer needs a public URL, so we note the local path
                outbox_entry["media"]["local_path"] = file_path
                outbox_entry["media"]["needs_upload"] = True

                outbox_entry["buffer_mcp"] = {
                    "action": "createPost",
                    "assets": [{"video": {"url": "<PUBLIC_URL_REQUIRED>"}}],
                    "hint": "Use Buffer MCP createPost with video asset "
                            "(video.url must be a public URL, not a local path), "
                            "metadata.youtube={{title, categoryId, privacy}}",
                }
            else:
                outbox_entry["buffer_mcp"] = {
                    "action": "createPost",
                    "hint": "Use Buffer MCP createPost with text content only, "
                            "metadata.youtube={{title, categoryId, privacy}}",
                }

        # ── Bluesky-specific ──────────────────────────────────────────────
        elif platform == "bluesky":
            cfg = PLATFORM_CONFIG.get("bluesky", {})
            # Bluesky has 300 char limit — truncate if needed
            max_chars = cfg.get("max_chars", 300)
            if len(text) > max_chars:
                text = text[:max_chars - 3] + "..."
            outbox_entry["content"]["text"] = text
            outbox_entry["content"]["max_chars"] = max_chars

            if public_url:
                # Public URL provided (e.g. Pollinations image) — no upload needed
                outbox_entry["media"]["image_path"] = file_path or ""
                outbox_entry["media"]["public_url"] = public_url
                outbox_entry["media"]["needs_upload"] = False
                outbox_entry["buffer_mcp"] = {
                    "action": "createPost",
                    "hint": "Use Buffer MCP createPost with image asset.",
                    "assets": [{"image": {"url": public_url}}],
                }
            elif file_path_is_valid:
                outbox_entry["media"]["image_path"] = file_path
                outbox_entry["media"]["local_path"] = file_path
                outbox_entry["media"]["needs_upload"] = True

                outbox_entry["buffer_mcp"] = {
                    "action": "createPost",
                    "hint": "Use Buffer MCP createPost with image asset "
                            "(image.url must be a public URL, not a local path).",
                    "assets": [{"image": {"url": "<PUBLIC_URL_REQUIRED>"}}],
                }
            else:
                outbox_entry["buffer_mcp"] = {
                    "action": "createPost",
                    "hint": "Use Buffer MCP createPost with text content only.",
                }

        # Write the outbox entry
        outbox_path = buffer_outbox_dir / filename
        outbox_path.write_text(json.dumps(outbox_entry, indent=2), encoding="utf-8")
        print(f"[PUBLISH] Saved for Buffer MCP publish: {outbox_path}")

        entry = {
            "timestamp": timestamp,
            "platform": platform,
            "saved_to": str(outbox_path),
            "action": "buffer_mcp_outbox",
        }
        self.publish_log.append(entry)
        self._save_persistent_log()

        return {"status": "saved_for_buffer_mcp", "path": str(outbox_path), **entry}

    # ── Reporting ──────────────────────────────────────────────────────────────

    def publish_summary(self) -> str:
        """Return a summary of all publishes in this session."""
        lines = ["=== Publishing Bridge Log ==="]
        for entry in self.publish_log:
            lines.append(
                f"  {entry.get('timestamp', '?')}: "
                f"{entry.get('platform', '?')} -> "
                f"post_id={entry.get('post_id', 'N/A')}"
            )
        return "\n".join(lines) if self.publish_log else "No publishes yet."


# ── CLI Entry Point ────────────────────────────────────────────────────────────

def main():
    """CLI entry point for testing."""
    import argparse

    parser = argparse.ArgumentParser(description="Publishing Bridge")
    parser.add_argument("--platform", default="tiktok",
                        choices=list(WOOP_ACCOUNTS.keys())
                        + ["youtube", "bluesky", "reddit", "quora", "medium"])
    parser.add_argument("--video", help="Path to video file")
    parser.add_argument("--caption", default="Test caption from Publishing Bridge")
    parser.add_argument("--schedule", help="ISO 8601 schedule time")
    parser.add_argument("--dry-run", action="store_true", help="Validate only")
    args = parser.parse_args()

    bridge = PublishingBridge()
    content = {
        "caption": args.caption,
        "hook": "Try this 10-second anxiety reset.",
        "hashtags": ["anxietyrelief", "nervoussystem"],
    }

    result = bridge.publish(
        video_path=args.video,
        content=content,
        platform=args.platform,
        schedule=args.schedule,
        dry_run=args.dry_run,
    )

    print(f"\n{'='*60}")
    print(f"PUBLISH RESULT — {args.platform.upper()}")
    print(f"{'='*60}")
    print(json.dumps(result, indent=2, default=str))


if __name__ == "__main__":
    main()
