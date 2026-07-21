"""CEO Dashboard — executive summary of analytics.

Generates a concise markdown briefing covering:
  - Publishing KPIs (posts, success rate, failures)
  - Platform health (per-platform breakdown)
  - Anomaly/alert summary
  - KPI history trend
  - Revenue snapshot (if revenue data exists)

Output: Dashboard/ceo-dashboard-{date}.md
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent.parent.parent.parent  # Business-OS root
STORE_PATH = ROOT / "Businesses" / "Digital-Products-Business" / "Publishing" / "Analytics-Collector" / "analytics-store.json"
KPI_DIR = ROOT / "Analytics"
DASHBOARD_DIR = ROOT / "Dashboard"
REVENUE_DIR = ROOT / "Analytics" / "revenue"
ALERTS_STORE = ROOT / "Businesses" / "Digital-Products-Business" / "Analytics" / "alerts" / "alerts-store.json"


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


def generate_ceo_dashboard() -> dict[str, Any]:
    """Generate the full CEO dashboard data."""
    store = load_json(STORE_PATH) or {"records": []}
    records = store.get("records", [])
    today = today_str()
    now = now_iso()

    # ── Core KPIs ──
    total_posts = len(records)
    successes = sum(1 for r in records if r.get("action") == "publish_success")
    failures = sum(1 for r in records if r.get("action") == "publish_fail")
    attempts = sum(1 for r in records if r.get("action") == "publish_attempt")
    success_rate = round(successes / max(total_posts, 1) * 100, 1)

    # ── Today's stats ──
    today_records = [r for r in records if r.get("timestamp", "").startswith(today)]
    today_posts = len(today_records)
    today_successes = sum(1 for r in today_records if r.get("action") == "publish_success")
    today_failures = sum(1 for r in today_records if r.get("action") == "publish_fail")

    # ── Per-platform breakdown (normalized) ──
    platform_stats: dict[str, dict] = {}
    for r in records:
        plat = r.get("platform", "unknown")
        if plat not in platform_stats:
            platform_stats[plat] = {"total": 0, "success": 0, "fail": 0}
        platform_stats[plat]["total"] += 1
        if r.get("action") == "publish_success":
            platform_stats[plat]["success"] += 1
        elif r.get("action") == "publish_fail":
            platform_stats[plat]["fail"] += 1
    for p, s in platform_stats.items():
        s["rate"] = round(s["success"] / max(s["total"], 1) * 100, 1)

    platform_summary = dict(sorted(platform_stats.items(), key=lambda x: x[1]["total"], reverse=True))

    # ── KPI history trend ──
    kpi_history = load_json(KPI_DIR / "kpi-history.json") or []
    trend = {
        "days_tracked": len(kpi_history),
        "first_day": kpi_history[0]["date"] if kpi_history else "N/A",
        "last_day": kpi_history[-1]["date"] if kpi_history else "N/A",
        "posts_today": kpi_history[-1].get("posts_today", 0) if kpi_history else 0,
        "posts_all_time": kpi_history[-1].get("posts_all_time", 0) if kpi_history else 0,
        "days_automated": kpi_history[-1].get("days_automated", 0) if kpi_history else 0,
    }

    # ── Active alerts ──
    alert_store = load_json(ALERTS_STORE) or []
    open_alerts = [a for a in alert_store if a.get("status") in ("open", "acknowledged")]
    critical_alerts = [a for a in open_alerts if a.get("severity") == "critical"]
    warn_alerts = [a for a in open_alerts if a.get("severity") == "warn"]

    # ── Revenue snapshot (if available) ──
    revenue_snapshot = None
    latest_revenue = load_json(REVENUE_DIR / "latest-revenue.json") or None
    if latest_revenue:
        revenue_snapshot = {
            "total": latest_revenue.get("total", 0),
            "today": latest_revenue.get("today", 0),
            "source": "revenue/latest-revenue.json",
        }

    # ── Platform names (canonical) ──
    unique_platforms = sorted(set(r.get("platform", "") for r in records if r.get("platform")))

    dashboard = {
        "generated_at": now,
        "date": today,
        "overview": {
            "total_posts": total_posts,
            "successes": successes,
            "failures": failures,
            "attempts": attempts,
            "success_rate": success_rate,
            "unique_platforms": len(unique_platforms),
            "platforms": unique_platforms,
        },
        "today": {
            "posts": today_posts,
            "successes": today_successes,
            "failures": today_failures,
        },
        "platforms": platform_summary,
        "trend": trend,
        "alerts": {
            "open_total": len(open_alerts),
            "critical": len(critical_alerts),
            "warnings": len(warn_alerts),
        },
        "revenue": revenue_snapshot or {"status": "no_data"},
        "store_updated": store.get("last_updated", "unknown"),
    }
    return dashboard


def generate_markdown(dashboard: dict[str, Any]) -> str:
    """Render the dashboard dict as a markdown briefing."""
    o = dashboard["overview"]
    t = dashboard["today"]
    trend = dashboard["trend"]
    alerts = dashboard["alerts"]
    rev = dashboard["revenue"]

    md = f"""# CEO Dashboard — {dashboard['date']}

> **Generated:** {dashboard['generated_at'][:19]}
> **Status:** {'🟢 Healthy' if alerts['critical'] == 0 else '🔴 Issues detected'}

---

## 1. Publishing KPIs

| Metric | All-Time | Today |
|--------|----------|-------|
| Total Posts | {o['total_posts']} | {t['posts']} |
| Successes | {o['successes']} | {t['successes']} |
| Failures | {o['failures']} | {t['failures']} |
| Success Rate | {o['success_rate']}% | {f'{(t["successes"] / max(t["posts"], 1) * 100):.1f}%' if t['posts'] else 'N/A'} |
| Unique Platforms | {o['unique_platforms']} | |

---

## 2. Platform Performance

| Platform | Total | Success | Fail | Rate |
|----------|-------|---------|------|------|
"""
    for plat, stats in dashboard["platforms"].items():
        md += f"| {plat} | {stats['total']} | {stats['success']} | {stats['fail']} | {stats['rate']}% |\n"

    md += f"""
---

## 3. KPI Trend

| Metric | Value |
|--------|-------|
| Days Tracked | {trend['days_tracked']} |
| First Day | {trend['first_day']} |
| Last Day | {trend['last_day']} |
| Posts Today | {trend['posts_today']} |
| All-Time Posts | {trend['posts_all_time']} |
| Days Automated | {trend['days_automated']} |

"""

    if alerts["open_total"] > 0:
        md += f"""## 4. Active Alerts

| Severity | Count |
|----------|-------|
| 🔴 Critical | {alerts['critical']} |
| ⚠️ Warning | {alerts['warnings']} |
| Total | {alerts['open_total']} |

"""
    else:
        md += "## 4. Active Alerts\n\n✅ No active alerts.\n\n"

    if dashboard.get("revenue") and dashboard["revenue"].get("total"):
        md += f"""## 5. Revenue Snapshot

| Metric | Value |
|--------|-------|
| Total Revenue | ${dashboard['revenue']['total']:.2f} |
| Source | {dashboard['revenue'].get('source', 'N/A')} |

"""
    else:
        md += "## 5. Revenue\n\n_No revenue data available._\n\n"

    md += f"""---

*Dashboard auto-generated by Analytics System*
"""
    return md


def save_dashboard(dashboard: dict[str, Any] | None = None) -> Path:
    """Generate and save the CEO dashboard to disk.

    Returns the path to the saved markdown file.
    """
    if dashboard is None:
        dashboard = generate_ceo_dashboard()

    DASHBOARD_DIR.mkdir(parents=True, exist_ok=True)
    date = dashboard["date"]

    # Save markdown
    md = generate_markdown(dashboard)
    md_path = DASHBOARD_DIR / f"ceo-dashboard-{date}.md"
    md_path.write_text(md, encoding="utf-8")
    print(f"  CEO Dashboard saved: {md_path}")

    # Also save JSON for machine consumption
    json_path = DASHBOARD_DIR / f"ceo-dashboard-{date}.json"
    json_path.write_text(json.dumps(dashboard, indent=2), encoding="utf-8")

    return md_path


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="CEO Dashboard Generator")
    parser.add_argument("--json", action="store_true", help="Output JSON to stdout")
    args = parser.parse_args()

    dashboard = generate_ceo_dashboard()

    if args.json:
        print(json.dumps(dashboard, indent=2))
    else:
        save_dashboard(dashboard)
        print(f"CEO Dashboard generated for {dashboard['date']}")
        print(f"  Total posts: {dashboard['overview']['total_posts']}")
        print(f"  Today: {dashboard['today']['posts']} ({dashboard['today']['successes']} ok, {dashboard['today']['failures']} fail)")
        print(f"  Success rate: {dashboard['overview']['success_rate']}%")
        print(f"  Alerts: {dashboard['alerts']['open_total']} open")
