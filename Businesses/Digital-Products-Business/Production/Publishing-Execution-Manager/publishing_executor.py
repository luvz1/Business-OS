"""Publishing Executor — Batch publishing orchestration layer.

Wraps the PublishingBridge with concurrent batch execution, queue persistence,
platform cooldowns, webhook callbacks, and batch archiving.

Usage:
    from publishing_executor import PublishingExecutor

    executor = PublishingExecutor()
    result = executor.submit_and_publish(
        jobs=[
            {"video_path": "renders/video.mp4",
             "content": {"caption": "Video caption", "hashtags": ["tag1"]},
             "platform": "tiktok"},
        ],
        webhook_url="https://hooks.example.com/publish-complete",
    )
"""

from __future__ import annotations

import json
import os
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from threading import Lock
from typing import Any, Callable, Optional

import requests

# ── Import existing PublishingBridge ────────────────────────────────────────────
_BRIDGE_PATH = Path(__file__).resolve().parent.parent / "Content-Factory"
if str(_BRIDGE_PATH) not in sys.path:
    sys.path.insert(0, str(_BRIDGE_PATH))

from publishing_bridge import PublishingBridge, WOOP_ACCOUNTS, WOOP_PROJECT_ID

# ── Data Paths ──────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "publishing"
QUEUE_FILE = OUTPUT_DIR / "queue.json"
BATCHES_DIR = OUTPUT_DIR / "batches"
LOGS_DIR = OUTPUT_DIR / "logs"

for d in [OUTPUT_DIR, BATCHES_DIR, LOGS_DIR]:
    d.mkdir(parents=True, exist_ok=True)


class PublishStatus(str, Enum):
    """Status of a publish job."""
    PENDING = "pending"
    PUBLISHING = "publishing"
    PUBLISHED = "published"
    SAVED_FOR_BUFFER = "saved_for_buffer"  # Content routed to Buffer MCP outbox
    SAVED_FOR_MANUAL = "saved_for_manual"  # Content saved for manual publishing
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


# ── Platform Configuration ──────────────────────────────────────────────────────
PLATFORM_POST_TYPES = {
    "tiktok": "VIDEO",
    "instagram": "POST",    # POST (image), REEL (video), STORY — set per publish job
    "pinterest": "PIN",
    "youtube": "SHORTS",    # via Buffer MCP
    "bluesky": "TEXT",      # via Buffer MCP
}

MAX_CONCURRENT_PUBLISHES = 2  # WoopSocial/platform rate limits

# Platform cooldown after a publish (seconds)
PLATFORM_COOLDOWN_SECONDS = {
    "tiktok": 60,
    "instagram": 60,
    "pinterest": 30,
    "youtube": 120,   # Buffer/YouTube rate limits
    "bluesky": 10,    # No significant rate limit
}


class PublishingExecutor:
    """Batch publishing executor wrapping PublishingBridge.

    Manages:
      - Batch submission with concurrent publishing
      - Queue persistence (live queue + archived batches)
      - Platform cooldown tracking
      - Webhook callbacks on batch completion
      - Per-platform rate limiting
    """

    def __init__(self, api_key: Optional[str] = None, project_id: str = WOOP_PROJECT_ID):
        self.id = str(uuid.uuid4())[:8]
        self.api_key = api_key or os.getenv("WOOP_API_KEY", "")
        self.project_id = project_id
        self._bridge: Optional[PublishingBridge] = None
        self._lock = Lock()
        self._platform_cooldowns: dict[str, float] = {}  # platform -> cooldown until (epoch)
        self._load_queue()

    # ── Bridge (lazy) ──────────────────────────────────────────────────────────

    @property
    def bridge(self) -> PublishingBridge:
        if self._bridge is None:
            self._bridge = PublishingBridge(project_id=self.project_id)
        return self._bridge

    # ── Queue ──────────────────────────────────────────────────────────────────

    def _queue_path(self) -> Path:
        return QUEUE_FILE

    def _load_queue(self) -> None:
        """Load live queue from disk, or initialise empty."""
        path = self._queue_path()
        if path.exists():
            with open(path, encoding="utf-8") as f:
                self._queue: list[dict] = json.load(f)
        else:
            self._queue = []

    def _save_queue(self) -> None:
        """Persist live queue to disk."""
        with self._lock:
            self._queue_path().write_text(
                json.dumps(self._queue, indent=2, default=str), encoding="utf-8"
            )

    def _archive_batch(self, batch_id: str, jobs: list[dict]) -> None:
        """Write a completed batch to the archive store."""
        archive = {
            "batch_id": batch_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "job_count": len(jobs),
            "jobs": jobs,
        }
        archive_path = BATCHES_DIR / f"{batch_id}.json"
        archive_path.write_text(json.dumps(archive, indent=2, default=str), encoding="utf-8")

    # ── Cooldown Management ────────────────────────────────────────────────────

    def _check_cooldown(self, platform: str) -> bool:
        """Check if a platform is still in cooldown. True = still cooling down."""
        until = self._platform_cooldowns.get(platform, 0.0)
        return time.time() < until

    def _set_cooldown(self, platform: str) -> None:
        """Set a cooldown period for a platform after a publish."""
        seconds = PLATFORM_COOLDOWN_SECONDS.get(platform, 60)
        self._platform_cooldowns[platform] = time.time() + seconds

    def clear_cooldown(self, platform: str) -> None:
        """Manually clear cooldown for a platform."""
        self._platform_cooldowns.pop(platform, None)

    def get_cooldowns(self) -> dict[str, float]:
        """Return active cooldowns with remaining seconds."""
        now = time.time()
        active = {}
        for platform, until in self._platform_cooldowns.items():
            remaining = until - now
            if remaining > 0:
                active[platform] = round(remaining, 1)
        return active

    # ── Job Execution ──────────────────────────────────────────────────────────

    def _execute_single_publish(
        self,
        job: dict,
        batch_id: str,
    ) -> dict:
        """Execute a single publish job via PublishingBridge.

        Args:
            job: Dict with video_path, content, platform, schedule, etc.
            batch_id: Parent batch ID for traceability.

        Returns:
            Job dict updated with status, result, and timing.
        """
        platform = job.get("platform", "tiktok")
        video_path = job.get("video_path")
        image_path = job.get("image_path")
        content = job.get("content", {})
        schedule = job.get("schedule")

        # Add bridge_id for traceability
        content["bridger_id"] = job.get("id", batch_id)

        job["status"] = PublishStatus.PUBLISHING.value
        job["started_at"] = datetime.now(timezone.utc).isoformat()

        # Check cooldown
        if self._check_cooldown(platform):
            print(f"  [PUBLISH] {platform} in cooldown — waiting 5s")
            time.sleep(5)

        start = time.time()
        try:
            result = self.bridge.publish(
                video_path=video_path,
                image_path=image_path,
                content=content,
                platform=platform,
                schedule=schedule,
                post_type=content.get("post_type"),
            )

            elapsed = round(time.time() - start, 2)
            status = result.get("status", "error")

            if status == "published":
                job["status"] = PublishStatus.PUBLISHED.value
                job["post_id"] = result.get("post_id", "")
                self._set_cooldown(platform)
                print(f"  [PUBLISH] Published to {platform} in {elapsed}s")
            elif status == "saved_for_buffer_mcp":
                job["status"] = PublishStatus.SAVED_FOR_BUFFER.value
                job["post_id"] = result.get("path", "")
                print(f"  [PUBLISH] Saved to Buffer outbox for {platform} in {elapsed}s")
            elif status == "saved_for_manual":
                job["status"] = PublishStatus.SAVED_FOR_MANUAL.value
                job["post_id"] = result.get("path", "")
                print(f"  [PUBLISH] Saved for manual publishing: {platform} in {elapsed}s")
            else:
                job["status"] = PublishStatus.FAILED.value
                job["error"] = result.get("error", f"Publish returned status: {status}")
                print(f"  [PUBLISH] Failed to publish to {platform}: {job['error']}")

            job["result"] = result
            job["elapsed_s"] = elapsed

        except Exception as exc:
            elapsed = round(time.time() - start, 2)
            job["status"] = PublishStatus.FAILED.value
            job["error"] = str(exc)
            job["elapsed_s"] = elapsed
            print(f"  [PUBLISH] Error publishing to {platform}: {exc}")

        return job

    # ── Batch API ──────────────────────────────────────────────────────────────

    def submit_batch(
        self,
        jobs: list[dict],
        webhook_url: Optional[str] = None,
    ) -> str:
        """Submit a batch of publish jobs to the queue.

        Each job may contain:
          - video_path (str): path to video file
          - image_path (str): path to image file
          - content (dict): caption, hashtags, title, hook, etc.
          - platform (str): tiktok, instagram, pinterest, youtube, bluesky
          - schedule (str): ISO 8601 datetime (None = publish now)

        Returns:
            batch_id string for tracking.
        """
        batch_id = str(uuid.uuid4())[:12]

        for job in jobs:
            entry = {
                "id": str(uuid.uuid4())[:8],
                "batch_id": batch_id,
                "status": PublishStatus.PENDING.value,
                "platform": job.get("platform", "tiktok"),
                "video_path": job.get("video_path"),
                "image_path": job.get("image_path"),
                "content": job.get("content", {}),
                "schedule": job.get("schedule"),
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            self._queue.append(entry)

        self._save_queue()

        print(f"[EXECUTOR] Batch {batch_id}: {len(jobs)} jobs queued")
        return batch_id

    def execute_batch(
        self,
        batch_id: Optional[str] = None,
        webhook_url: Optional[str] = None,
    ) -> list[dict]:
        """Execute all pending jobs for a batch.

        If batch_id is None, executes ALL pending jobs in the queue.
        Uses ThreadPoolExecutor for concurrent publishing (max 2).

        Args:
            batch_id: Specific batch to execute. None = execute all pending.
            webhook_url: Optional webhook to notify on completion.

        Returns:
            List of completed job dicts with status and results.
        """
        # Collect pending jobs
        pending = []
        remaining = []

        for job in self._queue:
            if job.get("status") == PublishStatus.PENDING.value:
                if batch_id is None or job.get("batch_id") == batch_id:
                    pending.append(job)
                else:
                    remaining.append(job)
            else:
                remaining.append(job)

        if not pending:
            print("[EXECUTOR] No pending jobs to execute")
            return []

        # Group by platform for rate-limit awareness
        platform_groups: dict[str, list[dict]] = {}
        for job in pending:
            plat = job.get("platform", "tiktok")
            platform_groups.setdefault(plat, []).append(job)

        print(f"[EXECUTOR] Executing {len(pending)} publish jobs "
              f"across {len(platform_groups)} platforms")

        completed = []
        with ThreadPoolExecutor(max_workers=MAX_CONCURRENT_PUBLISHES) as pool:
            futures = {
                pool.submit(self._execute_single_publish, job, batch_id or ""): job
                for job in pending
            }
            for future in as_completed(futures):
                result = future.result()
                completed.append(result)

        # Organise completed jobs by platform
        results_by_platform: dict[str, list[dict]] = {}
        for job in completed:
            plat = job.get("platform", "tiktok")
            results_by_platform.setdefault(plat, []).append(job)

        # Summary
        total = len(completed)
        _SUCCESS_STATUSES = {
            PublishStatus.PUBLISHED.value,
            PublishStatus.SAVED_FOR_BUFFER.value,
            PublishStatus.SAVED_FOR_MANUAL.value,
        }
        succeeded = sum(1 for j in completed if j["status"] in _SUCCESS_STATUSES)
        failed = sum(1 for j in completed if j["status"] == PublishStatus.FAILED.value)

        print(f"\n[EXECUTOR] Batch complete:")
        for plat, jobs in sorted(results_by_platform.items()):
            plat_ok = sum(1 for j in jobs if j["status"] in _SUCCESS_STATUSES)
            plat_fail = sum(1 for j in jobs if j["status"] == PublishStatus.FAILED.value)
            print(f"  {plat}: {plat_ok} ok, {plat_fail} failed")

        # Webhook
        if webhook_url:
            self._fire_webhook(webhook_url, batch_id or "all", completed)

        # Archive the batch
        if batch_id:
            self._archive_batch(batch_id, completed)

        # Update queue: replace completed jobs in place
        self._queue = remaining + completed
        self._save_queue()

        return completed

    def submit_and_publish(
        self,
        jobs: list[dict],
        webhook_url: Optional[str] = None,
    ) -> dict:
        """Submit and immediately execute a batch.

        Convenience wrapper for submit_batch + execute_batch.

        Args:
            jobs: List of publish job dicts.
            webhook_url: Optional webhook URL for completion notification.

        Returns:
            Dict with batch_id, progress summary.
        """
        batch_id = self.submit_batch(jobs, webhook_url=webhook_url)
        completed = self.execute_batch(batch_id=batch_id, webhook_url=webhook_url)

        total = len(completed)
        _SUCCESS_STATUSES = {
            PublishStatus.PUBLISHED.value,
            PublishStatus.SAVED_FOR_BUFFER.value,
            PublishStatus.SAVED_FOR_MANUAL.value,
        }
        succeeded = sum(1 for j in completed if j["status"] in _SUCCESS_STATUSES)
        failed = sum(1 for j in completed if j["status"] == PublishStatus.FAILED.value)

        return {
            "batch_id": batch_id,
            "total": total,
            "published": succeeded,
            "failed": failed,
            "progress": {"total": total, "completed": succeeded + failed, "failed": failed},
            "jobs": completed,
        }

    # ── Queue Management ───────────────────────────────────────────────────────

    def get_queue_summary(self) -> dict:
        """Return a summary of the current queue."""
        total = len(self._queue)
        by_status: dict[str, int] = {}
        by_platform: dict[str, int] = {}
        for job in self._queue:
            s = job.get("status", "unknown")
            by_status[s] = by_status.get(s, 0) + 1
            p = job.get("platform", "unknown")
            by_platform[p] = by_platform.get(p, 0) + 1

        return {
            "total": total,
            "by_status": by_status,
            "by_platform": by_platform,
            "active_cooldowns": self.get_cooldowns(),
        }

    def cancel_batch(self, batch_id: str) -> int:
        """Cancel all pending jobs in a batch.

        Returns:
            Number of jobs cancelled.
        """
        count = 0
        for job in self._queue:
            if job.get("batch_id") == batch_id and job.get("status") == PublishStatus.PENDING.value:
                job["status"] = PublishStatus.CANCELLED.value
                count += 1
        self._save_queue()
        return count

    def list_batches(self) -> list[dict]:
        """List archived batch records."""
        if not BATCHES_DIR.exists():
            return []
        batches = []
        for f in sorted(BATCHES_DIR.glob("*.json"), reverse=True)[:50]:
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                batches.append({
                    "batch_id": data.get("batch_id", f.stem),
                    "timestamp": data.get("timestamp", ""),
                    "jobs": len(data.get("jobs", [])),
                })
            except (json.JSONDecodeError, OSError):
                continue
        return batches

    # ── Webhooks ───────────────────────────────────────────────────────────────

    def _fire_webhook(self, url: str, batch_id: str, jobs: list[dict]) -> None:
        """POST a batch completion payload to the webhook URL."""
        payload = {
            "event": "publish_batch_complete",
            "batch_id": batch_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "summary": {
                "total": len(jobs),
                "published": sum(1 for j in jobs if j["status"] == PublishStatus.PUBLISHED.value),
                "failed": sum(1 for j in jobs if j["status"] == PublishStatus.FAILED.value),
            },
            "jobs": [
                {
                    "id": j.get("id"),
                    "platform": j.get("platform"),
                    "status": j.get("status"),
                    "post_id": j.get("post_id"),
                    "elapsed_s": j.get("elapsed_s"),
                }
                for j in jobs
            ],
        }

        try:
            resp = requests.post(url, json=payload, timeout=15)
            print(f"[WEBHOOK] Posted to {url}: {resp.status_code}")
        except requests.RequestException as e:
            print(f"[WEBHOOK] Failed: {e}")


# ── Convenience ─────────────────────────────────────────────────────────────────

def validate_platform_config() -> dict:
    """Validate that the publishing platform configuration is complete."""
    config = {
        "project_id": WOOP_PROJECT_ID,
        "accounts": {},
        "platforms": {},
    }

    for platform, account_id in WOOP_ACCOUNTS.items():
        config["accounts"][platform] = {
            "account_id": account_id,
            "configured": bool(account_id),
        }

    for platform in PLATFORM_POST_TYPES:
        config["platforms"][platform] = {
            "post_type": PLATFORM_POST_TYPES[platform],
            "cooldown_s": PLATFORM_COOLDOWN_SECONDS.get(platform, 60),
            "warnings": [],
        }
        if platform not in WOOP_ACCOUNTS:
            config["platforms"][platform]["warnings"].append(
                "No WoopSocial account configured"
            )

    return config
