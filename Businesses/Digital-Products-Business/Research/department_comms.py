"""Research Department Communication — sends intelligence to all 14 departments.

Follows the standard Department-Communication protocol:
  receive -> validate -> acknowledge -> process -> respond -> archive
"""

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

BUSINESS_DIR = Path(__file__).resolve().parent.parent
COMMS_DIR = BUSINESS_DIR / "Department-Communication"

DEPARTMENTS = [
    "Analytics", "Business-Memory", "Content-Factory", "Continuous-Learning",
    "Decision-Executive", "Email", "Knowledge-Graph", "Product-Factory",
    "Publishing", "Sales", "SEO", "Strategy", "Video-Production", "Website",
]

REPORT_TYPES = [
    "daily-trend-report", "daily-competitor-report", "daily-product-opportunities",
    "daily-customer-pain-points", "keyword-report", "seo-report",
    "market-report", "reddit-insight", "youtube-trend", "pinterest-trend",
    "tiktok-trend", "emerging-products", "threat-report",
    "opportunity-report", "weekly-executive", "monthly-market",
    "ai-industry-report",
]


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def short_id() -> str:
    import hashlib, random
    return hashlib.md5(str(random.random()).encode()).hexdigest()[:8]


def _ensure_inbox(department: str) -> Path:
    """Create department inbox directory if needed."""
    inbox = COMMS_DIR / "Inboxes" / department
    inbox.mkdir(parents=True, exist_ok=True)
    return inbox


# ── Send Intelligence to a Department ──────────────────────────────────────

def send_intel(
    department: str,
    report_type: str,
    title: str,
    summary: str,
    body: str = "",
    priority: str = "NORMAL",
    attachments: list = None,
    source_agents: list = None,
) -> dict:
    """Send an intelligence dispatch to a department's inbox.

    Returns the dispatch record. Departments must acknowledge receipt.
    """
    assert department in DEPARTMENTS, f"Unknown department: {department}"
    assert report_type in REPORT_TYPES, f"Unknown report type: {report_type}"

    dispatch = {
        "id": f"research-{short_id()}",
        "type": "research_dispatch",
        "report_type": report_type,
        "title": title,
        "summary": summary,
        "body": body,
        "priority": priority,
        "source_department": "Research",
        "target_department": department,
        "source_agents": source_agents or [],
        "attachments": attachments or [],
        "status": "sent",
        "acknowledged": False,
        "sent_at": now_iso(),
        "processed_at": None,
    }

    inbox = _ensure_inbox(department)
    filename = f"research-{report_type}-{today_str()}-{dispatch['id']}.json"
    filepath = inbox / filename
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(dispatch, f, indent=2)

    return dispatch


def send_broadcast(report_type: str, title: str, summary: str,
                   body: str = "", priority: str = "NORMAL") -> list:
    """Send the same intelligence to ALL 14 departments."""
    results = []
    for dept in DEPARTMENTS:
        d = send_intel(dept, report_type, title, summary, body, priority,
                       source_agents=["Research-Pipeline"])
        results.append(d)
    return results


def list_pending_acknowledgements(department: str) -> list:
    """List dispatches that haven't been acknowledged yet."""
    inbox = COMMS_DIR / "Inboxes" / department
    pending = []
    if inbox.exists():
        for f in sorted(inbox.glob("research-*.json")):
            try:
                with open(f, "r", encoding="utf-8") as fh:
                    data = json.load(fh)
                if not data.get("acknowledged", False):
                    pending.append(data)
            except (json.JSONDecodeError, OSError):
                continue
    return pending


# ── Direct Knowledge Store Updates ─────────────────────────────────────────

def update_knowledge_store(store_name: str, data: Any) -> bool:
    """Write directly to a knowledge store from research output."""
    from knowledge_stores import save
    return save(store_name, data)


# ── Report Generators Registry ────────────────────────────────────────────

def get_active_reports() -> list:
    """Return the list of reports generated today."""
    today = today_str()
    reports = []
    reports_dir = BUSINESS_DIR / "Analytics" / "reports"
    if reports_dir.exists():
        for f in reports_dir.glob(f"*{today}*.json"):
            reports.append(f.name)
    return reports


if __name__ == "__main__":
    print(f"Research Department Communication")
    print(f"  Departments ({len(DEPARTMENTS)}): {', '.join(DEPARTMENTS)}")
    print(f"  Report Types ({len(REPORT_TYPES)}): {', '.join(REPORT_TYPES)}")
    print(f"  Inbox Path: {COMMS_DIR / 'Inboxes'}")
