#!/usr/bin/env python3
"""
Revenue Tracker — Real revenue intelligence from Gumroad and other sources.
Pulls actual sales data, computes metrics, and feeds into Master Intelligence.

Data Sources:
  - Gumroad API (sales, refunds, products)
  - Revenue-Streams.md (configured streams)
  - Manually logged affiliate/product revenue (future)

Output:
  - Finance dashboard (Analytics/revenue/)
  - Executive dashboard (Research/intelligence/)
  - Master Intelligence feed (structured JSON)

Usage:
    python Scripts/executive/revenue_tracker.py                  # Full revenue update
    python Scripts/executive/revenue_tracker.py --today          # Today's revenue only
    python Scripts/executive/revenue_tracker.py --dashboard      # Generate dashboards
    python Scripts/executive/revenue_tracker.py --status         # Show revenue health
"""

import json
import os
import sys
import argparse
from datetime import datetime, timezone, timedelta
from pathlib import Path
from collections import defaultdict

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent
GUMROAD_API_KEY = os.getenv("GUMROAD_API_KEY", "")
REVENUE_DIR = ROOT / "Analytics" / "revenue"
INTELLIGENCE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "intelligence"


def log(message: str, level: str = "INFO"):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"  [{level}] {message}")
    REVENUE_DIR.mkdir(parents=True, exist_ok=True)
    log_file = REVENUE_DIR / f"tracker-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps({"timestamp": ts, "message": message, "level": level}) + "\n")


def fetch_gumroad_sales() -> list[dict]:
    """Fetch all sales from Gumroad API."""
    if not GUMROAD_API_KEY:
        log("GUMROAD_API_KEY not set", "WARN")
        return []

    try:
        import requests as req

        all_sales = []
        page = 1
        while True:
            resp = req.get(
                "https://api.gumroad.com/v2/sales",
                params={"access_token": GUMROAD_API_KEY, "page": page},
                timeout=15,
            )
            if resp.status_code != 200:
                log(f"Gumroad API error (page {page}): {resp.status_code}", "FAIL")
                break

            data = resp.json()
            sales = data.get("sales", [])
            if not sales:
                break

            all_sales.extend(sales)
            # Check if there are more pages
            if data.get("next_page_url"):
                page += 1
            else:
                break

        log(f"Fetched {len(all_sales)} sales from Gumroad")
        return all_sales

    except ImportError:
        log("requests library not installed", "FAIL")
        return []
    except Exception as e:
        log(f"Gumroad fetch error: {e}", "FAIL")
        return []


def compute_revenue_metrics(sales: list[dict]) -> dict:
    """Compute revenue metrics from sales data."""
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    month_start = today_start.replace(day=1)

    metrics = {
        "total_sales": len(sales),
        "total_revenue": 0.0,
        "total_refunds": 0,
        "total_refund_amount": 0.0,
        "average_order_value": 0.0,
        "today": {"sales": 0, "revenue": 0.0},
        "this_week": {"sales": 0, "revenue": 0.0},
        "this_month": {"sales": 0, "revenue": 0.0},
        "per_product": defaultdict(lambda: {"sales": 0, "revenue": 0.0, "refunds": 0}),
        "per_day": defaultdict(lambda: {"sales": 0, "revenue": 0.0}),
        "recent_sales": [],
        "products": set(),
    }

    for sale in sales:
        price_str = sale.get("formatted_total_price", "$0").replace("$", "").replace(",", "")
        try:
            price = float(price_str)
        except (ValueError, TypeError):
            price = 0.0

        created_str = sale.get("created_at", "")
        try:
            created = datetime.fromisoformat(created_str.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            created = now

        product_name = sale.get("product_name", "Unknown Product")
        refunded = sale.get("refunded", False)
        chargebacked = sale.get("chargebacked", False)

        metrics["products"].add(product_name)

        if refunded or chargebacked:
            metrics["total_refunds"] += 1
            metrics["total_refund_amount"] += price
            metrics["per_product"][product_name]["refunds"] += 1
        else:
            metrics["total_revenue"] += price
            metrics["per_product"][product_name]["sales"] += 1
            metrics["per_product"][product_name]["revenue"] += price

            # Time-based groupings
            day_key = created.strftime("%Y-%m-%d")
            metrics["per_day"][day_key]["sales"] += 1
            metrics["per_day"][day_key]["revenue"] += price

            if created >= today_start:
                metrics["today"]["sales"] += 1
                metrics["today"]["revenue"] += price
            if created >= week_start:
                metrics["this_week"]["sales"] += 1
                metrics["this_week"]["revenue"] += price
            if created >= month_start:
                metrics["this_month"]["sales"] += 1
                metrics["this_month"]["revenue"] += price

            # Recent sales (last 10)
            metrics["recent_sales"].append({
                "product": product_name,
                "price": f"${price:.2f}",
                "date": created_str[:10],
                "email": sale.get("email", "")[:20] + "..." if len(sale.get("email", "")) > 20 else sale.get("email", ""),
            })

    # Sort recent sales by date
    metrics["recent_sales"] = sorted(
        metrics["recent_sales"], key=lambda x: x["date"], reverse=True
    )[:10]

    # Average order value (non-refunded only)
    non_refunded = metrics["total_sales"] - metrics["total_refunds"]
    if non_refunded > 0:
        metrics["average_order_value"] = round(metrics["total_revenue"] / non_refunded, 2)

    # Round all floats
    metrics["total_revenue"] = round(metrics["total_revenue"], 2)
    metrics["total_refund_amount"] = round(metrics["total_refund_amount"], 2)
    metrics["today"]["revenue"] = round(metrics["today"]["revenue"], 2)
    metrics["this_week"]["revenue"] = round(metrics["this_week"]["revenue"], 2)
    metrics["this_month"]["revenue"] = round(metrics["this_month"]["revenue"], 2)

    # Convert defaultdicts to regular dicts
    metrics["per_product"] = dict(metrics["per_product"])
    metrics["per_day"] = dict(metrics["per_day"])
    metrics["products"] = list(metrics["products"])

    return metrics


def generate_revenue_dashboard(metrics: dict):
    """Write revenue dashboard files."""
    REVENUE_DIR.mkdir(parents=True, exist_ok=True)
    today = datetime.now().strftime("%Y-%m-%d")

    # Save structured JSON
    dashboard = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "metrics": {
            "total_revenue": metrics["total_revenue"],
            "total_sales": metrics["total_sales"],
            "total_refunds": metrics["total_refunds"],
            "aov": metrics["average_order_value"],
            "today_revenue": metrics["today"]["revenue"],
            "today_sales": metrics["today"]["sales"],
            "week_revenue": metrics["this_week"]["revenue"],
            "week_sales": metrics["this_week"]["sales"],
            "month_revenue": metrics["this_month"]["revenue"],
            "month_sales": metrics["this_month"]["sales"],
        },
        "products": metrics["per_product"],
        "recent_sales": metrics["recent_sales"],
    }

    dashboard_path = REVENUE_DIR / f"revenue-dashboard-{today}.json"
    dashboard_path.write_text(json.dumps(dashboard, indent=2), encoding="utf-8")
    log(f"Revenue dashboard written: {dashboard_path.name}")

    # Also write latest (overwrite) for Master Intelligence consumption
    latest_path = REVENUE_DIR / "latest-revenue.json"
    latest_path.write_text(json.dumps(dashboard, indent=2), encoding="utf-8")
    log(f"Latest revenue data saved for Master Intelligence")

    return dashboard


def generate_revenue_markdown(metrics: dict) -> str:
    """Generate a human-readable revenue report."""
    today = datetime.now().strftime("%B %d, %Y")
    target_revenue = 500.0  # $500 in 7 days
    days_elapsed = (datetime.now().replace(hour=0, minute=0, second=0, microsecond=0) -
                    datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)).days + 1
    daily_target = target_revenue / 7

    lines = []
    lines.append("# 💰 Revenue Report")
    lines.append(f"**Generated:** {today}")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("| Metric | Value |")
    lines.append("|---|---|")
    lines.append(f"| Total Revenue | **${metrics['total_revenue']:.2f}** |")
    lines.append(f"| Total Sales | **{metrics['total_sales']}** |")
    lines.append(f"| Average Order Value | **${metrics['average_order_value']:.2f}** |")
    lines.append(f"| Total Refunds | {metrics['total_refunds']} (${metrics['total_refund_amount']:.2f}) |")
    lines.append(f"| Active Products | {len(metrics['products'])} |")
    lines.append("")
    lines.append("## Today")
    lines.append("")
    lines.append(f"| Metric | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Revenue | ${metrics['today']['revenue']:.2f} |")
    lines.append(f"| Sales | {metrics['today']['sales']} |")
    lines.append("")
    lines.append("## This Week")
    lines.append("")
    lines.append(f"| Metric | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Revenue | ${metrics['this_week']['revenue']:.2f} |")
    lines.append(f"| Sales | {metrics['this_week']['sales']} |")
    lines.append("")
    lines.append("## This Month")
    lines.append("")
    lines.append(f"| Metric | Value |")
    lines.append(f"|---|---|")
    lines.append(f"| Revenue | ${metrics['this_month']['revenue']:.2f} |")
    lines.append(f"| Sales | {metrics['this_month']['sales']} |")
    lines.append("")
    lines.append(f"**Revenue Target:** ${target_revenue:.0f} in 7 days (${daily_target:.2f}/day)")
    lines.append(f"**Progress:** ${metrics['total_revenue']:.2f} / ${target_revenue:.0f} — {metrics['total_revenue']/target_revenue*100:.1f}%")
    lines.append("")

    if metrics["per_product"]:
        lines.append("## Per Product")
        lines.append("")
        lines.append("| Product | Sales | Revenue | Refunds |")
        lines.append("|---|---|---|---|")
        for product, data in sorted(metrics["per_product"].items(), key=lambda x: -x[1]["revenue"]):
            lines.append(f"| {product} | {data['sales']} | ${data['revenue']:.2f} | {data['refunds']} |")
        lines.append("")

    if metrics["recent_sales"]:
        lines.append("## Recent Sales")
        lines.append("")
        lines.append("| Date | Product | Amount | Buyer |")
        lines.append("|---|---|---|---|")
        for s in metrics["recent_sales"][:5]:
            lines.append(f"| {s['date']} | {s['product'][:30]} | {s['price']} | {s['email']} |")
        lines.append("")

    lines.append("---")
    lines.append(f"*Generated at {datetime.now().strftime('%H:%M UTC')}*")

    return "\n".join(lines)


def update_master_intelligence_feed(metrics: dict):
    """Write revenue data as structured JSON for Master Intelligence consumption."""
    INTELLIGENCE_DIR.mkdir(parents=True, exist_ok=True)
    feed = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "tracked_revenue": metrics["total_revenue"],
        "tracked_sales": metrics["total_sales"],
        "today_revenue": metrics["today"]["revenue"],
        "today_sales": metrics["today"]["sales"],
        "aov": metrics["average_order_value"],
        "refunds": metrics["total_refunds"],
        "refund_amount": metrics["total_refund_amount"],
        "products": len(metrics["products"]),
    }
    feed_path = INTELLIGENCE_DIR / "revenue-feed.json"
    feed_path.write_text(json.dumps(feed, indent=2), encoding="utf-8")
    log(f"Master Intelligence feed updated")


def full_revenue_update() -> dict:
    """Run full revenue tracking cycle."""
    print(f"\n{'='*60}")
    print(f"  💰 REVENUE TRACKER")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    # Step 1: Fetch data
    print(f"\n  ┌─ Fetching sales data...")
    print(f"  └{'─'*25}")

    sales = fetch_gumroad_sales()
    if not sales:
        print(f"  [INFO] No sales data found (first run, or no sales yet)")
        sales = []

    # Step 2: Compute metrics
    print(f"\n  ┌─ Computing revenue metrics...")
    print(f"  └{'─'*30}")
    metrics = compute_revenue_metrics(sales)

    print(f"    • Total revenue:    ${metrics['total_revenue']:.2f}")
    print(f"    • Total sales:      {metrics['total_sales']}")
    print(f"    • AOV:              ${metrics['average_order_value']:.2f}")
    print(f"    • Today:            ${metrics['today']['revenue']:.2f} ({metrics['today']['sales']} sales)")
    print(f"    • This week:        ${metrics['this_week']['revenue']:.2f} ({metrics['this_week']['sales']} sales)")
    print(f"    • Refunds:          {metrics['total_refunds']} (${metrics['total_refund_amount']:.2f})")
    print(f"    • Products:         {len(metrics['products'])}")

    # Step 3: Generate dashboard
    print(f"\n  ┌─ Generating dashboards...")
    print(f"  └{'─'*30}")
    dashboard = generate_revenue_dashboard(metrics)

    # Step 4: Generate markdown report
    print(f"\n  ┌─ Generating revenue report...")
    print(f"  └{'─'*30}")
    md = generate_revenue_markdown(metrics)
    today = datetime.now().strftime("%Y-%m-%d")
    md_path = REVENUE_DIR / f"revenue-report-{today}.md"
    md_path.write_text(md, encoding="utf-8")
    print(f"    • Report: {md_path.name}")

    # Step 5: Update Master Intelligence feed
    print(f"\n  ┌─ Updating Master Intelligence feed...")
    print(f"  └{'─'*35}")
    update_master_intelligence_feed(metrics)

    print(f"\n{'='*60}")
    print(f"  ✅ REVENUE TRACKING COMPLETE")
    print(f"{'='*60}")

    return metrics


def show_status():
    """Show revenue tracking status."""
    print(f"\n  Revenue Tracking Status:")
    print(f"  {'='*40}")

    # Check Gumroad API
    print(f"\n  🔌 Data Sources:")
    print(f"     {'✅' if GUMROAD_API_KEY else '❌'} Gumroad API (key: {'set' if GUMROAD_API_KEY else 'not set'})")

    # Check latest revenue data
    latest = REVENUE_DIR / "latest-revenue.json"
    if latest.exists():
        try:
            data = json.loads(latest.read_text(encoding="utf-8"))
            m = data.get("metrics", {})
            print(f"\n  💰 Latest Metrics:")
            print(f"     Revenue:    ${m.get('total_revenue', 0):.2f}")
            print(f"     Sales:      {m.get('total_sales', 0)}")
            print(f"     Today:      ${m.get('today_revenue', 0):.2f}")
            print(f"     This Week:  ${m.get('week_revenue', 0):.2f}")
            print(f"     AOV:        ${m.get('aov', 0):.2f}")
        except Exception:
            print(f"\n  ❌ Revenue data corrupted")
    else:
        print(f"\n  📊 No revenue data yet")
        print(f"     Run: python Scripts/executive/revenue_tracker.py")

    # Check revenue reports
    reports = sorted(REVENUE_DIR.glob("revenue-report-*.md"), reverse=True)
    dashboards = sorted(REVENUE_DIR.glob("revenue-dashboard-*.json"), reverse=True)
    print(f"\n  📋 Reports: {len(reports)} markdown, {len(dashboards)} JSON")
    if reports:
        print(f"     Latest: {reports[0].name}")
    print()


def main():
    parser = argparse.ArgumentParser(description="Revenue Tracker")
    parser.add_argument("--today", action="store_true", help="Today's revenue only")
    parser.add_argument("--dashboard", action="store_true", help="Generate dashboards only")
    parser.add_argument("--status", action="store_true", help="Show revenue health")
    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.today:
        # Quick today-only check
        sales = fetch_gumroad_sales()
        metrics = compute_revenue_metrics(sales)
        print(f"\n  📊 Today's Revenue: ${metrics['today']['revenue']:.2f} ({metrics['today']['sales']} sales)")
        return

    if args.dashboard:
        # Re-generate dashboards from existing data
        sales = fetch_gumroad_sales()
        metrics = compute_revenue_metrics(sales)
        generate_revenue_dashboard(metrics)
        md = generate_revenue_markdown(metrics)
        today = datetime.now().strftime("%Y-%m-%d")
        md_path = REVENUE_DIR / f"revenue-report-{today}.md"
        md_path.write_text(md, encoding="utf-8")
        update_master_intelligence_feed(metrics)
        print(f"\n  ✅ Dashboards regenerated")
        return

    # Full cycle
    full_revenue_update()


if __name__ == "__main__":
    main()
