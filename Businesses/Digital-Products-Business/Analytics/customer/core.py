"""Customer Analytics — tracks audience engagement metrics.

Provides basic customer/audience analytics derived from
publishing patterns: reach by platform, engagement trends,
and audience growth estimates.

Usage:
    from customer.core import CustomerAnalytics
    ca = CustomerAnalytics()
    report = ca.analyze()
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
CUSTOMER_DIR = ROOT / "Analytics" / "customer"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class CustomerAnalytics:
    """Audience and customer analytics."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or STORE_PATH

    def analyze(self, store: dict[str, Any] | None = None) -> dict[str, Any]:
        """Analyze audience-facing metrics from publishing data."""
        if store is None:
            store = load_json(self.store_path) or {"records": []}
        records = store.get("records", [])

        # ── Platform reach (successful publishes = content delivered) ──
        platform_reach: dict[str, int] = defaultdict(int)
        for r in records:
            if r.get("action") == "publish_success":
                platform_reach[r.get("platform", "unknown")] += 1

        # ── Daily engagement (successful publishes per day) ──
        daily_success: dict[str, int] = defaultdict(int)
        for r in records:
            if r.get("action") == "publish_success":
                day = r.get("timestamp", "")[:10]
                if day:
                    daily_success[day] += 1

        # ── Publishing days (consistency metric) ──
        all_days = sorted(set(
            r.get("timestamp", "")[:10] for r in records if r.get("timestamp")
        ))

        total_successful = sum(platform_reach.values())

        return {
            "generated_at": now_iso(),
            "total_successful_posts": total_successful,
            "publishing_days": len(all_days),
            "platform_reach": dict(platform_reach),
            "daily_success": {d: daily_success[d] for d in all_days[-14:]},  # last 14 days
            "avg_success_per_day": round(total_successful / max(len(all_days), 1), 1),
        }

    def save_report(self, report: dict[str, Any] | None = None) -> Path:
        """Save customer analytics report."""
        if report is None:
            report = self.analyze()

        CUSTOMER_DIR.mkdir(parents=True, exist_ok=True)
        path = CUSTOMER_DIR / f"customer-{datetime.now().strftime('%Y-%m-%d')}.json"
        path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        return path


if __name__ == "__main__":
    ca = CustomerAnalytics()
    report = ca.analyze()
    ca.save_report(report)
    print(f"Customer Analytics:")
    print(f"  Total successful posts: {report['total_successful_posts']}")
    print(f"  Publishing days: {report['publishing_days']}")
    print(f"  Avg per day: {report['avg_success_per_day']}")
    for plat, count in sorted(report['platform_reach'].items(), key=lambda x: x[1], reverse=True):
        print(f"  {plat}: {count} successful")
