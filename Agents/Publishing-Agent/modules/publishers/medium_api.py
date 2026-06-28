"""
Medium API Publisher — stub for future Medium integration.

Medium publishing is on the roadmap but not yet implemented.
"""

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class MediumApiPublisher:
    """Stub publisher for Medium (not yet implemented)."""

    def publish(self, bundle: dict, media_ids: Optional[List[str]] = None) -> dict:
        raise NotImplementedError("Medium publisher is not yet implemented")
