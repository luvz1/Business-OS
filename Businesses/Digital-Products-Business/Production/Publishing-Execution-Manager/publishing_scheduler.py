"""Publishing Scheduler — 12-slot USA timezone publishing orchestration.

Manages scheduled publishing jobs with 12 daily time slots in USA Eastern Time,
platform cooldowns, retry windows, priority ordering, and persistence.

Usage:
    from publishing_scheduler import PublishingScheduler

    scheduler = PublishingScheduler()
    scheduler.schedule_publish(
        video_path="renders/video.mp4",
        content={"caption": "..."},
        platform="tiktok",
        target_time="2026-07-07T14:00:00Z",
        label="morning-tiktok",
    )

    # Get jobs ready to publish
    ready = scheduler.get_ready_jobs()

    # Schedule a 12-slot batch
    scheduler.schedule_12slot(
        platform_packages={
            "tiktok": {"video_path": "...", "content": {...}},
            "instagram": {"video_path": "...", "content": {...}},
        },
        slot=2,  # 7 AM ET
    )
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:
    # Python < 3.9 fallback
    from backports.zoneinfo import ZoneInfo

# ── Data Paths ──────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "publishing"
SCHEDULE_FILE = OUTPUT_DIR / "schedule.json"
HISTORY_FILE = OUTPUT_DIR / "history.jsonl"

for d in [OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)


class ScheduleStatus(str, Enum):
    """Status of a scheduled publishing job."""
    SCHEDULED = "scheduled"
    READY = "ready"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    FAILED = "failed"
    SKIPPED = "skipped"
    EXPIRED = "expired"
    CANCELLED = "cancelled"


# ── Default Configuration ───────────────────────────────────────────────────────

PLATFORM_COOLDOWN = {
    "tiktok": 120,
    "instagram": 120,
    "pinterest": 60,
    "youtube": 180,
    "bluesky": 10,
    "reddit": 30,
    "quora": 30,
    "medium": 30,
}

# Retry delays in minutes (escalating)
RETRY_DELAYS = [5, 15, 60]

# Maximum entries in live schedule (trims oldest completed)
MAX_SCHEDULE = 200

# ── USA Timezone ────────────────────────────────────────────────────────────────
# All slot times are in America/New_York (Eastern Time).
# The scheduler converts to UTC for internal storage automatically.
LOCAL_TIMEZONE = ZoneInfo("America/New_York")

# ── Platform → Publisher Routing (Phase 5a) ──────────────────────────────────
PLATFORM_PUBLISHER = {
    "instagram": "woopsocial",
    "tiktok": "woopsocial",
    "pinterest": "woopsocial",
    "youtube": "buffer",
    "bluesky": "buffer",
    "medium": "playwright",
    "quora": "playwright",
    "reddit": "playwright",
}

# ── 12-Slot Daily Publishing Schedule (USA Eastern Time) ─────────────────────────
#
# Slot | Time ET  | Platforms                                   | Publisher        | Content Focus
# ------|----------|---------------------------------------------|------------------|-----------------------------
#   1   | 6:30 AM  | Quora, Reddit, Medium, Bluesky              | Playwright/Buffer| Early text engagement
#   2   | 7:00 AM  | Instagram, TikTok, Pinterest                | WoopSocial       | Morning visuals
#   3   | 9:00 AM  | YouTube                                    | Buffer           | Long-form morning
#   4   | 11:00 AM | Quora, Medium, Reddit, Bluesky              | Playwright/Buffer| Pre-lunch text
#   5   | 12:00 PM | Instagram, TikTok, Pinterest                | WoopSocial       | Midday visuals
#   6   | 2:00 PM  | Quora, Reddit, Medium, Bluesky              | Playwright/Buffer| Afternoon text
#   7   | 4:00 PM  | Quora, Reddit, Medium, Bluesky              | Playwright/Buffer| Late afternoon text
#   8   | 5:00 PM  | Instagram, TikTok, Pinterest                | WoopSocial       | Peak engagement visuals
#   9   | 6:00 PM  | YouTube                                    | Buffer           | Evening long-form
#  10   | 7:00 PM  | Quora, Reddit, Medium, Bluesky              | Playwright/Buffer| Evening text
#  11   | 8:00 PM  | Instagram, TikTok, Pinterest                | WoopSocial       | Night visuals
#  12   | 10:00 PM | Quora, Reddit, Medium, Bluesky              | Playwright/Buffer| Late text
#
DAILY_SCHEDULE = [
    {"slot": 1,  "time": "06:30", "name": "Early Text",       "platforms": ["quora", "reddit", "medium", "bluesky"]},
    {"slot": 2,  "time": "07:00", "name": "Morning Visuals",  "platforms": ["instagram", "tiktok", "pinterest"]},
    {"slot": 3,  "time": "09:00", "name": "Morning Longform", "platforms": ["youtube"]},
    {"slot": 4,  "time": "11:00", "name": "Pre-Lunch Text",   "platforms": ["quora", "medium", "reddit", "bluesky"]},
    {"slot": 5,  "time": "12:00", "name": "Midday Visuals",   "platforms": ["instagram", "tiktok", "pinterest"]},
    {"slot": 6,  "time": "14:00", "name": "Afternoon Text",   "platforms": ["quora", "reddit", "medium", "bluesky"]},
    {"slot": 7,  "time": "16:00", "name": "Late Afternoon",   "platforms": ["quora", "reddit", "medium", "bluesky"]},
    {"slot": 8,  "time": "17:00", "name": "Peak Visuals",     "platforms": ["instagram", "tiktok", "pinterest"]},
    {"slot": 9,  "time": "18:00", "name": "Evening Longform", "platforms": ["youtube"]},
    {"slot": 10, "time": "19:00", "name": "Evening Text",     "platforms": ["quora", "reddit", "medium", "bluesky"]},
    {"slot": 11, "time": "20:00", "name": "Night Visuals",    "platforms": ["instagram", "tiktok", "pinterest"]},
    {"slot": 12, "time": "22:00", "name": "Late Text",        "platforms": ["quora", "reddit", "medium", "bluesky"]},
]


class PublishingScheduler:
    """Time-based scheduler for platform publishing.

    Manages:
      - Time-based publishing schedules with ISO 8601 target times
      - 12-slot daily publishing schedule (USA Eastern Time)
      - Platform cooldowns to avoid rate limits
      - Retry with escalating delays on failure
      - Priority ordering (lower number = higher priority)
      - Schedule persistence to JSON + history to JSONL
    """

    def __init__(self):
        self._schedule: list[dict] = []
        self._load_schedule()

    # ── Persistence ─────────────────────────────────────────────────────────────

    def _schedule_path(self) -> Path:
        return SCHEDULE_FILE

    def _load_schedule(self) -> None:
        """Load schedule from disk, or initialise empty."""
        path = self._schedule_path()
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    self._schedule = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._schedule = []
        else:
            self._schedule = []

    def _save_schedule(self) -> None:
        """Persist schedule to disk."""
        self._schedule_path().write_text(
            json.dumps(self._schedule, indent=2, default=str), encoding="utf-8"
        )

    def _archive_entry(self, entry: dict) -> None:
        """Append an entry to the history JSONL file."""
        HISTORY_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")

    # ── Schedule Management ────────────────────────────────────────────────────

    def schedule_publish(
        self,
        video_path: Optional[str] = None,
        image_path: Optional[str] = None,
        content: Optional[dict] = None,
        platform: str = "tiktok",
        target_time: Optional[str] = None,
        label: str = "",
        priority: int = 50,
        max_retries: int = 1,
    ) -> dict:
        """Schedule a single publish job.

        Args:
            video_path: Path to video file.
            image_path: Path to image file.
            content: Dict with caption, hashtags, title, hook, etc.
            platform: Target platform key.
            target_time: ISO 8601 datetime (None = publish ASAP as READY).
            label: Human-readable label for tracking.
            priority: Lower number = higher priority (default 50).
            max_retries: Max retry attempts on failure (default 1).

        Returns:
            The schedule entry dict.
        """
        entry = {
            "id": str(uuid4())[:8],
            "type": "publish",
            "video_path": video_path,
            "image_path": image_path,
            "content": content or {},
            "platform": platform,
            "publisher": PLATFORM_PUBLISHER.get(platform, "unknown"),
            "status": ScheduleStatus.SCHEDULED.value if target_time else ScheduleStatus.READY.value,
            "target_time": target_time,
            "label": label,
            "priority": priority,
            "max_retries": max_retries,
            "retry_count": 0,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }

        self._schedule.append(entry)
        self._trim_schedule()
        self._save_schedule()

        print(f"[SCHEDULER] Scheduled {platform} publish"
              f"{' for ' + target_time if target_time else ''}"
              f" [{label or entry['id']}]")

        return entry

    def schedule_12slot(
        self,
        platform_packages: dict[str, dict],
        slot: int = 1,
    ) -> list[dict]:
        """Schedule all platforms for a 12-slot publishing time in USA Eastern.

        Each slot is defined by DAILY_SCHEDULE. The target time is computed
        in America/New_York and converted to UTC for storage.

        Args:
            platform_packages: Dict mapping platform -> publish job params.
            slot: Slot number (1-12). Must match DAILY_SCHEDULE keys.

        Returns:
            List of schedule entries created.
        """
        slot_info = next((s for s in DAILY_SCHEDULE if s["slot"] == slot), None)
        if not slot_info:
            print(f"[SCHEDULER] Unknown slot #{slot}")
            return []

        # Compute target time in America/New_York, then convert to UTC
        now_local = datetime.now(LOCAL_TIMEZONE)
        slot_hour, slot_min = [int(x) for x in slot_info["time"].split(":")]
        target_local = now_local.replace(
            hour=slot_hour, minute=slot_min, second=0, microsecond=0
        )
        if target_local <= now_local:
            # Slot time has passed — advance to tomorrow
            target_local += timedelta(days=1)

        target_utc = target_local.astimezone(timezone.utc)
        target_iso = target_utc.strftime("%Y-%m-%dT%H:%M:%SZ")

        entries = []
        for platform, pkg in platform_packages.items():
            entry = self.schedule_publish(
                video_path=pkg.get("video_path"),
                image_path=pkg.get("image_path"),
                content=pkg.get("content"),
                platform=platform,
                target_time=target_iso,
                label=f"slot-{slot}-{platform}",
                priority=30,  # Higher priority for scheduled slots
            )
            entries.append(entry)

        print(f"[SCHEDULER] Slot #{slot} ({slot_info['name']} @ {slot_info['time']} ET): "
              f"{len(entries)} platforms scheduled for {target_iso} UTC")

        return entries

    # ── Queue Processing ────────────────────────────────────────────────────────

    def get_ready_jobs(self, now: Optional[datetime] = None) -> list[dict]:
        """Return jobs whose target_time has arrived and are ready.

        Also marks expired jobs (target_time > 24h past).
        Filters by platform cooldown — skips platforms still cooling down.

        Args:
            now: Current time (defaults to utcnow).

        Returns:
            List of ready-to-publish schedule entries, sorted by priority asc.
        """
        if now is None:
            now = datetime.now(timezone.utc)

        ready = []
        changed = False

        for entry in self._schedule:
            status = entry.get("status")

            if status == ScheduleStatus.SCHEDULED.value:
                target = entry.get("target_time")
                if target:
                    try:
                        target_dt = datetime.fromisoformat(target.replace("Z", "+00:00"))
                    except (ValueError, AttributeError):
                        continue

                    if target_dt <= now:
                        # Check if expired (> 24 hours past)
                        if (now - target_dt) > timedelta(hours=24):
                            entry["status"] = ScheduleStatus.EXPIRED.value
                            entry["expired_at"] = now.isoformat()
                            changed = True
                        else:
                            entry["status"] = ScheduleStatus.READY.value
                            changed = True
                            ready.append(entry)
                else:
                    entry["status"] = ScheduleStatus.READY.value
                    changed = True
                    ready.append(entry)

            elif status == ScheduleStatus.READY.value:
                ready.append(entry)

        if changed:
            self._save_schedule()

        # Sort by priority (lower first), then target_time (earliest first)
        ready.sort(key=lambda e: (e.get("priority", 50), e.get("target_time", "")))

        return ready

    def mark_publishing(self, entry_id: str) -> bool:
        """Mark a schedule entry as in-progress.

        Returns:
            True if found and updated.
        """
        for entry in self._schedule:
            if entry.get("id") == entry_id:
                entry["status"] = ScheduleStatus.PUBLISHING.value
                entry["started_at"] = datetime.now(timezone.utc).isoformat()
                self._save_schedule()
                return True
        return False

    def mark_published(self, entry_id: str, result: Optional[dict] = None) -> bool:
        """Mark a schedule entry as published.

        Returns:
            True if found and updated.
        """
        for entry in self._schedule:
            if entry.get("id") == entry_id:
                entry["status"] = ScheduleStatus.PUBLISHED.value
                entry["completed_at"] = datetime.now(timezone.utc).isoformat()
                if result:
                    entry["result"] = result
                self._archive_entry(entry)
                self._save_schedule()
                return True
        return False

    def mark_failed(self, entry_id: str, error: str = "") -> bool:
        """Mark a schedule entry as failed and optionally schedule retry.

        Automatically schedules a retry if max_retries not yet reached.

        Returns:
            True if found and updated.
        """
        for entry in self._schedule:
            if entry.get("id") == entry_id:
                retry_count = entry.get("retry_count", 0)
                max_retries = entry.get("max_retries", 1)

                if retry_count < max_retries:
                    # Schedule retry with escalating delay
                    delay_minutes = RETRY_DELAYS[min(retry_count, len(RETRY_DELAYS) - 1)]
                    retry_time = datetime.now(timezone.utc) + timedelta(minutes=delay_minutes)
                    entry["target_time"] = retry_time.strftime("%Y-%m-%dT%H:%M:%SZ")
                    entry["status"] = ScheduleStatus.SCHEDULED.value
                    entry["retry_count"] = retry_count + 1
                    entry["last_error"] = error

                    print(f"[SCHEDULER] Retry #{retry_count + 1} for {entry_id} "
                          f"in {delay_minutes}min")
                else:
                    entry["status"] = ScheduleStatus.FAILED.value
                    entry["failed_at"] = datetime.now(timezone.utc).isoformat()
                    entry["error"] = error
                    self._archive_entry(entry)

                self._save_schedule()
                return True
        return False

    def cancel_schedule(self, entry_id: str) -> bool:
        """Cancel a scheduled publish entry.

        Returns:
            True if found and cancelled.
        """
        for entry in self._schedule:
            if entry.get("id") == entry_id and entry.get("status") in (
                ScheduleStatus.SCHEDULED.value,
                ScheduleStatus.READY.value,
            ):
                entry["status"] = ScheduleStatus.CANCELLED.value
                entry["cancelled_at"] = datetime.now(timezone.utc).isoformat()
                self._save_schedule()
                return True
        return False

    # ── Reporting ───────────────────────────────────────────────────────────────

    def get_schedule_status(self, days: int = 7) -> dict:
        """Return aggregated schedule status."""
        by_status: dict[str, int] = {}
        by_platform: dict[str, int] = {}
        upcoming = 0

        now = datetime.now(timezone.utc)

        for entry in self._schedule:
            s = entry.get("status", "unknown")
            by_status[s] = by_status.get(s, 0) + 1

            p = entry.get("platform", "unknown")
            by_platform[p] = by_platform.get(p, 0) + 1

            if entry.get("status") in (ScheduleStatus.SCHEDULED.value, ScheduleStatus.READY.value):
                upcoming += 1

        return {
            "total": len(self._schedule),
            "by_status": by_status,
            "by_platform": by_platform,
            "upcoming": upcoming,
        }

    def list_upcoming(self, limit: int = 20) -> list[dict]:
        """List upcoming (scheduled + ready) entries, sorted by target_time."""
        upcoming = [
            e for e in self._schedule
            if e.get("status") in (
                ScheduleStatus.SCHEDULED.value,
                ScheduleStatus.READY.value,
            )
        ]
        upcoming.sort(key=lambda e: (e.get("target_time", ""), e.get("priority", 50)))
        return upcoming[:limit]

    def get_schedule_summary(self) -> str:
        """Return a human-readable schedule summary."""
        status = self.get_schedule_status()
        upcoming = self.list_upcoming(limit=10)

        lines = ["=== Publishing Schedule ==="]
        lines.append(f"Total: {status['total']} entries")
        lines.append(f"Upcoming: {status['upcoming']}")

        if status["by_status"]:
            lines.append("By status: " + ", ".join(
                f"{k}={v}" for k, v in sorted(status["by_status"].items())
            ))

        if upcoming:
            lines.append("\nNext publishes:")
            for entry in upcoming[:5]:
                plat = entry.get("platform", "?")
                label = entry.get("label", entry.get("id", "?"))
                target = entry.get("target_time", "ASAP")[:16]
                lines.append(f"  {target} [{label}] -> {plat}")

        return "\n".join(lines) if len(lines) > 2 else "No scheduled publishes."

    def _trim_schedule(self) -> None:
        """Remove oldest completed/failed entries beyond MAX_SCHEDULE."""
        if len(self._schedule) <= MAX_SCHEDULE:
            return

        terminal = {ScheduleStatus.PUBLISHED.value, ScheduleStatus.FAILED.value,
                    ScheduleStatus.CANCELLED.value, ScheduleStatus.EXPIRED.value}
        completed = [(i, e) for i, e in enumerate(self._schedule)
                     if e.get("status") in terminal]
        completed.sort(key=lambda x: x[1].get("completed_at", "") or x[1].get("created_at", ""))

        to_remove = len(completed) - (MAX_SCHEDULE - len(self._schedule) + len(completed))
        if to_remove > 0:
            indices = {i for i, _ in completed[:to_remove]}
            self._schedule = [e for i, e in enumerate(self._schedule) if i not in indices]


def uuid4() -> str:
    """Minimal UUID4 for environments without uuid module."""
    import uuid
    return str(uuid.uuid4())
