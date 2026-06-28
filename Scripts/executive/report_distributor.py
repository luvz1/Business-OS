#!/usr/bin/env python3
"""
Report Distribution Engine.
Runs at 06:30 daily. Sends intelligence briefs to stakeholders.

Deliverables:
  - CEO Daily Brief → email to business owner
  - Department Briefs → reference only (stored for agent consumption)
  - Delivery log → Analytics/reports/

Usage:
    python Scripts/executive/report_distributor.py                # Send all reports
    python Scripts/executive/report_distributor.py --brief ceo     # Single department
    python Scripts/executive/report_distributor.py --status        # Check delivery status
    python Scripts/executive/report_distributor.py --list          # List available reports
"""

import json
import os
import sys
import argparse
from datetime import datetime, timezone
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent
INTELLIGENCE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Research" / "intelligence"
ROUTED_DIR = INTELLIGENCE_DIR / "routed"
REPORT_LOG_DIR = ROOT / "Analytics" / "reports"

# Email config
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
SENDER_EMAIL = os.getenv("SENDER_EMAIL_ADDRESS", "hello@blueprintstudios.site")

# Recipients — the business owner who needs to receive reports
CEO_EMAIL = os.getenv("CEO_EMAIL", "luvzb86@gmail.com")

# Department briefs and their email recipients (can be expanded)
DEPARTMENT_RECIPIENTS = {
    "ceo": CEO_EMAIL,
    "coo": CEO_EMAIL,      # Route to owner until COO email is set
    "cso": CEO_EMAIL,
    "product": CEO_EMAIL,
    "content": CEO_EMAIL,
    "marketing": CEO_EMAIL,
    "finance": CEO_EMAIL,
    "publishing": CEO_EMAIL,
}


def log(message: str, level: str = "INFO"):
    """Log distribution activity."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"  [{level}] {message}")
    # Also write to delivery log
    REPORT_LOG_DIR.mkdir(parents=True, exist_ok=True)
    delivery_log = REPORT_LOG_DIR / f"delivery-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(delivery_log, "a", encoding="utf-8") as f:
        f.write(json.dumps({
            "timestamp": ts,
            "message": message,
            "level": level,
        }) + "\n")


def send_email(to: str, subject: str, body: str) -> bool:
    """Send an email via Resend API."""
    if not RESEND_API_KEY:
        log(f"RESEND_API_KEY not set. Email to {to} not sent.", "WARN")
        log(f"  Subject: {subject}")
        log(f"  Body preview: {body[:100]}...")
        return False

    try:
        import requests as req

        # Convert markdown to plain text for email (strip headers/markup)
        text_lines = []
        for line in body.split("\n"):
            # Strip markdown formatting
            clean = line
            if clean.startswith("# "):
                clean = clean.replace("# ", "").upper()
            elif clean.startswith("## "):
                clean = clean.replace("## ", "")
            elif clean.startswith("### "):
                clean = clean.replace("### ", "")
            elif clean.startswith("- "):
                clean = "• " + clean[2:]
            elif clean.startswith("|"):
                # Table row — simplify
                cells = [c.strip() for c in clean.split("|") if c.strip()]
                clean = " | ".join(cells) if cells else ""
            # Remove bold/italic markers
            clean = clean.replace("**", "").replace("*", "")
            text_lines.append(clean)

        text_body = "\n".join(text_lines)

        # Build a simple HTML version
        html_body = body.replace("\n", "<br>\n")

        resp = req.post(
            "https://api.resend.com/emails",
            headers={
                "Authorization": f"Bearer {RESEND_API_KEY}",
                "Content-Type": "application/json",
            },
            json={
                "from": f"Business-OS <{SENDER_EMAIL}>",
                "to": [to],
                "subject": subject,
                "text": text_body,
                "html": f"<html><body><pre style='font-family: sans-serif;'>{html_body}</pre></body></html>",
            },
            timeout=30,
        )

        if resp.status_code == 200:
            data = resp.json()
            log(f"Email sent to {to}: id={data.get('id', '?')}")
            return True
        else:
            log(f"Email failed (HTTP {resp.status_code}): {resp.text[:200]}", "FAIL")
            return False

    except ImportError:
        log("requests library not installed. Cannot send email.", "FAIL")
        return False
    except Exception as e:
        log(f"Email send error: {e}", "FAIL")
        return False


def get_latest_brief(prefix: str) -> str | None:
    """Read the latest brief for a given department."""
    today = datetime.now().strftime("%Y-%m-%d")

    # Try today's brief in routed directory
    brief_path = ROUTED_DIR / f"{prefix}-brief-{today}.md"
    if brief_path.exists():
        return brief_path.read_text(encoding="utf-8")

    # Try today's CEO brief in intelligence directory
    if prefix == "ceo":
        ceo_path = INTELLIGENCE_DIR / f"ceo-brief-{today}.md"
        if ceo_path.exists():
            return ceo_path.read_text(encoding="utf-8")

    # Fallback: try yesterday
    from datetime import timedelta
    yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
    brief_path = ROUTED_DIR / f"{prefix}-brief-{yesterday}.md"
    if brief_path.exists():
        return brief_path.read_text(encoding="utf-8")

    return None


def get_all_reports_status() -> dict:
    """Check which reports are available for delivery."""
    today = datetime.now().strftime("%Y-%m-%d")
    status = {}

    departments = ["ceo", "coo", "cso", "product", "content", "marketing", "finance", "publishing"]
    for dept in departments:
        brief_path = ROUTED_DIR / f"{dept}-brief-{today}.md"
        status[dept] = {
            "available": brief_path.exists(),
            "path": str(brief_path.relative_to(ROOT)) if brief_path.exists() else None,
            "recipient": DEPARTMENT_RECIPIENTS.get(dept, CEO_EMAIL),
        }

    # Also check CEO brief in main directory
    ceo_main = INTELLIGENCE_DIR / f"ceo-brief-{today}.md"
    status["ceo_main"] = {
        "available": ceo_main.exists(),
        "path": str(ceo_main.relative_to(ROOT)) if ceo_main.exists() else None,
        "recipient": CEO_EMAIL,
    }

    return status


def deliver_ceo_report() -> bool:
    """Send the CEO daily brief via email."""
    log("Preparing CEO Daily Brief...")

    brief = get_latest_brief("ceo")
    if not brief:
        log("No CEO brief found. Run Master Intelligence first.", "WARN")
        return False

    today = datetime.now().strftime("%B %d, %Y")
    subject = f"🧠 Business-OS Daily Brief — {today}"

    success = send_email(CEO_EMAIL, subject, brief)
    if success:
        log("✅ CEO Daily Brief delivered")
    else:
        log("❌ CEO Daily Brief delivery failed", "FAIL")

    return success


def deliver_all_department_reports() -> dict:
    """Send all available department briefs."""
    results = {}
    departments = ["ceo", "coo", "cso", "product", "content", "marketing", "finance", "publishing"]

    for dept in departments:
        brief = get_latest_brief(dept)
        if not brief:
            log(f"No {dept.upper()} brief available yet", "WARN")
            results[dept] = {"status": "skipped", "reason": "no_brief"}
            continue

        recipient = DEPARTMENT_RECIPIENTS.get(dept, CEO_EMAIL)
        today = datetime.now().strftime("%B %d, %Y")
        subject = f"📋 {dept.upper()} Department Brief — {today}"

        success = send_email(recipient, subject, brief)
        results[dept] = {"status": "sent" if success else "failed"}
        if success:
            log(f"✅ {dept.upper()} brief delivered to {recipient}")
        else:
            log(f"❌ {dept.upper()} brief delivery failed", "FAIL")

    return results


def check_delivery_status():
    """Check delivery history and available reports."""
    print(f"\n  {'='*50}")
    print(f"  REPORT DISTRIBUTION STATUS")
    print(f"  {'='*50}")

    # Available reports
    status = get_all_reports_status()
    print(f"\n  📋 Available Reports ({datetime.now().strftime('%Y-%m-%d')}):")
    print(f"  {'='*40}")
    for dept, info in sorted(status.items()):
        icon = "✅" if info["available"] else "⏳"
        print(f"  {icon} {dept.upper():12s} → {info['recipient']}")

    # Delivery history
    today = datetime.now().strftime("%Y-%m-%d")
    delivery_log = REPORT_LOG_DIR / f"delivery-{today}.jsonl"
    if delivery_log.exists():
        lines = [l for l in delivery_log.read_text(encoding="utf-8").strip().split("\n") if l]
        sent = sum(1 for l in lines if "sent to" in l or "delivered" in l)
        failed = sum(1 for l in lines if "failed" in l)
        print(f"\n  📬 Delivery History Today:")
        print(f"     {sent} delivered, {failed} failed, {len(lines)} total events")
    else:
        print(f"\n  📬 Delivery History Today:")
        print(f"     No deliveries yet")

    print()


def list_reports():
    """List all available report files."""
    print(f"\n  Available Reports:")
    print(f"  {'='*50}")

    # CEO briefs
    ceo_briefs = sorted(INTELLIGENCE_DIR.glob("ceo-brief-*.md"), reverse=True)
    print(f"\n  CEO Briefs ({len(ceo_briefs)}):")
    for b in ceo_briefs[:5]:
        lines = len(b.read_text(encoding="utf-8").split("\n"))
        print(f"    {b.name} ({lines} lines)")

    # Department briefs
    dept_briefs = sorted(ROUTED_DIR.glob("*-brief-*.md"), reverse=True)
    groups = {}
    for b in dept_briefs:
        prefix = b.name.split("-brief-")[0]
        if prefix not in groups:
            groups[prefix] = []
        groups[prefix].append(b)

    for prefix, files in sorted(groups.items()):
        print(f"\n  {prefix.upper()} Briefs ({len(files)}):")
        for f in files[:3]:
            lines = len(f.read_text(encoding="utf-8").split("\n"))
            print(f"    {f.name} ({lines} lines)")

    print()


def main():
    parser = argparse.ArgumentParser(description="Report Distribution Engine")
    parser.add_argument("--brief", choices=["ceo", "coo", "cso", "product", "content", "marketing", "finance", "publishing"],
                        help="Send a specific department brief")
    parser.add_argument("--status", action="store_true", help="Check delivery status")
    parser.add_argument("--list", action="store_true", help="List available reports")
    parser.add_argument("--all", action="store_true", help="Deliver all department briefs")
    args = parser.parse_args()

    print(f"\n{'='*60}")
    print(f"  📬 REPORT DISTRIBUTION ENGINE")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*60}")

    if args.status:
        check_delivery_status()
        return

    if args.list:
        list_reports()
        return

    if args.brief:
        # Send single department brief
        brief = get_latest_brief(args.brief)
        if not brief:
            print(f"\n  ❌ No {args.brief.upper()} brief available.")
            return
        recipient = DEPARTMENT_RECIPIENTS.get(args.brief, CEO_EMAIL)
        today = datetime.now().strftime("%B %d, %Y")
        subject = f"📋 {args.brief.upper()} Department Brief — {today}"
        send_email(recipient, subject, brief)
        return

    # Default: send CEO brief
    print(f"\n  📧 Using Resend: {'✅ Configured' if RESEND_API_KEY else '❌ Not configured'}")
    print(f"  📬 Sender: {SENDER_EMAIL}")
    print(f"  📬 Recipient: {CEO_EMAIL}")

    print(f"\n  {'─'*50}")
    print(f"  DELIVERING REPORTS")
    print(f"  {'─'*50}")

    ceo_ok = deliver_ceo_report()

    if args.all:
        print(f"\n  {'─'*50}")
        print(f"  DELIVERING DEPARTMENT BRIEFS")
        print(f"  {'─'*50}")
        dept_results = deliver_all_department_reports()
        sent = sum(1 for r in dept_results.values() if r.get("status") == "sent")
        failed = sum(1 for r in dept_results.values() if r.get("status") == "failed")
        skipped = sum(1 for r in dept_results.values() if r.get("status") == "skipped")
        print(f"\n  ✅ {sent} delivered · ❌ {failed} failed · ⏭️ {skipped} skipped")

    print(f"\n  {'='*60}")
    print(f"  {'✅ DELIVERY COMPLETE' if ceo_ok else '❌ DELIVERY FAILED'}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
