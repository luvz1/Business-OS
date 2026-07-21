#!/usr/bin/env python3
"""
Sales Department — Dispatch Entry Point.

Connects to Gumroad API to sync product catalog, generate daily sales reports,
and check for new revenue. Called daily by the Master Orchestrator.

Usage:
    python sales_dispatch.py                   # Full dispatch cycle
    python sales_dispatch.py --daily            # Daily sales ops (same as no flag)
    python sales_dispatch.py --status           # Sales department status
    python sales_dispatch.py --sync             # Sync Gumroad catalog + report
"""

import json
import sys
import os
from datetime import datetime, timezone
from pathlib import Path

BUSINESS_DIR = Path(__file__).resolve().parent.parent

# ── Environment ─────────────────────────────────────────────────────────
# Load .env from the DPB directory so Gumroad API key is available
from dotenv import load_dotenv
DPB_ENV = BUSINESS_DIR / ".env"
if DPB_ENV.exists():
    load_dotenv(DPB_ENV, override=False)


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _load_gumroad_manager():
    """Lazy-load GumroadManager, returning None if not available."""
    try:
        sys.path.insert(0, str(BUSINESS_DIR / "Products" / "Gumroad"))
        from gumroad_manager import GumroadManager
        from gumroad_client import GumroadClient
        # Quick health check — if no API key, this will raise
        client = GumroadClient()
        return GumroadManager()
    except RuntimeError as e:
        if "GUMROAD_API_KEY" in str(e):
            print(f"[SALES] ⚠️  GUMROAD_API_KEY not configured — Gumroad sync skipped")
            print(f"[SALES]    Set GUMROAD_API_KEY in .env to enable revenue tracking")
        else:
            print(f"[SALES] ⚠️  Gumroad client error: {e}")
        return None
    except ImportError as e:
        print(f"[SALES] ⚠️  Gumroad modules not available: {e}")
        return None
    except Exception as e:
        print(f"[SALES] ⚠️  Unexpected error loading Gumroad: {e}")
        return None


def dispatch_daily() -> dict:
    """Run daily sales operations: Gumroad sync + revenue check."""
    print("[SALES] Running daily dispatch...")
    result = {
        "status": "completed",
        "timestamp": now_iso(),
        "operations": [],
    }

    gm = _load_gumroad_manager()
    if gm:
        try:
            # Step 1: Full sync (catalog + sales report)
            print("  Syncing Gumroad catalog...")
            catalog = gm.sync_product_catalog()
            result["operations"].append({
                "type": "sync_catalog",
                "product_count": catalog.get("product_count", 0),
                "status": "completed",
            })
            print(f"  Products synced: {catalog.get('product_count', 0)}")

            # Step 2: Generate daily revenue report
            print("  Generating daily revenue report...")
            report = gm.generate_daily_report()
            result["operations"].append({
                "type": "daily_report",
                "report_id": report.get("report_id", ""),
                "all_time_revenue": report.get("revenue", {}).get("all_time", 0),
                "total_sales": sum(p.get("total_sales", 0) for p in report.get("products", [])),
                "status": "completed",
            })

            revenue = report.get("revenue", {}).get("all_time", 0)
            sales_count = report.get("revenue", {}).get("all_time", 0)
            print(f"  Revenue: ${revenue:.2f}")
            print(f"  Daily target: ${gm.DAILY_REVENUE_TARGET}")

            # Step 3: Revenue readiness check
            result["revenue"] = {
                "all_time": revenue,
                "daily_target": gm.DAILY_REVENUE_TARGET,
                "target_met": revenue >= gm.DAILY_REVENUE_TARGET,
            }

        except Exception as e:
            print(f"  Error during Gumroad sync: {e}")
            result["status"] = "partial"
            result["operations"].append({
                "type": "sync_error",
                "error": str(e),
                "status": "failed",
            })
    else:
        result["status"] = "no_api_key"
        result["operations"].append({
            "type": "gumroad_sync",
            "status": "skipped",
            "reason": "GUMROAD_API_KEY not configured",
        })

    # Check leads directory
    leads_dir = BUSINESS_DIR / "Sales" / "Leads"
    if leads_dir.exists():
        lead_files = list(leads_dir.glob("*.json")) + list(leads_dir.glob("*.csv"))
        result["operations"].append({
            "type": "leads_check",
            "lead_files": len(lead_files),
            "status": "checked",
        })
        print(f"  Lead files: {len(lead_files)}")

    print(f"  Status: {result['status']}")
    return result


def show_status() -> dict:
    """Show Sales department status."""
    print(f"\n  Sales Department Status — {today_str()}")
    print(f"  {'='*45}")

    # Check Gumroad
    gm = _load_gumroad_manager()
    gumroad_status = "not configured"
    if gm:
        try:
            health = gm.health_check()
            gumroad_status = health.get("status", "unknown")
            products = health.get("product_count", 0)
            sales = health.get("sales_total", 0)
            print(f"  Gumroad: {gumroad_status} — {products} products, {sales} sales")
        except Exception as e:
            gumroad_status = f"error: {e}"
            print(f"  Gumroad: error — {e}")
    else:
        print(f"  Gumroad: {gumroad_status}")

    # Check directories
    items = [
        ("Leads", "Sales/Leads"),
        ("Revenue", "Sales/Revenue"),
        ("Email Sequences", "Sales/Email-Sequences"),
        ("Landing Pages", "Sales/Landing-Pages"),
    ]
    for name, rel_path in items:
        path = BUSINESS_DIR / rel_path
        exists = path.exists()
        files = len(list(path.rglob("*"))) if exists else 0
        print(f"  {name}: {'✅' if exists else '❌'} ({files} files)")

    return {
        "status": "active" if gumroad_status == "connected" else "partial",
        "gumroad": gumroad_status,
        "timestamp": now_iso(),
    }


def sync_gumroad() -> dict:
    """Force a full Gumroad sync (catalog + report)."""
    print("[SALES] Running full Gumroad sync...")
    gm = _load_gumroad_manager()
    if not gm:
        return {"status": "failed", "error": "Gumroad not configured"}

    try:
        result = gm.sync_all()
        print(f"  Sync ID: {result.get('sync_id', '?')}")
        print(f"  Products: {result.get('catalog', {}).get('product_count', 0)}")
        print(f"  Revenue: ${result.get('report', {}).get('total_revenue', 0):.2f}")
        return {"status": "completed", **result}
    except Exception as e:
        return {"status": "failed", "error": str(e)}


def main():
    """Parse args and dispatch."""
    args = sys.argv[1:]

    if "--status" in args:
        result = show_status()
    elif "--sync" in args:
        result = sync_gumroad()
    else:
        result = dispatch_daily()

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
