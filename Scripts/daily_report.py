#!/usr/bin/env python3
"""
daily_report.py — Daily Email Performance Report Generator (Phase 7).

Generates a comprehensive daily report covering:
- Subscriber growth
- Email delivery statistics
- Open/click rates
- Sequence progress
- Revenue correlation (from Gumroad)
- Failed email summaries

Outputs: Reports/email-performance/daily-YYYY-MM-DD.json
         Reports/email-performance/latest.json (symlink/sync)

Usage:
    python Scripts/daily_report.py                    # Today's report
    python Scripts/daily_report.py --date 2026-06-20  # Historical
    python Scripts/daily_report.py --html             # Also output HTML
"""

import sys
import os
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from email_lib import (
    jsonl_read_all, jsonl_read_latest,
    SUBSCRIBERS_FILE, EVENTS_FILE, SEQUENCE_FILE, UNSUBSCRIBES_FILE,
    REPORTS_DIR, generate_daily_report, ensure_dirs,
)


def get_historical_report(date_str: str) -> dict:
    """Generate a report for a specific date."""
    date = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return _compute_report(date)


def _compute_report(date: datetime) -> dict:
    """Compute a report for a given date."""
    day_start = date.replace(hour=0, minute=0, second=0, microsecond=0)
    day_end = day_start + timedelta(days=1)

    events = jsonl_read_all(EVENTS_FILE)
    subscribers = jsonl_read_latest(SUBSCRIBERS_FILE)
    sequences = jsonl_read_latest(SEQUENCE_FILE)
    unsubscribes = jsonl_read_latest(UNSUBSCRIBES_FILE)

    # Filter events on this date
    day_events = [
        e for e in events
        if day_start.isoformat() <= e.get("timestamp", "") < day_end.isoformat()
    ]

    # All-time events (for rates)
    all_captured = [e for e in events if e.get("event") == "captured"]
    all_sent = [e for e in events if e.get("event") == "sent"]
    all_opened = [e for e in events if e.get("event") == "opened"]
    all_clicked = [e for e in events if e.get("event") == "clicked"]

    def count(ev_list, event_name):
        return len([e for e in ev_list if e.get("event") == event_name])

    day_captured = count(day_events, "captured")
    day_sent = count(day_events, "sent")
    day_delivered = count(day_events, "delivered")
    day_opened = count(day_events, "opened")
    day_clicked = count(day_events, "clicked")
    day_unsubscribed = count(day_events, "unsubscribed")
    day_failed = count(day_events, "failed")
    day_perm_failed = count(day_events, "permanent_failure")

    # Open/click rates
    daily_open_rate = round(day_opened / day_sent * 100, 1) if day_sent else 0.0
    daily_click_rate = round(day_clicked / day_sent * 100, 1) if day_sent else 0.0
    all_time_open_rate = round(len(all_opened) / len(all_sent) * 100, 1) if all_sent else 0.0
    all_time_click_rate = round(len(all_clicked) / len(all_sent) * 100, 1) if all_sent else 0.0

    # Sequence progress
    seq_lead = sum(1 for s in sequences.values() if s.get("leadMagnetSent"))
    seq_welcome = sum(1 for s in sequences.values() if s.get("welcomeSent"))
    seq_nurture = sum(1 for s in sequences.values() if s.get("nurtureSent"))
    seq_sales = sum(1 for s in sequences.values() if s.get("salesSent"))
    seq_failed = sum(1 for s in sequences.values() if s.get("failedAttempts", 0) >= 3)

    report = {
        "date": date.strftime("%Y-%m-%d"),
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "totals": {
            "totalSubscribers": len(subscribers),
            "activeSubscribers": len([s for s in subscribers.values() if s.get("status") == "active"]),
            "unsubscribed": len(unsubscribes),
            "totalCaptured": len(all_captured),
            "totalEmailsSent": len(all_sent),
        },
        "daily": {
            "newLeads": day_captured,
            "emailsSent": day_sent,
            "emailsDelivered": day_delivered,
            "emailsOpened": day_opened,
            "linksClicked": day_clicked,
            "unsubscribes": day_unsubscribed,
            "failed": day_failed,
            "permanentFailures": day_perm_failed,
        },
        "rates": {
            "dailyOpenRate": f"{daily_open_rate}%",
            "dailyClickRate": f"{daily_click_rate}%",
            "allTimeOpenRate": f"{all_time_open_rate}%",
            "allTimeClickRate": f"{all_time_click_rate}%",
        },
        "sequenceProgress": {
            "leadMagnetSent": seq_lead,
            "welcomeSent": seq_welcome,
            "nurtureSent": seq_nurture,
            "salesSent": seq_sales,
            "failedSequences": seq_failed,
        },
        "failedEmails": [],
    }

    # Collect detailed failed email info
    for email, seq in sorted(sequences.items(), key=lambda x: x[1].get("failedAttempts", 0), reverse=True):
        if seq.get("failedAttempts", 0) > 0:
            report["failedEmails"].append({
                "email": email,
                "attempts": seq["failedAttempts"],
                "stage": seq.get("stage", "unknown"),
                "lastAttemptAt": seq.get("lastAttemptAt", ""),
                "nextRetryAt": seq.get("nextRetryAt", ""),
            })

    return report


def _normalize_report(report: dict) -> dict:
    """Normalize report to common structure for HTML generation."""
    r = dict(report)

    # email_lib generates "today", historical _compute_report generates "daily"
    if "today" in r and "daily" not in r:
        r["daily"] = r["today"]
    elif "daily" in r and "today" not in r:
        r["today"] = r["daily"]

    # Normalize rates: email_lib uses openRate/clickRate, historical uses dailyOpenRate/dailyClickRate
    r.setdefault("rates", {})
    if "openRate" in r["rates"] and "dailyOpenRate" not in r["rates"]:
        r["rates"]["dailyOpenRate"] = f'{r["rates"]["openRate"]}%'
        r["rates"]["dailyClickRate"] = f'{r["rates"].get("clickRate", 0)}%'
        r["rates"]["allTimeOpenRate"] = f'{r["rates"]["openRate"]}%'
        r["rates"]["allTimeClickRate"] = f'{r["rates"].get("clickRate", 0)}%'
    if "dailyOpenRate" in r["rates"] and "openRate" not in r["rates"]:
        r["rates"]["openRate"] = float(r["rates"]["dailyOpenRate"].rstrip("%"))
        r["rates"]["clickRate"] = float(r["rates"]["dailyClickRate"].rstrip("%"))

    # Normalize sequences
    if "sequenceProgress" not in r and "sequences" in r:
        r["sequenceProgress"] = {
            "leadMagnetSent": r["sequences"].get("leadMagnetSent", 0),
            "welcomeSent": r["sequences"].get("welcomeSent", 0),
            "nurtureSent": r["sequences"].get("nurtureSent", 0),
            "salesSent": r["sequences"].get("salesSent", 0),
            "failedSequences": r["sequences"].get("failedEmails", 0),
        }
    elif "sequenceProgress" not in r:
        r["sequenceProgress"] = {"leadMagnetSent": 0, "welcomeSent": 0, "nurtureSent": 0, "salesSent": 0, "failedSequences": 0}

    if "failedEmails" not in r:
        r["failedEmails"] = []

    # Ensure all totals keys present
    if "totalEmailsSent" not in r.get("totals", {}):
        # Compute from events
        events = jsonl_read_all(EVENTS_FILE)
        r["totals"]["totalEmailsSent"] = len([e for e in events if e.get("event") == "sent"])
        r["totals"]["totalCaptured"] = len([e for e in events if e.get("event") == "captured"])

    return r


def generate_html_report(report: dict) -> str:
    """Generate an HTML version of the report for easy viewing."""
    rpt = _normalize_report(report)
    d = rpt["daily"]
    r = rpt["rates"]
    s = rpt["sequenceProgress"]

    failed_rows = ""
    for f in rpt.get("failedEmails", []):
        failed_rows += f"""
            <tr>
                <td style="padding:6px 12px;border-bottom:1px solid #eee;font-size:13px;">{f['email']}</td>
                <td style="padding:6px 12px;border-bottom:1px solid #eee;font-size:13px;">{f['stage']}</td>
                <td style="padding:6px 12px;border-bottom:1px solid #eee;font-size:13px;color:{'red' if f['attempts'] >= 3 else 'orange'};">{f['attempts']}/3</td>
                <td style="padding:6px 12px;border-bottom:1px solid #eee;font-size:13px;">{f.get('nextRetryAt','')[:19] or 'Done'}</td>
            </tr>"""

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<title>Email Performance Report — {report['date']}</title>
<style>
  body {{ font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif; background:#f8fafc; padding:24px; color:#1e293b; }}
  .container {{ max-width:800px; margin:0 auto; }}
  h1 {{ font-size:24px; margin:0 0 4px; }}
  .subtitle {{ color:#64748b; font-size:14px; margin-bottom:20px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(160px,1fr)); gap:12px; margin-bottom:24px; }}
  .card {{ background:#fff; border-radius:8px; padding:16px; text-align:center; box-shadow:0 1px 4px rgba(0,0,0,.06); }}
  .card .num {{ font-size:28px;font-weight:700;color:#6366f1; }}
  .card .label {{ font-size:12px;color:#94a3b8;margin-top:2px; }}
  .section {{ background:#fff; border-radius:8px; padding:16px; margin-bottom:16px; box-shadow:0 1px 4px rgba(0,0,0,.06); }}
  .section h2 {{ font-size:16px;font-weight:600;margin:0 0 12px;padding-bottom:8px;border-bottom:2px solid #6366f1; }}
  table {{ width:100%; border-collapse:collapse; }}
  th {{ text-align:left;padding:6px 12px;font-size:12px;color:#94a3b8;text-transform:uppercase;letter-spacing:0.5px;border-bottom:2px solid #e2e8f0; }}
  td {{ padding:6px 12px;border-bottom:1px solid #f1f5f9;font-size:14px; }}
  .good {{ color:#22c55e; }}
  .warn {{ color:#f59e0b; }}
  .bad {{ color:#ef4444; }}
</style></head><body>
<div class="container">
<h1>📊 Email Performance Report</h1>
<p class="subtitle">Date: {report['date']} · Generated: {report['generatedAt'][:19]} UTC</p>

<div class="grid">
  <div class="card"><div class="num">{report['totals']['totalSubscribers']}</div><div class="label">Total Subscribers</div></div>
  <div class="card"><div class="num">{report['totals']['activeSubscribers']}</div><div class="label">Active</div></div>
  <div class="card"><div class="num">{report['totals']['unsubscribed']}</div><div class="label">Unsubscribed</div></div>
  <div class="card"><div class="num">{report['totals']['totalEmailsSent']}</div><div class="label">Emails Sent</div></div>
</div>

<div class="section">
  <h2>Today's Activity</h2>
  <div class="grid">
    <div class="card"><div class="num">{d['newLeads']}</div><div class="label">New Leads</div></div>
    <div class="card"><div class="num">{d['emailsSent']}</div><div class="label">Emails Sent</div></div>
    <div class="card"><div class="num">{d['emailsOpened']}</div><div class="label">Opened</div></div>
    <div class="card"><div class="num">{d['linksClicked']}</div><div class="label">Clicked</div></div>
    <div class="card"><div class="num">{d['unsubscribes']}</div><div class="label">Unsubscribes</div></div>
    <div class="card"><div class="num">{d['failed']}</div><div class="label">Failed</div></div>
  </div>
</div>

<div class="section">
  <h2>Rates</h2>
  <div class="grid">
    <div class="card"><div class="num">{r['dailyOpenRate']}</div><div class="label">Daily Open Rate</div></div>
    <div class="card"><div class="num">{r['dailyClickRate']}</div><div class="label">Daily Click Rate</div></div>
    <div class="card"><div class="num">{r['allTimeOpenRate']}</div><div class="label">All-Time Open Rate</div></div>
    <div class="card"><div class="num">{r['allTimeClickRate']}</div><div class="label">All-Time Click Rate</div></div>
  </div>
</div>

<div class="section">
  <h2>Sequence Progress</h2>
  <table>
    <tr><th>Stage</th><th>Sent</th></tr>
    <tr><td>Lead Magnet</td><td>{s['leadMagnetSent']}</td></tr>
    <tr><td>Welcome</td><td>{s['welcomeSent']}</td></tr>
    <tr><td>Nurture</td><td>{s['nurtureSent']}</td></tr>
    <tr><td>Sales</td><td>{s['salesSent']}</td></tr>
    <tr><td>Failed</td><td style="color:{'#ef4444' if s['failedSequences'] > 0 else '#22c55e'}">{s['failedSequences']}</td></tr>
  </table>
</div>

{f'''
<div class="section">
  <h2>Failed Emails</h2>
  <table>
    <tr><th>Email</th><th>Stage</th><th>Attempts</th><th>Next Retry</th></tr>
    {failed_rows}
  </table>
</div>''' if rpt['failedEmails'] else ''}

<p style="text-align:center;color:#94a3b8;font-size:12px;margin-top:32px;">Generated by Business-OS Revenue Email System</p>
</div></body></html>"""


def main():
    ensure_dirs()
    args = sys.argv[1:]
    date_arg = None
    output_html = "--html" in args

    for i, a in enumerate(args):
        if a == "--date" and i + 1 < len(args):
            date_arg = args[i + 1]

    if date_arg:
        report = get_historical_report(date_arg)
    else:
        report = generate_daily_report()

    # Normalize for consistent downstream use
    report = _normalize_report(report)

    # Save JSON
    json_path = REPORTS_DIR / f"daily-{report['date']}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"✓ JSON report saved: {json_path}")

    # Save latest copy
    latest_path = REPORTS_DIR / "latest.json"
    with open(latest_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # Print summary
    d = report["today"]
    print(f"  Report for {report['date']}")
    print(f"  Subscribers: {report['totals']['totalSubscribers']} total, {report['totals']['activeSubscribers']} active")
    print(f"  Today: +{d['newLeads']} leads, {d['emailsSent']} sent, {d['emailsOpened']} opened, {d['linksClicked']} clicked")
    print(f"  Failed: {d['failed']} today")
    print(f"  Open rate: {report['rates']['openRate']}%")

    # Generate HTML report if requested
    if output_html:
        html = generate_html_report(report)
        html_path = REPORTS_DIR / f"daily-{report['date']}.html"
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html)
        print(f"✓ HTML report saved: {html_path}")


if __name__ == "__main__":
    main()
