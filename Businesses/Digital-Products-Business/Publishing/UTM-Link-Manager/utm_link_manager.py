"""UTM / Link Manager — campaign tracking link builder.

Builds, validates, and manages UTM-tagged URLs for all publishing
campaigns. Ensures consistent tracking parameters across platforms
and provides a structured registry of active links.

Features:
  - Build UTM URLs with validated parameters
  - Predefined campaign types with standard parameters
  - Link shortening via configurable providers
  - Link registry with creation/status tracking
  - Per-platform campaign naming conventions
  - Bulk link generation for batch posts

Usage:
    from utm_link_manager import UTMLinkManager
    um = UTMLinkManager()
    url = um.build_url("https://bluestudios.com/cbt-guide",
                       source="tiktok", medium="social",
                       campaign="anxiety-tips-2026-07")
    print(url)
    # https://bluestudios.com/cbt-guide?utm_source=tiktok&utm_medium=social&...
"""

from __future__ import annotations

import json
import logging
import re
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

logger = logging.getLogger(__name__)

# ── Paths ───────────────────────────────────────────────────────────────────
UTM_DIR = Path(__file__).resolve().parent
REGISTRY_PATH = UTM_DIR / "link-registry.json"
HISTORY_LOG = UTM_DIR / "link-history.jsonl"

for d in [UTM_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Campaign Type Templates ─────────────────────────────────────────────────

CAMPAIGN_TEMPLATES = {
    "product_launch": {
        "source": "website",
        "medium": "banner",
        "campaign_prefix": "launch",
        "required_params": ["product_id"],
    },
    "social_post": {
        "source": None,  # filled per platform
        "medium": "social",
        "campaign_prefix": "social",
        "required_params": [],
    },
    "email": {
        "source": "email",
        "medium": "email",
        "campaign_prefix": "newsletter",
        "required_params": [],
    },
    "blog": {
        "source": "blog",
        "medium": "referral",
        "campaign_prefix": "blog",
        "required_params": [],
    },
    "ad": {
        "source": None,
        "medium": "paid",
        "campaign_prefix": "ad",
        "required_params": ["ad_id", "ad_set"],
    },
    "affiliate": {
        "source": None,
        "medium": "affiliate",
        "campaign_prefix": "aff",
        "required_params": ["partner_id"],
    },
    "cross_promotion": {
        "source": None,
        "medium": "cross",
        "campaign_prefix": "xpromo",
        "required_params": ["partner"],
    },
}

PLATFORM_SOURCES = {
    "tiktok": "tiktok",
    "instagram": "instagram",
    "youtube": "youtube",
    "pinterest": "pinterest",
    "facebook": "facebook",
    "linkedin": "linkedin",
    "twitter": "twitter",
    "bluesky": "bluesky",
    "reddit": "reddit",
    "quora": "quora",
    "medium": "medium",
}


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def slugify(text: str) -> str:
    """Convert text to URL-safe slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[-\s]+", "-", text)
    return text.strip("-")


def validate_url(url: str) -> bool:
    """Basic URL validation."""
    parsed = urlparse(url)
    return bool(parsed.netloc) and bool(parsed.scheme)


class UTMLinkManager:
    """Builds, validates, and manages UTM-tagged URLs.

    Provides a consistent interface for creating campaign tracking links
    across all publishing platforms. Maintains a link registry for
    deduplication and auditing.
    """

    def __init__(self, registry_path: Optional[Path] = None):
        self.registry_path = registry_path or REGISTRY_PATH
        self._registry: dict[str, Any] = self._load_registry()

    # ── URL Building ───────────────────────────────────────────────────────────

    def build_url(
        self,
        base_url: str,
        source: str = "",
        medium: str = "social",
        campaign: str = "",
        term: Optional[str] = None,
        content: Optional[str] = None,
        campaign_type: Optional[str] = None,
        platform: Optional[str] = None,
        **extra_params,
    ) -> str:
        """Build a UTM-tagged URL.

        Args:
            base_url: The destination URL.
            source: utm_source (auto-filled from platform if omitted).
            medium: utm_medium.
            campaign: utm_campaign (auto-generated if omitted).
            term: utm_term (optional — for search keywords).
            content: utm_content (optional — for A/B testing).
            campaign_type: Use a campaign template for preset params.
            platform: Auto-fill source from platform name.
            **extra_params: Additional UTM params.

        Returns:
            Full URL with UTM parameters appended.
        """
        if not validate_url(base_url):
            raise ValueError(f"Invalid base URL: {base_url}")

        parsed = urlparse(base_url)

        # Resolve source
        if not source and platform:
            source = PLATFORM_SOURCES.get(platform.lower(), platform.lower())
        if not source and campaign_type:
            tmpl = CAMPAIGN_TEMPLATES.get(campaign_type, {})
            source = tmpl.get("source", "")
        if not source:
            source = "direct"

        # Auto-generate campaign name if missing
        if not campaign:
            campaign = self._auto_campaign(source, medium)

        # Build UTM params
        utm_params: dict[str, str] = {
            "utm_source": self._sanitize(source),
            "utm_medium": self._sanitize(medium),
            "utm_campaign": self._sanitize(campaign),
        }

        if term:
            utm_params["utm_term"] = self._sanitize(term)
        if content:
            utm_params["utm_content"] = self._sanitize(content)

        # Add any extra params (lowercase keys only)
        for k, v in extra_params.items():
            key = k.lower().replace("utm_", "utm_")
            if key.startswith("utm_"):
                utm_params[key] = self._sanitize(str(v))

        # Merge with existing query params
        existing_params = parse_qs(parsed.query, keep_blank_values=True)
        # Flatten parse_qs lists (take first value)
        merged: dict[str, str] = {
            k: v[0] if isinstance(v, list) else v
            for k, v in existing_params.items()
        }
        # UTM params override existing (don't double-up)
        merged.update(utm_params)

        # Rebuild URL
        new_query = urlencode(merged)
        result = urlunparse((
            parsed.scheme,
            parsed.netloc,
            parsed.path,
            parsed.params,
            new_query,
            parsed.fragment,
        ))

        # Log
        self._log_link_creation(result, source, medium, campaign)

        return result

    def batch_build(
        self,
        base_urls: list[str],
        source: str = "",
        medium: str = "social",
        campaign: str = "",
        platform: Optional[str] = None,
    ) -> list[str]:
        """Build UTM URLs for multiple base URLs."""
        return [
            self.build_url(url, source=source, medium=medium,
                           campaign=campaign, platform=platform)
            for url in base_urls
        ]

    def for_platform(
        self,
        base_url: str,
        platform: str,
        campaign_name: str = "",
        content_type: str = "post",
    ) -> str:
        """Create a platform-specific UTM URL.

        Convenience method that auto-fills the source and campaign
        based on platform.

        Args:
            base_url: Destination URL.
            platform: Target platform (tiktok, instagram, etc.).
            campaign_name: Optional campaign name override.
            content_type: Content category for campaign naming.

        Returns:
            UTM-tagged URL.
        """
        source = PLATFORM_SOURCES.get(platform.lower(), platform.lower())
        campaign = campaign_name or f"{source}_{content_type}_{datetime.now(timezone.utc).strftime('%Y-%m-%d')}"
        medium = "social"

        return self.build_url(base_url, source=source, medium=medium,
                              campaign=campaign)

    def for_campaign_type(
        self,
        base_url: str,
        campaign_type: str,
        **kwargs,
    ) -> str:
        """Create a URL using a predefined campaign template.

        Args:
            base_url: Destination URL.
            campaign_type: Template key (product_launch, social_post, etc.).
            **kwargs: Override template params or add extras.

        Returns:
            UTM-tagged URL.
        """
        template = CAMPAIGN_TEMPLATES.get(campaign_type)
        if not template:
            raise ValueError(f"Unknown campaign type: {campaign_type}. "
                             f"Available: {list(CAMPAIGN_TEMPLATES.keys())}")

        source = kwargs.pop("source", template["source"])
        medium = kwargs.pop("medium", template["medium"])
        campaign_prefix = template["campaign_prefix"]

        # Auto-build campaign name
        campaign = kwargs.pop("campaign", f"{campaign_prefix}_{slugify(kwargs.get('product_id', now_iso()))}")

        return self.build_url(
            base_url,
            source=source or "direct",
            medium=medium,
            campaign=campaign,
            **kwargs,
        )

    # ── Link Registry ──────────────────────────────────────────────────────────

    def register_link(self, url: str, metadata: Optional[dict] = None) -> str:
        """Register a link in the registry for tracking.

        Args:
            url: The full UTM-tagged URL.
            metadata: Optional metadata (platform, post_id, etc.).

        Returns:
            A unique link ID.
        """
        link_id = f"LNK-{int(time.time())}-{len(self._registry.get('links', [])) + 1}"

        entry = {
            "link_id": link_id,
            "url": url,
            "created_at": now_iso(),
            "metadata": metadata or {},
        }

        self._registry.setdefault("links", []).append(entry)
        self._save_registry()

        return link_id

    def list_links(
        self,
        platform: Optional[str] = None,
        campaign: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict]:
        """List registered links, optionally filtered."""
        links = self._registry.get("links", [])

        if platform:
            links = [
                l for l in links
                if l.get("metadata", {}).get("platform", "").lower() == platform.lower()
            ]
        if campaign:
            links = [
                l for l in links
                if campaign.lower() in l.get("url", "").lower()
            ]

        links.sort(key=lambda l: l.get("created_at", ""), reverse=True)
        return links[:limit]

    def get_link(self, link_id: str) -> Optional[dict]:
        """Get a registered link by ID."""
        for link in self._registry.get("links", []):
            if link.get("link_id") == link_id:
                return link
        return None

    def stats(self) -> dict:
        """Return UTM/Link Manager statistics."""
        links = self._registry.get("links", [])
        platform_counts: dict[str, int] = {}

        for link in links:
            plat = link.get("metadata", {}).get("platform", "unknown")
            platform_counts[plat] = platform_counts.get(plat, 0) + 1

        return {
            "total_links": len(links),
            "platforms_used": platform_counts,
            "templates_available": list(CAMPAIGN_TEMPLATES.keys()),
            "last_updated": now_iso(),
        }

    # ── Internal ───────────────────────────────────────────────────────────────

    def _auto_campaign(self, source: str, medium: str) -> str:
        """Auto-generate a campaign name."""
        date_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        return f"{source}_{medium}_{date_str}"

    def _sanitize(self, value: str) -> str:
        """Sanitize a parameter value (lowercase, spaces->plus)."""
        value = value.strip().lower()
        value = re.sub(r"[^\w\s\-_.]", "", value)
        value = value.replace(" ", "+")
        return value

    def _log_link_creation(
        self, url: str, source: str, medium: str, campaign: str
    ) -> None:
        """Log link creation to history."""
        entry = {
            "timestamp": now_iso(),
            "url": url,
            "utm_source": source,
            "utm_medium": medium,
            "utm_campaign": campaign,
        }
        try:
            with open(HISTORY_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry) + "\n")
        except OSError:
            pass

    def _load_registry(self) -> dict[str, Any]:
        """Load link registry from disk."""
        if self.registry_path.exists():
            try:
                return json.loads(self.registry_path.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                pass
        return {"links": [], "last_updated": now_iso()}

    def _save_registry(self) -> None:
        """Persist link registry to disk."""
        self._registry["last_updated"] = now_iso()
        try:
            self.registry_path.write_text(
                json.dumps(self._registry, indent=2), encoding="utf-8"
            )
        except OSError as e:
            logger.error(f"Failed to save link registry: {e}")


# ── CLI ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="UTM / Link Manager")
    parser.add_argument("url", nargs="?", help="Base URL to tag")
    parser.add_argument("--source", help="utm_source")
    parser.add_argument("--medium", default="social", help="utm_medium")
    parser.add_argument("--campaign", help="utm_campaign")
    parser.add_argument("--term", help="utm_term")
    parser.add_argument("--content", help="utm_content")
    parser.add_argument("--platform", help="Auto-fill source from platform")
    parser.add_argument("--type", dest="campaign_type",
                        help=f"Campaign template: {list(CAMPAIGN_TEMPLATES.keys())}")
    parser.add_argument("--register", action="store_true",
                        help="Register link after building")
    parser.add_argument("--list", action="store_true", help="List registered links")
    parser.add_argument("--stats", action="store_true", help="Show stats")

    args = parser.parse_args()
    um = UTMLinkManager()

    if args.url:
        try:
            if args.campaign_type:
                url = um.for_campaign_type(
                    args.url, args.campaign_type,
                    source=args.source, medium=args.medium,
                    campaign=args.campaign,
                    term=args.term, content=args.content,
                )
            else:
                url = um.build_url(
                    args.url,
                    source=args.source or "",
                    medium=args.medium,
                    campaign=args.campaign or "",
                    term=args.term,
                    content=args.content,
                    platform=args.platform,
                )
            print(url)

            if args.register:
                link_id = um.register_link(url, metadata={"source": args.source, "platform": args.platform})
                print(f"Registered: {link_id}")

        except ValueError as e:
            print(f"Error: {e}")

    elif args.list:
        links = um.list_links()
        for l in links:
            print(f"  {l['link_id']:20s} {l['created_at'][:19]}  {l['url'][:80]}...")

    elif args.stats:
        s = um.stats()
        print(json.dumps(s, indent=2))

    else:
        parser.print_help()
