"""Email Engine — brand-consistent HTML email generation.

Generates responsive, client-compatible HTML emails using brand colors
from brand_style.json. Supports multiple email types:
    - welcome        Onboarding / welcome sequence
    - product_launch New product announcement
    - newsletter     General content / tips newsletter
    - freebie        Free download / lead magnet delivery
    - content        Single-topic content email (article roundup)

Usage:
    from email_engine import EmailEngine

    engine = EmailEngine()
    html = engine.render(
        email_type="welcome",
        title="Welcome to Calm Mind!",
        recipient_name="Sarah",
        body="We're so glad you're here...",
        cta_text="Get Started",
        cta_url="https://blueprintstudios.site/dashboard",
    )
    path = engine.save(html, slug="welcome-email")
"""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

try:
    sys.stdout.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

# ── Paths ─────────────────────────────────────────────────────────────────────

THIS_DIR = Path(__file__).resolve().parent
DESIGN_DIR = THIS_DIR.parent
EMAILS_DIR = DESIGN_DIR / "output" / "emails"
EMAILS_DIR.mkdir(parents=True, exist_ok=True)

# ── Brand Colors (fallback) ───────────────────────────────────────────────────

_loaded_brand: dict[str, Any] | None = None


def _load_brand() -> dict:
    global _loaded_brand
    if _loaded_brand is None:
        style_path = DESIGN_DIR / "brand_style.json"
        if style_path.exists():
            import json
            _loaded_brand = json.loads(style_path.read_text(encoding="utf-8"))
        else:
            _loaded_brand = {}
    return _loaded_brand


def _color(key: str, fallback: str) -> str:
    """Get a brand color hex from brand_style.json, falling back to default."""
    brand = _load_brand()
    try:
        p = brand.get("visual_identity", {}).get("color_palette", {})
        for section in ("primary", "accent", "neutral"):
            if key in p.get(section, {}):
                return p[section][key]
    except Exception:
        pass
    return fallback


# ── Color Constants ───────────────────────────────────────────────────────────

TEAL = _color("calm_teal", "#4A9E8E")
SAGE = _color("soft_sage", "#8CBEB2")
AMBER = _color("warm_amber", "#E8A87C")
CORAL = _color("gentle_coral", "#D98A7C")
OFF_WHITE = _color("off_white", "#F7F5F0")
GRAY = _color("warm_gray", "#8C8A86")
CHARCOAL = _color("deep_charcoal", "#2D2A26")
LIGHT_BORDER = "#E5E3DE"

# ── Email Type Config ─────────────────────────────────────────────────────────

EMAIL_TYPES: dict[str, dict[str, str]] = {
    "welcome": {
        "subject_prefix": "Welcome to Calm Mind",
        "body_greeting": "welcome",
        "btn_label": "Get Started",
    },
    "product_launch": {
        "subject_prefix": "New from Calm Mind",
        "body_greeting": "exciting news",
        "btn_label": "Learn More",
    },
    "newsletter": {
        "subject_prefix": "Calm Mind Weekly",
        "body_greeting": "check-in",
        "btn_label": "Read More",
    },
    "freebie": {
        "subject_prefix": "Your Free Download",
        "body_greeting": "your request",
        "btn_label": "Download Now",
    },
    "content": {
        "subject_prefix": "Calm Mind",
        "body_greeting": "thought",
        "btn_label": "Read Article",
    },
}


def _brand_name() -> str:
    brand = _load_brand()
    return brand.get("brand_name", "Calm Mind Blueprint")


def _short_name() -> str:
    brand = _load_brand()
    return brand.get("short_name", "Calm Mind")


# ── HTML Template ─────────────────────────────────────────────────────────────

EMAIL_TEMPLATE = """\
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{subject}</title>
</head>
<body style="margin:0; padding:0; background:{bg}; font-family:Inter, Arial, sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{bg}; padding:32px 16px;">
    <tr>
      <td align="center">
        <!-- Preheader -->
        <div style="display:none; font-size:1px; color:{bg}; line-height:1px; max-height:0; max-width:0; opacity:0; overflow:hidden;">
          {preheader}
        </div>
        <!-- Container -->
        <table role="presentation" width="600" cellpadding="0" cellspacing="0" style="max-width:600px; width:100%; background:#FFFFFF; border-radius:12px; overflow:hidden;">
          <!-- Header -->
          <tr>
            <td style="background:{teal}; padding:32px 40px; text-align:center;">
              {header_image}
              <h1 style="margin:0; font-family:Georgia, 'Times New Roman', serif; font-size:24px; color:#FFFFFF; font-weight:700;">{brand_name}</h1>
              <p style="margin:8px 0 0; font-size:14px; color:rgba(255,255,255,0.85);">{tagline}</p>
            </td>
          </tr>
          <!-- Body -->
          <tr>
            <td style="padding:40px; color:{charcoal};">
              {body}
              <!-- CTA -->
              {cta_html}
              <!-- Divider -->
              <hr style="border:none; border-top:1px solid {border}; margin:32px 0;" />
              <p style="margin:0; font-size:14px; color:{gray};">If you have any questions, reply to this email or visit our <a href="https://blueprintstudios.site" style="color:{teal}; text-decoration:none;">Help Center</a>.</p>
            </td>
          </tr>
          <!-- Footer -->
          <tr>
            <td style="background:{charcoal}; padding:24px 40px; text-align:center;">
              <p style="margin:0; font-size:12px; color:rgba(255,255,255,0.6);">&copy; {year} {studio_name}. All rights reserved.</p>
              <p style="margin:8px 0 0; font-size:12px;">
                <a href="{unsubscribe_url}" style="color:rgba(255,255,255,0.6); text-decoration:underline; margin:0 8px;">Unsubscribe</a>
                <a href="https://blueprintstudios.site/privacy" style="color:rgba(255,255,255,0.6); text-decoration:underline; margin:0 8px;">Privacy Policy</a>
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
"""


# ── Email Engine ──────────────────────────────────────────────────────────────


class EmailEngine:
    """Generates brand-consistent, responsive HTML emails."""

    def __init__(self) -> None:
        self.brand_name: str = _brand_name()
        self.short_name: str = _short_name()
        self.brand_config: dict[str, Any] = _load_brand()
        self.teal: str = TEAL
        self.amber: str = AMBER
        self.charcoal: str = CHARCOAL
        self.off_white: str = OFF_WHITE
        self.gray: str = GRAY
        self.border: str = LIGHT_BORDER

    # ── Public API ────────────────────────────────────────────────────────

    def render(
        self,
        email_type: str = "content",
        title: str = "",
        recipient_name: str = "",
        body: str = "",
        preheader: str = "",
        cta_text: str = "",
        cta_url: str = "https://blueprintstudios.site",
        header_image_html: str = "",
        unsubscribe_url: str = "https://blueprintstudios.site/unsubscribe",
    ) -> str:
        """Render a full HTML email string.

        Args:
            email_type: One of welcome, product_launch, newsletter, freebie, content.
            title: Email subject line / H2 heading.
            recipient_name: Optional personalization ("Hi {name},").
            body: Inner HTML for the email body section.
            preheader: Hidden preheader text for inbox preview.
            cta_text: Button label text.
            cta_url: Button link URL.
            header_image_html: Optional <img> tag for branded header image.
            unsubscribe_url: Unsubscribe link (CAN-SPAM compliance).

        Returns:
            Complete HTML email string.
        """
        config = EMAIL_TYPES.get(email_type, EMAIL_TYPES["content"])
        if not preheader:
            preheader = f"{config['subject_prefix']} — {title}" if title else config["subject_prefix"]
        if not cta_text:
            cta_text = config["btn_label"]
        if not title:
            title = f"{config['subject_prefix']}"

        subject = title
        greeting = f"Hi {recipient_name}," if recipient_name else "Hello,"
        body_html = ""

        # Build body with greeting
        body_html += f"""
              <h2 style="margin:0 0 16px; font-family:Georgia, 'Times New Roman', serif; font-size:20px; color:{self.charcoal};">{title}</h2>
              <p style="margin:0 0 16px; font-size:16px; line-height:1.6; color:{self.charcoal};">{greeting}</p>
              <div style="margin:0 0 16px; font-size:16px; line-height:1.6; color:{self.charcoal};">{body}</div>
"""

        # CTA button (bulletproof button pattern)
        cta_html = ""
        if cta_text and cta_url:
            cta_html = f"""
              <table role="presentation" cellpadding="0" cellspacing="0" style="margin:24px 0;">
                <tr>
                  <td style="background:{self.amber}; border-radius:50px; padding:12px 32px; text-align:center;">
                    <a href="{cta_url}" style="color:#FFFFFF; text-decoration:none; font-size:16px; font-weight:600; display:inline-block;">{cta_text}</a>
                  </td>
                </tr>
              </table>
"""

        brand = _load_brand()
        tagline = brand.get("tagline", "Science-backed anxiety relief, made practical.")
        studio_name = brand.get("visual_identity", {}).get("studio_name", "Blueprint Studios")

        if not header_image_html:
            header_image_html = ""

        year = datetime.now(timezone.utc).strftime("%Y")

        return EMAIL_TEMPLATE.format(
            subject=subject,
            bg=self.off_white,
            teal=self.teal,
            charcoal=self.charcoal,
            gray=self.gray,
            border=self.border,
            preheader=preheader,
            brand_name=self.brand_name,
            tagline=tagline,
            header_image=header_image_html,
            body=body_html,
            cta_html=cta_html,
            studio_name=studio_name,
            year=year,
            unsubscribe_url=unsubscribe_url,
        )

    def render_welcome(
        self,
        recipient_name: str = "",
        title: str = "Welcome to Calm Mind!",
        body_html: str = "",
        cta_text: str = "Get Started",
        cta_url: str = "https://blueprintstudios.site/dashboard",
    ) -> str:
        """Convenience: render a welcome email."""
        if not body_html:
            body_html = (
                "<p>We're so glad you've joined us on this journey toward "
                "a calmer, more centered life. Every resource we create is designed "
                "to help you manage anxiety with science-backed tools that actually work.</p>"
                "<p>Here's what you can expect:</p>"
                "<ul style='margin:0 0 16px; padding-left:20px; line-height:1.8;'>"
                "<li><strong>Weekly insights</strong> — evidence-based tips delivered to your inbox</li>"
                "<li><strong>Exclusive resources</strong> — workbooks, guides, and checklists</li>"
                "<li><strong>Community stories</strong> — real people, real progress</li>"
                "</ul>"
            )
        return self.render(
            email_type="welcome",
            title=title,
            recipient_name=recipient_name,
            body=body_html,
            cta_text=cta_text,
            cta_url=cta_url,
        )

    def render_product_launch(
        self,
        product_name: str,
        product_description: str = "",
        recipient_name: str = "",
        cta_text: str = "Learn More",
        cta_url: str = "https://blueprintstudios.site/products",
    ) -> str:
        """Convenience: render a product launch email."""
        title = f"Introducing: {product_name}"
        if not product_description:
            product_description = (
                f"We've created something new to help you on your anxiety relief journey. "
                f"Check out {product_name} and see how it can make a difference in your daily practice."
            )
        return self.render(
            email_type="product_launch",
            title=title,
            recipient_name=recipient_name,
            body=f"<p>{product_description}</p>",
            cta_text=cta_text,
            cta_url=cta_url,
        )

    def render_freebie(
        self,
        resource_name: str,
        recipient_name: str = "",
        delivery_instructions: str = "",
        cta_text: str = "Download Now",
        cta_url: str = "https://blueprintstudios.site/download",
    ) -> str:
        """Convenience: render a freebie/free download delivery email."""
        title = f"Your Free Resource: {resource_name}"
        if not delivery_instructions:
            delivery_instructions = (
                f"Your copy of <strong>{resource_name}</strong> is ready. "
                "Click the button below to download instantly. "
                "No strings attached — just tools that work."
            )
        return self.render(
            email_type="freebie",
            title=title,
            recipient_name=recipient_name,
            body=f"<p>{delivery_instructions}</p>",
            cta_text=cta_text,
            cta_url=cta_url,
        )

    def render_newsletter(
        self,
        subject: str = "Your Weekly Calm",
        recipient_name: str = "",
        sections: list[dict[str, str]] | None = None,
        cta_text: str = "Read More",
        cta_url: str = "https://blueprintstudios.site/blog",
    ) -> str:
        """Convenience: render a newsletter with multiple content sections.

        Args:
            subject: Newsletter subject / title.
            recipient_name: Optional personalization.
            sections: List of dicts with 'heading' and 'body' keys.
            cta_text: Button label.
            cta_url: Button link.
        """
        body_parts = ""
        if sections:
            for sec in sections:
                heading = sec.get("heading", "")
                body_text = sec.get("body", "")
                body_parts += f"<h3 style='margin:24px 0 8px; font-size:18px; color:{self.charcoal};'>{heading}</h3>\n"
                body_parts += f"<p style='margin:0 0 8px; font-size:16px; line-height:1.6; color:{self.charcoal};'>{body_text}</p>\n"
        return self.render(
            email_type="newsletter",
            title=subject,
            recipient_name=recipient_name,
            body=body_parts,
            cta_text=cta_text,
            cta_url=cta_url,
        )

    def save(self, html: str, slug: str = "email") -> str:
        """Save rendered HTML to Design/output/emails/.

        Args:
            html: Full HTML email string.
            slug: URL-safe filename slug (without extension).

        Returns:
            Absolute path to the saved file.
        """
        ts = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
        filename = f"{slug}-{ts}.html"
        path = EMAILS_DIR / filename
        path.write_text(html, encoding="utf-8")
        return str(path)


# ── CLI ───────────────────────────────────────────────────────────────────────


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Email Engine — brand-consistent HTML email generation")
    parser.add_argument("--type", default="welcome", choices=list(EMAIL_TYPES.keys()),
                        help="Email type")
    parser.add_argument("--title", default="", help="Email title/heading")
    parser.add_argument("--recipient", default="", help="Recipient name for greeting")
    parser.add_argument("--body", default="", help="Inner HTML body content")
    parser.add_argument("--cta-text", default="", dest="cta_text", help="CTA button label")
    parser.add_argument("--cta-url", default="https://blueprintstudios.site", dest="cta_url",
                        help="CTA button URL")
    parser.add_argument("--slug", default="email", help="Output filename slug")
    parser.add_argument("--product", default="", help="Product name (product_launch type)")
    parser.add_argument("--resource", default="", help="Resource name (freebie type)")
    parser.add_argument("--save", action="store_true", default=True,
                        help="Save to file (default: True)")
    parser.add_argument("--print", action="store_true", dest="print_html",
                        help="Print HTML to stdout instead of saving")
    args = parser.parse_args()

    engine = EmailEngine()

    if args.type == "welcome":
        html = engine.render_welcome(
            recipient_name=args.recipient,
            title=args.title or "Welcome to Calm Mind!",
            body_html=args.body,
            cta_text=args.cta_text or "Get Started",
            cta_url=args.cta_url,
        )
    elif args.type == "product_launch":
        html = engine.render_product_launch(
            product_name=args.product or args.title or "New Product",
            product_description=args.body,
            recipient_name=args.recipient,
            cta_text=args.cta_text or "Learn More",
            cta_url=args.cta_url,
        )
    elif args.type == "freebie":
        html = engine.render_freebie(
            resource_name=args.resource or args.title or "Your Resource",
            recipient_name=args.recipient,
            delivery_instructions=args.body,
            cta_text=args.cta_text or "Download Now",
            cta_url=args.cta_url,
        )
    elif args.type == "newsletter":
        html = engine.render_newsletter(
            subject=args.title or "Your Weekly Calm",
            recipient_name=args.recipient,
            cta_text=args.cta_text or "Read More",
            cta_url=args.cta_url,
        )
    else:
        html = engine.render(
            email_type=args.type,
            title=args.title or "Calm Mind Update",
            recipient_name=args.recipient,
            body=args.body,
            cta_text=args.cta_text,
            cta_url=args.cta_url,
        )

    if args.print_html:
        print(html)
        return

    path = engine.save(html, args.slug)
    size_kb = Path(path).stat().st_size / 1024
    print(f"✅ Email saved: {path} ({size_kb:.0f} KB)")


if __name__ == "__main__":
    main()
