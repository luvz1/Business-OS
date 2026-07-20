"""Email Client — Resend-based transactional email sending.

Provides a clean wrapper around the Resend API for sending branded
transactional emails, with built-in HTML templates for post-purchase
sequences, lead magnet delivery, and abandoned cart recovery.

Usage:
    from email_client import EmailClient

    client = EmailClient()
    result = client.send(
        to="customer@example.com",
        subject="Your download is ready",
        template="lead_magnet_delivery",
        template_data={
            "product_name": "Nervous System Regulation Toolkit",
            "download_link": "https://blueprintstudios.gumroad.com/l/nsr-toolkit",
        },
    )
"""

from __future__ import annotations

import json
import logging
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "email-sales"
LOGS_DIR = OUTPUT_DIR / "logs"
EMAIL_LOG_FILE = LOGS_DIR / "emails.jsonl"
ERROR_LOG_FILE = LOGS_DIR / "errors.jsonl"

for d in [LOGS_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Default Sender ──────────────────────────────────────────────────────────────
DEFAULT_FROM_NAME = "The Calm Mind"
DEFAULT_FROM_EMAIL = "calm@blueprintstudios.site"
DEFAULT_REPLY_TO = "calm@blueprintstudios.site"


# ── HTML Templates ──────────────────────────────────────────────────────────────

def _base_template(body_html: str, headline: str = "") -> str:
    """Wrap body HTML in a branded email template (Calm Mind palette)."""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>The Calm Mind</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
</head>
<body style="margin:0;padding:0;background-color:#F7F5F0;font-family:'Inter','Helvetica Neue',Arial,sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0" style="background-color:#F7F5F0;">
    <tr>
      <td align="center" style="padding:20px 10px;">
        <table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;">
          <!-- Header -->
          <tr>
            <td style="background:#2D2A26;padding:30px 40px;border-radius:12px 12px 0 0;text-align:center;">
              <h1 style="color:#E8A87C;font-size:22px;margin:0;font-weight:400;letter-spacing:1px;">The Calm Mind</h1>
              {f'<p style="color:#8CBEB2;font-size:14px;margin:8px 0 0 0;">{headline}</p>' if headline else ''}
            </td>
          </tr>
          <!-- Body -->
          <tr>
            <td style="background-color:#ffffff;padding:40px;border-left:1px solid #e0e0e0;border-right:1px solid #e0e0e0;">
              {body_html}
            </td>
          </tr>
          <!-- Footer -->
          <tr>
            <td style="background-color:#2D2A26;padding:20px 40px;border-radius:0 0 12px 12px;text-align:center;">
              <p style="color:#8CBEB2;font-size:12px;margin:0 0 8px 0;">
                The Calm Mind &mdash; Science-backed tools for anxiety relief
              </p>
              <p style="color:#8CBEB2;font-size:11px;margin:0;">
                You received this email because you purchased a product or subscribed.
                <br>
                <a href="[UNSUBSCRIBE]" style="color:#4A9E8E;text-decoration:underline;">Unsubscribe</a>
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def _post_purchase_welcome(data: dict) -> str:
    """Day 0: Welcome + download links after purchase."""
    product = data.get("product_name", "your product")
    download = data.get("download_link", "#")
    return _base_template(f"""
    <h2 style="color:#2D2A26;font-size:20px;margin:0 0 16px 0;">
      Welcome to {product}!
    </h2>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      Thank you for your purchase. You've taken the first step toward
      reclaiming your calm — and we're here to support you every step of the way.
    </p>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      <strong>Your download is ready:</strong>
    </p>
    <table cellpadding="0" cellspacing="0" style="margin:0 0 20px 0;">
      <tr>
        <td style="background-color:#2D2A26;border-radius:8px;padding:14px 32px;">
          <a href="{download}" style="color:#E8A87C;font-size:15px;text-decoration:none;font-weight:bold;">
            Download Now &rarr;
          </a>
        </td>
      </tr>
    </table>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      If you have any trouble accessing your purchase, simply reply to this email
      and we'll help you out.
    </p>
    <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
    <p style="color:#8CBEB2;font-size:13px;line-height:1.5;margin:0;">
      <strong>Coming up:</strong> Over the next week, we'll send you a few
      science-backed techniques to help you get the most out of your purchase.
    </p>
    """, headline="Your download is ready")


def _post_purchase_tips(data: dict) -> str:
    """Day 3: Tips and best practices."""
    product = data.get("product_name", "your product")
    return _base_template(f"""
    <h2 style="color:#2D2A26;font-size:20px;margin:0 0 16px 0;">
      Getting the most from {product}
    </h2>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      Here are three science-backed tips to maximise your results:
    </p>
    <table width="100%" cellpadding="0" cellspacing="0" style="margin:0 0 20px 0;">
      <tr>
        <td style="background-color:#F7F5F0;border-radius:8px;padding:16px;margin:0 0 12px 0;display:block;">
          <strong style="color:#2D2A26;">1. Consistency > Intensity</strong>
          <p style="color:#4a4a4a;font-size:14px;line-height:1.5;margin:4px 0 0 0;">
            Five minutes daily beats an hour once a week. Set a reminder.
          </p>
        </td>
      </tr>
      <tr>
        <td style="background-color:#F7F5F0;border-radius:8px;padding:16px;margin:0 0 12px 0;display:block;">
          <strong style="color:#2D2A26;">2. Pair with your existing routine</strong>
          <p style="color:#4a4a4a;font-size:14px;line-height:1.5;margin:4px 0 0 0;">
            Attach your practice to something you already do daily (morning coffee,
            before bed, after brushing your teeth).
          </p>
        </td>
      </tr>
      <tr>
        <td style="background-color:#F7F5F0;border-radius:8px;padding:16px;margin:0 0 12px 0;display:block;">
          <strong style="color:#2D2A26;">3. Track your progress</strong>
          <p style="color:#4a4a4a;font-size:14px;line-height:1.5;margin:4px 0 0 0;">
            Note how you feel before and after each session. Seeing your progress
            reinforces the habit.
          </p>
        </td>
      </tr>
    </table>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0;">
      Need help getting started? Just reply to this email — we're here for you.
    </p>
    """, headline="Tips to get started")


def _post_purchase_review(data: dict) -> str:
    """Day 7: Review request + upsell opportunity."""
    product = data.get("product_name", "your product")
    upsell_link = data.get("upsell_link", "")
    upsell_name = data.get("upsell_name", "our complete blueprint")
    return _base_template(f"""
    <h2 style="color:#2D2A26;font-size:20px;margin:0 0 16px 0;">
      How are you finding {product}?
    </h2>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      It's been a week since your purchase — we'd love to hear how it's going.
      Your feedback helps us improve and helps others find the right tools
      for their journey.
    </p>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      If you're finding value, would you consider leaving a review on Gumroad?
      It makes a real difference for people searching for anxiety relief.
    </p>
    {f'''
    <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 8px 0;">
      <strong>Ready to go deeper?</strong> Many of our customers pair this with
      <a href="{upsell_link}" style="color:#2D2A26;font-weight:bold;">{upsell_name}</a>
      for a complete nervous system transformation.
    </p>
    ''' if upsell_link else ''}
    <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
    <p style="color:#8CBEB2;font-size:13px;line-height:1.5;margin:0;">
      P.S. You'll continue receiving science-backed tips and techniques
      periodically. If you'd like to adjust frequency, reply to this email.
    </p>
    """, headline="How is it going?")


def _lead_magnet_delivery(data: dict) -> str:
    """Deliver a free lead magnet / downloadable resource."""
    resource_name = data.get("resource_name", "your free guide")
    download_link = data.get("download_link", "#")
    return _base_template(f"""
    <h2 style="color:#2D2A26;font-size:20px;margin:0 0 16px 0;">
      Your free resource is ready
    </h2>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      Thanks for downloading <strong>{resource_name}</strong>. Here's your link:
    </p>
    <table cellpadding="0" cellspacing="0" style="margin:0 0 20px 0;">
      <tr>
        <td style="background-color:#2D2A26;border-radius:8px;padding:14px 32px;">
          <a href="{download_link}" style="color:#E8A87C;font-size:15px;text-decoration:none;font-weight:bold;">
            Download {resource_name} &rarr;
          </a>
        </td>
      </tr>
    </table>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      We'll send you occasional science-backed techniques to help calm your
      nervous system. You can unsubscribe at any time.
    </p>
    <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
    <p style="color:#8CBEB2;font-size:13px;line-height:1.5;margin:0;">
      In the meantime, follow us on TikTok
      (<a href="https://tiktok.com/@thecalmmindz" style="color:#8CBEB2;">@thecalmmindz</a>)
      for daily anxiety relief tips.
    </p>
    """, headline="Your download is ready")


def _abandoned_checkout(data: dict) -> str:
    """Recover abandoned checkouts."""
    product = data.get("product_name", "your product")
    checkout_link = data.get("checkout_link", "#")
    return _base_template(f"""
    <h2 style="color:#2D2A26;font-size:20px;margin:0 0 16px 0;">
      You left something behind
    </h2>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      We noticed you started checking out <strong>{product}</strong> but didn't
      complete your purchase. No pressure — we know life gets busy.
    </p>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      Your cart is still saved:
    </p>
    <table cellpadding="0" cellspacing="0" style="margin:0 0 20px 0;">
      <tr>
        <td style="background-color:#2D2A26;border-radius:8px;padding:14px 32px;">
          <a href="{checkout_link}" style="color:#E8A87C;font-size:15px;text-decoration:none;font-weight:bold;">
            Complete Your Purchase &rarr;
          </a>
        </td>
      </tr>
    </table>
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      If you have any questions about the product, just reply to this email.
    </p>
    <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
    <p style="color:#8CBEB2;font-size:13px;line-height:1.5;margin:0;">
      If you've already completed your purchase, please ignore this email.
    </p>
    """, headline="Don't miss out")


def _generic_email(data: dict) -> str:
    """Generic email template used when no specific template matches."""
    content = data.get("content", "")
    return _base_template(f"""
    <p style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0;">
      {content}
    </p>
    """)


def _lead_nurture(data: dict) -> str:
    """Lead nurture sequence email — day-specific content for 7-day sequence.

    Template data expected:
      - body_html: The day's main content (HTML)
      - day_number: 1-7 for tracking
      - cta_text: Optional CTA button label
      - cta_url: Optional CTA button URL
      - subject: Email subject line (shown as H2)
    """
    body_html = data.get("body_html", "")
    cta_text = data.get("cta_text", "")
    cta_url = data.get("cta_url", "")
    subject = data.get("subject", "Daily Calm")

    cta_section = ""
    if cta_text and cta_url:
        cta_section = f"""
    <table cellpadding="0" cellspacing="0" style="margin:24px 0;">
      <tr>
        <td style="background-color:#2D2A26;border-radius:8px;padding:14px 32px;">
          <a href="{cta_url}" style="color:#E8A87C;font-size:15px;text-decoration:none;font-weight:bold;">
            {cta_text} &rarr;
          </a>
        </td>
      </tr>
    </table>"""

    return _base_template(f"""
    <h2 style="color:#2D2A26;font-size:20px;margin:0 0 16px 0;">
      {subject}
    </h2>
    <div style="color:#2D2A26;font-size:15px;line-height:1.6;margin:0 0 16px 0;">
      {body_html}
    </div>
    {cta_section}
    <hr style="border:none;border-top:1px solid #eee;margin:24px 0;">
    <p style="color:#8CBEB2;font-size:13px;line-height:1.5;margin:0;">
      Day {data.get("day_number", "")} of 7 — {data.get("series_name", "Daily Calm")}
    </p>
    """, headline=f"Day {data.get('day_number', '')} of 7")


# Template registry
TEMPLATES = {
    "post_purchase_welcome": _post_purchase_welcome,
    "post_purchase_tips": _post_purchase_tips,
    "post_purchase_review": _post_purchase_review,
    "lead_magnet_delivery": _lead_magnet_delivery,
    "abandoned_checkout": _abandoned_checkout,
    "lead_nurture": _lead_nurture,
    "generic": _generic_email,
}

TEMPLATE_LABELS = {
    "post_purchase_welcome": "Day 0 — Welcome + Download",
    "post_purchase_tips": "Day 3 — Tips & Best Practices",
    "post_purchase_review": "Day 7 — Review Request + Upsell",
    "lead_magnet_delivery": "Lead Magnet Delivery",
    "abandoned_checkout": "Abandoned Checkout Recovery",
    "lead_nurture": "Lead Nurture — 7-Day Sequence",
    "generic": "Generic Email",
}


# ── Email Client ────────────────────────────────────────────────────────────────

class EmailClient:
    """Transactional email sender via Resend API.

    Manages:
      - Sending branded transactional emails
      - HTML template rendering with product-specific data
      - Delivery logging and error tracking
      - Rate-limit awareness (Resend: 10 emails/s on free tier)
    """

    def __init__(self):
        self._api_key = os.getenv("RESEND_API_KEY", "")
        self._from_name = os.getenv("EMAIL_FROM_NAME", DEFAULT_FROM_NAME)
        self._from_email = os.getenv("EMAIL_FROM_ADDRESS", DEFAULT_FROM_EMAIL)
        self._reply_to = os.getenv("EMAIL_REPLY_TO", DEFAULT_REPLY_TO)
        self._last_send_time = 0.0
        self._min_interval = 0.1  # 100ms between sends (free tier friendly)

    @property
    def configured(self) -> bool:
        """Check if the Resend API key is configured."""
        return bool(self._api_key) and self._api_key != "re_your-resend-api-key-here"

    def send(
        self,
        to: str,
        subject: str,
        template: str = "generic",
        template_data: Optional[dict] = None,
        html_body: Optional[str] = None,
    ) -> dict:
        """Send a transactional email.

        Args:
            to: Recipient email address.
            subject: Email subject line.
            template: Template key (post_purchase_welcome, lead_magnet_delivery, etc.).
            template_data: Data dict for template rendering.
            html_body: Raw HTML body (overrides template).

        Returns:
            Dict with status, message_id, or error.
        """
        if not self.configured:
            result = {
                "status": "skipped",
                "reason": "RESEND_API_KEY not configured",
                "to": to,
                "subject": subject,
            }
            self._log_send(result)
            return result

        # Rate limiting
        elapsed = time.time() - self._last_send_time
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)

        # Render HTML
        html = html_body
        if not html:
            template_fn = TEMPLATES.get(template, TEMPLATES["generic"])
            html = template_fn(template_data or {})

        # Build payload
        payload = {
            "from": f"{self._from_name} <{self._from_email}>",
            "to": [to],
            "subject": subject,
            "html": html,
            "reply_to": self._reply_to,
            "tags": [
                {"name": "template", "value": template},
            ],
        }

        # Call Resend API
        try:
            import urllib.request

            req = urllib.request.Request(
                "https://api.resend.com/emails",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "blueprint-studios-email-client/1.0",
                },
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=15) as resp:
                body = json.loads(resp.read().decode("utf-8"))

            result = {
                "status": "sent",
                "message_id": body.get("id", ""),
                "to": to,
                "subject": subject,
                "template": template,
                "sent_at": datetime.now(timezone.utc).isoformat(),
            }
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")
            result = {
                "status": "failed",
                "error": f"HTTP {e.code}: {error_body[:500]}",
                "to": to,
                "subject": subject,
                "template": template,
            }
        except Exception as e:
            result = {
                "status": "failed",
                "error": str(e)[:500],
                "to": to,
                "subject": subject,
                "template": template,
            }

        self._last_send_time = time.time()
        self._log_send(result)
        return result

    def send_bulk(
        self,
        recipients: list[str],
        subject: str,
        template: str = "generic",
        template_data: Optional[dict] = None,
    ) -> list[dict]:
        """Send the same email to multiple recipients.

        Args:
            recipients: List of email addresses.
            subject: Email subject line.
            template: Template key.
            template_data: Data dict for template rendering.

        Returns:
            List of per-recipient result dicts.
        """
        results = []
        for to in recipients:
            result = self.send(to=to, subject=subject, template=template, template_data=template_data)
            results.append(result)
        return results

    def preview(self, template: str, template_data: Optional[dict] = None) -> str:
        """Generate HTML preview of an email template without sending.

        Args:
            template: Template key.
            template_data: Data dict for template rendering.

        Returns:
            Rendered HTML string.
        """
        template_fn = TEMPLATES.get(template, TEMPLATES["generic"])
        return template_fn(template_data or {})

    # ── Logging ─────────────────────────────────────────────────────────────

    def _log_send(self, result: dict) -> None:
        """Log an email send attempt to the JSONL log."""
        record = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": "email_send",
            **result,
        }
        EMAIL_LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(EMAIL_LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(record, default=str) + "\n")

        if result.get("status") == "failed":
            with open(ERROR_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, default=str) + "\n")

    # ── Template Listing ────────────────────────────────────────────────────

    @staticmethod
    def list_templates() -> dict[str, str]:
        """Return available template keys and their labels."""
        return dict(TEMPLATE_LABELS)


def validate_email_config() -> dict:
    """Validate email configuration and return status."""
    client = EmailClient()
    return {
        "configured": client.configured,
        "from_name": client._from_name,
        "from_email": client._from_email,
        "reply_to": client._reply_to,
        "api_key_set": bool(client._api_key),
        "templates_available": len(TEMPLATES),
    }
