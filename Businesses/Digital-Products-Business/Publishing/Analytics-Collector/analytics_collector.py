"""Analytics Collector — publishing performance data ingestion engine.

Collects, normalizes, and stores publishing performance data from all
platforms into a unified analytics store. Provides query methods for
reporting, learning loops, and dashboard views.

Sources:
  - PublishingBridge JSONL logs (post ID, platform, status, timestamp)
  - WoopSocial social account post status API
  - Buffer MCP posting results
  - Playwright poster stdout/exit codes
  - Manual CSV/JSON imports

Usage:
    from analytics_collector import AnalyticsCollector
    ac = AnalyticsCollector()
    ac.ingest_all()
    report = ac.last_7_days()
"""

from __future__ import annotations

import csv
import json
import logging
import os
import re
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Paths ───────────────────────────────────────────────────────────────────
ANALYTICS_DIR = Path(__file__).resolve().parent
PUBLISHING_DIR = ANALYTICS_DIR.parent
BUSINESS_DIR = PUBLISHING_DIR.parent  # Digital-Products-Business root
ROOT_DIR = BUSINESS_DIR.parent.parent  # Business-OS root

LOGS_DIR = PUBLISHING_DIR / "Logs"
STORE_PATH = ANALYTICS_DIR / "analytics-store.json"
EVENTS_LOG = ANALYTICS_DIR / "events.jsonl"

# Actual log locations (where publishing engines write JSONL logs)
DPB_POSTING_LOGS = BUSINESS_DIR / "Analytics" / "posting-logs"
DPB_PUBLISHING_LOGS = BUSINESS_DIR / "Analytics" / "publishing-logs"
ROOT_PUBLISHING_LOGS = ROOT_DIR / "Analytics" / "publishing-logs"

for d in [ANALYTICS_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Data Models ─────────────────────────────────────────────────────────────

EVENT_SCHEMA = {
    "post_id": str,
    "platform": str,
    "action": str,        # "publish_attempt" | "publish_success" | "publish_fail" | "schedule"
    "timestamp": str,     # ISO 8601
    "details": dict,      # Additional metadata
}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(s: str) -> datetime:
    """Parse ISO 8601 string to datetime, handling Z suffix."""
    s = s.replace("Z", "+00:00")
    return datetime.fromisoformat(s)


class AnalyticsCollector:
    """Collects, normalizes, and stores publishing analytics.

    Maintains a unified analytics store (JSON) with daily rollups and
    per-post records. Supports incremental ingestion from multiple sources.
    """

    def __init__(self, store_path: Optional[Path] = None):
        self.store_path = store_path or STORE_PATH
        self._store: dict[str, Any] = self._load_store()

    # ── Ingestion ──────────────────────────────────────────────────────────────

    def ingest_all(self) -> dict[str, int]:
        """Ingest from all available sources.

        Returns:
            Counts per source: {"publishing_log": N, "events_log": N, ...}
        """
        counts: dict[str, int] = {}

        # 1. Publishing Bridge JSONL logs
        bridge_log = LOGS_DIR / "publishing-log.jsonl"
        if bridge_log.exists():
            n = self._ingest_jsonl(bridge_log, source="publishing_log")
            counts["publishing_log"] = n

        # 2. Analytics events log
        if EVENTS_LOG.exists():
            n = self._ingest_jsonl(EVENTS_LOG, source="events_log")
            counts["events_log"] = n

        # 3. Publishing executor logs (legacy format)
        executor_logs = list(LOGS_DIR.glob("publishing-executor*.jsonl"))
        for log in executor_logs:
            n = self._ingest_jsonl(log, source="executor_log")
            counts[f"executor_log:{log.name}"] = n

        # 4. Decision gate logs
        decision_logs = list(LOGS_DIR.glob("decision-gate*.jsonl"))
        for log in decision_logs:
            n = self._ingest_jsonl(log, source="decision_gate")
            counts[f"decision_gate:{log.name}"] = n

        # 5. DPB posting logs (per-day post-log files)
        if DPB_POSTING_LOGS.exists():
            post_logs = sorted(DPB_POSTING_LOGS.glob("post-log-*.jsonl"))
            for log in post_logs:
                n = self._ingest_jsonl(log, source=f"posting_log:{log.stem}")
                if n:
                    counts[f"posting_log:{log.name}"] = n
            # Also ingest the publish-log.jsonl consolidated file
            consolidated = DPB_POSTING_LOGS / "publish-log.jsonl"
            if consolidated.exists():
                n = self._ingest_jsonl(consolidated, source="posting_consolidated")
                counts["posting_consolidated"] = n

        # 6. DPB publishing logs (per-day publish files)
        if DPB_PUBLISHING_LOGS.exists():
            pub_logs = sorted(DPB_PUBLISHING_LOGS.glob("publish-*.jsonl"))
            for log in pub_logs:
                n = self._ingest_jsonl(log, source=f"dpb_publishing_log:{log.stem}")
                if n:
                    counts[f"dpb_publishing_log:{log.name}"] = n

        # 7. Root-level publishing logs
        if ROOT_PUBLISHING_LOGS.exists():
            root_logs = sorted(ROOT_PUBLISHING_LOGS.glob("publish-*.jsonl"))
            for log in root_logs:
                n = self._ingest_jsonl(log, source=f"root_publishing_log:{log.stem}")
                if n:
                    counts[f"root_publishing_log:{log.name}"] = n

        # Save after ingestion
        self._save_store()
        return counts

    def ingest_single_event(
        self,
        post_id: str,
        platform: str,
        action: str,
        details: Optional[dict] = None,
    ) -> None:
        """Record a single publishing event.

        Args:
            post_id: Unique post identifier.
            platform: Target platform.
            action: Event type (publish_attempt, publish_success, etc.).
            details: Optional metadata dict.
        """
        event = {
            "post_id": post_id,
            "platform": platform,
            "action": action,
            "timestamp": now_iso(),
            "details": details or {},
        }

        # Append to events log
        try:
            with open(EVENTS_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(event) + "\n")
        except OSError:
            pass

        # Update in-memory store
        self._record_event(event)

    # ── Queries ────────────────────────────────────────────────────────────────

    def last_7_days(self, platform: Optional[str] = None) -> dict[str, Any]:
        """Summary of the last 7 days."""
        cutoff = datetime.now(timezone.utc) - timedelta(days=7)
        return self._period_summary(cutoff, platform)

    def last_30_days(self, platform: Optional[str] = None) -> dict[str, Any]:
        """Summary of the last 30 days."""
        cutoff = datetime.now(timezone.utc) - timedelta(days=30)
        return self._period_summary(cutoff, platform)

    def by_platform(self) -> dict[str, Any]:
        """Aggregate stats per platform."""
        stats: dict[str, dict] = {}
        for record in self._store.get("records", []):
            plat = record.get("platform", "unknown")
            if plat not in stats:
                stats[plat] = {"total": 0, "success": 0, "failed": 0, "last_post": None}

            stats[plat]["total"] += 1
            action = record.get("action", "")
            if action == "publish_success":
                stats[plat]["success"] += 1
            elif action == "publish_fail":
                stats[plat]["failed"] += 1

            ts = record.get("timestamp", "")
            if ts and (stats[plat]["last_post"] is None or ts > stats[plat]["last_post"]):
                stats[plat]["last_post"] = ts

        # Add derived fields
        for plat, s in stats.items():
            s["success_rate"] = round(
                s["success"] / max(s["total"], 1) * 100, 1
            )
            s["days_since_last"] = self._days_since(s["last_post"]) if s["last_post"] else None

        return stats

    def by_date(self, days: int = 14) -> list[dict]:
        """Daily publishing activity for the last N days."""
        cutoff = datetime.now(timezone.utc) - timedelta(days=days)
        daily: dict[str, dict] = {}

        for record in self._store.get("records", []):
            ts = record.get("timestamp", "")
            if not ts:
                continue
            try:
                dt = parse_iso(ts)
            except (ValueError, TypeError):
                continue
            if dt < cutoff:
                continue

            day = dt.strftime("%Y-%m-%d")
            if day not in daily:
                daily[day] = {"date": day, "total": 0, "success": 0, "failed": 0, "platforms": set()}

            daily[day]["total"] += 1
            action = record.get("action", "")
            if action == "publish_success":
                daily[day]["success"] += 1
            elif action == "publish_fail":
                daily[day]["failed"] += 1
            daily[day]["platforms"].add(record.get("platform", "unknown"))

        result = sorted(daily.values(), key=lambda x: x["date"])
        for r in result:
            r["platforms"] = sorted(r["platforms"])
            r["success_rate"] = round(
                r["success"] / max(r["total"], 1) * 100, 1
            )

        return result

    def summary(self) -> dict[str, Any]:
        """Overall publishing summary."""
        records = self._store.get("records", [])
        if not records:
            return {"status": "no_data", "total_posts": 0}

        total = len(records)
        successes = sum(1 for r in records if r.get("action") == "publish_success")
        failures = sum(1 for r in records if r.get("action") == "publish_fail")
        attempts = sum(1 for r in records if r.get("action") == "publish_attempt")

        platforms = set(r.get("platform", "") for r in records if r.get("platform"))

        # Find last activity
        last_ts = max(
            (r.get("timestamp", "") for r in records if r.get("timestamp")),
            default=None,
        )

        return {
            "status": "active",
            "total_posts": total,
            "successes": successes,
            "failures": failures,
            "attempts": attempts,
            "unique_platforms": len(platforms),
            "platforms": sorted(platforms),
            "success_rate": round(successes / max(total, 1) * 100, 1),
            "failure_rate": round(failures / max(total, 1) * 100, 1),
            "last_activity": last_ts,
            "days_since_last_activity": self._days_since(last_ts) if last_ts else None,
            "last_updated": now_iso(),
        }

    def posts_by_platform(self, platform: str, limit: int = 20) -> list[dict]:
        """Recent posts for a specific platform."""
        matching = [
            r for r in self._store.get("records", [])
            if r.get("platform", "").lower() == platform.lower()
        ]
        matching.sort(key=lambda r: r.get("timestamp", ""), reverse=True)
        return matching[:limit]

    # ── Export ─────────────────────────────────────────────────────────────────

    def export_csv(self, path: Optional[Path] = None) -> Optional[Path]:
        """Export analytics to CSV.

        Args:
            path: Output CSV path. Defaults to analytics dir.

        Returns:
            Path to the created CSV, or None on failure.
        """
        path = path or (ANALYTICS_DIR / "analytics-export.csv")
        records = self._store.get("records", [])

        if not records:
            logger.info("No records to export")
            return None

        fieldnames = ["post_id", "platform", "action", "timestamp", "details"]
        try:
            with open(path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
                writer.writeheader()
                for r in records:
                    row = {k: r.get(k, "") for k in fieldnames}
                    row["details"] = json.dumps(r.get("details", {}))
                    writer.writerow(row)
            logger.info(f"Exported {len(records)} records to {path}")
            return path
        except OSError as e:
            logger.error(f"CSV export failed: {e}")
            return None

    def export_json(self, path: Optional[Path] = None) -> Optional[Path]:
        """Export full analytics store to JSON."""
        path = path or (ANALYTICS_DIR / "analytics-export.json")

        try:
            path.write_text(json.dumps(self._store, indent=2), encoding="utf-8")
            logger.info(f"Exported analytics to {path}")
            return path
        except OSError as e:
            logger.error(f"JSON export failed: {e}")
            return None

    # ── Internal ───────────────────────────────────────────────────────────────

    def _load_store(self) -> dict[str, Any]:
        """Load analytics store from disk."""
        if self.store_path.exists():
            try:
                return json.loads(self.store_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return {"records": [], "last_updated": now_iso()}

    def _save_store(self) -> None:
        """Persist analytics store to disk."""
        self._store["last_updated"] = now_iso()
        try:
            self.store_path.write_text(
                json.dumps(self._store, indent=2), encoding="utf-8"
            )
        except OSError as e:
            logger.error(f"Failed to save analytics store: {e}")

    def _ingest_jsonl(self, path: Path, source: str) -> int:
        """Ingest a JSONL file into the analytics store.

        Returns number of new records added.
        """
        if not path.exists():
            return 0

        existing_ids = {
            (r.get("post_id", ""), r.get("action", ""), r.get("timestamp", ""))
            for r in self._store.get("records", [])
        }

        count = 0
        try:
            with open(path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        event = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    # Normalize to standard format
                    record = self._normalize_event(event, source)

                    dedup_key = (
                        record.get("post_id", ""),
                        record.get("action", ""),
                        record.get("timestamp", ""),
                    )
                    if dedup_key in existing_ids:
                        continue

                    self._store.setdefault("records", []).append(record)
                    existing_ids.add(dedup_key)
                    count += 1
        except OSError as e:
            logger.warning(f"Error reading {path}: {e}")

        if count > 0:
            logger.info(f"  Ingestion: {count} new records from {source}")

        return count

    def _normalize_event(self, raw: dict, source: str) -> dict:
        """Normalize a raw event dict to the standard schema."""
        record: dict[str, Any] = {
            "post_id": raw.get("post_id") or raw.get("postId") or raw.get("id", ""),
            "platform": self._normalize_platform(raw.get("platform", "")),
            "action": self._map_action(raw, source),
            "timestamp": raw.get("timestamp") or raw.get("created_at") or raw.get("time", now_iso()),
            "details": {},
            "_source": source,
        }

        # Capture any extra fields as details
        known = {"post_id", "postId", "id", "platform", "action", "timestamp",
                 "created_at", "time", "status", "level"}
        for k, v in raw.items():
            if k not in known and v is not None:
                record["details"][k] = v

        return record

    def _map_action(self, raw: dict, source: str) -> str:
        """Map raw status fields to standard action names."""
        status = str(raw.get("status", "")).lower()
        level = str(raw.get("level", "")).lower()
        action = str(raw.get("action", "")).lower()

        if action in ("publish_attempt", "publish_success", "publish_fail", "schedule"):
            return action

        if status == "published" or "success" in status:
            return "publish_success"
        if status in ("failed", "error") or "fail" in status:
            return "publish_fail"
        if status in ("sending", "pending", "queued"):
            return "publish_attempt"

        if level == "error":
            return "publish_fail"

        return "publish_attempt"

    # ── Platform Normalization ────────────────────────────────────────────────

    PLATFORM_ALIASES: dict[str, str] = {
        # TikTok variants
        "tiktok": "TikTok",
        # Pinterest variants
        "pinterest": "Pinterest",
        # Instagram variants
        "instagram": "Instagram",
        "instagram story": "Instagram Story",
        "instagram_stories": "Instagram Story",
        "instagram_reels": "Instagram Reels",
        "instagram_reel": "Instagram Reels",
        # Facebook variants
        "facebook": "Facebook",
        "facebook_page": "Facebook",
        # LinkedIn variants
        "linkedin": "LinkedIn",
        "linkedin_pages": "LinkedIn",
        # X/Twitter variants
        "x": "X",
        "twitter": "X",
        # Bluesky variants
        "bluesky": "Bluesky",
        # YouTube variants
        "youtube": "YouTube",
        # Reddit variants
        "reddit": "Reddit",
        # Quora variants
        "quora": "Quora",
        # Medium variants
        "medium": "Medium",
        # Threads variants
        "threads": "Threads",
        # System events
        "system": "System",
    }

    def _normalize_platform(self, raw_platform: str) -> str:
        """Normalize platform name to canonical form."""
        key = raw_platform.strip().lower()
        return self.PLATFORM_ALIASES.get(key, raw_platform.strip())

    def renormalize_all(self) -> int:
        """Re-normalize all existing records (fix platform names, etc.).

        Returns number of records updated.
        """
        count = 0
        for record in self._store.get("records", []):
            old_platform = record.get("platform", "")
            new_platform = self._normalize_platform(old_platform)
            if new_platform != old_platform:
                record["platform"] = new_platform
                count += 1
        if count:
            self._save_store()
        return count

    def clear_and_reingest(self) -> dict[str, int]:
        """Clear store and re-ingest all sources from scratch."""
        self._store = {"records": [], "last_updated": now_iso()}
        counts = self.ingest_all()
        return counts

    def _record_event(self, event: dict) -> None:
        """Record a single event into the store."""
        self._store.setdefault("records", []).append(event)
        self._save_store()

    def _period_summary(
        self, cutoff: datetime, platform: Optional[str] = None
    ) -> dict[str, Any]:
        """Generate summary for records after cutoff."""
        filtered = []
        for r in self._store.get("records", []):
            ts = r.get("timestamp", "")
            if not ts:
                continue
            try:
                dt = parse_iso(ts)
            except (ValueError, TypeError):
                continue
            if dt < cutoff:
                continue
            if platform and r.get("platform", "").lower() != platform.lower():
                continue
            filtered.append(r)

        if not filtered:
            return {"status": "no_data", "posts": 0}

        successes = sum(1 for r in filtered if r.get("action") == "publish_success")
        failures = sum(1 for r in filtered if r.get("action") == "publish_fail")

        platforms = sorted(set(r.get("platform", "") for r in filtered if r.get("platform")))

        # Daily breakdown
        daily = defaultdict(lambda: {"success": 0, "fail": 0, "attempt": 0})
        for r in filtered:
            day = r.get("timestamp", "")[:10]
            action = r.get("action", "")
            if action == "publish_success":
                daily[day]["success"] += 1
            elif action == "publish_fail":
                daily[day]["fail"] += 1
            else:
                daily[day]["attempt"] += 1

        return {
            "status": "active",
            "posts": len(filtered),
            "successes": successes,
            "failures": failures,
            "success_rate": round(successes / max(len(filtered), 1) * 100, 1),
            "platforms": platforms,
            "daily": dict(daily),
        }

    @staticmethod
    def _days_since(iso_str: str) -> int:
        """Calculate days since an ISO timestamp."""
        try:
            dt = parse_iso(iso_str)
            delta = datetime.now(timezone.utc) - dt
            return max(0, delta.days)
        except (ValueError, TypeError):
            return -1


# ── CLI ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Analytics Collector")
    parser.add_argument("--ingest", action="store_true", help="Ingest all data")
    parser.add_argument("--summary", action="store_true", help="Show overall summary")
    parser.add_argument("--by-platform", action="store_true", help="Show per-platform stats")
    parser.add_argument("--last-7", action="store_true", help="Show last 7 days")
    parser.add_argument("--last-30", action="store_true", help="Show last 30 days")
    parser.add_argument("--by-date", type=int, metavar="DAYS", help="Daily breakdown for N days")
    parser.add_argument("--export-csv", action="store_true", help="Export to CSV")
    parser.add_argument("--export-json", action="store_true", help="Export to JSON")

    args = parser.parse_args()
    ac = AnalyticsCollector()

    if args.ingest:
        counts = ac.ingest_all()
        print("Ingestion complete:")
        for source, count in counts.items():
            print(f"  {source}: {count} records")
        print(f"\nTotal records: {len(ac._store.get('records', []))}")

    elif args.summary:
        s = ac.summary()
        print(json.dumps(s, indent=2))

    elif args.by_platform:
        stats = ac.by_platform()
        print(json.dumps(stats, indent=2))

    elif args.last_7:
        report = ac.last_7_days()
        print(json.dumps(report, indent=2))

    elif args.last_30:
        report = ac.last_30_days()
        print(json.dumps(report, indent=2))

    elif args.by_date is not None:
        daily = ac.by_date(days=args.by_date)
        print(json.dumps(daily, indent=2))

    elif args.export_csv:
        path = ac.export_csv()
        print(f"Exported to: {path}")

    elif args.export_json:
        path = ac.export_json()
        print(f"Exported to: {path}")

    else:
        parser.print_help()
