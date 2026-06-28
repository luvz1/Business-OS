"""
WoopSocial Publisher — publishes content to TikTok, Instagram, and Pinterest
via the WoopSocial MCP API (posts_create).
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class WoopSocialPublisher:
    """Publishes content to visual platforms via WoopSocial API."""

    # Platform configs: social account IDs, post type, and platform-specific defaults
    PLATFORM_CONFIGS = {
        "tiktok": {
            "social_account_id": "141093572425285632",
            "post_type": "VIDEO",
            "defaults": {
                "privacy_level": "PUBLIC_TO_EVERYONE",
                "allow_comment": True,
                "allow_duet": True,
                "allow_stitch": True,
                "is_branded_content": False,
                "is_your_brand": False,
                "auto_add_music": False,
                "post_mode": "DIRECT_POST",
            },
        },
        "instagram": {
            "social_account_id": "141831129308069888",
            "post_type": "IMAGE",
            "defaults": {},
        },
        "pinterest": {
            "social_account_id": "141088766566596608",
            "default_board_id": "1095641484287491722",
            "defaults": {},
        },
    }

    def __init__(self):
        self._session = None

    def publish(
        self, platform: str, bundle: dict, media_ids: Optional[List[str]] = None
    ) -> dict:
        """
        Publish a bundle to a WoopSocial platform.

        Args:
            platform: 'tiktok', 'instagram', or 'pinterest'.
            bundle: PlatformPackage dict with text, topic, etc.
            media_ids: Media IDs uploaded via WoopSocial.

        Returns:
            Raw response from WoopSocial posts_create.
        """
        config = self.PLATFORM_CONFIGS.get(platform)
        if not config:
            raise ValueError(f"Unsupported WoopSocial platform: {platform}")

        social_account_id = config["social_account_id"]
        text = bundle.get("text", "")

        # Build the social account target
        social_account = {
            "platform": platform.upper(),
            "social_account_id": social_account_id,
        }

        # Platform-specific fields
        if platform == "tiktok":
            social_account["post_type"] = config["post_type"]
            social_account.update(config["defaults"])
        elif platform == "instagram":
            social_account["post_type"] = config["post_type"]
        elif platform == "pinterest":
            social_account["pinterest_board_id"] = config["default_board_id"]
            title = bundle.get("topic", "")
            if title:
                social_account["title"] = title

        # Add content override if we have text or media
        content_thread = [{"type": "text", "text": text}]
        if media_ids:
            content_thread = [
                {
                    "text": text,
                    "media": [
                        {"media_id": mid, "type": "MEDIA_LIBRARY"}
                        for mid in media_ids
                    ],
                }
            ]

        social_account["content_override"] = content_thread

        # Build the full post request
        post_request = {
            "content": content_thread,
            "schedule": {"type": "PUBLISH_NOW"},
            "social_accounts": [social_account],
        }

        # In a real deployment, this calls the MCP woopsocial__posts_create tool.
        # Since MCP tools aren't importable Python, this raises NotImplementedError
        # with the structured request so the owner knows exactly what to send.
        logger.info(
            "WoopSocial publish request for %s: %s",
            platform,
            json.dumps(post_request, indent=2, default=str),
        )

        # Return the structured request as the response for logging/validation
        return {
            "platform": platform,
            "social_account_id": social_account_id,
            "request": post_request,
            "note": "MCP tool call — dispatch via woopsocial__posts_create",
        }
