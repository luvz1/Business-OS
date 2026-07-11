#!/usr/bin/env python3
"""
email_lib.py — Core library for the Revenue Email System.

Provides:
- JSONL database operations (read/write subscribers, events, sequences)
- Resend email client with full event logging
- Email template builder
- Retry/backoff logic
- Netlify Blob bridge (sync subscribers from Netlify)
"""

import json
import os
import time
import csv
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Optional

# ──────────────────────────────────────────────
# PATHS
# ──────────────────────────────────────────────

REPO_ROOT = Path(__file__).resolve().parent.parent
LEADS_DIR = REPO_ROOT / "Businesses" / "Digital-Products-Business" / "Leads"
REPORTS_DIR = REPO_ROOT / "Reports" / "email-performance"
ENV_FILE = REPO_ROOT / ".env"

SUBSCRIBERS_FILE = LEADS_DIR / "subscribers.jsonl"
EVENTS_FILE = LEADS_DIR / "email-events.jsonl"
SEQUENCE_FILE = LEADS_DIR / "sequence-status.jsonl"
UNSUBSCRIBES_FILE = LEADS_DIR / "unsubscribes.jsonl"
SUBSCRIBERS_CSV = LEADS_DIR / "subscribers.csv"

# ──────────────────────────────────────────────
# CONFIG — load from .env, fallback to defaults
# ──────────────────────────────────────────────

def load_env():
    """Load .env file into os.environ."""
    if ENV_FILE.exists():
        for line in ENV_FILE.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, val = line.partition("=")
            os.environ.setdefault(key.strip(), val.strip())


load_env()

RESEND_API_KEY = os.environ.get("RESEND_API_KEY", "re_TuSYcn62_7Fn9jW5FQ2bDuUYVMaRgW2oM")
SENDER_FROM = os.environ.get("SENDER_EMAIL_ADDRESS", "hello@blueprintstudios.site")
SENDER_NAME = os.environ.get("SENDER_NAME", "Calm Mind Blueprint")
SITE_URL = os.environ.get("SITE_URL", "https://blueprintstudios.site")
PDF_URL = f"{SITE_URL}/7-day-anxiety-relief-quick-start-guide.pdf"
GUMROAD_URL = "https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint"
NETLIFY_SITE_ID = os.environ.get("NETLIFY_SITE_ID", "9b4fc983-7d8e-4f82-9b52-6e2448195000")
NETLIFY_PAT = os.environ.get("NETLIFY_PAT", "")

# Auto-detect Netlify CLI token from local config (so Blob sync works without manual PAT setup)
_NETLIFY_CONFIG = Path(os.environ.get("APPDATA", "")) / "netlify" / "Config" / "config.json"
NETLIFY_CLI_TOKEN = os.environ.get("NETLIFY_CLI_TOKEN", "")
if not NETLIFY_CLI_TOKEN and _NETLIFY_CONFIG.exists():
    try:
        cfg = json.loads(_NETLIFY_CONFIG.read_text(encoding="utf-8"))
        users = cfg.get("users", {})
        for uid, u in users.items():
            token = u.get("auth", {}).get("token", "")
            if token:
                NETLIFY_CLI_TOKEN = token
                break
    except Exception:
        pass

# ──────────────────────────────────────────────
# SEQUENCE CONFIG
# ──────────────────────────────────────────────

SEQUENCE = [
    {
        "name": "lead_magnet",
        "label": "Lead Magnet Delivery",
        "delay_hours": 0,
        "subject": "Your 7-Day Anxiety Relief Guide — Download Now",
    },
    {
        "name": "welcome",
        "label": "Welcome Email",
        "delay_hours": 24,
        "subject": "Quick tip — make your first week count",
    },
    {
        "name": "nurture",
        "label": "Nurture Email",
        "delay_hours": 72,
        "subject": "The neuroscience behind what you're feeling",
    },
    {
        "name": "sales",
        "label": "Sales Email",
        "delay_hours": 168,
        "subject": "One week of calm — what's next?",
    },
]

# ──────────────────────────────────────────────
# JSONL DATABASE
# ──────────────────────────────────────────────

def jsonl_append(filepath: Path, record: dict):
    """Append one JSON line to a JSONL file."""
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "a", encoding="utf-8") as f:
        f.write(json.dumps(record, default=str) + "\n")


def jsonl_read_all(filepath: Path) -> list[dict]:
    """Read all lines from a JSONL file."""
    if not filepath.exists():
        return []
    records = []
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    records.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return records


def jsonl_read_latest(filepath: Path, key_field: str = "email") -> dict:
    """Read the latest record per unique key from a JSONL file."""
    records = jsonl_read_all(filepath)
    latest = {}
    for r in records:
        if isinstance(r, dict):
            key = r.get(key_field)
            if key:
                latest[key] = r
    return latest


def jsonl_write_latest(filepath: Path, record: dict, key_field: str = "email"):
    """Append a new record and rebuild the file with only the latest per key."""
    jsonl_append(filepath, record)
    merge_latest(filepath, key_field)


def merge_latest(filepath: Path, key_field: str = "email"):
    """Rewrite JSONL file keeping only the latest record per key."""
    latest = jsonl_read_latest(filepath, key_field)
    filepath.parent.mkdir(parents=True, exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        for key in sorted(latest.keys(), key=lambda k: latest[k].get("timestamp", "")):
            f.write(json.dumps(latest[key], default=str) + "\n")


# ──────────────────────────────────────────────
# SUBSCRIBER OPERATIONS
# ──────────────────────────────────────────────

def add_subscriber(email: str, source: str = "landing-page", first_name: str = ""):
    """Store a new subscriber in the database."""
    now = datetime.now(timezone.utc).isoformat()
    subscriber = {
        "email": email,
        "firstName": first_name or email.split("@")[0],
        "source": source,
        "capturedAt": now,
        "status": "active",
        "sequenceStarted": False,
    }
    jsonl_append(SUBSCRIBERS_FILE, subscriber)

    # Also log event
    log_event(email, "captured", {"source": source})

    # Update CSV
    _append_csv(subscriber)

    return subscriber


def _append_csv(record: dict):
    """Append a subscriber to the CSV export."""
    fieldnames = ["email", "firstName", "source", "capturedAt", "status", "sequenceStarted"]
    file_exists = SUBSCRIBERS_CSV.exists()
    with open(SUBSCRIBERS_CSV, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({k: record.get(k, "") for k in fieldnames})


def get_subscriber(email: str) -> Optional[dict]:
    """Get a subscriber by email."""
    subscribers = jsonl_read_latest(SUBSCRIBERS_FILE)
    return subscribers.get(email)


def is_unsubscribed(email: str) -> bool:
    """Check if an email is unsubscribed."""
    unsubs = jsonl_read_latest(UNSUBSCRIBES_FILE)
    return email in unsubs


def unsubscribe(email: str, reason: str = "manual"):
    """Unsubscribe an email."""
    now = datetime.now(timezone.utc).isoformat()
    record = {"email": email, "reason": reason, "unsubscribedAt": now, "timestamp": now}
    jsonl_append(UNSUBSCRIBES_FILE, record)

    # Mark subscriber as unsubscribed
    sub = get_subscriber(email)
    if sub:
        sub["status"] = "unsubscribed"
        jsonl_write_latest(SUBSCRIBERS_FILE, sub)

    log_event(email, "unsubscribed", {"reason": reason})


# ──────────────────────────────────────────────
# EVENT LOGGING
# ──────────────────────────────────────────────

def log_event(email: str, event: str, details: dict = None):
    """Log an email event permanently."""
    now = datetime.now(timezone.utc).isoformat()
    record = {
        "email": email,
        "event": event,
        "details": details or {},
        "timestamp": now,
    }
    jsonl_append(EVENTS_FILE, record)


# ──────────────────────────────────────────────
# SEQUENCE STATUS
# ──────────────────────────────────────────────

def get_sequence_status(email: str) -> dict:
    """Get the current sequence status for a subscriber."""
    statuses = jsonl_read_latest(SEQUENCE_FILE)
    return statuses.get(email, {
        "email": email,
        "stage": None,
        "leadMagnetSent": False,
        "welcomeSent": False,
        "nurtureSent": False,
        "salesSent": False,
        "failedAttempts": 0,
        "lastAttemptAt": None,
        "nextRetryAt": None,
    })


def update_sequence_status(email: str, updates: dict):
    """Update the sequence status for a subscriber."""
    current = get_sequence_status(email)
    current.update(updates)
    current["email"] = email
    current["updatedAt"] = datetime.now(timezone.utc).isoformat()
    jsonl_write_latest(SEQUENCE_FILE, current)


# ──────────────────────────────────────────────
# RESEND EMAIL CLIENT
# ──────────────────────────────────────────────

def send_email(to: str, subject: str, html: str) -> dict:
    """
    Send an email via Resend API.
    Returns {"sent": True, "id": "..."} on success.
    Returns {"sent": False, "error": "..."} on failure.
    """
    payload = json.dumps({
        "from": f"{SENDER_NAME} <{SENDER_FROM}>",
        "to": [to],
        "subject": subject,
        "html": html,
    })

    try:
        import requests as req_lib

        resp = req_lib.post(
            "https://api.resend.com/emails",
            data=payload.encode("utf-8"),
            headers={
                "Authorization": f"Bearer {RESEND_API_KEY}",
                "Content-Type": "application/json",
            },
            timeout=30,
        )

        if resp.status_code == 200:
            data = resp.json()
            return {"sent": True, "id": data.get("id", "unknown")}
        else:
            try:
                error_data = resp.json()
                error_msg = error_data.get("message", error_data.get("error", resp.text))
            except Exception:
                error_msg = resp.text
            return {"sent": False, "error": error_msg, "status_code": resp.status_code}

    except ImportError:
        # Fallback: use http.client if requests not available
        import http.client
        import json as _json

        conn = http.client.HTTPSConnection("api.resend.com", timeout=30)
        try:
            conn.request(
                "POST",
                "/emails",
                body=payload.encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {RESEND_API_KEY}",
                    "Content-Type": "application/json",
                },
            )
            resp = conn.getresponse()
            body = resp.read().decode("utf-8", errors="replace")
            if resp.status == 200:
                data = _json.loads(body)
                return {"sent": True, "id": data.get("id", "unknown")}
            else:
                try:
                    error_data = _json.loads(body)
                    error_msg = error_data.get("message", error_data.get("error", body))
                except Exception:
                    error_msg = body
                return {"sent": False, "error": error_msg, "status_code": resp.status}
        finally:
            conn.close()

    except Exception as e:
        return {"sent": False, "error": str(e)}


# ──────────────────────────────────────────────
# EMAIL TEMPLATES
# ──────────────────────────────────────────────

def _tracking_pixel(email: str, event: str = "opened") -> str:
    """Generate a tracking pixel URL."""
    return f"{SITE_URL}/.netlify/functions/track-event?email={email}&event={event}"


def _unsubscribe_url(email: str) -> str:
    """Generate an unsubscribe URL."""
    return f"{SITE_URL}/.netlify/functions/track-event?email={email}&event=unsubscribe"


def _wrap_template(email: str, first_name: str, body_html: str, subject: str = "") -> str:
    """Wrap email body HTML with standard header, footer, tracking."""
    tracking_pixel = _tracking_pixel(email, "opened")
    unsub_url = _unsubscribe_url(email)

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body style="font-family:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#F7F5F0;padding:24px;margin:0;">
<table width="100%" cellpadding="0" cellspacing="0"><tr><td align="center">
<table width="560" cellpadding="0" cellspacing="0" style="background:#ffffff;border-radius:12px;overflow:hidden;box-shadow:0 2px 12px rgba(45,42,38,.08);">
{body_html}
<tr><td style="background:#e8e4de;padding:16px 24px;text-align:center;font-size:12px;color:#8CBEB2;">
Blueprint Studios &bull; blueprintstudios.gumroad.com<br>
<a href="{unsub_url}" style="color:#4A9E8E;text-decoration:underline;">Unsubscribe</a>
</td></tr></table>
<img src="{tracking_pixel}" width="1" height="1" alt="" style="display:none;">
</td></tr></table>
</body>
</html>"""


def build_lead_magnet_email(email: str, first_name: str) -> tuple:
    """Build lead magnet delivery email. Returns (subject, html)."""
    unsub_url = _unsubscribe_url(email)
    body = f"""
<tr><td style="background:linear-gradient(135deg,#2D2A26,#4A9E8E);padding:32px 24px;text-align:center;">
<h1 style="color:#fff;font-size:22px;margin:0;font-weight:700;">Your 7-Day Anxiety Relief Guide</h1>
<p style="color:rgba(255,255,255,.85);font-size:14px;margin:8px 0 0;">Is on its way!</p>
</td></tr>
<tr><td style="padding:32px 24px;">
<p style="font-size:16px;color:#2D2A26;line-height:1.6;">Hi {first_name},</p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">Here's your <strong>instant download link</strong> for the <strong>7-Day Anxiety Relief Quick-Start Guide</strong>:</p>
<table cellpadding="0" cellspacing="0" style="margin:24px auto;">
<tr><td style="background:linear-gradient(135deg,#E8A87C,#D98A7A);border-radius:8px;">
<a href="{PDF_URL}" style="display:block;padding:14px 32px;color:#fff;text-decoration:none;font-size:16px;font-weight:600;">📥 Download Your Free Guide (PDF)</a>
</td></tr></table>
<hr style="border:none;border-top:1px solid #e8e4de;margin:24px 0;">
<p style="font-size:14px;color:#4a4a4a;"><strong>What's inside:</strong></p>
<ul style="font-size:14px;color:#4a4a4a;line-height:1.7;padding-left:20px;">
<li>Day 1: 5-4-3-2-1 Grounding — 2-minute panic reset</li>
<li>Day 2: Physiological Sigh — 10-second nervous system reset</li>
<li>Day 3: The Thought Record — CBT for racing thoughts</li>
<li>Day 4: Box Breathing — Navy SEAL calm under pressure</li>
<li>Day 5: The Worry Window — contain anxiety to 15min/day</li>
<li>Day 6: 7-Part Sleep Protocol — finally quiet your mind at night</li>
<li>Day 7: Review & Next Steps — build your personalized toolkit</li>
</ul>
<hr style="border:none;border-top:1px solid #e8e4de;margin:24px 0;">
<p style="font-size:14px;color:#8CBEB2;text-align:center;">Want the full 21-step system?<br>
<a href="{GUMROAD_URL}" style="color:#4A9E8E;font-weight:600;">The Calm Mind Blueprint →</a></p>
</td></tr>"""
    subject = "Your 7-Day Anxiety Relief Guide — Download Now"
    return subject, _wrap_template(email, first_name, body, subject)


def build_welcome_email(email: str, first_name: str) -> tuple:
    """Build welcome email. Returns (subject, html)."""
    body = f"""
<tr><td style="padding:32px 24px;">
<p style="font-size:16px;color:#2D2A26;line-height:1.6;">Welcome back, {first_name}!</p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">How's the first week going? Here's a quick tip to make the most of your guide:</p>
<div style="background:#F7F5F0;border-left:3px solid #4A9E8E;padding:16px;margin:16px 0;border-radius:4px;">
<p style="font-size:14px;color:#2D2A26;margin:0;"><strong>Don't try to master every technique.</strong><br>
Pick ONE technique from the guide. Practice it for 3 days straight. Then add another. Consistency beats intensity.</p>
</div>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">Over the next week, I'll send you more tips to help you build your calm practice. By the end, you'll have a personalized system that works for <em>you</em>.</p>
<hr style="border:none;border-top:1px solid #e8e4de;margin:24px 0;">
<p style="font-size:14px;color:#8CBEB2;text-align:center;">If you want to jump ahead, here's the full program:<br>
<a href="{GUMROAD_URL}" style="color:#E8A87C;font-weight:600;">The Calm Mind Blueprint →</a></p>
</td></tr>"""
    subject = "Quick tip — make your first week count"
    return subject, _wrap_template(email, first_name, body, subject)


def build_nurture_email(email: str, first_name: str) -> tuple:
    """Build nurture email (Day 3). Returns (subject, html)."""
    body = f"""
<tr><td style="padding:32px 24px;">
<p style="font-size:16px;color:#2D2A26;line-height:1.6;">Hi {first_name},</p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">By now you've probably noticed something: the techniques work <em>in the moment</em>, but the real change happens between practices.</p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">Here's a powerful insight from neuroscience: <strong>every time you interrupt an anxiety spiral with a grounding technique, you weaken that neural pathway</strong>. Over time, the anxious response gets quieter and quieter.</p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">This is called <em>neuroplasticity</em>, and it's the science behind why The Calm Mind Blueprint works.</p>
<hr style="border:none;border-top:1px solid #e8e4de;margin:24px 0;">
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">The full blueprint contains 21 techniques — including 14 more advanced ones not in the free guide — plus a 21-day action plan that builds these skills progressively.</p>
<table cellpadding="0" cellspacing="0" style="margin:24px auto;">
<tr><td style="background:linear-gradient(135deg,#2D2A26,#4A9E8E);border-radius:8px;">
<a href="{GUMROAD_URL}" style="display:block;padding:14px 32px;color:#fff;text-decoration:none;font-size:16px;font-weight:600;">👉 Get The Calm Mind Blueprint</a>
</td></tr></table>
</td></tr>"""
    subject = "The neuroscience behind what you're feeling"
    return subject, _wrap_template(email, first_name, body, subject)


def build_sales_email(email: str, first_name: str) -> tuple:
    """Build sales email (Day 7). Returns (subject, html)."""
    body = f"""
<tr><td style="background:linear-gradient(135deg,#2D2A26,#4A9E8E);padding:32px 24px;text-align:center;">
<h1 style="color:#fff;font-size:20px;margin:0;font-weight:700;">One Week of Calm 🎉</h1>
</td></tr>
<tr><td style="padding:32px 24px;">
<p style="font-size:16px;color:#2D2A26;line-height:1.6;">Hi {first_name},</p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">You've had the free guide for a week now. How's it going?</p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">If you've been practicing even a few of the techniques, you've already experienced the core idea: <strong>anxiety is a pattern, and patterns can be rewired.</strong></p>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;">The free guide gives you 7 techniques. The Calm Mind Blueprint gives you the complete system — 21 techniques, a 21-day action plan, printable worksheets, and a personalized approach based on <em>your</em> anxiety type.</p>
<div style="background:#F7F5F0;border-radius:8px;padding:20px;margin:20px 0;">
<p style="font-size:14px;color:#2D2A26;margin:0 0 8px;font-weight:600;">What you get:</p>
<ul style="font-size:14px;color:#4a4a4a;line-height:1.7;padding-left:20px;margin:0;">
<li>325+ page PDF — phone, tablet, desktop ready</li>
<li>21 evidence-based techniques with full instructions</li>
<li>Printable worksheets & anxiety trackers</li>
<li>21-Day Launch Plan — step by step</li>
<li>Lifetime access + free updates</li>
</ul>
</div>
<p style="font-size:15px;color:#4a4a4a;line-height:1.7;text-align:center;">All for <strong>$25</strong> — less than the cost of takeout.</p>
<table cellpadding="0" cellspacing="0" style="margin:24px auto;">
<tr><td style="background:linear-gradient(135deg,#E8A87C,#D98A7A);border-radius:8px;">
<a href="{GUMROAD_URL}" style="display:block;padding:14px 32px;color:#fff;text-decoration:none;font-size:16px;font-weight:600;">👉 Get The Calm Mind Blueprint for $25</a>
</td></tr></table>
<p style="font-size:13px;color:#8CBEB2;text-align:center;">30-day money-back guarantee. No questions asked.</p>
</td></tr>"""
    subject = "One week of calm — what's next?"
    return subject, _wrap_template(email, first_name, body, subject)


def build_email_for_stage(stage_name: str, email: str, first_name: str) -> tuple:
    """Build email for a given sequence stage name. Returns (subject, html)."""
    builders = {
        "lead_magnet": build_lead_magnet_email,
        "welcome": build_welcome_email,
        "nurture": build_nurture_email,
        "sales": build_sales_email,
    }
    builder = builders.get(stage_name)
    if not builder:
        raise ValueError(f"Unknown stage: {stage_name}")
    return builder(email, first_name)


# ──────────────────────────────────────────────
# RETRY / BACKOFF
# ──────────────────────────────────────────────

RETRY_DELAYS = [
    ("15 minutes", timedelta(minutes=15)),
    ("1 hour", timedelta(hours=1)),
    ("24 hours", timedelta(hours=24)),
]


def should_retry(status: dict) -> Optional[timedelta]:
    """
    Given a sequence status dict, determine if a failed email should be retried.
    Returns the delay for the next retry attempt, or None if exhausted.
    """
    failed = status.get("failedAttempts", 0)
    last_attempt_str = status.get("lastAttemptAt")

    if failed <= 0 or failed > len(RETRY_DELAYS):
        return None  # Nothing to retry or exhausted

    if not last_attempt_str:
        return RETRY_DELAYS[failed - 1][1]

    last_attempt = datetime.fromisoformat(last_attempt_str)
    if last_attempt.tzinfo is None:
        last_attempt = last_attempt.replace(tzinfo=timezone.utc)

    now = datetime.now(timezone.utc)
    delay = RETRY_DELAYS[failed - 1][1]

    if now - last_attempt >= delay:
        return delay  # Time to retry
    else:
        return None  # Not yet


# ──────────────────────────────────────────────
# NETLIFY BLOB BRIDGE
# ──────────────────────────────────────────────

def _http_get(url: str, headers: dict = None, timeout: int = 30) -> dict:
    """HTTP GET that returns JSON, follows redirects."""
    import urllib.request
    req = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read().decode("utf-8")
            return json.loads(data) if data else {}
    except urllib.error.HTTPError as e:
        print(f"[HTTP {e.code}] {url[:80]}...")
        return {}
    except Exception as e:
        print(f"[HTTP ERROR] {url[:80]}...: {e}")
        return {}


def netlify_api_call(endpoint: str, method: str = "GET", data: dict = None) -> dict:
    """Call the Netlify REST API via PAT (preferred) or 'npx netlify api' (fallback).

    Handles Blob endpoints that return pre-signed S3 URLs.
    """
    # Try direct HTTPS with PAT first
    if NETLIFY_PAT or NETLIFY_CLI_TOKEN:
        import urllib.request
        token = NETLIFY_PAT if NETLIFY_PAT else NETLIFY_CLI_TOKEN
        base = "https://api.netlify.com/api/v1"
        url = f"{base}/{endpoint.lstrip('/')}"
        headers = {
            "Authorization": f"Bearer {token}",
            "User-Agent": "Business-OS/1.0",
        }
        if data and method == "PUT":
            body = json.dumps(data).encode("utf-8")
            headers["Content-Type"] = "application/json"
        else:
            body = None
        req = urllib.request.Request(url, data=body, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                result = json.loads(resp.read().decode("utf-8"))
                # Handle presigned URL response (Blob stores return a redirect URL)
                if isinstance(result, dict) and "url" in result and method == "GET":
                    return {"blobs": [result]}  # single blob url
                return result if isinstance(result, dict) else {"blobs": result if isinstance(result, list) else []}
        except urllib.error.HTTPError as e:
            print(f"[NETLIFY API HTTP {e.code}] {endpoint}")
            try:
                return json.loads(e.read().decode("utf-8"))
            except Exception:
                return {}
        except Exception as e:
            print(f"[NETLIFY API EXCEPTION] HTTPS: {e}")

    # Fallback: npx netlify api (requires local CLI auth)
    NPX = "npx" if os.name != "nt" else "npx.cmd"
    cmd = [NPX, "netlify", "api", endpoint, "--json"]
    if data:
        cmd.extend(["--data", json.dumps(data)])
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        if result.returncode == 0:
            return json.loads(result.stdout)
        else:
            print(f"[NETLIFY API ERROR] {endpoint}: {result.stderr}")
            return {}
    except Exception as e:
        print(f"[NETLIFY API EXCEPTION] {endpoint}: {e}")
        return {}


def sync_subscribers_from_netlify() -> int:
    """
    Sync subscribers from Netlify Blob into local JSONL using the Netlify CLI.
    Uses blobs:list -> blobs:get for each key.
    Returns the number of new subscribers synced.
    """
    NPX = "npx" if os.name != "nt" else "npx.cmd"
    if not NETLIFY_SITE_ID:
        print("[SYNC] No NETLIFY_SITE_ID configured.")
        return 0

    if not NETLIFY_CLI_TOKEN and not NETLIFY_PAT:
        print("[SYNC] No Netlify token found (set NETLIFY_PAT in .env).")
        return 0

    existing = jsonl_read_latest(SUBSCRIBERS_FILE)
    count = 0

    # Step 1: List blob keys
    auth_flag = ["--auth", NETLIFY_PAT] if NETLIFY_PAT else []
    # blobs:list/blobs:get require being in a linked directory
    linked_dir = Path(__file__).resolve().parent.parent / "Businesses" / "Digital-Products-Business" / "Operations" / "Deploy"
    if not linked_dir.exists():
        linked_dir = Path.cwd()
    list_cmd = [NPX, "netlify", "blobs:list", "leads", "--json", *auth_flag]
    try:
        result = subprocess.run(list_cmd, capture_output=True, text=True, timeout=30, cwd=linked_dir)
        if result.returncode != 0:
            # Try without auth flag
            list_cmd = [NPX, "netlify", "blobs:list", "leads", "--json"]
            result = subprocess.run(list_cmd, capture_output=True, text=True, timeout=30, cwd=linked_dir)
            if result.returncode != 0:
                print(f"[SYNC] Could not list blobs: {result.stderr[:200]}")
                return 0

        blob_list = json.loads(result.stdout) if result.stdout.strip() else {}
        keys = blob_list.get("blobs", []) if isinstance(blob_list, dict) else blob_list
    except Exception as e:
        print(f"[SYNC] Blob list error: {e}")
        return 0

    if not keys:
        print("[SYNC] No blobs found in 'leads' store.")
        return 0

    print(f"[SYNC] Found {len(keys)} blob(s).")

    # Step 2: Fetch each blob content
    for entry in keys:
        key = entry.get("key", "") if isinstance(entry, dict) else entry
        if not key or key in existing:
            continue

        get_cmd = [NPX, "netlify", "blobs:get", "leads", key, *auth_flag]
        try:
            result = subprocess.run(get_cmd, capture_output=True, text=True, timeout=15, cwd=linked_dir)
            if result.returncode != 0:
                print(f"[SYNC] Could not read blob '{key}': {result.stderr[:100]}")
                continue

            content = result.stdout.strip()
            if not content:
                continue

            subscriber = json.loads(content)
            email = subscriber.get("email", key)
            if email and email not in existing:
                add_subscriber(
                    email=email,
                    source=subscriber.get("source", "netlify-sync"),
                    first_name=subscriber.get("firstName", subscriber.get("name", "")),
                )
                count += 1
                print(f"[SYNC] Synced: {email}")
        except Exception as e:
            print(f"[SYNC] Error reading blob '{key}': {e}")

    return count


def push_subscriber_to_netlify(subscriber: dict) -> bool:
    """
    Push a subscriber to Netlify Blob storage.
    Returns True on success.
    """
    if not NETLIFY_SITE_ID:
        return False

    email = subscriber.get("email", "")
    if not email:
        return False

    result = netlify_api_call(
        f"sites/{NETLIFY_SITE_ID}/blobs/leads/{email}",
        method="PUT",
        data={"data": json.dumps(subscriber, default=str)},
    )
    return bool(result)


# ──────────────────────────────────────────────
# REPORTING
# ──────────────────────────────────────────────

def generate_daily_report() -> dict:
    """Generate a daily email performance report."""
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    yesterday_start = today_start - timedelta(days=1)

    events = jsonl_read_all(EVENTS_FILE)
    subscribers = jsonl_read_latest(SUBSCRIBERS_FILE)
    sequences = jsonl_read_latest(SEQUENCE_FILE)

    # Filter today's events
    todays_events = [
        e for e in events
        if e.get("timestamp", "").startswith(today_start.strftime("%Y-%m-%d"))
    ]
    yesterdays_events = [
        e for e in events
        if e.get("timestamp", "").startswith(yesterday_start.strftime("%Y-%m-%d"))
    ]

    def count_events(ev_list, event_name):
        return len([e for e in ev_list if e.get("event") == event_name])

    report = {
        "date": now.strftime("%Y-%m-%d"),
        "generatedAt": now.isoformat(),
        "totals": {
            "totalSubscribers": len(subscribers),
            "activeSubscribers": len([s for s in subscribers.values() if s.get("status") == "active"]),
            "unsubscribed": count_events(events, "unsubscribed"),
        },
        "today": {
            "newLeads": count_events(todays_events, "captured"),
            "emailsSent": count_events(todays_events, "sent"),
            "emailsDelivered": count_events(todays_events, "delivered"),
            "emailsOpened": count_events(todays_events, "opened"),
            "linksClicked": count_events(todays_events, "clicked"),
            "unsubscribes": count_events(todays_events, "unsubscribed"),
            "failed": count_events(todays_events, "failed"),
        },
        "yesterday": {
            "newLeads": count_events(yesterdays_events, "captured"),
            "emailsSent": count_events(yesterdays_events, "sent"),
            "emailsDelivered": count_events(yesterdays_events, "delivered"),
            "emailsOpened": count_events(yesterdays_events, "opened"),
            "linksClicked": count_events(yesterdays_events, "clicked"),
            "unsubscribes": count_events(yesterdays_events, "unsubscribed"),
            "failed": count_events(yesterdays_events, "failed"),
        },
        "sequences": {
            "leadMagnetSent": len([s for s in sequences.values() if s.get("leadMagnetSent")]),
            "welcomeSent": len([s for s in sequences.values() if s.get("welcomeSent")]),
            "nurtureSent": len([s for s in sequences.values() if s.get("nurtureSent")]),
            "salesSent": len([s for s in sequences.values() if s.get("salesSent")]),
            "failedEmails": len([s for s in sequences.values() if s.get("failedAttempts", 0) > 0]),
        },
        "rates": {
            "openRate": 0.0,
            "clickRate": 0.0,
            "conversionRate": 0.0,
        },
    }

    # Calculate rates
    total_sent = len([e for e in events if e.get("event") == "sent"])
    total_opened = len([e for e in events if e.get("event") == "opened"])
    total_clicked = len([e for e in events if e.get("event") == "clicked"])

    today_sent = count_events(todays_events, "sent")
    today_opened = count_events(todays_events, "opened")

    if total_sent > 0:
        report["rates"]["openRate"] = round(total_opened / total_sent * 100, 1)
    if total_sent > 0:
        report["rates"]["clickRate"] = round(total_clicked / total_sent * 100, 1)

    # Save report
    report_path = REPORTS_DIR / f"daily-{now.strftime('%Y-%m-%d')}.json"
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    return report


# ──────────────────────────────────────────────
# INIT
# ──────────────────────────────────────────────

def ensure_dirs():
    """Ensure all required directories exist."""
    for d in [LEADS_DIR, REPORTS_DIR]:
        d.mkdir(parents=True, exist_ok=True)
