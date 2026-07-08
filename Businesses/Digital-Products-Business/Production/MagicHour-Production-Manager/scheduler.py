"""MagicHour Execution Scheduler.

Time-based scheduling with priority queues, platform-aware rotation,
retry windows, and cooldown management.

The Scheduler manages *when* renders happen — it sits between the
Executor (which runs things) and the caller (which submits them).

Usage:
    scheduler = MagicHourScheduler()
    scheduler.schedule_render(
        scene_plan=plan, topic="Nervous System",
        platform="tiktok", target_time="2026-07-07T14:00:00Z",
    )
    ready = scheduler.get_ready_jobs()  # Jobs whose time has come
"""

from __future__ import annotations

import json
import sys
import time
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, short_id, safe

from .executor import Priority, JobStatus


# ── Constants ───────────────────────────────────────────────────────────────────

SCHEDULER_DIR = OUTPUT_DIR / "magichour" / "scheduler"
SCHEDULER_DIR.mkdir(parents=True, exist_ok=True)

SCHEDULE_FILE = SCHEDULER_DIR / "schedule.json"
HISTORY_FILE = SCHEDULER_DIR / "history.jsonl"
LOCK_FILE = SCHEDULER_DIR / ".scheduler_lock"

# Minimum gap between renders on the same platform (seconds)
PLATFORM_COOLDOWN = {
    "tiktok":         120,   # 2 minutes
    "instagram_reel": 120,
    "youtube_short":  180,   # 3 minutes
    "pinterest":      120,
}

# Default retry windows (minutes after first failure)
RETRY_DELAYS = [5, 15, 60]  # Retry after 5m, 15m, 1h

# Max scheduled items to hold
MAX_SCHEDULE = 200


class ScheduleStatus(str, Enum):
    SCHEDULED = "scheduled"
    READY = "ready"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    EXPIRED = "expired"


class MagicHourScheduler:
    """Time-based scheduler for MagicHour renders.

    Maintains a persistent schedule file and provides methods to
    enqueue renders for specific times, check what's due, and
    manage retries and cooldowns.
    """

    def __init__(self):
        self.id = short_id()
        self._schedule: list[dict] = self._load_schedule()
        self._last_platform_run: dict[str, float] = {}  # platform → monotonic time
        self._lock_acquired = False

    # ── Public API ──────────────────────────────────────────────────────────

    def schedule_render(
        self,
        scene_plan: dict,
        topic: str,
        platform: str = "tiktok",
        target_time: Optional[str] = None,
        priority: int = Priority.NORMAL.value,
        duration_s: Optional[int] = None,
        label: Optional[str] = None,
        batch_id: Optional[str] = None,
        max_retries: int = 3,
    ) -> dict:
        """Schedule a render for execution at a specific time.

        Args:
            scene_plan: Full scene plan from Creative Director.
            topic: Content topic.
            platform: Target platform.
            target_time: ISO 8601 timestamp. If None, schedules immediately.
            priority: Priority level (0=highest, 100=lowest).
            duration_s: Override render duration.
            label: Human-readable label.
            batch_id: Optional batch grouping.
            max_retries: How many times to retry on failure.

        Returns:
            Schedule entry with ``schedule_id``.
        """
        if target_time is None:
            target_time = now_iso()

        entry = {
            "schedule_id": f"sched-{short_id()}",
            "scene_plan": scene_plan,
            "topic": topic,
            "platform": platform,
            "target_time": target_time,
            "priority": priority,
            "duration_s": duration_s,
            "label": label or f"{platform}-{short_id()[:6]}",
            "batch_id": batch_id or "",
            "max_retries": max_retries,
            "retry_count": 0,
            "retry_at": None,
            "status": ScheduleStatus.SCHEDULED.value,
            "created_at": now_iso(),
            "started_at": None,
            "completed_at": None,
            "result": None,
            "error": None,
        }

        self._schedule.append(entry)
        self._trim_schedule()
        self._save_schedule()

        print(f"[SCHEDULER] Scheduled {entry['label']} for {target_time} [{platform}]")
        return entry

    def schedule_batch(
        self,
        renders: list[dict],
        stagger_s: int = 30,
    ) -> list[dict]:
        """Schedule a batch of renders with staggered times.

        Args:
            renders: List of render spec dicts.
            stagger_s: Seconds between each render's target time.

        Returns:
            List of schedule entries.
        """
        entries = []
        base_time = datetime.now(timezone.utc) + timedelta(seconds=10)

        for i, spec in enumerate(renders):
            stagger = base_time + timedelta(seconds=i * stagger_s)
            entry = self.schedule_render(
                scene_plan=spec.get("scene_plan", {}),
                topic=spec.get("topic", ""),
                platform=spec.get("platform", "tiktok"),
                target_time=stagger.strftime("%Y-%m-%dT%H:%M:%SZ"),
                priority=spec.get("priority", Priority.NORMAL.value),
                duration_s=spec.get("duration_s"),
                label=spec.get("label"),
                batch_id=spec.get("batch_id"),
            )
            entries.append(entry)

        print(f"[SCHEDULER] Batch scheduled — {len(renders)} render(s), staggered {stagger_s}s apart")
        return entries

    def get_ready_jobs(self, now: Optional[datetime] = None) -> list[dict]:
        """Return all jobs whose target time has arrived.

        Filters by:
          - Status is ``scheduled`` or ``ready``
          - target_time <= now (or retry_at <= now for retries)
          - Platform cooldown has elapsed
          - Within retry window if applicable

        Returns ready jobs sorted by priority (highest first), then time.
        """
        now = now or datetime.now(timezone.utc)
        now_ts = now.timestamp()
        now_iso_str = now.strftime("%Y-%m-%dT%H:%M:%SZ")

        ready = []
        for entry in self._schedule:
            if entry["status"] not in (ScheduleStatus.SCHEDULED.value, ScheduleStatus.READY.value):
                continue

            # Check scheduled time or retry time
            check_time = entry.get("retry_at") or entry.get("target_time", "")
            if check_time > now_iso_str:
                continue

            # Check platform cooldown
            platform = entry.get("platform", "")
            last_run = self._last_platform_run.get(platform, 0)
            cooldown = PLATFORM_COOLDOWN.get(platform, 120)
            if time.monotonic() - last_run < cooldown:
                continue

            ready.append(entry)

        # Sort by priority (ascending = highest first), then by target time
        ready.sort(key=lambda e: (e.get("priority", 50), e.get("target_time", "")))
        return ready

    def mark_running(self, schedule_id: str) -> bool:
        """Mark a scheduled job as running."""
        entry = self._find_entry(schedule_id)
        if not entry:
            return False
        entry["status"] = ScheduleStatus.RUNNING.value
        entry["started_at"] = now_iso()
        platform = entry.get("platform", "")
        self._last_platform_run[platform] = time.monotonic()
        self._save_schedule()
        return True

    def mark_completed(
        self,
        schedule_id: str,
        result: Optional[dict] = None,
    ) -> bool:
        """Mark a scheduled job as completed successfully."""
        entry = self._find_entry(schedule_id)
        if not entry:
            return False
        entry["status"] = ScheduleStatus.COMPLETED.value
        entry["completed_at"] = now_iso()
        entry["result"] = result
        self._archive_entry(entry)
        self._remove_from_schedule(schedule_id)
        self._save_schedule()
        return True

    def mark_failed(
        self,
        schedule_id: str,
        error: str = "",
        schedule_retry: bool = True,
    ) -> bool:
        """Mark a scheduled job as failed (optionally schedule retry).

        Args:
            schedule_id: The schedule entry to mark.
            error: Error description.
            schedule_retry: If True, schedule an automatic retry.

        Returns:
            True if entry was found and updated.
        """
        entry = self._find_entry(schedule_id)
        if not entry:
            return False

        entry["error"] = error
        entry["retry_count"] = entry.get("retry_count", 0) + 1

        if schedule_retry and entry["retry_count"] <= entry.get("max_retries", 3):
            # Schedule retry
            delay_min = RETRY_DELAYS[min(entry["retry_count"] - 1, len(RETRY_DELAYS) - 1)]
            retry_time = datetime.now(timezone.utc) + timedelta(minutes=delay_min)
            entry["retry_at"] = retry_time.strftime("%Y-%m-%dT%H:%M:%SZ")
            entry["status"] = ScheduleStatus.READY.value
            print(f"[SCHEDULER] Retry {entry['retry_count']}/{entry['max_retries']} "
                  f"for {entry['label']} at {entry['retry_at']}")
        else:
            entry["status"] = ScheduleStatus.FAILED.value
            entry["completed_at"] = now_iso()
            self._archive_entry(entry)
            self._remove_from_schedule(schedule_id)
            print(f"[SCHEDULER] {entry['label']} failed after {entry['retry_count']} retries")

        self._save_schedule()
        return True

    def cancel_schedule(self, schedule_id: str) -> bool:
        """Cancel a scheduled job."""
        entry = self._find_entry(schedule_id)
        if not entry:
            return False
        entry["status"] = ScheduleStatus.SKIPPED.value
        entry["completed_at"] = now_iso()
        self._remove_from_schedule(schedule_id)
        self._save_schedule()
        print(f"[SCHEDULER] Cancelled {entry['label']}")
        return True

    def get_schedule_status(self, schedule_id: str) -> Optional[dict]:
        """Get current status of a scheduled job."""
        entry = self._find_entry(schedule_id)
        if entry:
            return entry
        # Check history
        return self._find_in_history(schedule_id)

    def list_upcoming(self, limit: int = 20) -> list[dict]:
        """List upcoming scheduled jobs (not yet completed)."""
        upcoming = [
            e for e in self._schedule
            if e["status"] in (
                ScheduleStatus.SCHEDULED.value,
                ScheduleStatus.READY.value,
            )
        ]
        upcoming.sort(key=lambda e: (e.get("priority", 50), e.get("target_time", "")))
        return upcoming[:limit]

    def get_schedule_summary(self) -> dict:
        """Return summary of all scheduled items."""
        counts: dict[str, int] = defaultdict(int)
        platforms: dict[str, int] = defaultdict(int)

        for entry in self._schedule:
            counts[entry.get("status", "unknown")] += 1
            platforms[entry.get("platform", "unknown")] += 1

        return {
            "total_scheduled": len(self._schedule),
            "by_status": dict(counts),
            "by_platform": dict(platforms),
            "ready_count": counts.get(ScheduleStatus.READY.value, 0),
            "timestamp": now_iso(),
        }

    # ── Internal ────────────────────────────────────────────────────────────

    def _find_entry(self, schedule_id: str) -> Optional[dict]:
        """Find a schedule entry by ID."""
        for entry in self._schedule:
            if entry.get("schedule_id") == schedule_id:
                return entry
        return None

    def _remove_from_schedule(self, schedule_id: str) -> None:
        """Remove an entry from the active schedule."""
        self._schedule = [e for e in self._schedule if e.get("schedule_id") != schedule_id]

    def _trim_schedule(self) -> None:
        """Trim schedule to max size (oldest completed/failed first)."""
        if len(self._schedule) <= MAX_SCHEDULE:
            return
        # Remove oldest completed/failed entries
        terminal = [e for e in self._schedule if e["status"] in (
            ScheduleStatus.COMPLETED.value,
            ScheduleStatus.FAILED.value,
            ScheduleStatus.EXPIRED.value,
        )]
        terminal.sort(key=lambda e: e.get("completed_at", ""))
        for entry in terminal[:len(self._schedule) - MAX_SCHEDULE]:
            self._schedule.remove(entry)

    # ── Persistence ─────────────────────────────────────────────────────────

    def _save_schedule(self) -> None:
        """Persist the schedule to disk."""
        try:
            SCHEDULE_FILE.write_text(
                json.dumps(self._schedule, indent=2, default=str),
                encoding="utf-8",
            )
        except OSError as exc:
            print(f"[SCHEDULER] Could not save schedule: {exc}")

    def _load_schedule(self) -> list[dict]:
        """Load the schedule from disk."""
        if not SCHEDULE_FILE.exists():
            return []
        try:
            return json.loads(SCHEDULE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def _archive_entry(self, entry: dict) -> None:
        """Append a completed/failed entry to the history log."""
        try:
            with open(HISTORY_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, default=str) + "\n")
        except OSError as exc:
            print(f"[SCHEDULER] Could not archive: {exc}")

    def _find_in_history(self, schedule_id: str) -> Optional[dict]:
        """Search history log for a schedule entry."""
        if not HISTORY_FILE.exists():
            return None
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if entry.get("schedule_id") == schedule_id:
                        return entry
        except OSError:
            pass
        return None

    def __repr__(self) -> str:
        return f"<MagicHourScheduler id={self.id} scheduled={len(self._schedule)}>"
