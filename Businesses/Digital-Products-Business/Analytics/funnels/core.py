"""Conversion Funnels — tracks publishing pipeline conversion rates.

Funnel stages tracked:
  1. Content Created (schedule)
  2. Publish Attempted
  3. Publish Succeeded
  4. Engagement (future: via platform APIs)

Usage:
    from funnels.core import FunnelAnalyzer
    fa = FunnelAnalyzer()
    report = fa.analyze()
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
FUNNELS_DIR = ROOT / "Analytics" / "funnels"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class FunnelAnalyzer:
    """Analyzes the publishing conversion funnel."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or STORE_PATH

    def analyze(
        self,
        store: dict[str, Any] | None = None,
        days: int | None = None,
    ) -> dict[str, Any]:
        """Analyze conversion funnel.

        Args:
            store: Optional store dict (loads from disk if None)
            days: Optional window in days (all data if None)

        Returns:
            Funnel report with stage counts and conversion rates.
        """
        if store is None:
            store = load_json(self.store_path) or {"records": []}
        records = store.get("records", [])

        if days:
            cutoff = datetime.now(timezone.utc).isoformat()[:10]
            records = [r for r in records if r.get("timestamp", "").startswith(cutoff)]

        # ── Funnel stages ──
        scheduled = sum(1 for r in records if r.get("action") == "schedule")
        attempted = sum(1 for r in records if r.get("action") == "publish_attempt")
        succeeded = sum(1 for r in records if r.get("action") == "publish_success")
        failed = sum(1 for r in records if r.get("action") == "publish_fail")

        total_records = len(records)
        # Estimate "content started" — unique post IDs across all actions
        unique_posts = len(set(r.get("post_id", "") for r in records if r.get("post_id")))

        # ── Conversion rates ──
        schedule_to_attempt = round(attempted / max(scheduled, 1) * 100, 1) if scheduled else 0.0
        attempt_to_success = round(succeeded / max(attempted, 1) * 100, 1) if attempted else 0.0
        overall_success_rate = round(succeeded / max(total_records, 1) * 100, 1)

        # ── Per-platform funnel ──
        platform_funnels: dict[str, dict[str, int | float]] = {}
        platforms: dict[str, dict[str, int]] = defaultdict(lambda: {"scheduled": 0, "attempted": 0, "succeeded": 0, "failed": 0})
        for r in records:
            plat = r.get("platform", "unknown")
            action = r.get("action", "")
            if action == "schedule":
                platforms[plat]["scheduled"] += 1
            elif action == "publish_attempt":
                platforms[plat]["attempted"] += 1
            elif action == "publish_success":
                platforms[plat]["succeeded"] += 1
            elif action == "publish_fail":
                platforms[plat]["failed"] += 1

        for plat, counts in sorted(platforms.items()):
            platform_funnels[plat] = {
                **counts,
                "conversion_rate": round(counts["succeeded"] / max(counts["scheduled"] + counts["attempted"], 1) * 100, 1),
            }

        report = {
            "generated_at": now_iso(),
            "total_records": total_records,
            "unique_posts": unique_posts,
            "funnel": {
                "scheduled": scheduled,
                "attempted": attempted,
                "succeeded": succeeded,
                "failed": failed,
            },
            "conversion_rates": {
                "schedule_to_attempt": schedule_to_attempt,
                "attempt_to_success": attempt_to_success,
                "overall_success_rate": overall_success_rate,
            },
            "by_platform": platform_funnels,
        }
        return report

    def save_report(self, report: dict[str, Any] | None = None) -> Path:
        """Save funnel report to disk."""
        if report is None:
            report = self.analyze()

        FUNNELS_DIR.mkdir(parents=True, exist_ok=True)
        path = FUNNELS_DIR / f"funnel-{datetime.now().strftime('%Y-%m-%d')}.json"
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return path


if __name__ == "__main__":
    fa = FunnelAnalyzer()
    report = fa.analyze()
    fa.save_report(report)
    print(f"Funnel analysis:")
    print(f"  Records: {report['total_records']}, Unique posts: {report['unique_posts']}")
    print(f"  Schedule→Attempt: {report['conversion_rates']['schedule_to_attempt']}%")
    print(f"  Attempt→Success:  {report['conversion_rates']['attempt_to_success']}%")
    print(f"  Overall success:  {report['conversion_rates']['overall_success_rate']}%")
