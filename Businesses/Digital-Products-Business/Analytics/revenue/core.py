"""Revenue Analytics — tracks revenue data snapshots.

Reads revenue data from the analytics revenue directory
and provides reporting, trends, and projections.

Usage:
    from revenue.core import RevenueTracker
    rt = RevenueTracker()
    report = rt.snapshot()
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent
REVENUE_DIR = ROOT / "Analytics" / "revenue"
ANALYTICS_DIR = ROOT / "Analytics"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class RevenueTracker:
    """Tracks and reports revenue data."""

    def __init__(self, revenue_dir: Path | None = None):
        self.revenue_dir = revenue_dir or REVENUE_DIR

    def snapshot(self) -> dict[str, Any]:
        """Get the current revenue snapshot."""
        latest = load_json(self.revenue_dir / "latest-revenue.json")
        if not latest:
            return {
                "status": "no_data",
                "generated_at": now_iso(),
                "total": 0.0,
                "today": 0.0,
                "note": "No revenue data available. Add revenue data to Analytics/revenue/latest-revenue.json",
            }

        return {
            "status": "ok",
            "generated_at": now_iso(),
            "total": latest.get("total", 0.0),
            "today": latest.get("today", 0.0),
            "source": "latest-revenue.json",
            "currency": latest.get("currency", "USD"),
            "metadata": {
                "last_updated": latest.get("updated_at", "unknown"),
                "source_file": str(self.revenue_dir / "latest-revenue.json"),
            },
        }

    def trend(self, days: int = 30) -> dict[str, Any]:
        """Calculate revenue trend from available data."""
        latest = load_json(self.revenue_dir / "latest-revenue.json")
        if not latest:
            return {"status": "no_data", "generated_at": now_iso()}

        total = latest.get("total", 0.0)
        daily_avg = total / max(days, 1)

        return {
            "status": "ok",
            "generated_at": now_iso(),
            "total": total,
            "daily_average_30d": round(daily_avg, 2),
            "projected_monthly": round(daily_avg * 30, 2),
            "projected_annual": round(daily_avg * 365, 2),
        }

    def save_snapshot(self, snapshot: dict[str, Any] | None = None) -> Path:
        """Save revenue snapshot to disk."""
        if snapshot is None:
            snapshot = self.snapshot()

        self.revenue_dir.mkdir(parents=True, exist_ok=True)
        path = self.revenue_dir / f"revenue-{datetime.now().strftime('%Y-%m-%d')}.json"
        path.write_text(json.dumps(snapshot, indent=2), encoding="utf-8")
        return path


if __name__ == "__main__":
    rt = RevenueTracker()
    snap = rt.snapshot()
    print(f"Revenue snapshot: {snap.get('status', 'unknown')}")
    if snap.get("status") == "ok":
        print(f"  Total: ${snap['total']:.2f}")
        print(f"  Today: ${snap['today']:.2f}")

        trend = rt.trend()
        print(f"\nProjections:")
        print(f"  Daily avg (30d): ${trend['daily_average_30d']:.2f}")
        print(f"  Monthly projection: ${trend['projected_monthly']:.2f}")
        print(f"  Annual projection: ${trend['projected_annual']:.2f}")
