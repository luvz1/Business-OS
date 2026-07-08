"""Publishing Log — Structured logging and analytics for publishing.

Provides persistent logging of all publish events with error categorisation,
daily stats aggregation, and analytics export.

Usage:
    from publishing_log import PublishingLog, categorize_publish_error

    log = PublishingLog()
    log.log_publish(
        batch_id="batch_001",
        platform="tiktok",
        success=True,
        post_id="12345",
    )

    # Get aggregated stats
    stats = log.get_stats(days=7)

    # Export for analytics dashboards
    log.export_to_analytics()
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Data Paths ──────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "publishing"
LOGS_DIR = OUTPUT_DIR / "logs"
DAILY_DIR = LOGS_DIR / "daily"
ANALYTICS_DIR = PM_DIR.parent.parent.parent.parent.parent.parent / "Analytics" / "revenue"

for d in [LOGS_DIR, DAILY_DIR, ANALYTICS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

PUBLISH_LOG_FILE = LOGS_DIR / "publishes.jsonl"
ERROR_LOG_FILE = LOGS_DIR / "errors.jsonl"


# ── Error Categories ────────────────────────────────────────────────────────────

ERROR_CATEGORIES = {
    "api_error": {
        "pattern": "API",
        "severity": "high",
        "recovery": "Check WoopSocial API key validity, network connectivity",
    },
    "upload_failed": {
        "pattern": "upload",
        "severity": "high",
        "recovery": "Verify file exists, check file size limits per platform",
    },
    "media_too_large": {
        "pattern": "too large",
        "severity": "medium",
        "recovery": "Compress media to meet platform size limits (TikTok: 500MB, Instagram: 250MB)",
    },
    "validation_failed": {
        "pattern": "validation",
        "severity": "high",
        "recovery": "Check post payload for invalid fields per platform requirements",
    },
    "authentication_failed": {
        "pattern": "401",
        "severity": "critical",
        "recovery": "Re-authenticate WoopSocial account via OAuth",
    },
    "rate_limited": {
        "pattern": "429",
        "severity": "medium",
        "recovery": "Respect platform cooldowns — wait before retrying",
    },
    "platform_error": {
        "pattern": "5xx",
        "severity": "medium",
        "recovery": "Platform may be temporarily unavailable — retry with backoff",
    },
    "account_disconnected": {
        "pattern": "disconnected",
        "severity": "critical",
        "recovery": "Re-connect the social account in WoopSocial",
    },
    "unknown_platform": {
        "pattern": "unsupported",
        "severity": "low",
        "recovery": "Platform not configured in WoopSocial — use fallback",
    },
    "timeout": {
        "pattern": "timed out",
        "severity": "medium",
        "recovery": "Upload or API call timed out — retry with longer timeout",
    },
}


def categorize_publish_error(error_str: str) -> dict:
    """Categorise a publish error string into a structured category.

    Args:
        error_str: The error message or exception string.

    Returns:
        Dict with category, severity, and recovery suggestion.
    """
    error_lower = error_str.lower() if error_str else ""

    for category, info in ERROR_CATEGORIES.items():
        if info["pattern"].lower() in error_lower:
            return {
                "category": category,
                "severity": info["severity"],
                "recovery": info["recovery"],
                "matched_pattern": info["pattern"],
            }

    return {
        "category": "unknown",
        "severity": "medium",
        "recovery": "Check logs for details",
        "matched_pattern": "",
    }


class PublishingLog:
    """Persistent publishing log with error categorisation and analytics.

    Data stored in JSONL format under:
      - output/publishing/logs/publishes.jsonl  (all events)
      - output/publishing/logs/errors.jsonl     (failed events only)
      - output/publishing/logs/daily/YYYY-MM-DD.json  (daily aggregations)
      - Analytics/revenue/publishing-stats.json   (analytics export)
    """

    def __init__(self):
        self._publish_log_path = PUBLISH_LOG_FILE
        self._error_log_path = ERROR_LOG_FILE

    # ── Logging ─────────────────────────────────────────────────────────────────

    def log_publish(
        self,
        batch_id: str = "",
        platform: str = "",
        topic: str = "",
        success: bool = True,
        post_id: str = "",
        video_path: str = "",
        error: str = "",
        duration_s: float = 0.0,
        schedule_id: str = "",
        schedule_label: str = "",
    ) -> dict:
        """Write a structured publish event to the JSONL log.

        Args:
            batch_id: Batch identifier.
            platform: Target platform.
            topic: Content topic.
            success: Whether the publish succeeded.
            post_id: Platform post ID (if published).
            video_path: Path to the published video.
            error: Error message (if failed).
            duration_s: Time taken to publish.
            schedule_id: Schedule entry ID (if from scheduler).
            schedule_label: Schedule label (if from scheduler).

        Returns:
            The structured record dict.
        """
        now = datetime.now(timezone.utc)
        date_key = now.strftime("%Y-%m-%d")

        record = {
            "timestamp": now.isoformat(),
            "date": date_key,
            "batch_id": batch_id,
            "platform": platform,
            "topic": topic,
            "success": success,
            "post_id": post_id,
            "video_path": video_path,
            "error": error,
            "duration_s": duration_s,
            "schedule_id": schedule_id,
            "schedule_label": schedule_label,
        }

        # Append to JSONL
        self._publish_log_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self._publish_log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

        # Log errors separately
        if not success and error:
            error_record = {
                **record,
                "category": categorize_publish_error(error),
            }
            with open(self._error_log_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(error_record, default=str) + "\n")

        # Update daily aggregation
        self._update_daily(date_key, success, platform, duration_s)

        return record

    # ── Daily Aggregation ──────────────────────────────────────────────────────

    def _update_daily(self, date_key: str, success: bool, platform: str, duration_s: float) -> None:
        """Update the daily aggregation file with a new record."""
        daily_path = DAILY_DIR / f"{date_key}.json"

        if daily_path.exists():
            try:
                daily = json.loads(daily_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                daily = self._empty_daily()
        else:
            daily = self._empty_daily()

        daily["total"] += 1
        if success:
            daily["published"] += 1
        else:
            daily["failed"] += 1
        daily["total_duration_s"] += duration_s
        daily["by_platform"][platform] = daily["by_platform"].get(platform, 0) + 1
        daily["last_event"] = datetime.now(timezone.utc).isoformat()

        daily_path.write_text(json.dumps(daily, indent=2, default=str), encoding="utf-8")

    def _empty_daily(self) -> dict:
        """Return an empty daily aggregation dict."""
        return {
            "date": "",
            "total": 0,
            "published": 0,
            "failed": 0,
            "total_duration_s": 0.0,
            "by_platform": {},
            "last_event": "",
        }

    # ── Querying ───────────────────────────────────────────────────────────────

    def get_history(
        self,
        limit: int = 50,
        platform: Optional[str] = None,
        success_only: Optional[bool] = None,
        since: Optional[str] = None,
    ) -> list[dict]:
        """Read recent publish log entries from JSONL.

        Args:
            limit: Maximum entries to return.
            platform: Filter by platform.
            success_only: Only return successful entries.
            since: ISO date string to filter from.

        Returns:
            List of publish record dicts, newest first.
        """
        if not self._publish_log_path.exists():
            return []

        entries = []
        with open(self._publish_log_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if platform and entry.get("platform") != platform:
                    continue
                if success_only is not None and entry.get("success") != success_only:
                    continue
                if since and entry.get("date", "") < since:
                    continue

                entries.append(entry)

        # Newest first
        entries.sort(key=lambda e: e.get("timestamp", ""), reverse=True)
        return entries[:limit]

    def get_stats(self, days: int = 7) -> dict:
        """Get aggregated publishing statistics for the last N days.

        Args:
            days: Number of days to aggregate.

        Returns:
            Dict with totals, success rate, platform breakdown, duration, errors.
        """
        now = datetime.now(timezone.utc)
        cutoff = (now - __import__("datetime").timedelta(days=days)).strftime("%Y-%m-%d")

        total = 0
        published = 0
        total_duration = 0.0
        by_platform: dict[str, int] = {}
        error_breakdown: dict[str, int] = {}

        if not self._publish_log_path.exists():
            return self._empty_stats()

        with open(self._publish_log_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if entry.get("date", "") < cutoff:
                    continue

                total += 1
                if entry.get("success"):
                    published += 1
                total_duration += entry.get("duration_s", 0.0)

                plat = entry.get("platform", "unknown")
                by_platform[plat] = by_platform.get(plat, 0) + 1

                if not entry.get("success") and entry.get("error"):
                    cat = categorize_publish_error(entry["error"])
                    cat_name = cat["category"]
                    error_breakdown[cat_name] = error_breakdown.get(cat_name, 0) + 1

        success_rate = (published / total * 100) if total > 0 else 0.0
        avg_duration = (total_duration / total) if total > 0 else 0.0

        return {
            "period_days": days,
            "total": total,
            "published": published,
            "failed": total - published,
            "success_rate": round(success_rate, 1),
            "avg_duration_s": round(avg_duration, 1),
            "total_duration_s": round(total_duration, 1),
            "by_platform": by_platform,
            "error_breakdown": error_breakdown,
        }

    def get_error_report(self, days: int = 7) -> list[dict]:
        """Get categorized error report for the last N days.

        Returns:
            List of error records with categories and recovery suggestions.
        """
        now = datetime.now(timezone.utc)
        cutoff = (now - __import__("datetime").timedelta(days=days)).strftime("%Y-%m-%d")

        if not self._error_log_path.exists():
            return []

        errors = []
        with open(self._error_log_path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue

                if entry.get("date", "") < cutoff:
                    continue

                errors.append({
                    "timestamp": entry.get("timestamp", ""),
                    "platform": entry.get("platform", ""),
                    "error": entry.get("error", ""),
                    "category": entry.get("category", {}).get("category", "unknown"),
                    "severity": entry.get("category", {}).get("severity", "medium"),
                    "recovery": entry.get("category", {}).get("recovery", ""),
                })

        errors.sort(key=lambda e: e.get("timestamp", ""), reverse=True)
        return errors

    # ── Analytics Export ────────────────────────────────────────────────────────

    def export_to_analytics(self) -> dict:
        """Export aggregated stats to Analytics/revenue/publishing-stats.json.

        Returns:
            The exported stats dict.
        """
        stats = self.get_stats(days=30)  # 30-day view for analytics
        stats["exported_at"] = datetime.now(timezone.utc).isoformat()

        export_path = ANALYTICS_DIR / "publishing-stats.json"
        export_path.write_text(json.dumps(stats, indent=2, default=str), encoding="utf-8")

        print(f"[PUBLOG] Exported stats to {export_path}")
        return stats

    # ── Helpers ─────────────────────────────────────────────────────────────────

    def _empty_stats(self) -> dict:
        """Return empty stats for when no data exists."""
        return {
            "period_days": 0, "total": 0, "published": 0, "failed": 0,
            "success_rate": 0.0, "avg_duration_s": 0.0, "total_duration_s": 0.0,
            "by_platform": {}, "error_breakdown": {},
        }
