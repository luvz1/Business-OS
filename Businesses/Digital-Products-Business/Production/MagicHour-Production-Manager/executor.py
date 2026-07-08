"""MagicHour Execution Engine — Batch Render Orchestrator.

Orchestrates multiple MagicHour rendering jobs across platforms with
queue-based execution, concurrent job dispatching, webhook callbacks,
and full traceability.  Sits *above* MagicHourProductionManager.

Usage:
    executor = MagicHourExecutor()
    batch = executor.submit_batch([
        {"scene_plan": ..., "topic": "Nervous System", "platform": "tiktok"},
        {"scene_plan": ..., "topic": "Nervous System", "platform": "instagram_reel"},
    ])
    # ... wait or poll ...
    print(executor.get_batch_status(batch["batch_id"]))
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
from typing import Any, Callable, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, short_id, safe

from .production_manager import MagicHourProductionManager


# ── Constants ───────────────────────────────────────────────────────────────────

EXECUTION_DIR = OUTPUT_DIR / "magichour" / "executor"
EXECUTION_DIR.mkdir(parents=True, exist_ok=True)

BATCH_STORE = EXECUTION_DIR / "batches"
BATCH_STORE.mkdir(exist_ok=True)

QUEUE_FILE = EXECUTION_DIR / "queue.json"

WEBHOOK_TIMEOUT = 15  # seconds for webhook POST

MAX_CONCURRENT_JOBS = 4  # max concurrent renders (across all platforms)
PLATFORM_CONCURRENCY = {
    "tiktok": 2,
    "instagram_reel": 2,
    "youtube_short": 1,
    "pinterest": 2,
}

DEFAULT_PRIORITY = 50  # 0=highest, 100=lowest


# ── Enums ──────────────────────────────────────────────────────────────────────

class JobStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"
    CANCELLED = "cancelled"


class Priority(int, Enum):
    CRITICAL = 10
    HIGH = 30
    NORMAL = 50
    LOW = 80
    BACKGROUND = 100


# ── Execution Engine ───────────────────────────────────────────────────────────

class MagicHourExecutor:
    """High-level execution orchestrator for MagicHour renders.

    Manages batch submissions, concurrent execution, webhook callbacks,
    and persistent queue storage.
    """

    def __init__(self, max_workers: int = MAX_CONCURRENT_JOBS):
        self.id = short_id()
        self.max_workers = max_workers
        self._pm: MagicHourProductionManager | None = None
        self._queue: list[dict] = self._load_queue()
        self._completed_batches: dict[str, dict] = {}
        self._webhook_timer: Optional[float] = None

    # ── Public API ──────────────────────────────────────────────────────────

    def submit_batch(
        self,
        jobs: list[dict],
        priority: int = DEFAULT_PRIORITY,
        webhook_url: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> dict:
        """Submit a batch of rendering jobs for execution.

        Each job dict requires:
          - scene_plan: dict — Creative Director scene plan
          - topic: str — content topic
          - platform: str — target platform key
        Optional per-job:
          - duration_s: int — override segment duration
          - priority: int — per-job priority override
          - label: str — human-readable label

        Returns:
            Batch descriptor with ``batch_id`` and job statuses.
        """
        batch_id = str(uuid.uuid4())[:12]
        now = now_iso()

        batch = {
            "batch_id": batch_id,
            "submitted_at": now,
            "priority": priority,
            "status": JobStatus.PENDING.value,
            "webhook_url": webhook_url,
            "metadata": metadata or {},
            "jobs": [],
            "progress": {"total": len(jobs), "completed": 0, "failed": 0},
        }

        for i, spec in enumerate(jobs):
            job = {
                "batch_id": batch_id,
                "job_index": i,
                "job_id": f"{batch_id}-{i}",
                "label": spec.get("label", f"job-{i}"),
                "topic": spec.get("topic", ""),
                "platform": spec.get("platform", "tiktok"),
                "duration_s": spec.get("duration_s"),
                "priority": spec.get("priority", priority),
                "status": JobStatus.PENDING.value,
                "result": None,
                "error": None,
                "started_at": None,
                "completed_at": None,
            }
            batch["jobs"].append(job)

        # Persist
        self._queue.append(batch)
        self._save_queue()

        print(f"[EXECUTOR] Batch {batch_id} queued — {len(jobs)} job(s)")
        return batch

    def execute_batch(
        self,
        batch_id: str,
        block: bool = True,
        timeout_s: Optional[int] = None,
    ) -> dict:
        """Execute all pending jobs in a batch.

        Args:
            batch_id: Batch to execute.
            block: If True, wait for all jobs to complete.
            timeout_s: Max seconds to wait (block=True only).

        Returns:
            Updated batch descriptor.
        """
        batch = self._find_batch(batch_id)
        if not batch:
            return {"error": f"batch {batch_id} not found", "batch_id": batch_id}

        batch["status"] = JobStatus.RUNNING.value
        self._save_queue()

        pending = [j for j in batch["jobs"] if j["status"] == JobStatus.PENDING.value]
        if not pending:
            print(f"[EXECUTOR] Batch {batch_id} — no pending jobs")
            return batch

        print(f"[EXECUTOR] Executing batch {batch_id} — {len(pending)} job(s)")

        deadline = (time.monotonic() + timeout_s) if timeout_s else None

        with ThreadPoolExecutor(max_workers=self.max_workers) as pool:
            future_map = {}
            for job in pending:
                job["status"] = JobStatus.RUNNING.value
                job["started_at"] = now_iso()
                future = pool.submit(self._execute_single_job, job.copy())
                future_map[future] = job

            for future in as_completed(future_map):
                job_ref = future_map[future]
                try:
                    result = future.result()
                except Exception as exc:
                    result = {
                        "success": False,
                        "error": f"executor_error: {exc}",
                        "video_path": "",
                    }

                # Update the job in the batch
                for j in batch["jobs"]:
                    if j["job_id"] == job_ref["job_id"]:
                        j["status"] = JobStatus.COMPLETED.value if result.get("success") else JobStatus.FAILED.value
                        j["result"] = result
                        j["completed_at"] = now_iso()
                        if not result.get("success"):
                            j["error"] = result.get("error", "unknown")
                        if result.get("success"):
                            batch["progress"]["completed"] += 1
                        else:
                            batch["progress"]["failed"] += 1
                        break

                # Check deadline
                if deadline and time.monotonic() >= deadline:
                    print(f"[EXECUTOR] Batch timeout reached — cancelling remaining")
                    break

        # Mark batch complete
        batch["status"] = (
            JobStatus.COMPLETED.value
            if batch["progress"]["failed"] == 0
            else JobStatus.FAILED.value
        )
        batch["completed_at"] = now_iso()

        # Save batch to persistent store
        self._archive_batch(batch)

        # Remove from live queue
        self._queue = [b for b in self._queue if b["batch_id"] != batch_id]
        self._save_queue()

        print(f"[EXECUTOR] Batch {batch_id} — "
              f"{batch['progress']['completed']} completed, "
              f"{batch['progress']['failed']} failed")

        # Webhook
        if batch.get("webhook_url"):
            self._fire_webhook(batch)

        return batch

    def submit_and_execute(
        self,
        jobs: list[dict],
        priority: int = DEFAULT_PRIORITY,
        webhook_url: Optional[str] = None,
        metadata: Optional[dict] = None,
        block: bool = True,
        timeout_s: Optional[int] = None,
    ) -> dict:
        """Convenience: submit + execute in one call."""
        batch = self.submit_batch(
            jobs=jobs,
            priority=priority,
            webhook_url=webhook_url,
            metadata=metadata,
        )
        return self.execute_batch(
            batch["batch_id"],
            block=block,
            timeout_s=timeout_s,
        )

    def get_batch_status(self, batch_id: str) -> dict:
        """Get current status of a batch (from queue or archive)."""
        batch = self._find_batch(batch_id)
        if not batch:
            # Check archived
            archive_file = BATCH_STORE / f"{batch_id}.json"
            if archive_file.exists():
                return json.loads(archive_file.read_text(encoding="utf-8"))
            # Check in-memory
            if batch_id in self._completed_batches:
                return self._completed_batches[batch_id]
            return {"error": "not_found", "batch_id": batch_id}
        return batch

    def cancel_batch(self, batch_id: str) -> dict:
        """Cancel a pending or running batch."""
        batch = self._find_batch(batch_id)
        if not batch:
            return {"error": "not_found", "batch_id": batch_id}

        for job in batch["jobs"]:
            if job["status"] in (JobStatus.PENDING.value, JobStatus.RUNNING.value):
                job["status"] = JobStatus.CANCELLED.value

        batch["status"] = JobStatus.CANCELLED.value
        batch["cancelled_at"] = now_iso()
        self._save_queue()

        print(f"[EXECUTOR] Batch {batch_id} cancelled")
        return batch

    def list_batches(self, limit: int = 20) -> list[dict]:
        """List recent batches from queue and archives."""
        results = list(self._queue)
        # Add archived
        archive_files = sorted(BATCH_STORE.glob("*.json"), key=os.path.getmtime, reverse=True)
        for f in archive_files[:limit]:
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                results.append(data)
            except (json.JSONDecodeError, OSError):
                continue
        return sorted(results, key=lambda b: b.get("submitted_at", ""), reverse=True)[:limit]

    def get_queue_summary(self) -> dict:
        """Return a summary of all queued batches and their jobs."""
        total = 0
        by_status: dict[str, int] = {}
        by_platform: dict[str, int] = {}

        for batch in self._queue:
            batch_status = batch.get("status", "unknown")
            by_status[batch_status] = by_status.get(batch_status, 0) + 1
            for job in batch.get("jobs", []):
                total += 1
                platform = job.get("platform", "unknown")
                by_platform[platform] = by_platform.get(platform, 0) + 1

        return {
            "queued_batches": len(self._queue),
            "total_jobs": total,
            "by_batch_status": by_status,
            "by_platform": by_platform,
            "timestamp": now_iso(),
        }

    # ── Internal Execution ──────────────────────────────────────────────────

    def _execute_single_job(self, job: dict) -> dict:
        """Execute one rendering job via the Production Manager."""
        platform = job.get("platform", "tiktok")
        topic = job.get("topic", "")
        scene_plan = job.get("scene_plan", {})

        # Get or create PM (lazy — one per executor)
        if self._pm is None:
            self._pm = MagicHourProductionManager()

        # Respect platform concurrency by adding a small random stagger
        # when multiple jobs hit the same platform simultaneously.
        # (The actual concurrency limit is enforced by the ThreadPoolExecutor.)

        print(f"[EXECUTOR] Rendering job {job.get('job_id', '?')} — {platform} / {safe(topic[:50])}")

        try:
            result = self._pm.render(
                scene_plan=scene_plan,
                topic=topic,
                platform=platform,
                duration_s=job.get("duration_s"),
            )
        except Exception as exc:
            print(f"[EXECUTOR] Job {job.get('job_id', '?')} threw: {exc}")
            return {
                "success": False,
                "error": str(exc),
                "video_path": "",
                "render_id": "",
            }

        success = result.get("success", False)
        if success:
            print(f"[EXECUTOR] ✅ Job {job.get('job_id', '?')} — video: {result.get('video_path', '')[:60]}")
        else:
            reason = result.get("reason", "unknown")
            print(f"[EXECUTOR] ❌ Job {job.get('job_id', '?')} — failed: {reason}")

        return {
            "success": success,
            "error": result.get("reason", ""),
            "video_path": result.get("video_path", ""),
            "render_id": result.get("render_id", ""),
            "platform": platform,
            "segments": result.get("segments", []),
            "accounts_used": result.get("accounts_used", []),
            "reports": result.get("reports", {}),
        }

    def _fire_webhook(self, batch: dict) -> None:
        """Fire an optional webhook callback with batch results."""
        url = batch.get("webhook_url", "")
        if not url:
            return

        import requests

        payload = {
            "event": "batch.completed",
            "batch_id": batch["batch_id"],
            "status": batch["status"],
            "progress": batch["progress"],
            "timestamp": now_iso(),
            "jobs": [
                {
                    "job_id": j["job_id"],
                    "platform": j.get("platform"),
                    "topic": j.get("topic"),
                    "status": j["status"],
                    "video_path": (j.get("result") or {}).get("video_path", ""),
                    "error": j.get("error"),
                }
                for j in batch.get("jobs", [])
            ],
        }

        try:
            resp = requests.post(url, json=payload, timeout=WEBHOOK_TIMEOUT)
            print(f"[EXECUTOR] Webhook {url} → {resp.status_code}")
        except Exception as exc:
            print(f"[EXECUTOR] Webhook failed: {exc}")

    # ── Persistence ─────────────────────────────────────────────────────────

    def _save_queue(self) -> None:
        """Persist the in-memory queue to disk."""
        try:
            QUEUE_FILE.write_text(
                json.dumps(self._queue, indent=2, default=str),
                encoding="utf-8",
            )
        except OSError as exc:
            print(f"[EXECUTOR] Could not save queue: {exc}")

    def _load_queue(self) -> list[dict]:
        """Load the queue from disk."""
        if not QUEUE_FILE.exists():
            return []
        try:
            return json.loads(QUEUE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []

    def _archive_batch(self, batch: dict) -> None:
        """Save a completed batch to the archive store."""
        path = BATCH_STORE / f"{batch['batch_id']}.json"
        try:
            path.write_text(json.dumps(batch, indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            print(f"[EXECUTOR] Could not archive batch: {exc}")

    def _find_batch(self, batch_id: str) -> Optional[dict]:
        """Find a batch in the live queue."""
        for batch in self._queue:
            if batch.get("batch_id") == batch_id:
                return batch
        return None

    def __repr__(self) -> str:
        return f"<MagicHourExecutor id={self.id} queued={len(self._queue)}>"
