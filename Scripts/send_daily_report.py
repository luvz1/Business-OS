"""Send daily executive report via Resend email."""
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

REPORTS_DIR = Path(r"C:\Users\tnduk\Business-OS\Businesses\Digital-Products-Business\reports")
BUSINESS_DIR = Path(r"C:\Users\tnduk\Business-OS\Businesses\Digital-Products-Business")
ROOT = Path(r"C:\Users\tnduk\Business-OS")

RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
SENDER = os.getenv("SENDER_EMAIL_ADDRESS", "hello@blueprintstudios.site")
RECIPIENT = "luvzb86@gmail.com"

def get_revenue_data():
    """Read revenue tracker if exists."""
    tracker = BUSINESS_DIR / "revenue-tracker.json"
    if tracker.exists():
        try:
            return json.loads(tracker.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"total_revenue": 0.0, "total_sales": 0, "today_revenue": 0.0, "today_sales": 0}

def get_post_log():
    """Count posts published today."""
    log_file = ROOT / "Businesses" / "Digital-Products-Business" / "automation-log.json"
    today = datetime.now().strftime("%Y-%m-%d")
    if log_file.exists():
        try:
            data = json.loads(log_file.read_text(encoding="utf-8"))
            today_posts = [e for e in data.get("entries", []) if e.get("timestamp", "").startswith(today)]
            platforms = {}
            for p in today_posts:
                plat = p.get("platform", "unknown")
                platforms[plat] = platforms.get(plat, 0) + 1
            return len(today_posts), platforms
        except Exception:
            pass
    return 0, {}

def get_competitor_insights():
    """Read latest research for competitor insights."""
    research_dir = BUSINESS_DIR / "research"
    insights = []
    if research_dir.exists():
        for f in sorted(research_dir.glob("*.md"), reverse=True)[:1]:
            content = f.read_text(encoding="utf-8")
            for line in content.split("\n"):
                if "competitor" in line.lower() or "trend" in line.lower():
                    insights.append(line.strip())
    return insights[:5] if insights else ["No competitor data collected yet"]

def get_today_target():
    """Check progress on $500/7-day challenge."""
    today = datetime.now()
    day_of_challenge = min((today - datetime(2026, 6, 18)).days + 1, 7)
    day_of_challenge = max(day_of_challenge, 1)
    daily_target = 500 / 7
    cumulative_target = daily_target * day_of_challenge
    return day_of_challenge, daily_target, cumulative_target

def build_html_report():
    """Build HTML email report."""
    revenue = get_revenue_data()
    total_posts, platform_counts = get_post_log()
    day_num, daily_target, cum_target = get_today_target()
    insights = get_competitor_insights()

    today = datetime.now().strftime("%B %d, %Y")
    today_short = datetime.now().strftime("%Y-%m-%d")

    # Platform status
    platform_rows = ""
    platforms = [
        ("TikTok", "thecalmmindz", "Connected"),
        ("Instagram", "dcalmmind", "Connected"),
        ("Pinterest", "thecalmmindz", "Connected"),
        ("Bluesky", "calmmindz.bsky.social", "Connected"),
        ("Quora", "Calmmind", "Connected"),
        ("Reddit", "blueprintcalmmind", "Connected"),
        ("Medium", "calmmind540@gmail.com", "Needs Login"),
        ("Facebook", "Pending", "Not Created"),
    ]
    status_icon = {"Connected": "✅", "Needs Login": "🟡", "Not Created": "🔴"}
    for name, handle, status in platforms:
        posts = platform_counts.get(name.lower(), 0)
        icon = status_icon.get(status, "❌")
        platform_rows += f"""
        <tr>
            <td style="padding:6px 10px;border-bottom:1px solid #e5e7eb;">{icon} {name}</td>
            <td style="padding:6px 10px;border-bottom:1px solid #e5e7eb;color:#6b7280;">{handle}</td>
            <td style="padding:6px 10px;border-bottom:1px solid #e5e7eb;"><span style="color:{'#10b981' if status=='Connected' else '#f59e0b' if status=='Needs Login' else '#ef4444'}">{status}</span></td>
            <td style="padding:6px 10px;border-bottom:1px solid #e5e7eb;text-align:center;">{posts}</td>
        </tr>"""

    # Insight bullets
    insight_items = "".join(f"<li>{i}</li>" for i in insights)

    # Challenge progress
    revenue_color = "#10b981" if revenue["today_revenue"] > 0 else "#ef4444"
    progress_pct = min((revenue["total_revenue"] / cum_target * 100) if cum_target > 0 else 0, 100)

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#f9fafb;margin:0;padding:0;">
<table width="100%" cellpadding="0" cellspacing="0"><tr><td align="center" style="padding:20px;">
<table width="600" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,0.1);">

<!-- Header -->
<tr><td style="background:linear-gradient(135deg,#0a1426,#1a2a4a);padding:30px;text-align:center;">
<h1 style="color:#10b981;margin:0;font-size:24px;">The Calm Mind Daily Report</h1>
<p style="color:#9ca3af;margin:8px 0 0 0;font-size:14px;">{today}</p>
</td></tr>

<!-- Revenue Card -->
<tr><td style="padding:20px;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:{'#ecfdf5' if revenue['today_revenue']>0 else '#fef2f2'};border-radius:8px;padding:15px;">
<tr>
<td width="50%" style="text-align:center;padding:10px;">
<p style="margin:0;color:#6b7280;font-size:12px;text-transform:uppercase;">Today's Revenue</p>
<p style="margin:4px 0 0 0;font-size:28px;font-weight:bold;color:{revenue_color};">${revenue['today_revenue']:.2f}</p>
</td>
<td width="50%" style="text-align:center;padding:10px;">
<p style="margin:0;color:#6b7280;font-size:12px;text-transform:uppercase;">Total Sales</p>
<p style="margin:4px 0 0 0;font-size:28px;font-weight:bold;color:#374151;">{revenue['total_sales']}</p>
</td>
</tr>
</table>
</td></tr>

<!-- 7-Day Challenge -->
<tr><td style="padding:0 20px 10px 20px;">
<h2 style="font-size:16px;color:#374151;margin:0 0 10px 0;">🎯 7-Day Challenge Progress</h2>
<table width="100%" cellpadding="0" cellspacing="0">
<tr><td style="background:#e5e7eb;border-radius:6px;height:10px;overflow:hidden;">
<div style="width:{progress_pct:.0f}%;height:100%;background:linear-gradient(90deg,#10b981,#059669);border-radius:6px;"></div>
</td></tr>
</table>
<p style="font-size:12px;color:#6b7280;margin:6px 0 0 0;">Day {day_num}/7: Target ${cum_target:.0f} | Current: ${revenue['total_revenue']:.2f} | Daily target: ${daily_target:.0f}/day</p>
</td></tr>

<!-- Content Published -->
<tr><td style="padding:10px 20px;">
<h2 style="font-size:16px;color:#374151;margin:0 0 10px 0;">📤 Content Published Today</h2>
<p style="font-size:24px;font-weight:bold;color:#10b981;margin:0;">{total_posts}</p>
<p style="font-size:12px;color:#6b7280;margin:2px 0 0 0;">posts across all platforms</p>
</td></tr>

<!-- Platform Status -->
<tr><td style="padding:10px 20px;">
<h2 style="font-size:16px;color:#374151;margin:0 0 10px 0;">📊 Platform Status</h2>
<table width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #e5e7eb;border-radius:6px;font-size:13px;">
<thead>
<tr style="background:#f9fafb;">
<th style="padding:8px 10px;text-align:left;border-bottom:1px solid #e5e7eb;">Platform</th>
<th style="padding:8px 10px;text-align:left;border-bottom:1px solid #e5e7eb;">Account</th>
<th style="padding:8px 10px;text-align:left;border-bottom:1px solid #e5e7eb;">Status</th>
<th style="padding:8px 10px;text-align:center;border-bottom:1px solid #e5e7eb;">Posts</th>
</tr>
</thead>
<tbody>
{platform_rows}
</tbody>
</table>
</td></tr>

<!-- Competitor Insights -->
<tr><td style="padding:10px 20px;">
<h2 style="font-size:16px;color:#374151;margin:0 0 10px 0;">🔍 Market Intelligence</h2>
<ul style="margin:0;padding-left:20px;">
{insight_items}
</ul>
</td></tr>

<!-- Action Items -->
<tr><td style="padding:20px;">
<h2 style="font-size:16px;color:#374151;margin:0 0 10px 0;">⚡ Priority Actions Today</h2>
<table width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #e5e7eb;border-radius:6px;font-size:13px;">
<tr><td style="padding:10px;border-bottom:1px solid #e5e7eb;">
<p style="margin:0;color:#ef4444;font-weight:bold;">🔴 Critical</p>
{'' if revenue['total_sales']>0 else '<p style="margin:4px 0 0 0;">No sales yet - check Gumroad page optimization</p>'}
<p style="margin:4px 0 0 0;">Post today's content to all connected platforms</p>
</td></tr>
<tr><td style="padding:10px;border-bottom:1px solid #e5e7eb;">
<p style="margin:0;color:#f59e0b;font-weight:bold;">🟡 Important</p>
<p style="margin:4px 0 0 0;">Review competitor content strategies for improvements</p>
</td></tr>
<tr><td style="padding:10px;">
<p style="margin:0;color:#10b981;font-weight:bold;">🟢 Good To Do</p>
<p style="margin:4px 0 0 0;">Generate next day's content batch for today</p>
</td></tr>
</table>
</td></tr>

<!-- Footer -->
<tr><td style="background:#f9fafb;padding:20px;text-align:center;border-top:1px solid #e5e7eb;">
<p style="font-size:11px;color:#9ca3af;margin:0;">Generated by Business-OS · The Calm Mind Blueprint</p>
<p style="font-size:11px;color:#9ca3af;margin:4px 0 0 0;">Powered by Resend + Claude Code</p>
</td></tr>

</table>
</td></tr></table>
</body>
</html>"""

def send_report():
    """Build and send the daily report via Resend MCP."""
    html = build_html_report()
    today = datetime.now().strftime("%Y-%m-%d")

    # Call Resend API directly
    import requests
    resp = requests.post(
        "https://api.resend.com/emails",
        headers={
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "from": f"Business-OS Daily Report <{SENDER}>",
            "to": [RECIPIENT],
            "reply_to": ["calmmind540@gmail.com"],
            "subject": f"📊 The Calm Mind Daily Report - {today}",
            "html": html,
        },
    )

    if resp.status_code == 200:
        print(f"✅ Daily report sent to {RECIPIENT}")
        print(f"   Subject: The Calm Mind Daily Report - {today}")
        return True
    else:
        print(f"❌ Failed to send: {resp.status_code} - {resp.text}")
        return False


def save_local_report():
    """Also save the report locally."""
    today = datetime.now().strftime("%Y-%m-%d")
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    path = REPORTS_DIR / f"email-report-{today}.html"
    html = build_html_report()
    path.write_text(html, encoding="utf-8")
    print(f"   Local copy: {path}")
    return path


if __name__ == "__main__":
    print("=" * 50)
    print("  BUSINESS-OS DAILY REPORT")
    print("=" * 50)

    path = save_local_report()
    sent = send_report()

    print("-" * 50)
    if sent:
        print("  ✅ Report delivered to calmmind540@gmail.com")
    else:
        print("  ⚠️ Report saved locally. Email failed.")
    print(f"  📁 Local: {path}")
    print("=" * 50)
