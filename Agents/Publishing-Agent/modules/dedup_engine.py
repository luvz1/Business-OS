"""
Dedup Engine — prevents duplicate posts within the same business day.

Uses publish-log.jsonl to check whether a given bundle (identified by
its file path) has already been published to a specific platform today.
"""

import json
import logging
import os
from typing import Set

logger = logging.getLogger(__name__)


class DedupEngine:
    """Centralized deduplication for publishing."""

    def __init__(self, publish_log_path: str):
        """
        Args:
            publish_log_path: Path to publish-log.jsonl.
        """
        self.publish_log_path = publish_log_path

    def is_already_posted(self, day: int, bundle_file: str, platform: str) -> bool:
        """
        Check if a bundle has already been published to a platform on this day.

        Args:
            day: Business day number.
            bundle_file: Filename of the bundle (e.g. 'platform-bundle-tiktok.json').
            platform: Target platform identifier.

        Returns:
            True if a matching publish record exists with status 'success'.
        """
        if not os.path.exists(self.publish_log_path):
            return False

        try:
            with open(self.publish_log_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    if (
                        record.get("day") == day
                        and record.get("platform") == platform
                        and record.get("file") == bundle_file
                        and record.get("status") == "success"
                    ):
                        logger.debug(
                            "Dedup hit: day=%s platform=%s file=%s",
                            day, platform, bundle_file,
                        )
                        return True
        except OSError as e:
            logger.warning("Cannot read publish log for dedup: %s", e)
            return False

        return False

    def get_successful_platforms(self, day: int) -> Set[str]:
        """Return the set of platforms that have published successfully on a given day."""
        if not os.path.exists(self.publish_log_path):
            return set()

        platforms: Set[str] = set()
        try:
            with open(self.publish_log_path, "r") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        record = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    if record.get("day") == day and record.get("status") == "success":
                        platforms.add(record.get("platform", ""))
        except OSError:
            pass

        return platforms
