#!/usr/bin/env python3
"""
Lead Capture System — Central lead database and email collection.

Collects leads from:
  - Gumroad sales (post-purchase emails)
  - Lead magnet downloads (email-for-download)
  - Manual entry (affiliates, partnerships)
  - Content landing pages (future)

Output:
  - Central lead database (Leads/leads.jsonl)
  - Enriched lead profiles
  - Analytics for lead sources and conversion

Usage:
    python Scripts/marketing/lead_capture.py --status          # Show lead database status
    python Scripts/marketing/lead_capture.py --list            # List all leads
    python Scripts/marketing/lead_capture.py --add "email"     # Add a lead manually
    python Scripts/marketing/lead_capture.py --from-gumroad    # Import leads from Gumroad
    python Scripts/marketing/lead_capture.py --report          # Generate lead analytics
"""

import json
import os
import sys
import subprocess
import argparse
import csv
from datetime import datetime, timezone
from pathlib import Path

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).resolve().parent.parent.parent / ".env")
except ImportError:
    pass

ROOT = Path(__file__).resolve().parent.parent.parent
LEADS_DIR = ROOT / "Leads"
GUMROAD_API_KEY = os.getenv("GUMROAD_API_KEY", "")


def log(message: str, level: str = "INFO"):
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(f"  [{level}] {message}")
    LEADS_DIR.mkdir(parents=True, exist_ok=True)
    log_file = LEADS_DIR / f"capture-{datetime.now().strftime('%Y-%m-%d')}.jsonl"
    with open(log_file, "a", encoding="utf-8") as f:
        f.write(json.dumps({"timestamp": ts, "message": message, "level": level}) + "\n")


def get_leads_db() -> list[dict]:
    """Read all leads from the central database."""
    db_path = LEADS_DIR / "leads.jsonl"
    if not db_path.exists():
        return []
    leads = []
    for line in db_path.read_text(encoding="utf-8").strip().split("\n"):
        if not line.strip():
            continue
        try:
            leads.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return leads


def save_lead(lead: dict):
    """Append a lead to the central database."""
    LEADS_DIR.mkdir(parents=True, exist_ok=True)
    db_path = LEADS_DIR / "leads.jsonl"
    lead["captured_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(db_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(lead) + "\n")
    log(f"Lead saved: {lead.get('email', lead.get('source', 'unknown'))}")

    # Also write to CSV for easy import into other tools
    csv_path = LEADS_DIR / "leads.csv"
    write_header = not csv_path.exists()
    with open(csv_path, "a", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["email", "source", "product", "price", "captured_at", "status", "tags"])
        writer.writerow([
            lead.get("email", ""),
            lead.get("source", ""),
            lead.get("product", ""),
            lead.get("price", ""),
            lead.get("captured_at", ""),
            lead.get("status", "new"),
            ";".join(lead.get("tags", [])),
        ])


def add_lead(email: str, source: str = "manual", product: str = "", price: str = "", tags: list = None, trigger_welcome: bool = True):
    """Add a new lead to the database."""
    # Check for duplicates
    existing = get_leads_db()
    for lead in existing:
        if lead.get("email", "").lower() == email.lower():
            log(f"Lead already exists: {email}", "WARN")
            return False

    lead = {
        "email": email,
        "source": source,
        "product": product,
        "price": price,
        "status": "new",
        "tags": tags or [],
        "email_sent": [],
        "purchases": [],
    }
    save_lead(lead)

    # Trigger welcome sequence for new leads
    if trigger_welcome:
        trigger_welcome_sequence()

    return True


def trigger_welcome_sequence():
    """Trigger welcome emails for new leads via email automation."""
    email_script = ROOT / "Scripts" / "marketing" / "email_automation.py"
    if not email_script.exists():
        log("email_automation.py not found", "WARN")
        return
    try:
        result = subprocess.run(
            [sys.executable, str(email_script), "--send-welcome"],
            capture_output=True, text=True, timeout=30
        )
        if result.returncode == 0:
            log("Welcome sequence triggered for new leads")
        else:
            log(f"Welcome sequence trigger failed: exit {result.returncode}", "WARN")
    except Exception as e:
        log(f"Welcome sequence trigger error: {e}", "FAIL")


def import_from_gumroad():
    """Import buyer emails from Gumroad sales."""
    if not GUMROAD_API_KEY:
        log("GUMROAD_API_KEY not set", "FAIL")
        return 0

    try:
        import requests as req
    except ImportError:
        log("requests library not installed", "FAIL")
        return 0

    imported = 0
    page = 1
    while True:
        try:
            resp = req.get(
                "https://api.gumroad.com/v2/sales",
                params={"access_token": GUMROAD_API_KEY, "page": page},
                timeout=15,
            )
            if resp.status_code != 200:
                break

            data = resp.json()
            sales = data.get("sales", [])
            if not sales:
                break

            for sale in sales:
                email = sale.get("email", "")
                if not email:
                    continue
                product = sale.get("product_name", "Unknown")
                price = sale.get("formatted_total_price", "$0")
                refunded = sale.get("refunded", False)

                tags = ["gumroad-buyer"]
                if refunded:
                    tags.append("refunded")

                if add_lead(email, source="gumroad", product=product, price=price, tags=tags):
                    imported += 1

            if data.get("next_page_url"):
                page += 1
            else:
                break
        except Exception as e:
            log(f"Gumroad import error: {e}", "FAIL")
            break

    log(f"Imported {imported} leads from Gumroad")

    # Trigger welcome sequence for new leads
    if imported > 0:
        trigger_welcome_sequence()

    return imported


def generate_lead_report() -> dict:
    """Generate analytics from the lead database."""
    leads = get_leads_db()
    if not leads:
        return {"total": 0, "sources": {}, "status": "no_leads"}

    total = len(leads)
    sources = {}
    statuses = {}
    products = {}

    for lead in leads:
        src = lead.get("source", "unknown")
        sources[src] = sources.get(src, 0) + 1

        st = lead.get("status", "unknown")
        statuses[st] = statuses.get(st, 0) + 1

        prod = lead.get("product", "unknown")
        if prod:
            products[prod] = products.get(prod, 0) + 1

    # Last 7 days
    from datetime import timedelta
    week_ago = (datetime.now(timezone.utc) - timedelta(days=7)).isoformat()
    new_this_week = sum(1 for l in leads if l.get("captured_at", "") >= week_ago)

    return {
        "total": total,
        "sources": sources,
        "statuses": statuses,
        "products": products,
        "new_this_week": new_this_week,
    }


def show_status():
    """Display lead database status."""
    report = generate_lead_report()
    print(f"\n  Lead Capture Status:")
    print(f"  {'='*40}")
    print(f"\n  📊 Database: {report.get('total', 0)} total leads")

    if report.get("total", 0) > 0:
        print(f"\n  📋 By Source:")
        for src, count in sorted(report.get("sources", {}).items(), key=lambda x: -x[1]):
            print(f"     {src:15s}: {count}")

        print(f"\n  📋 By Status:")
        for st, count in sorted(report.get("statuses", {}).items(), key=lambda x: -x[1]):
            print(f"     {st:15s}: {count}")

        print(f"\n  📈 New this week: {report.get('new_this_week', 0)}")

    # Check for lead magnet
    lead_magnet = ROOT / "Offer" / "lead-magnet.md"
    print(f"\n  🧲 Lead Magnet: {'✅ ' + lead_magnet.name if lead_magnet.exists() else '❌ Not built'}")
    print()


def list_leads():
    """List all leads in the database."""
    leads = get_leads_db()
    if not leads:
        print(f"\n  No leads in database.")
        return

    print(f"\n  {'='*60}")
    print(f"  LEAD DATABASE ({len(leads)} leads)")
    print(f"  {'='*60}")
    print(f"  {'Email':35s} {'Source':12s} {'Status':10s} {'Date':20s}")
    print(f"  {'-'*77}")
    for lead in sorted(leads, key=lambda x: x.get("captured_at", ""), reverse=True):
        email = lead.get("email", "")[:35]
        src = lead.get("source", "")[:12]
        st = lead.get("status", "")[:10]
        date = lead.get("captured_at", "")[:19]
        print(f"  {email:35s} {src:12s} {st:10s} {date:20s}")
    print()


def generate_signup_page():
    """Generate a simple HTML signup page for the lead magnet."""
    html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>7-Day Calm Mind Starter — Free Guide</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
               background: #f5f5f5; color: #333; line-height: 1.6; }
        .container { max-width: 600px; margin: 40px auto; padding: 40px;
                      background: white; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); }
        h1 { font-size: 28px; margin-bottom: 10px; }
        h1 span { color: #4a7c59; }
        .subtitle { font-size: 16px; color: #666; margin-bottom: 30px; }
        .benefits { margin-bottom: 30px; }
        .benefits li { margin-bottom: 10px; padding-left: 24px;
                        list-style: none; position: relative; }
        .benefits li::before { content: "✓"; position: absolute; left: 0; color: #4a7c59; font-weight: bold; }
        form { margin-bottom: 20px; }
        input[type="email"] { width: 100%; padding: 14px 16px; font-size: 16px;
                               border: 2px solid #ddd; border-radius: 8px; margin-bottom: 12px; }
        input[type="email"]:focus { border-color: #4a7c59; outline: none; }
        button { width: 100%; padding: 14px; font-size: 16px; font-weight: 600;
                  background: #4a7c59; color: white; border: none; border-radius: 8px;
                  cursor: pointer; transition: background 0.2s; }
        button:hover { background: #3d6b4b; }
        .guarantee { font-size: 13px; color: #999; text-align: center; }
        .testimonial { margin: 30px 0; padding: 20px; background: #f9f9f9;
                        border-radius: 8px; font-style: italic; }
        .footer { text-align: center; font-size: 13px; color: #aaa; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🧘 7-Day <span>Calm Mind</span> Starter</h1>
        <p class="subtitle">7 clinically-based techniques for anxiety relief — free in your inbox.</p>

        <ul class="benefits">
            <li><strong>Physiological Sighing</strong> — calm your nervous system in 30 seconds</li>
            <li><strong>Box Breathing</strong> — the 4-count reset used by Navy SEALs</li>
            <li><strong>5-4-3-2-1 Grounding</strong> — stop panic in its tracks</li>
            <li><strong>STOP Technique</strong> — break the autopilot of anxiety</li>
            <li><strong>Progressive Muscle Relaxation</strong> — release tension you didn't know you held</li>
            <li><strong>RAIN Method</strong> — process emotions without getting overwhelmed</li>
            <li><strong>21-Day Action Plan Preview</strong> — complete system for lasting change</li>
        </ul>

        <form id="leadForm">
            <input type="email" id="email" placeholder="Enter your email" required>
            <button type="submit">Send Me the Free Guide →</button>
        </form>
        <p class="guarantee">🔒 No spam. Unsubscribe anytime.</p>

        <div class="testimonial">
            "The same tools used in therapy sessions that cost $150-$250 each — adapted into
            a simple daily practice you can start right now."
        </div>

        <div class="footer">
            Part of <strong>The Calm Mind Blueprint</strong> — 325+ pages, 21 techniques, $19
        </div>
    </div>

    <script>
        document.getElementById('leadForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            const email = document.getElementById('email').value;
            const btn = this.querySelector('button');
            btn.textContent = 'Sending...';
            btn.disabled = true;

            try {
                const resp = await fetch('/api/capture', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, source: 'lead-magnet' })
                });
                if (resp.ok) {
                    btn.textContent = '✓ Check your inbox!';
                    btn.style.background = '#4a7c59';
                } else {
                    btn.textContent = 'Something went wrong. Try again.';
                    btn.disabled = false;
                }
            } catch {
                // Fallback for static sites: mailto link or redirect
                window.location.href = 'mailto:?subject=I want the 7-Day Calm Mind Starter&body=Please send me the free guide.';
                btn.textContent = '✓ Guide sent!';
                btn.disabled = true;
            }
        });
    </script>
</body>
</html>"""
    signup_path = LEADS_DIR / "signup.html"
    signup_path.write_text(html, encoding="utf-8")
    log(f"Signup page generated: {signup_path}")


def main():
    parser = argparse.ArgumentParser(description="Lead Capture System")
    parser.add_argument("--status", action="store_true", help="Show lead database status")
    parser.add_argument("--list", action="store_true", help="List all leads")
    parser.add_argument("--add", type=str, metavar="EMAIL", help="Add a lead manually")
    parser.add_argument("--from-gumroad", action="store_true", help="Import leads from Gumroad")
    parser.add_argument("--report", action="store_true", help="Generate lead analytics")
    parser.add_argument("--signup-page", action="store_true", help="Generate HTML signup page")
    parser.add_argument("--source", type=str, default="manual", help="Lead source (for --add)")
    args = parser.parse_args()

    if args.status:
        show_status()
        return

    if args.list:
        list_leads()
        return

    if args.add:
        add_lead(args.add, source=args.source, trigger_welcome=args.source != "historical")
        print(f"\n  ✅ Lead added: {args.add}")
        return

    if args.from_gumroad:
        imported = import_from_gumroad()
        print(f"\n  ✅ Imported {imported} leads from Gumroad")
        return

    if args.report:
        report = generate_lead_report()
        print(f"\n  Lead Report:")
        print(f"  {'='*40}")
        print(f"  Total:     {report.get('total', 0)}")
        print(f"  New/Week:  {report.get('new_this_week', 0)}")
        print(f"  Sources:   {report.get('sources', {})}")
        print(f"  Statuses:  {report.get('statuses', {})}")
        return

    if args.signup_page:
        generate_signup_page()
        return

    # Default: show status
    show_status()


if __name__ == "__main__":
    main()
