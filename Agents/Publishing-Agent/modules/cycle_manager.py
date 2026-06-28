"""
Cycle Manager — orchestrates the 4-cycle daily publishing schedule.

Each cycle targets a specific set of platforms and content types:
  Cycle 1: Midday Visuals (TikTok, Pinterest @ 12:00 UTC)
  Cycle 2: Afternoon Engagement (Instagram, Reddit @ 15:00 UTC)
  Cycle 3: Evening Discussion (Bluesky, Quora @ 18:00 UTC)
  Cycle 4: Night Long-Form (Reddit @ 21:00 UTC)
"""

import json
import logging
import os
from dataclasses import dataclass, field
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from .dedup_engine import DedupEngine
from .dispatcher import dispatch, get_publisher_type

logger = logging.getLogger(__name__)


@dataclass
class CycleConfig:
    """Configuration for a single publishing cycle."""

    number: int
    name: str
    time: str  # HH:MM
    platforms: List[str]
    description: str = ""


# Standard 4-cycle schedule
CYCLES: Dict[int, CycleConfig] = {
    1: CycleConfig(
        number=1,
        name="Midday Visuals",
        time="12:00",
        platforms=["tiktok", "pinterest"],
        description="Visual content — TikTok video and Pinterest pin",
    ),
    2: CycleConfig(
        number=2,
        name="Afternoon Engagement",
        time="15:00",
        platforms=["instagram", "reddit"],
        description="Engagement content — Instagram post and Reddit thread",
    ),
    3: CycleConfig(
        number=3,
        name="Evening Discussion",
        time="18:00",
        platforms=["bluesky", "quora"],
        description="Discussion content — Bluesky and Quora posts",
    ),
    4: CycleConfig(
        number=4,
        name="Night Long-Form",
        time="22:00",
        platforms=["reddit"],
        description="Long-form content — Reddit deep-dive post",
    ),
}


class CycleManager:
    """Manages the 4-cycle publishing schedule."""

    def __init__(
        self,
        cycles_log_path: str,
        publish_log_path: str,
        queue_base_dir: str = "Queue",
        config_overrides: Optional[dict] = None,
    ):
        """
        Args:
            cycles_log_path: Path to cycles.jsonl.
            publish_log_path: Path to publish-log.jsonl.
            queue_base_dir: Base directory for the Queue.
            config_overrides: Optional dict to override cycle or retry settings.
        """
        self.cycles_log_path = cycles_log_path
        self.publish_log_path = publish_log_path
        self.queue_base_dir = queue_base_dir
        self.dedup = DedupEngine(publish_log_path)

        self.circuit_breakers: Dict[str, dict] = {}
        self.config_overrides = config_overrides or {}

    # --- Circuit Breaker ---

    def _get_circuit_config(self) -> dict:
        """Return circuit breaker thresholds."""
        return self.config_overrides.get("circuit_breaker", {
            "failure_threshold": 5,
            "reset_timeout_seconds": 300,
        })

    def _is_circuit_open(self, platform: str) -> bool:
        """Check if the circuit breaker is open for a platform."""
        cb = self.circuit_breakers.get(platform)
        if not cb:
            return False
        if cb.get("open") and cb.get("opened_at"):
            elapsed = (datetime.now(timezone.utc) - cb["opened_at"]).total_seconds()
            if elapsed >= self._get_circuit_config()["reset_timeout_seconds"]:
                logger.info("Circuit breaker reset for %s (timeout elapsed)", platform)
                cb["open"] = False
                cb["failures"] = 0
                cb["opened_at"] = None
                return False
            return True
        return False

    def _record_failure(self, platform: str):
        """Record a publish failure for circuit breaker tracking."""
        now = datetime.now(timezone.utc)
        cb = self.circuit_breakers.setdefault(platform, {
            "failures": 0,
            "open": False,
            "opened_at": None,
        })
        cb["failures"] += 1
        threshold = self._get_circuit_config()["failure_threshold"]
        if cb["failures"] >= threshold:
            cb["open"] = True
            cb["opened_at"] = now
            logger.warning(
                "Circuit breaker OPEN for %s (%d failures)",
                platform, cb["failures"],
            )

    def _record_success(self, platform: str):
        """Reset circuit breaker on successful publish."""
        cb = self.circuit_breakers.get(platform)
        if cb:
            cb["failures"] = 0
            cb["open"] = False
            cb["opened_at"] = None

    # --- Day Directory Resolution ---

    def _resolve_day_dir(self, day: int) -> Optional[str]:
        """Find the Queue directory for a given business day."""
        base = Path(self.queue_base_dir)
        if not base.exists():
            logger.error("Queue base directory not found: %s", base)
            return None

        # Search for DAY-<N>-* pattern
        for entry in base.iterdir():
            if entry.is_dir() and entry.name.startswith(f"DAY-{day:03d}-"):
                return str(entry)

        logger.warning("No day directory found for day %d", day)
        return None

    def _load_bundle(self, day_dir: str, platform: str) -> Optional[dict]:
        """Load a platform bundle from disk."""
        bundle_path = Path(day_dir) / "bundles" / f"platform-bundle-{platform}.json"
        if not bundle_path.exists():
            logger.info("Bundle not found: %s", bundle_path)
            return None
        try:
            with open(bundle_path, "r") as f:
                bundle = json.load(f)
            bundle["_source_file"] = bundle_path.name
            return bundle
        except (json.JSONDecodeError, OSError) as e:
            logger.error("Failed to load bundle %s: %s", bundle_path, e)
            return None

    def _load_media_ids(self, day_dir: str, platform: str) -> List[str]:
        """Load media IDs for a platform from media-ids.json."""
        media_path = Path(day_dir) / "media-ids.json"
        if not media_path.exists():
            return []
        try:
            with open(media_path, "r") as f:
                media_data = json.load(f)
            # media-ids.json is keyed by platform
            entries = media_data.get(platform, [])
            if isinstance(entries, list):
                return [m.get("media_id", "") for m in entries if isinstance(m, dict)]
            return []
        except (json.JSONDecodeError, OSError) as e:
            logger.warning("Failed to load media IDs from %s: %s", media_path, e)
            return []

    # --- Logging ---

    def _log_publish_result(self, result: dict):
        """Append a publish result to publish-log.jsonl."""
        try:
            os.makedirs(os.path.dirname(self.publish_log_path), exist_ok=True)
            with open(self.publish_log_path, "a") as f:
                f.write(json.dumps(result, default=str) + "\n")
        except OSError as e:
            logger.error("Failed to write publish log: %s", e)

    def _log_cycle_completion(self, cycle_number: int, day: int, results: List[dict]):
        """Write a cycle completion record to cycles.jsonl."""
        record = {
            "cycle": cycle_number,
            "day": day,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "platforms": CYCLES[cycle_number].platforms,
            "results": results,
        }
        try:
            os.makedirs(os.path.dirname(self.cycles_log_path), exist_ok=True)
            with open(self.cycles_log_path, "a") as f:
                f.write(json.dumps(record, default=str) + "\n")
        except OSError as e:
            logger.error("Failed to write cycle log: %s", e)

    # --- Execute Cycle ---

    def execute_cycle(self, cycle_number: int, day: int, dry_run: bool = False) -> List[dict]:
        """
        Execute a full publishing cycle.

        Args:
            cycle_number: Cycle number (1-4).
            day: Business day number.
            dry_run: If True, validate without publishing.

        Returns:
            List of PublishResult dicts, one per platform.
        """
        cycle = CYCLES.get(cycle_number)
        if not cycle:
            logger.error("Invalid cycle number: %d", cycle_number)
            return []

        day_dir = self._resolve_day_dir(day)
        if not day_dir:
            logger.error("Cannot resolve day directory for day %d", day)
            return []

        logger.info(
            "Executing %s (Cycle %d, Day %d) — platforms: %s",
            cycle.name, cycle_number, day, cycle.platforms,
        )

        results: List[dict] = []

        for platform in cycle.platforms:
            # 1. Check circuit breaker
            if self._is_circuit_open(platform):
                logger.warning("Skipping %s — circuit breaker open", platform)
                result = self._make_skip_result(
                    day, platform, "", "skipped_circuit_breaker",
                    "Circuit breaker open",
                )
                results.append(result)
                self._log_publish_result(result)
                continue

            # 2. Load bundle
            bundle = self._load_bundle(day_dir, platform)
            if bundle is None:
                result = self._make_skip_result(
                    day, platform, "", "skipped",
                    "Bundle not found",
                )
                results.append(result)
                self._log_publish_result(result)
                continue

            # 3. Check dedup
            bundle_file = bundle.get("_source_file", "")
            if self.dedup.is_already_posted(day, bundle_file, platform):
                logger.info("Skipping %s — already posted (dedup)", platform)
                result = self._make_skip_result(
                    day, platform, bundle_file, "skipped_dedup",
                    "Already posted this day",
                )
                results.append(result)
                self._log_publish_result(result)
                continue

            # 4. Check if publisher is implemented
            pub_type = get_publisher_type(platform)
            if pub_type == "not_implemented":
                logger.info("Skipping %s — publisher not implemented", platform)
                result = self._make_skip_result(
                    day, platform, bundle_file, "not_implemented",
                    "Publisher not yet implemented",
                )
                results.append(result)
                self._log_publish_result(result)
                continue

            # 5. Load media IDs
            media_ids = self._load_media_ids(day_dir, platform)

            # 6. Check media requirements
            media_req = bundle.get("media_requirements", {})
            if media_req.get("requires_media") and not media_ids:
                logger.warning("Skipping %s — media required but none found", platform)
                result = self._make_skip_result(
                    day, platform, bundle_file, "skipped_no_media",
                    "Media required but none available",
                )
                results.append(result)
                self._log_publish_result(result)
                continue

            # 7. Dispatch
            result = dispatch(platform, bundle, media_ids, dry_run=dry_run)

            # 8. Add day info
            result["day"] = day
            result["file"] = bundle_file

            # 9. Update circuit breaker
            if result["status"] == "success":
                self._record_success(platform)
            elif result["status"] == "failed":
                self._record_failure(platform)

            # 10. Log
            self._log_publish_result(result)
            results.append(result)

        # Write cycle completion
        self._log_cycle_completion(cycle_number, day, results)

        return results

    def _make_skip_result(
        self, day: int, platform: str, bundle_file: str,
        status: str, error: str,
    ) -> dict:
        """Create a standardized skip result."""
        return {
            "day": day,
            "platform": platform,
            "file": bundle_file,
            "status": status,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "topic": "",
            "category": "",
            "technique": "",
            "error": error,
            "duration_ms": 0,
        }
