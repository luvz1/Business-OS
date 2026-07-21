#!/usr/bin/env python3
"""
Customer Service Department — Dispatch Entry Point.

Monitors support tickets, checks customer feedback, and reports status.
Called by the Master Orchestrator.

Usage:
    python customer_service_dispatch.py           # Full dispatch cycle
    python customer_service_dispatch.py --daily    # Daily ops (same as no flag)
    python customer_service_dispatch.py --status   # Department status report
"""

import json
import sys
import os
from datetime import datetime, timezone
from pathlib import Path

BUSINESS_DIR = Path(__file__).resolve().parent.parent

# ── Environment ─────────────────────────────────────────────────────────
from dotenv import load_dotenv
DPB_ENV = BUSINESS_DIR / ".env"
if DPB_ENV.exists():
    load_dotenv(DPB_ENV, override=False)

# ── Paths ───────────────────────────────────────────────────────────────
TICKETS_DIR = BUSINESS_DIR / "Customer-Service" / "Tickets"
REPORTS_DIR = BUSINESS_DIR / "Customer-Service" / "Reports"


def ensure_dirs():
    """Create required directories if they don't exist."""
    TICKETS_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def check_tickets() -> dict:
    """Check for pending support tickets."""
    tickets = []
    if TICKETS_DIR.exists():
        for f in sorted(TICKETS_DIR.glob("*.json")):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                tickets.append({
                    "file": f.name,
                    "status": data.get("status", "unknown"),
                    "created": data.get("created_at", "unknown"),
                    "subject": data.get("subject", "")[:80],
                })
            except (json.JSONDecodeError, OSError):
                pass
    return {
        "total_tickets": len(tickets),
        "pending": [t for t in tickets if t["status"] == "open"],
        "resolved": [t for t in tickets if t["status"] == "closed"],
    }


def generate_status() -> dict:
    """Generate customer service status report."""
    tickets = check_tickets()
    status = {
        "department": "customer-service",
        "status": "ACTIVE",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "metrics": {
            "total_tickets": tickets["total_tickets"],
            "pending": len(tickets["pending"]),
            "resolved": len(tickets["resolved"]),
        },
        "health": "healthy" if len(tickets["pending"]) < 20 else "degraded",
    }
    # Save status report
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    report_path = REPORTS_DIR / "latest-status.json"
    report_path.write_text(json.dumps(status, indent=2), encoding="utf-8")
    return status


def run_daily() -> dict:
    """Run daily customer service cycle."""
    ensure_dirs()
    status = generate_status()
    print(f"[CUSTOMER-SERVICE] Status: {status['health']}")
    print(f"[CUSTOMER-SERVICE] Tickets: {status['metrics']['total_tickets']} total "
          f"({status['metrics']['pending']} pending, {status['metrics']['resolved']} resolved)")
    if status["metrics"]["pending"] > 0:
        print(f"[CUSTOMER-SERVICE] {status['metrics']['pending']} ticket(s) need attention")
    return status


def main():
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg == "--status":
            status = generate_status()
            print(json.dumps(status, indent=2))
            return
        elif arg == "--daily" or arg == "--run":
            run_daily()
            return
        elif arg == "--help":
            print(__doc__)
            return
        else:
            print(f"Unknown flag: {arg}")
            sys.exit(1)
    run_daily()


if __name__ == "__main__":
    main()
