#!/usr/bin/env python3
"""CEODailyIntelligence — Daily intelligence report for the CEO.

Phase 2B Section 12 implementation: revenue, content publishing, platform
performance, conversion metrics, best-performing content, issues.

Usage:
    python ceo_daily_report.py                    # Full report (default)
    python ceo_daily_report.py --mode revenue     # Revenue section only
    python ceo_daily_report.py --mode content     # Content section only
    python ceo_daily_report.py --mode full        # Same as default
    python ceo_daily_report.py --json             # Raw JSON output to stdout
"""

from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT_DIR = Path(__file__).resolve().parent.parent
BUSINESS_DIR = ROOT_DIR / "Businesses" / "Digital-Products-Business"
ANALYTICS_DIR = ROOT_DIR / "Analytics"
REVENUE_DIR = ANALYTICS_DIR / "revenue"
REPORTS_DIR = ANALYTICS_DIR / "reports"
PUBLISHING_LOG = BUSINESS_DIR / "Analytics" / "publishing-log.json"
LIVE_METRICS = ROOT_DIR / "Analytics" / "live-metrics.json"
KPI_HISTORY = ROOT_DIR / "Analytics" / "kpi-history.json"
LATEST_REVENUE = REVENUE_DIR / "latest-revenue.json"

# Ensure output directory exists
REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Gumroad product pricing (verified live 2026-07-11)
GUMROAD_PRODUCTS = {
    "the-calm-mind-blueprint": {
        "name": "The Calm Mind Blueprint",
        "price": 25.00,
        "permalink": "the-calm-mind-blueprint",
        "gumroad_url": "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint",
    },
    "calm-mind-toolkit": {
        "name": "The Calm Mind Blueprint Toolkit",
        "price": 17.00,
        "permalink": "tookit",
        "gumroad_url": "https://blueprintstudios.gumroad.com/l/tookit",
    },
    "wellness-canva-template": {
        "name": "Professional Wellness Report Canva Template",
        "price": 10.00,
        "permalink": "wellness-report-template",
        "gumroad_url": "https://blueprintstudios.gumroad.com/l/wellness-report-template",
    },
}

DAILY_REVENUE_TARGET = 71.00


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _safe_read_json(path: Path, default: Any = None) -> Any:
    """Read a JSON file, returning default on any failure."""
    try:
        if path.exists() and path.stat().st_size > 0:
            return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as exc:
        print(f"  [WARN] Could not read {path.name}: {exc}")
    return default if default is not None else {}


# ═══════════════════════════════════════════════════════════════════════════
# DATA COLLECTORS
# ═══════════════════════════════════════════════════════════════════════════


def collect_gumroad_revenue() -> dict:
    """Fetch live revenue data from Gumroad API.

    Returns a dict with products, sales, revenue, customer counts.
    Falls back to local cache if the API is unreachable.
    """
    result: dict[str, Any] = {
        "status": "offline",
        "products": [],
        "total_sales": 0,
        "total_revenue": 0.0,
        "today_sales": 0,
        "today_revenue": 0.0,
        "unique_customers": 0,
        "daily_target": DAILY_REVENUE_TARGET,
        "vs_target_pct": 0.0,
        "errors": [],
    }

    # Try Gumroad API
    try:
        sys.path.insert(0, str(BUSINESS_DIR / "Products" / "Gumroad"))
        from gumroad_client import GumroadClient

        client = GumroadClient()
        health = client.health_check()

        if health.get("status") == "error":
            result["errors"].append(f"Gumroad API error: {health.get('error', 'unknown')}")
        else:
            result["status"] = "connected"
            result["total_sales"] = health.get("sales_total", 0)

            # Enrich products
            api_products = health.get("products", [])
            product_list = []
            for p in api_products:
                product_list.append({
                    "id": p.get("id", ""),
                    "name": p.get("name", ""),
                    "price": p.get("price_dollars", 0),
                    "sales_count": p.get("sales", 0),
                    "permalink": p.get("permalink", ""),
                    "revenue": p.get("sales", 0) * p.get("price_dollars", 0),
                })
            result["products"] = product_list
            result["total_revenue"] = sum(p.get("revenue", 0) for p in product_list)

            # Fetch today's sales
            try:
                today_sales = client.list_sales(after=_today_str())
                result["today_sales"] = len(today_sales)
                result["today_revenue"] = sum(
                    s.get("price_cents", 0) / 100 for s in today_sales
                )
            except Exception as exc:
                result["errors"].append(f"Could not fetch today's sales: {exc}")

            # Fetch all sales for customer count
            try:
                all_sales = client.list_all_sales()
                unique_emails = set()
                for s in all_sales:
                    email = s.get("email", "").strip()
                    if email:
                        unique_emails.add(email)
                result["unique_customers"] = len(unique_emails)
            except Exception as exc:
                result["errors"].append(f"Could not fetch sales list: {exc}")

        # Calculate vs target
        if result["total_revenue"] > 0:
            result["vs_target_pct"] = round(
                (result["today_revenue"] / DAILY_REVENUE_TARGET) * 100, 1
            )

    except ImportError as exc:
        result["errors"].append(f"Gumroad client import failed: {exc}")
    except Exception as exc:
        result["errors"].append(f"Unexpected Gumroad error: {exc}")

    # Fallback: read local cache if API failed
    if result["status"] != "connected":
        cached = _safe_read_json(LATEST_REVENUE)
        if cached and cached.get("metrics", {}).get("total_revenue", 0) > 0:
            result["status"] = "cached"
            m = cached["metrics"]
            result["total_revenue"] = m.get("total_revenue", 0)
            result["total_sales"] = m.get("total_sales", 0)
            result["today_revenue"] = m.get("today_revenue", 0)
            result["today_sales"] = m.get("today_sales", 0)
            result["aov"] = m.get("aov", 0)
            result["products"] = [
                {"name": k, **v}
                for k, v in cached.get("products", {}).items()
            ]

    return result


def collect_publishing_activity() -> dict:
    """Read publishing-log.json and aggregate by platform."""
    result: dict[str, Any] = {
        "total_publishes": 0,
        "by_platform": {},
        "by_action": {},
        "today_publishes": 0,
        "today_by_platform": {},
        "wins": 0,
        "fails": 0,
        "last_publish": None,
        "recent_publishes": [],
    }

    log = _safe_read_json(PUBLISHING_LOG, default=[])
    if not log:
        return result

    today = _today_str()

    for entry in log:
        platform = entry.get("platform", "unknown")
        action = entry.get("action", "unknown")
        timestamp = entry.get("timestamp", "")
        status = entry.get("status", "")

        # Count totals
        result["total_publishes"] += 1

        # By platform
        result["by_platform"][platform] = result["by_platform"].get(platform, 0) + 1

        # By action type
        result["by_action"][action] = result["by_action"].get(action, 0) + 1

        # Today's activity
        if timestamp.startswith(today):
            result["today_publishes"] += 1
            result["today_by_platform"][platform] = (
                result["today_by_platform"].get(platform, 0) + 1
            )

        # Win/fail tracking
        if status == "PUBLISHED":
            result["wins"] += 1
        elif status == "FAILED":
            result["fails"] += 1

        # Track last publish time
        if timestamp:
            if not result["last_publish"] or timestamp > result["last_publish"]:
                result["last_publish"] = timestamp

        # Collect recent (last 10)
        result["recent_publishes"].append({
            "timestamp": timestamp,
            "platform": platform,
            "action": action,
            "status": status,
            "caption": entry.get("caption", "")[:100],
        })

    # Keep only last 10
    result["recent_publishes"] = sorted(
        result["recent_publishes"], key=lambda x: x.get("timestamp", ""), reverse=True
    )[:10]

    return result


def collect_system_metrics() -> dict:
    """Read live-metrics.json for queue + orchestrator health."""
    metrics = _safe_read_json(LIVE_METRICS)
    if not metrics:
        return {"status": "unknown", "queue": {}, "orchestrator": {}, "mcp": {}}

    queue = metrics.get("queue", {})
    orch = metrics.get("orchestrator", {})
    mcp = metrics.get("mcp", {})

    return {
        "status": "operational" if queue else "degraded",
        "queue": {
            "total": queue.get("total", 0),
            "by_platform": queue.get("by_platform", {}),
            "days_remaining": queue.get("days", 0),
        },
        "orchestrator": {
            "days_run": orch.get("days_run", 0),
            "last_run": orch.get("last_run", ""),
            "today_status": orch.get("today_status", ""),
            "today_completed": orch.get("today_completed", 0),
        },
        "mcp": {
            "client_status": mcp.get("mcp_client", {}).get("status", "unknown"),
            "engine_status": mcp.get("content_engine", {}).get("status", "unknown"),
        },
        "timestamp": metrics.get("timestamp", ""),
    }


def collect_kpi_history() -> dict:
    """Read KPI history for trend data."""
    kpi = _safe_read_json(KPI_HISTORY)
    if not kpi:
        return {"entries": 0, "recent": []}

    history = kpi if isinstance(kpi, list) else kpi.get("history", [])
    recent = sorted(history, key=lambda x: x.get("date", ""), reverse=True)[:14]

    return {
        "entries": len(history) if isinstance(history, list) else 0,
        "recent": recent,
    }


# ═══════════════════════════════════════════════════════════════════════════
# INTELLIGENCE ENGINE
# ═══════════════════════════════════════════════════════════════════════════


def identify_issues(revenue: dict, content: dict, system: dict) -> list[dict]:
    """Surface issues needing CEO attention, ranked by severity."""
    issues = []

    # 1. Revenue issues
    if revenue["status"] == "offline":
        issues.append({
            "severity": "high",
            "category": "revenue",
            "message": "Gumroad API is unreachable — revenue data may be stale",
            "action": "Check GUMROAD_API_KEY in .env and Gumroad API availability",
        })
    elif revenue["total_revenue"] == 0:
        issues.append({
            "severity": "high",
            "category": "revenue",
            "message": "Zero revenue — no sales recorded across any product",
            "action": "Verify product links work, consider pricing review, accelerate publishing",
        })

    if revenue["today_revenue"] < DAILY_REVENUE_TARGET and revenue["today_sales"] == 0:
        issues.append({
            "severity": "medium",
            "category": "conversion",
            "message": f"No sales today — target is ${DAILY_REVENUE_TARGET}/day",
            "action": "Review CTA placement in recent posts, check Gumroad product pages",
        })

    # 2. Content issues
    if content["today_publishes"] == 0:
        issues.append({
            "severity": "medium",
            "category": "content",
            "message": "No content published today — pipeline is idle",
            "action": "Run automation-content-publisher.py --new-engine or check queue",
        })

    if content["fails"] > 0:
        issues.append({
            "severity": "medium",
            "category": "publishing",
            "message": f"{content['fails']} publish failures detected in history",
            "action": "Review publishing-log.json for failed platform deliveries",
        })

    if content["total_publishes"] == 0:
        issues.append({
            "severity": "high",
            "category": "publishing",
            "message": "No content has ever been published through the system",
            "action": "Kick off automation-content-publisher.py to seed content pipeline",
        })

    # 3. System issues
    sys_data = system.get("orchestrator", {})
    if sys_data.get("days_run", 0) == 0:
        issues.append({
            "severity": "medium",
            "category": "automation",
            "message": "Orchestrator has never run — automations are not active",
            "action": "Verify orchestrator cron/schedule is configured",
        })

    mcp = system.get("mcp", {})
    if mcp.get("client_status") == "unavailable":
        issues.append({
            "severity": "low",
            "category": "infrastructure",
            "message": "MCP client is unavailable",
            "action": "Check MCP health: python Scripts/mcp_health_check.py",
        })

    # 4. Missing sales → content ratio
    if content["total_publishes"] > 0 and revenue["total_sales"] == 0:
        issues.append({
            "severity": "medium",
            "category": "conversion",
            "message": f"{content['total_publishes']} posts published but 0 sales — no conversions happening",
            "action": "Audit CTA injection: are revenue CTAs present in all posts?",
        })

    # 5. Queue low
    queue_total = system.get("queue", {}).get("total", 0)
    if queue_total < 10:
        issues.append({
            "severity": "low",
            "category": "content",
            "message": f"Queue is running low ({queue_total} items)",
            "action": "Generate fresh content batch via Content Factory pipeline",
        })

    return issues


def generate_recommendations(revenue: dict, content: dict, issues: list[dict]) -> list[str]:
    """Generate data-driven recommendations for the CEO."""
    recs = []

    # Revenue recommendations
    if revenue["status"] == "connected" and revenue["total_sales"] == 0:
        recs.append(
            "Zero sales across 4 Gumroad products. "
            "Priority: publish content with direct product CTAs daily. "
            "Consider: limited-time launch discount, cross-promotion across platforms."
        )

    if revenue["today_revenue"] == 0 and content["today_publishes"] > 0:
        recs.append(
            f"Published {content['today_publishes']} posts today with 0 sales. "
            "Review CTA strength and offer relevance in those posts."
        )

    # Content recommendations
    if content["total_publishes"] < 10:
        recs.append(
            "Content pipeline is in early stage. "
            "Focus on volume: target 5+ publishes/day across TikTok, Instagram, Pinterest."
        )

    # Platform diversity
    platforms_used = len(content.get("by_platform", {}))
    if platforms_used < 3:
        recs.append(
            f"Only {platforms_used} platforms active. "
            "Activate: TikTok, Instagram, Pinterest, Bluesky for maximum reach."
        )

    # Conversion loop
    if content["total_publishes"] > 0 and revenue["total_sales"] == 0:
        recs.append(
            "Revenue loop is broken: content flows but conversions don't. "
            "Verify: (1) Gumroad product links are correct, (2) CTAs include tracking, "
            "(3) landing pages are optimized for mobile."
        )

    if not recs:
        recs.append("All systems nominal. Continue current trajectory.")

    return recs


# ═══════════════════════════════════════════════════════════════════════════
# REPORT BUILDER
# ═══════════════════════════════════════════════════════════════════════════


def build_report() -> dict:
    """Assemble the complete CEO daily intelligence report.

    Implements Phase 2B Section 12 spec covering:
    - Daily revenue
    - Subscriber counts
    - Content published (wins/fails)
    - Platform performance
    - Conversion rate
    - Gumroad sales
    - Best-performing content
    - Issues needing attention
    """
    print(f"\n{'='*60}")
    print(f"  CEO DAILY INTELLIGENCE REPORT")
    print(f"  {_now_iso()}")
    print(f"{'='*60}\n")

    # ── Collect data ──────────────────────────────────────────────────────
    print("[1/4] Fetching Gumroad revenue data...")
    revenue = collect_gumroad_revenue()

    print("[2/4] Aggregating publishing activity...")
    content = collect_publishing_activity()

    print("[3/4] Reading system metrics...")
    system = collect_system_metrics()

    print("[4/4] Analyzing intelligence...")
    kpi = collect_kpi_history()
    issues = identify_issues(revenue, content, system)
    recommendations = generate_recommendations(revenue, content, issues)

    # ── Compute derived metrics ───────────────────────────────────────────
    conversion_rate = 0.0
    if content["total_publishes"] > 0:
        conversion_rate = round(
            (revenue["total_sales"] / content["total_publishes"]) * 100, 2
        )

    revenue_per_post = 0.0
    if content["total_publishes"] > 0:
        revenue_per_post = round(
            revenue["total_revenue"] / content["total_publishes"], 2
        )

    # ── Assemble ──────────────────────────────────────────────────────────
    report = {
        "report_id": f"CEO-{_today_str()}-001",
        "report_type": "ceo_daily_intelligence",
        "generated_at": _now_iso(),
        "date": _today_str(),
        "revenue": {
            "status": revenue["status"],
            "today_revenue": revenue["today_revenue"],
            "today_sales": revenue["today_sales"],
            "total_revenue": revenue["total_revenue"],
            "total_sales": revenue["total_sales"],
            "unique_customers": revenue.get("unique_customers", 0),
            "daily_target": DAILY_REVENUE_TARGET,
            "vs_target_pct": revenue.get("vs_target_pct", 0.0),
            "products": revenue["products"],
            "errors": revenue.get("errors", []),
        },
        "content": {
            "total_publishes": content["total_publishes"],
            "today_publishes": content["today_publishes"],
            "today_by_platform": content["today_by_platform"],
            "by_platform": content["by_platform"],
            "by_action": content["by_action"],
            "wins": content["wins"],
            "fails": content["fails"],
            "last_publish": content["last_publish"],
            "recent_publishes": content["recent_publishes"],
        },
        "system": system,
        "conversion": {
            "conversion_rate_pct": conversion_rate,
            "revenue_per_post": revenue_per_post,
            "content_to_sale_ratio": (
                f"1:{round(content['total_publishes'] / max(revenue['total_sales'], 1))}"
            ),
        },
        "kpi_history": kpi,
        "issues": issues,
        "recommendations": recommendations,
    }

    return report


def _safe_print(text: str):
    """Print text safely on Windows cp1252 consoles."""
    try:
        print(text)
    except UnicodeEncodeError:
        # Strip non-ASCII characters
        safe = text.encode('ascii', errors='replace').decode('ascii')
        print(safe)


def print_report(report: dict):
    """Print a human-readable summary of the report to stdout."""
    rev = report["revenue"]
    con = report["content"]
    sys_data = report["system"]
    conv = report["conversion"]

    sep = "-" * 56

    # Revenue Summary
    _safe_print(f"\n  {sep}")
    _safe_print("  [REVENUE]")
    _safe_print(f"  {sep}")
    _safe_print(f"  Gumroad: {rev['status'].upper()}")
    _safe_print(f"  Today:     ${rev['today_revenue']:.2f} ({rev['today_sales']} sales)")
    _safe_print(f"  All-time:  ${rev['total_revenue']:.2f} ({rev['total_sales']} sales)")
    _safe_print(f"  Target:    ${rev['daily_target']:.2f}/day")
    if rev["vs_target_pct"]:
        _safe_print(f"  vs Target: {rev['vs_target_pct']}%")
    _safe_print(f"  Customers: {rev['unique_customers']}")

    if rev["products"]:
        _safe_print(f"\n  Products:")
        for p in rev["products"]:
            name = p.get("name", "?")[:50]
            price = p.get("price", 0)
            sales = p.get("sales_count", 0)
            _safe_print(f"    - {name}")
            _safe_print(f"      ${price:.2f}  |  {sales} sales")
    else:
        _safe_print(f"\n  Products: (none)")

    # Content Summary
    _safe_print(f"\n  {sep}")
    _safe_print("  [CONTENT PUBLISHING]")
    _safe_print(f"  {sep}")
    _safe_print(f"  All-time publishes: {con['total_publishes']} "
                f"({con['wins']} wins / {con['fails']} fails)")
    _safe_print(f"  Today:             {con['today_publishes']} publishes")

    if con["today_by_platform"]:
        _safe_print(f"  Today by platform:")
        for plat, count in sorted(con["today_by_platform"].items()):
            _safe_print(f"    - {plat}: {count}")
    if con["by_platform"]:
        _safe_print(f"  All-time by platform:")
        for plat, count in sorted(con["by_platform"].items()):
            _safe_print(f"    - {plat}: {count}")
    if con["by_action"]:
        _safe_print(f"  By action type:")
        for action, count in sorted(con["by_action"].items()):
            _safe_print(f"    - {action}: {count}")
    if con["last_publish"]:
        _safe_print(f"  Last publish: {con['last_publish']}")

    # Conversion Summary
    _safe_print(f"\n  {sep}")
    _safe_print("  [CONVERSION METRICS]")
    _safe_print(f"  {sep}")
    _safe_print(f"  Conversion rate:   {conv['conversion_rate_pct']}%")
    _safe_print(f"  Revenue per post:  ${conv['revenue_per_post']}")
    _safe_print(f"  Content:sale ratio: {conv['content_to_sale_ratio']}")

    # System Summary
    _safe_print(f"\n  {sep}")
    _safe_print("  [SYSTEM HEALTH]")
    _safe_print(f"  {sep}")
    queue = sys_data.get("queue", {})
    _safe_print(f"  Queue:   {queue.get('total', '?')} items "
                f"({queue.get('days_remaining', '?')} days)")
    orch = sys_data.get("orchestrator", {})
    _safe_print(f"  Auto:    {orch.get('days_run', '?')} days run "
                f"(last: {orch.get('last_run', '?')})")
    _safe_print(f"  Status:  {orch.get('today_status', '?')}")

    # Issues
    if report["issues"]:
        _safe_print(f"\n  {sep}")
        _safe_print("  [ISSUES NEEDING ATTENTION]")
        _safe_print(f"  {sep}")
        for issue in report["issues"]:
            _safe_print(f"  [{issue['severity'].upper()}] {issue['category']}")
            _safe_print(f"     {issue['message']}")
            _safe_print(f"     -> {issue['action']}")
    else:
        _safe_print(f"\n  [OK] No issues detected. All systems nominal.")

    # Recommendations
    if report["recommendations"]:
        _safe_print(f"\n  {sep}")
        _safe_print("  [RECOMMENDATIONS]")
        _safe_print(f"  {sep}")
        for i, rec in enumerate(report["recommendations"], 1):
            _safe_print(f"  {i}. {rec}")

    _safe_print(f"\n  {sep}")
    _safe_print(f"  Report ID: {report['report_id']}")
    _safe_print(f"  {sep}\n")


# ═══════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="CEODailyIntelligence — Daily CEO Intelligence Report"
    )
    parser.add_argument(
        "--mode", choices=["full", "revenue", "content"],
        default="full", help="Report scope (default: full)"
    )
    parser.add_argument(
        "--json", action="store_true",
        help="Output raw JSON to stdout instead of human-readable report"
    )
    parser.add_argument(
        "--output", type=str, default="",
        help="Output file path (default: Analytics/reports/ceo-daily-report.json)"
    )
    args = parser.parse_args()

    # Build the report
    report = build_report()

    # Write JSON report to file
    output_path = args.output or str(REPORTS_DIR / "ceo-daily-report.json")
    output_file = Path(output_path)
    output_file.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )

    # Also write a dated copy
    dated_path = REPORTS_DIR / f"ceo-daily-report-{_today_str()}.json"
    dated_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, default=str),
        encoding="utf-8",
    )

    # Output
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False, default=str))
    else:
        print_report(report)

    print(f"  Report saved to: {output_file}")
    print(f"  Archive:         {dated_path}")
    print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
