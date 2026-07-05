"""Offer Injection Agent — 5-CTA Revenue System.

Automatically injects platform-appropriate CTAs (choose 1 per post):
- Toolkit CTA (free lead magnet)
- Lead Magnet CTA (free guide)
- Newsletter CTA (email capture)
- Gumroad CTA (paid product, $27)
- Ebook CTA (free ebook download)

Strategy: one CTA per post, selected by platform + content type.
Paid product for high-intent, lead magnets for educational.
"""

import json
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import PLATFORM_CONFIGS, OFFERS, MONETIZATION, now_iso, short_id


class OfferInjector:
    """Injects revenue-driving CTAs into scripts based on platform and content type."""

    def __init__(self):
        self.id = short_id()

    def inject(self, script: dict, platform: str, content_type: str = "educational",
               audience: str = "") -> dict:
        """Inject appropriate offers into a script dict.

        Modifies the script's CTA section and adds offer metadata.
        Returns the enhanced script.
        """
        platform_config = PLATFORM_CONFIGS.get(platform, PLATFORM_CONFIGS["tiktok"])
        allowed_offers = platform_config.get("offer_types", ["toolkit_cta", "newsletter_cta"])

        # Select best offer for this content
        selected = self._select_offer(allowed_offers, content_type, platform)

        # Inject into script
        offer = OFFERS.get(selected, {})
        monetization = MONETIZATION.get(selected, {})

        cta_text = offer.get("text", "")
        gumroad_link = offer.get("gumroad_link", "")

        # Build the injected CTA
        if platform in ("tiktok", "youtube_short", "instagram_reel"):
            # Short-form: quick verbal CTA
            injected_cta = f"{cta_text.split('→')[0].strip()} — link in bio."
        elif platform == "pinterest":
            injected_cta = f"Save this pin. {cta_text}"
        else:
            injected_cta = cta_text

        # Merge into script
        enhanced = dict(script)
        enhanced["cta"] = injected_cta
        enhanced["injected_cta"] = injected_cta
        enhanced["offer"] = {
            "type": selected,
            "text": cta_text,
            "gumroad_link": gumroad_link,
            "monetization": monetization,
            "platform": platform,
        }
        enhanced["offers_injected"] = [selected]

        # Update full_script if it exists
        if "full_script" in enhanced:
            # Replace or append CTA in full_script
            fs = enhanced["full_script"]
            # If CTA already exists at the end, replace it
            # Simple approach: just ensure the injected CTA is at the end
            enhanced["full_script"] = fs.rstrip(".!?") + f". {injected_cta}"

        enhanced["metadata"] = {
            **enhanced.get("metadata", {}),
            "injected_at": now_iso(),
            "injector_id": self.id,
            "offer_type": selected,
        }

        return enhanced

    def _select_offer(self, allowed_offers: list, content_type: str, platform: str) -> str:
        """Select the best offer for the content."""
        # Priority: paid > lead magnet > newsletter > toolkit
        priority = {"gumroad_cta": 5, "ebook_cta": 4, "lead_magnet_cta": 3, "newsletter_cta": 2, "toolkit_cta": 1}

        available = [(priority.get(o, 0), o) for o in allowed_offers]
        available.sort(reverse=True)

        if content_type in ("product", "sales"):
            # Direct sales content: push gumroad
            for _, offer in available:
                if offer == "gumroad_cta":
                    return offer

        if content_type in ("educational", "awareness"):
            # Educational: lead magnet first, then newsletter
            for _, offer in available:
                if offer in ("lead_magnet_cta", "newsletter_cta"):
                    return offer

        # Default: highest priority available
        return available[0][1] if available else "toolkit_cta"

    def inject_multi_platform(self, script: dict, platforms: list,
                              content_type: str = "educational",
                              audience: str = "") -> dict:
        """Generate platform-specific versions of the script with appropriate offers."""
        versions = {}
        for platform in platforms:
            versions[platform] = self.inject(
                dict(script), platform, content_type, audience
            )
        return versions
