"""Publishing Bridge — Multi-Platform Publishing (8 Platforms).

Routes content to the correct publishing channel:
  - WoopSocial (REST API): TikTok, Instagram, Pinterest
  - Buffer (MCP HTTP JSON-RPC): YouTube Shorts, Bluesky
  - Playwright (disk &rarr; poster scripts): Reddit, Quora, Medium

Phase 1.9+: Facebook and X publishing disabled. Pinterest uses image-only
posting via Pollinations.ai image generation (no video).

Buffer platforms call the Buffer MCP HTTP endpoint directly
(https://mcp.buffer.com/mcp) via JSON-RPC.
No manual intervention required.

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

# Cloudinary upload integration
CLOUDINARY_UPLOAD_DIR = Path(__file__).resolve().parent.parent.parent / "Scripts" / "posting"
sys.path.insert(0, str(CLOUDINARY_UPLOAD_DIR))

# Pollinations.ai image generation for Pinterest pins
POLLINATIONS_DIR = Path(__file__).resolve().parent.parent.parent / "Image-Generation"
sys.path.insert(0, str(POLLINATIONS_DIR))
try:
    from pollinations_client import PollinationsClient
    _has_pollinations = True
except ImportError as exc:
    print(f"[PUBLISH] WARNING: PollinationsClient not available: {exc}")
    _has_pollinations = False

# ── WoopSocial API Config ──────────────────────────────────────────────────────
WOOP_BASE_URL = "https://api.woopsocial.com/v1"
WOOP_MEDIA_SESSIONS_URL = f"{WOOP_BASE_URL}/media/upload-sessions"
WOOP_MEDIA_URL = f"{WOOP_BASE_URL}/media"
WOOP_POSTS_URL = f"{WOOP_BASE_URL}/posts"
WOOP_SOCIAL_ACCOUNTS_URL = f"{WOOP_BASE_URL}/social-accounts"
WOOP_PROJECTS_URL = f"{WOOP_BASE_URL}/projects"

# Project and account IDs (from WoopSocial MCP discovery)
# Phase 1.9+: Only tiktok, instagram, pinterest have active accounts.
# Facebook and X require OAuth — disabled for now.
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

SUPPORTED_WOOP_PLATFORMS = {"tiktok", "instagram", "instagram_reel", "pinterest"}

# Buffer-routed platforms (published via Buffer MCP HTTP JSON-RPC)
BUFFER_ROUTED_PLATFORMS = {"youtube", "youtube_short", "bluesky"}
BUFFER_MCP_URL = "https://mcp.buffer.com/mcp"

# Fallback outbox directory if Buffer MCP fails
BUFFER_OUTBOX_DIR = OUTPUT_DIR / "buffer-outbox"

# Platform name normalization (pipeline key → account/resource key)
PLATFORM_ALIASES = {
    "instagram_reel": "instagram",
    "youtube_short": "youtube",
}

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
        "auto_add_music": True,  # Used by PHOTO posts; ignored by VIDEO per WoopSocial
        "post_mode": "DIRECT_POST",
        "is_ai_generated_content": True,
    },
    "instagram": {
        "post_type": "REEL",
    },
    "pinterest": {
        "board_id": "1095641484287491983",  # Profile board (temp - create branded boards)
    },
    "youtube": {
        "title_prefix": "YouTube Shorts",
        "privacy": "public",
        "category": "22",  # People & Blogs
        "tags": ["digital products", "productivity tools", "business automation"],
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


# ── MCP HTTP Client ──────────────────────────────────────────────────────────────


def _mcp_http_call(url: str, headers: dict, tool: str, args: dict = None,
                   timeout: int = 30) -> dict:
    """Call an HTTP MCP server tool via JSON-RPC POST and return the result.

    Args:
        url: MCP server URL (e.g. https://mcp.buffer.com/mcp).
        headers: Dict of HTTP headers (Authorization, etc.).
        tool: MCP tool name (e.g. "get_account", "createPost").
        args: Tool arguments dict.
        timeout: Request timeout in seconds.

    Returns:
        Dict with status ("collected"|"error") and data or message.
    """
    payload = {
        "jsonrpc": "2.0",
        "id": "1",
        "method": "tools/call",
        "params": {"name": tool, "arguments": args or {}},
    }
    request_headers = {
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
        **headers,
    }
    try:
        resp = requests.post(url, json=payload, headers=request_headers,
                             timeout=timeout)
        if resp.status_code not in (200, 202):
            return {"status": "error",
                    "message": f"HTTP {resp.status_code}: {resp.text[:200]}"}
        data = resp.json()
        result = data.get("result", {})
        content = result.get("content", [])
        if result.get("isError"):
            error_text = content[0].get("text", "Unknown MCP error") if content else "Unknown"
            return {"status": "error", "message": error_text}
        # Parse text content from MCP response
        texts = []
        for item in content:
            if item.get("type") == "text":
                try:
                    texts.append(json.loads(item["text"]))
                except (json.JSONDecodeError, KeyError):
                    texts.append(item.get("text", ""))
        return {"status": "collected", "data": texts[0] if len(texts) == 1 else texts}
    except requests.exceptions.Timeout:
        return {"status": "error", "message": f"MCP tool '{tool}' timed out ({timeout}s)"}
    except requests.exceptions.ConnectionError as exc:
        return {"status": "error", "message": f"MCP connection failed: {exc}"}
    except Exception as exc:
        return {"status": "error", "message": f"MCP tool '{tool}' failed: {exc}"}


class PublishingBridge:
    """Publishes optimized content to social platforms via WoopSocial API.

    Handles:
      - Media upload (chunked for large files)
      - Post creation with platform-specific payloads
      - Scheduling
      - Pinterest image auto-generation via Pollinations.ai
      - Buffer (MCP HTTP JSON-RPC) for YouTube, Bluesky
      - Playwright (disk save) for Reddit, Quora, Medium
    """

    def __init__(self, project_id: str = WOOP_PROJECT_ID):
        self.id = short_id()
        self.project_id = project_id
        self.api_key = os.getenv("WOOP_API_KEY", "")
        self.publish_log = []
        self._instagram_post_counter = 0  # Tracks alternation across a session

        if not self.api_key:
            print("[PUBLISH] WARNING: WOOP_API_KEY not set — "
                  "publishing will save to disk instead.")

    @staticmethod
    def select_instagram_post_type() -> str:
        """Dynamically select Instagram post type (REEL or STORY).

        Uses a time-based heuristic:
          - Morning (local 5-9 AM): STORY — casual, personal window
          - Midday peak (11 AM-6 PM): REEL — high engagement
          - Evening (7 PM+): STORY — winding down
          - Default fallback: REEL

        NOTE: This logic is owned by the Research & Decision department.
        Update this method to change the strategy (time-based, alternating,
        content-based, or random) without touching any other code.

        WoopSocial valid types: POST | REEL | STORY
        """
        now = datetime.now()
        hour = now.hour

        # Local time heuristic — America/New_York rough zones
        if 5 <= hour < 9:
            return "STORY"     # Morning — casual, personal connection
        elif 9 <= hour < 11:
            return "REEL"      # Late morning — building engagement
        elif 11 <= hour < 18:
            return "REEL"      # Peak hours — highest reach via Reels
        elif 18 <= hour < 21:
            return "STORY"     # Early evening — winding down
        else:
            return "STORY"     # Night — Stories fit lower-engagement time

    def select_session_alternating_post_type(self) -> str:
        """Select Instagram post type using session-based alternation.

        Cycles: REEL → STORY → REEL → STORY ...
        Use this when you want even alternation regardless of time of day.
        """
        types = ["REEL", "STORY"]
        self._instagram_post_counter += 1
        return types[self._instagram_post_counter % 2]

    # ── Public API ──────────────────────────────────────────────────────────────

    def publish(
        self,
        video_path: Optional[str] = None,
        image_path: Optional[str] = None,
        content: Optional[dict] = None,
        platform: str = "tiktok",
        schedule: Optional[str] = None,
        dry_run: bool = False,
        decision_id: Optional[str] = None,
    ) -> dict:
        """Publish content to a social platform.

        Routes by platform:
          - WoopSocial (REST API):   tiktok, instagram, pinterest
          - Buffer (MCP JSON-RPC):   youtube, bluesky
          - Playwright (disk save):  reddit, quora, medium

        Phase 1.9+: Pinterest auto-generates a Pollinations image when no
        image_path or video_path is provided. Facebook and X are disabled.

        Args:
            video_path: Path to video file (for video platforms).
            image_path: Path to image file (for image-only platforms).
            content: Dict with caption, hashtags, title, link, etc.
            platform: Target platform key.
            schedule: ISO 8601 datetime for scheduled posting (None = publish now).
            dry_run: If True, validate only — don't actually publish.

        Returns:
            Dict with publish result: status, post_id, platform, url, errors.
        """
        content = content or {}
        payload_path = video_path or image_path or ""

        # Phase 1.9+: Auto-generate Pinterest image if none provided
        if platform == "pinterest" and not payload_path and not dry_run:
            print(f"[PUBLISH] No media for Pinterest — generating Pollinations image...")
            generated_path = self._generate_pinterest_image(content)
            if generated_path:
                payload_path = generated_path
                image_path = generated_path
                print(f"[PUBLISH] Pinterest image generated: {payload_path}")
            else:
                print(f"[PUBLISH] Pinterest image generation failed — posting text-only")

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
            )

        # ── Buffer-routed platforms (MCP HTTP JSON-RPC) ───────────────────
        if platform in BUFFER_ROUTED_PLATFORMS:
            return self._publish_via_buffer(
                file_path=payload_path,
                content=content,
                platform=platform,
                schedule=schedule,
                dry_run=dry_run,
            )

        # ── Fallback for manual-publish platforms (Playwright) ────────────
        return self._save_for_manual_publish(
            file_path=payload_path,
            content=content,
            platform=platform,
            dry_run=dry_run,
            decision_id=decision_id,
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

    # ── Pinterest Image Generation ─────────────────────────────────────────────

    def _generate_pinterest_image(self, content: dict) -> Optional[str]:
        """Generate a Pinterest pin image via Pollinations.ai.

        Creates a 1000×1500 portrait image using brand style from
        Design/brand_style.json. Derives the prompt from content topic/hook.

        Returns:
            Path to the generated image, or None on failure.
        """
        if not _has_pollinations:
            print("[PUBLISH] PollinationsClient not available — "
                  "cannot generate Pinterest image")
            return None

        try:
            # Derive prompt from content topic
            topic = content.get("topic", "") or content.get("hook", "") or "educational content"
            # Load brand style for default aesthetic guidance
            brand_file = Path(__file__).resolve().parent.parent.parent / "Design" / "brand_style.json"
            brand_palette = "modern, clean, professional"
            if brand_file.exists():
                try:
                    brand_data = json.loads(brand_file.read_text(encoding="utf-8"))
                    palette = brand_data.get("colors", {})
                    if palette:
                        colors = [v for v in palette.values() if isinstance(v, str)]
                        if colors:
                            brand_palette = ", ".join(colors[:3])
                except (json.JSONDecodeError, OSError):
                    pass

            prompt = (
                f"{topic}, clean professional aesthetic, "
                f"brand colors: {brand_palette}, "
                f"high contrast text area, subtle gradient background, minimalist design"
            )

            client = PollinationsClient(
                default_output_dir=str(OUTPUT_DIR / "pollinations"),
            )
            image_path = client.generate(
                prompt=prompt,
                width=1000,
                height=1500,
                brand_style="calm",
                filename=f"pinterest_pin_{short_id()}",
            )
            if image_path:
                return str(image_path)
        except Exception as e:
            print(f"[PUBLISH] Pinterest image generation failed: {e}")

        return None

    # ── WoopSocial Publishing ─────────────────────────────────────────────────

    def _publish_via_woop(
        self,
        file_path: str,
        content: dict,
        platform: str,
        schedule: Optional[str] = None,
        dry_run: bool = False,
    ) -> dict:
        """Publish via WoopSocial REST API."""
        # Normalize platform key (e.g. instagram_reel → instagram)
        woop_platform = PLATFORM_ALIASES.get(platform, platform)
        social_account_id = WOOP_ACCOUNTS.get(woop_platform)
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

        # Determine TikTok post type from file extension
        #   VIDEO → .mp4/.mov/.avi   PHOTO → .png/.jpg/.jpeg/.webp
        inferred_post_type = None
        if platform == "tiktok" and file_path and os.path.isfile(file_path):
            ext = os.path.splitext(file_path)[1].lower()
            if ext in (".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"):
                inferred_post_type = "PHOTO"
            elif ext in (".mp4", ".mov", ".avi", ".webm", ".mkv"):
                inferred_post_type = "VIDEO"

        # Step 2: Validate post
        post_payload = self._build_post_payload(
            media_id=media_id,
            content=content,
            platform=platform,
            social_account_id=social_account_id,
            schedule=schedule,
            post_type_override=inferred_post_type,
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
            print(f"[PUBLISH] ✅ Post created: {post_id}")
            entry = {
                "timestamp": now_iso(),
                "bridger_id": self.id,
                "platform": platform,
                "post_id": post_id,
                "media_id": media_id,
                "scheduled": schedule or "now",
            }
            self.publish_log.append(entry)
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
        post_type_override: Optional[str] = None,
    ) -> dict:
        """Build the WoopSocial post creation payload."""
        caption = content.get("formatted_caption", "") or content.get("caption", "")
        text = content.get("hook", "") + "\n\n" + caption if content.get("hook") else caption

        # Build platform-specific payload
        if platform == "tiktok":
            cfg = PLATFORM_CONFIG["tiktok"]
            # Dynamic post_type: PHOTO for images, VIDEO for video files
            resolved_post_type = post_type_override or cfg["post_type"]
            social_account = {
                "platform": "TIKTOK",
                "socialAccountId": social_account_id,
                "postType": resolved_post_type,
                "privacyLevel": cfg["privacy_level"],
                "allowComment": cfg["allow_comment"],
                "allowDuet": cfg["allow_duet"],
                "allowStitch": cfg["allow_stitch"],
                "isBrandedContent": cfg["is_branded_content"],
                "isYourBrand": cfg["is_your_brand"],
                "autoAddMusic": cfg["auto_add_music"],
                "postMode": cfg["post_mode"],
                "isAiGeneratedContent": cfg["is_ai_generated_content"],
            }
            if media_id:
                social_account["contentOverride"] = [
                    {"text": text, "media": [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]}
                ]

        elif platform in ("instagram", "instagram_reel"):
            social_account = {
                "platform": "INSTAGRAM",
                "socialAccountId": social_account_id,
                "postType": self.select_instagram_post_type(),
            }
            if media_id:
                social_account["contentOverride"] = [
                    {"text": text, "media": [{"type": "MEDIA_LIBRARY", "mediaId": media_id}]}
                ]

        elif platform == "pinterest":
            board_id_str = PLATFORM_CONFIG["pinterest"]["board_id"]
            # Attach the Gumroad link — Pinterest is a visual storefront
            gumroad_url = (
                content.get("offer", {}).get("gumroad_link", "")
                or "https://blueprintstudios.gumroad.com/"
            )
            social_account = {
                "platform": "PINTEREST",
                "socialAccountId": social_account_id,
                "pinterestBoardId": board_id_str,
                "title": content.get("title", "") or content.get("hook", ""),
                "link": gumroad_url,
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
        decision_id: Optional[str] = None,
    ) -> dict:
        """Save publish-ready content to disk for decision gate and Playwright posting.

        Content is saved to pending/ subdirectory, requiring approval through the
        Decision Gate (decision_gate.py) before it can be posted.
        """
        publish_dir = OUTPUT_DIR / "pending-publishes" / platform / "pending"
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
            "decision_gate": {
                "status": "pending",
                "decision_id": decision_id,
            },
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
        }
        self.publish_log.append(entry)

        return {"status": "saved_for_manual", "path": str(json_path), **entry}

    # ── Buffer MCP Publishing (direct HTTP JSON-RPC) ──────────────────────────

    def _publish_via_buffer(
        self,
        file_path: str,
        content: dict,
        platform: str,
        schedule: Optional[str] = None,
        dry_run: bool = False,
    ) -> dict:
        """Publish content via Buffer MCP HTTP JSON-RPC.

        Calls Buffer MCP tools directly instead of saving to an outbox:
          1. get_account — resolves organization ID
          2. list_channels — finds the channel matching the target platform
          3. createPost — publishes with text and optional media

        For YouTube, videos are uploaded to Cloudinary first (for a public URL)
        before being sent to Buffer.  For Bluesky, text-only posting with a
        300-char limit.

        Args:
            file_path: Path to video/image file (used for YouTube Cloudinary upload).
            content: Dict with caption, hashtags, title, hook, etc.
            platform: Target platform key (youtube, youtube_short, bluesky).
            schedule: ISO 8601 datetime for scheduled posting.
            dry_run: If True, validate only — skip actual calls.

        Returns:
            Dict with publish result (status, post_id, url).
        """
        buffer_token = os.getenv("BUFFER_ACCESS_TOKEN", "")
        if not buffer_token:
            print("[PUBLISH] BUFFER_ACCESS_TOKEN not set — falling back to outbox")
            return self._save_for_buffer_outbox(
                file_path=file_path, content=content, platform=platform,
                schedule=schedule, dry_run=dry_run,
            )

        if dry_run:
            print(f"  [BUFFER] DRY-RUN: Would post to {platform}")
            return {"status": "dry_run", "platform": platform}

        url = BUFFER_MCP_URL
        headers = {"Authorization": f"Bearer {buffer_token}"}

        # ── Step 1: Get organization info ─────────────────────────────────
        print(f"  [BUFFER] Resolving account...")
        account_result = _mcp_http_call(url, headers, "get_account")
        if account_result.get("status") != "collected":
            msg = account_result.get("message", "unknown error")
            print(f"  [BUFFER] Account access failed ({msg}) — falling back to outbox")
            return self._save_for_buffer_outbox(
                file_path=file_path, content=content, platform=platform,
                schedule=schedule, dry_run=dry_run,
            )

        account_data = account_result.get("data", {})
        orgs = (account_data.get("organizations", []) if isinstance(account_data, dict) else [])
        if not orgs:
            print(f"  [BUFFER] No organizations found — falling back to outbox")
            return self._save_for_buffer_outbox(
                file_path=file_path, content=content, platform=platform,
                schedule=schedule, dry_run=dry_run,
            )
        org_id = orgs[0].get("id", "")

        # ── Step 2: Find the right channel ────────────────────────────────
        buffer_platform = PLATFORM_ALIASES.get(platform, platform)
        print(f"  [BUFFER] Looking up channel for {buffer_platform}...")

        channels_result = _mcp_http_call(url, headers, "list_channels",
                                         {"organizationId": org_id})
        channels = channels_result.get("data", []) if channels_result.get("status") == "collected" else []

        channel_id = None
        channel_name = ""
        for ch in (channels if isinstance(channels, list) else []):
            if isinstance(ch, dict) and ch.get("service", "").lower() == buffer_platform:
                channel_id = ch.get("id", "")
                channel_name = ch.get("name", "") or ch.get("displayName", "")
                break

        if not channel_id:
            print(f"  [BUFFER] No channel found for {buffer_platform} — falling back to outbox")
            return self._save_for_buffer_outbox(
                file_path=file_path, content=content, platform=platform,
                schedule=schedule, dry_run=dry_run,
            )

        print(f"  [BUFFER] Channel found: {channel_name or channel_id}")

        # ── Step 3: Build post content ────────────────────────────────────
        caption = content.get("formatted_caption", "") or content.get("caption", "")
        hook = content.get("hook", "")
        text = hook + "\n\n" + caption if hook else caption
        hashtags = content.get("hashtags", [])
        tag_text = " ".join(f"#{t}" for t in hashtags) if hashtags else ""
        if tag_text:
            text = text + "\n\n" + tag_text

        create_args: dict[str, object] = {
            "channelId": channel_id,
            "text": text,
        }

        # ── YouTube: Cloudinary upload for public video URL ──────────────
        if buffer_platform == "youtube":
            cfg = PLATFORM_CONFIG.get("youtube", {})
            title = content.get("title", "") or content.get("hook", "")
            create_args["metadata"] = {
                "youtube": {
                    "title": title,
                    "categoryId": cfg.get("category", "22"),
                    "privacy": cfg.get("privacy", "public"),
                }
            }

            # Upload video to Cloudinary for a publicly accessible URL
            if file_path and os.path.isfile(file_path):
                print(f"  [BUFFER] Uploading video to Cloudinary...")
                try:
                    from cloudinary_upload import upload_to_cloudinary
                    public_video_url = upload_to_cloudinary(
                        file_path=str(file_path),
                        folder="youtube-shorts",
                    ) or ""
                    if public_video_url:
                        create_args["media"] = {"video": {"url": public_video_url}}
                        print(f"  [BUFFER] Video uploaded: {public_video_url[:60]}...")
                    else:
                        print(f"  [BUFFER] Cloudinary returned empty URL — posting text-only")
                except Exception as exc:
                    print(f"  [BUFFER] Cloudinary upload failed: {exc}")

        # ── Bluesky: enforce 300-char limit ──────────────────────────────
        elif buffer_platform == "bluesky":
            cfg = PLATFORM_CONFIG.get("bluesky", {})
            max_chars = cfg.get("max_chars", 300)
            if len(text) > max_chars:
                text = text[:max_chars - 3] + "..."
                create_args["text"] = text

            # Upload image if provided
            if file_path and os.path.isfile(file_path):
                create_args["media"] = {"image": {"path": file_path}}

        # ── Add scheduling if provided ────────────────────────────────────
        if schedule:
            create_args["scheduledAt"] = schedule

        # ── Step 4: Create the post ───────────────────────────────────────
        print(f"  [BUFFER] Creating post on {buffer_platform}...")
        result = _mcp_http_call(url, headers, "createPost", create_args)

        if result.get("status") == "collected":
            post_data = result.get("data", {})
            post_id = (post_data.get("id", "")
                       if isinstance(post_data, dict) else "")
            post_url = (post_data.get("url", "")
                        if isinstance(post_data, dict) else "")

            entry = {
                "timestamp": now_iso(),
                "platform": platform,
                "post_id": post_id,
            }
            self.publish_log.append(entry)

            print(f"  [BUFFER] [OK] Published to {buffer_platform}"
                  f"{' — ' + post_url[:60] if post_url else ''}")

            return {
                "status": "published",
                "platform": platform,
                "method": "buffer_mcp",
                "post_id": post_id,
                "url": post_url,
            }
        else:
            error = result.get("message", "Unknown Buffer MCP error")
            print(f"  [BUFFER] Publish failed: {error} — falling back to outbox")
            return self._save_for_buffer_outbox(
                file_path=file_path, content=content, platform=platform,
                schedule=schedule, dry_run=dry_run,
            )

    # ── Buffer Outbox Fallback (shim when MCP endpoint is unreachable) ────────

    def _save_for_buffer_outbox(
        self,
        file_path: str,
        content: dict,
        platform: str,
        schedule: Optional[str] = None,
        dry_run: bool = False,
    ) -> dict:
        """Fallback: save content to buffer-outbox/ for manual processing.

        Only used when the Buffer MCP endpoint is unreachable or credentials
        are missing.  The outbox files serve as a last-resort backlog.
        """
        buffer_outbox_dir = OUTPUT_DIR / "buffer-outbox"
        buffer_outbox_dir.mkdir(parents=True, exist_ok=True)

        timestamp = now_iso().replace(":", "-")

        caption = content.get("formatted_caption", "") or content.get("caption", "")
        text = content.get("hook", "") + "\n\n" + caption if content.get("hook") else caption
        hashtags = content.get("hashtags", [])
        tag_text = " ".join(f"#{t}" for t in hashtags) if hashtags else ""
        if tag_text:
            text = text + "\n\n" + tag_text

        buffer_platform = PLATFORM_ALIASES.get(platform, platform)

        outbox_entry = {
            "platform": buffer_platform,
            "original_platform": platform,
            "timestamp": timestamp,
            "bridger_id": self.id,
            "dry_run": dry_run,
            "content": {"text": text, "hashtags": hashtags},
            "media": {},
            "reason": "buffer_mcp_unreachable_fallback",
        }

        if buffer_platform == "youtube":
            cfg = PLATFORM_CONFIG.get("youtube", {})
            title = content.get("title", "") or content.get("hook", "")
            outbox_entry["content"]["title"] = title
            outbox_entry["content"]["privacy"] = cfg.get("privacy", "public")
            outbox_entry["content"]["category"] = cfg.get("category", "22")
            outbox_entry["content"]["tags"] = cfg.get("tags", []) + hashtags
            outbox_entry["content"]["description"] = text

            public_video_url = ""
            if file_path and os.path.isfile(file_path) and not dry_run:
                try:
                    from cloudinary_upload import upload_to_cloudinary
                    public_video_url = upload_to_cloudinary(
                        file_path=str(file_path), folder="youtube-shorts",
                    ) or ""
                except Exception as exc:
                    print(f"[PUBLISH] Cloudinary upload failed: {exc}")

            outbox_entry["media"]["video_path"] = str(file_path) if file_path else ""
            outbox_entry["media"]["local_path"] = str(file_path) if file_path else ""
            if public_video_url:
                outbox_entry["media"]["public_url"] = public_video_url
                outbox_entry["media"]["needs_upload"] = False
            else:
                outbox_entry["media"]["needs_upload"] = True

        elif buffer_platform == "bluesky":
            cfg = PLATFORM_CONFIG.get("bluesky", {})
            max_chars = cfg.get("max_chars", 300)
            if len(text) > max_chars:
                text = text[:max_chars - 3] + "..."
            outbox_entry["content"]["text"] = text
            outbox_entry["content"]["max_chars"] = max_chars
            if file_path and os.path.isfile(file_path):
                outbox_entry["media"]["image_path"] = file_path
                outbox_entry["media"]["local_path"] = file_path
                outbox_entry["media"]["needs_upload"] = True

        filename = f"{platform}_{self.id}_{timestamp}.json"
        outbox_path = buffer_outbox_dir / filename
        outbox_path.write_text(json.dumps(outbox_entry, indent=2), encoding="utf-8")
        print(f"[PUBLISH] [FALLBACK] Saved to outbox: {outbox_path}")

        entry = {"timestamp": timestamp, "platform": platform, "saved_to": str(outbox_path)}
        self.publish_log.append(entry)

        return {"status": "saved_for_buffer_outbox", "path": str(outbox_path), **entry}

    # ── Reporting ──────────────────────────────────────────────────────────────

    def publish_summary(self) -> str:
        """Return a summary of all publishes in this session."""
        lines = ["=== Publishing Bridge Log ==="]
        for entry in self.publish_log:
            lines.append(
                f"  {entry.get('timestamp', '?'):s}: "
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
    parser.add_argument("--image", help="Path to image file (for Pinterest)")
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
        image_path=args.image,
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
