"""
YouTube API Publisher — stub for future YouTube integration.

YouTube publishing is on the roadmap but not yet implemented.
"""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class YouTubeApiPublisher:
    """Stub publisher for YouTube (not yet implemented)."""

    def publish(self, bundle: dict, media_ids: Optional[List[str]] = None) -> dict:
        raise NotImplementedError("YouTube publisher is not yet implemented")
