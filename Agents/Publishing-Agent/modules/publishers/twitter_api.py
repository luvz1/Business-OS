"""
Twitter/X API Publisher — stub for future X/Twitter integration.

Twitter/X publishing is on the roadmap but not yet implemented.
"""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class TwitterApiPublisher:
    """Stub publisher for X/Twitter (not yet implemented)."""

    def publish(self, bundle: dict, media_ids: Optional[List[str]] = None) -> dict:
        raise NotImplementedError("X/Twitter publisher is not yet implemented")
