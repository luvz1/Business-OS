"""KPI Engine — calculates publishing KPIs from the analytics store.

Produces:
  - Daily KPIs (posts, success rate, platform breakdown)
  - KPI history (rolling 90-day archive)
  - Live metrics (for dashboard consumption)

Usage:
    from kpi.core import KPIEngine
    engine = KPIEngine()
    kpi = engine.calculate()
"""

from __future__ import annotations

import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS root
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
ANALYTICS_DIR = ROOT / "Analytics"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def load_json(path: Path) -> Any:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return None
    return None


class KPIEngine:
    """Calculates and persists analytics KPIs."""

    def __init__(self, store_path: Path | None = None):
        self.store_path = store_path or STORE_PATH

    def load_store(self) -> dict[str, Any]:
        return load_json(self.store_path) or {"records": []}

    def calculate(self) -> dict[str, Any]:
        """Calculate all KPIs from the analytics store."""
        store = self.load_store()
        records = store.get("records", [])
        today = today_str()

        # ── Overview ──
        total_posts = len(records)
        successes = sum(1 for r in records if r.get("action") == "publish_success")
        failures = sum(1 for r in records if r.get("action") == "publish_fail")
        attempts = sum(1 for r in records if r.get("action") == "publish_attempt")
        success_rate = round(successes / max(total_posts, 1) * 100, 1)

        # ── Today ──
        today_records = [r for r in records if r.get("timestamp", "").startswith(today)]
        today_posts = len(today_records)

        # ── Per-platform ──
        by_platform: dict[str, dict[str, int]] = {}
        for r in records:
            plat = r.get("platform", "unknown")
            if plat not in by_platform:
                by_platform[plat] = {"total": 0, "success": 0, "fail": 0, "attempt": 0}
            by_platform[plat]["total"] += 1
            action = r.get("action", "")
            if action in by_platform[plat]:
                by_platform[plat][action.lstrip("publish_")] += 1

        # ── Daily breakdown (last 7 days) ──
        daily: dict[str, dict[str, int]] = {}
        for r in records:
            day = r.get("timestamp", "")[:10]
            if not day:
                continue
            if day not in daily:
                daily[day] = {"total": 0, "success": 0, "fail": 0}
            daily[day]["total"] += 1
            if r.get("action") == "publish_success":
                daily[day]["success"] += 1
            elif r.get("action") == "publish_fail":
                daily[day]["fail"] += 1

        last_7_days = sorted(daily.keys())[-7:]

        return {
            "date": today,
            "generated_at": now_iso(),
            "overview": {
                "total_posts": total_posts,
                "successes": successes,
                "failures": failures,
                "attempts": attempts,
                "success_rate": success_rate,
            },
            "today": {
                "posts": today_posts,
            },
            "by_platform": by_platform,
            "last_7_days": {d: daily[d] for d in last_7_days},
        }

    def update_history(self, kpi: dict[str, Any] | None = None) -> list[dict]:
        """Append today's KPI to the rolling 90-day history."""
        if kpi is None:
            kpi = self.calculate()

        history_path = ANALYTICS_DIR / "kpi-history.json"
        history = load_json(history_path) or []

        history.append({
            "date": kpi["date"],
            "posts_today": kpi["today"]["posts"],
            "posts_all_time": kpi["overview"]["total_posts"],
        })
        history = history[-90:]

        ANALYTICS_DIR.mkdir(parents=True, exist_ok=True)
        history_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
        return history

    def save_live_metrics(self, kpi: dict[str, Any] | None = None) -> Path:
        """Save live-metrics.json for dashboard consumption."""
        if kpi is None:
            kpi = self.calculate()

        live_path = ANALYTICS_DIR / "live-metrics.json"
        live_path.write_text(json.dumps(kpi, indent=2), encoding="utf-8")
        return live_path

    def save_daily_kpi(self, kpi: dict[str, Any] | None = None) -> Path:
        """Save daily KPI JSON file."""
        if kpi is None:
            kpi = self.calculate()

        kpi_path = ANALYTICS_DIR / f"kpi-{kpi['date']}.json"
        kpi_path.write_text(json.dumps(kpi, indent=2), encoding="utf-8")
        return kpi_path


if __name__ == "__main__":
    engine = KPIEngine()
    kpi = engine.calculate()
    history = engine.update_history(kpi)
    engine.save_live_metrics(kpi)
    engine.save_daily_kpi(kpi)
    print(f"KPI calculated for {kpi['date']}")
    print(f"  Total posts: {kpi['overview']['total_posts']}")
    print(f"  Today: {kpi['today']['posts']}")
    print(f"  Success rate: {kpi['overview']['success_rate']}%")
    print(f"  Platforms: {len(kpi['by_platform'])}")
    print(f"  History entries: {len(history)}")
