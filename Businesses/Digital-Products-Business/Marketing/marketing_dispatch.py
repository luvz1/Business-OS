#!/usr/bin/env python3
"""
Marketing Department — Dispatch Entry Point.

Dispatches marketing operations: content scheduling, campaign tracking,
platform distribution, and performance analytics.

Usage:
    python marketing_dispatch.py                   # Full dispatch cycle
    python marketing_dispatch.py --daily            # Daily marketing ops
    python marketing_dispatch.py --status           # Marketing department status
    python marketing_dispatch.py --campaign         # Campaign engine dispatch
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

BUSINESS_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BUSINESS_DIR / "Marketing" / "Production" / "output"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def dispatch_daily() -> dict:
    """Run daily marketing operations."""
    print("[MARKETING] Running daily dispatch...")
    result = {
        "status": "completed",
        "timestamp": now_iso(),
        "operations": [],
    }

    # Check for pending campaigns
    campaign_dir = BUSINESS_DIR / "Marketing" / "Campaign-Engine"
    if campaign_dir.exists():
        pending = list(campaign_dir.glob("*.json"))
        result["operations"].append({
            "type": "campaign-check",
            "pending": len(pending),
            "status": "checked",
        })
        print(f"  Campaign Engine: {len(pending)} pending campaign(s)")

    # Check PDE briefs
    pde_dir = BUSINESS_DIR / "Marketing" / "PDE"
    if pde_dir.exists():
        briefs = list(pde_dir.glob("production_requirements*.json"))
        result["operations"].append({
            "type": "pde-check",
            "briefs": len(briefs),
            "status": "checked",
        })
        print(f"  PDE Briefs: {len(briefs)} available")

    # Log dispatch result
    print(f"  Status: {result['status']}")
    return result


def show_status() -> dict:
    """Show Marketing department status."""
    print(f"\n  Marketing Department Status — {today_str()}")
    print(f"  {'='*45}")

    platforms = ["Bluesky", "Email", "Facebook", "Instagram", "LinkedIn",
                 "Medium", "Pinterest", "Quora", "Reddit", "TikTok", "X", "YouTube"]
    active = [p for p in platforms if (BUSINESS_DIR / "Marketing" / p).exists()]

    print(f"  Platform configs: {len(active)}/{len(platforms)}")
    print(f"  Active: {', '.join(active[:5])}{'...' if len(active) > 5 else ''}")

    campaign_dir = BUSINESS_DIR / "Marketing" / "Campaign-Engine"
    if campaign_dir.exists():
        campaigns = list(campaign_dir.glob("*.json"))
        print(f"  Campaign files: {len(campaigns)}")

    return {
        "status": "active",
        "platforms_configured": len(active),
        "total_platforms": len(platforms),
        "timestamp": now_iso(),
    }


def dispatch_campaigns() -> dict:
    """Run campaign engine dispatch."""
    print("[MARKETING] Dispatching campaigns...")
    campaign_engine = BUSINESS_DIR / "Marketing" / "Campaign-Engine"

    if not campaign_engine.exists():
        return {"status": "no_campaign_engine", "note": "Campaign Engine not found"}

    campaigns = list(campaign_engine.glob("*.json"))
    result = {"status": "completed", "campaigns_found": len(campaigns), "processed": 0}

    for campaign_file in campaigns:
        try:
            data = json.loads(campaign_file.read_text(encoding="utf-8"))
            print(f"  Campaign: {data.get('name', campaign_file.stem)}")
            result["processed"] += 1
        except (json.JSONDecodeError, Exception) as e:
            print(f"  Error reading {campaign_file.name}: {e}")

    print(f"  Processed: {result['processed']}/{result['campaigns_found']}")
    return result


def main():
    """Parse args and dispatch."""
    args = sys.argv[1:]

    if "--status" in args:
        result = show_status()
    elif "--campaign" in args or "--campaigns" in args:
        result = dispatch_campaigns()
    else:
        # Default: run daily cycle
        if "--daily" in args:
            result = dispatch_daily()
        else:
            result = dispatch_daily()

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
