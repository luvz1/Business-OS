"""
Dispatcher — routes platform bundles to the correct publisher.

Determines the publisher type based on platform registry:
- 'woopsocial': TikTok, Instagram, Pinterest — via WoopSocial MCP API
- 'browser': Reddit, Bluesky, Quora — via Playwright browser automation
- 'not_implemented': Medium, YouTube, X/Twitter — stubs
"""

import logging
import time
from datetime import datetime, timezone
from typing import Optional

from .publishers.woopsocial import WoopSocialPublisher
from .publishers.browser_reddit import BrowserRedditPublisher
from .publishers.browser_bluesky import BrowserBlueskyPublisher
from .publishers.browser_quora import BrowserQuoraPublisher

logger = logging.getLogger(__name__)

# Publisher groups — maps platform -> publisher type
PLATFORM_GROUP_WOOPSOCIAL = {"tiktok", "instagram", "pinterest"}
PLATFORM_GROUP_BROWSER = {"reddit", "bluesky", "quora"}
PLATFORM_GROUP_NOT_IMPLEMENTED = {"medium", "youtube", "x_twitter"}

# Browser publisher instances (lazy init)
_browser_publishers: dict = {}


def get_publisher_type(platform: str) -> str:
    """Return the publisher group for a platform: 'woopsocial', 'browser', or 'not_implemented'."""
    if platform in PLATFORM_GROUP_WOOPSOCIAL:
        return "woopsocial"
    if platform in PLATFORM_GROUP_BROWSER:
        return "browser"
    if platform in PLATFORM_GROUP_NOT_IMPLEMENTED:
        return "not_implemented"
    return "unknown"


def _get_browser_publisher(platform: str):
    """Lazy-load and cache browser publisher instances."""
    if platform not in _browser_publishers:
        if platform == "reddit":
            _browser_publishers[platform] = BrowserRedditPublisher()
        elif platform == "bluesky":
            _browser_publishers[platform] = BrowserBlueskyPublisher()
        elif platform == "quora":
            _browser_publishers[platform] = BrowserQuoraPublisher()
    return _browser_publishers.get(platform)


def dispatch(
    platform: str,
    bundle: dict,
    media_ids: Optional[list] = None,
    dry_run: bool = False,
) -> dict:
    """
    Dispatch a platform bundle to the correct publisher.

    Args:
        platform: Target platform identifier (e.g. 'tiktok', 'reddit').
        bundle: PlatformPackage dict with text, topic, category, technique.
        media_ids: Optional list of media_id strings for rich-media posts.
        dry_run: If True, validate but do not publish.

    Returns:
        PublishResult dict with status, platform, timestamp, etc.
    """
    publisher_type = get_publisher_type(platform)
    start_time = time.time()

    result = {
        "platform": platform,
        "file": bundle.get("_source_file", ""),
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "topic": bundle.get("topic", ""),
        "category": bundle.get("category", ""),
        "technique": bundle.get("technique", ""),
        "media_ids": media_ids or [],
    }

    if publisher_type == "woopsocial":
        if dry_run:
            result["status"] = "success"
            result["duration_ms"] = int((time.time() - start_time) * 1000)
            return result

        publisher = WoopSocialPublisher()
        try:
            response = publisher.publish(platform, bundle, media_ids)
            result["status"] = "success"
            result["publish_response"] = response
        except Exception as e:
            logger.error("WoopSocial publish failed for %s: %s", platform, e)
            result["status"] = "failed"
            result["error"] = str(e)

    elif publisher_type == "browser":
        if dry_run:
            result["status"] = "success"
            result["duration_ms"] = int((time.time() - start_time) * 1000)
            return result

        publisher = _get_browser_publisher(platform)
        if not publisher:
            result["status"] = "failed"
            result["error"] = f"No browser publisher for platform: {platform}"
        else:
            try:
                response = publisher.publish(bundle, media_ids)
                result["status"] = "success"
                result["publish_response"] = response
            except Exception as e:
                logger.error("Browser publish failed for %s: %s", platform, e)
                result["status"] = "failed"
                result["error"] = str(e)

    elif publisher_type == "not_implemented":
        result["status"] = "not_implemented"
        result["error"] = f"Publisher for '{platform}' is not yet implemented"

    else:
        result["status"] = "failed"
        result["error"] = f"Unknown platform: {platform}"

    result["duration_ms"] = int((time.time() - start_time) * 1000)
    return result
