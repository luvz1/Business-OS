"""Gumroad REST API v2 Client — Core API wrapper for Gumroad marketplace.

Handles authentication, rate-limiting, and all Gumroad API endpoints
used by the Gumroad Manager V2 and downstream analytics modules.

Usage:
    from gumroad_client import GumroadClient

    client = GumroadClient()
    products = client.list_products()
    sales = client.list_sales()
"""

from __future__ import annotations

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional
from urllib.parse import urlencode

import requests

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent.parent
ENV_PATH = BUSINESS_DIR.parent.parent / ".env"
DPB_ENV_PATH = BUSINESS_DIR / ".env"


# ── Helpers ────────────────────────────────────────────────────────────────────

def _load_api_key() -> str:
    """Load GUMROAD_API_KEY from environment or .env file."""
    key = os.getenv("GUMROAD_API_KEY")
    if key:
        return key.strip()

    # Check multiple .env locations in order
    for env_path in [ENV_PATH, DPB_ENV_PATH]:
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8").splitlines():
                line = line.strip()
                if line.startswith("GUMROAD_API_KEY="):
                    val = line.split("=", 1)[1].strip()
                    if val:
                        return val

    raise RuntimeError(
        "GUMROAD_API_KEY not found in environment or .env file. "
        "Ensure it is set in the root .env or Businesses/Digital-Products-Business/.env file."
    )


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ═══════════════════════════════════════════════════════════════════════════════
# GUMROAD API CLIENT
# ═══════════════════════════════════════════════════════════════════════════════


class GumroadClient:
    """Thin REST client for the Gumroad API v2.

    Docs: https://app.gumroad.com/api
    Base: https://api.gumroad.com/v2
    Auth: Bearer token (access token)
    """

    BASE_URL = "https://api.gumroad.com/v2"
    MAX_RETRIES = 3
    RETRY_DELAY = 1.0  # seconds

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or _load_api_key()
        self._session: requests.Session | None = None
        self._last_request_time = 0.0
        self._min_interval = 0.3  # 300ms between requests (rate limit safety)

    # ── Session Management ─────────────────────────────────────────────────

    @property
    def session(self) -> requests.Session:
        if self._session is None:
            self._session = requests.Session()
            self._session.headers.update({
                "Authorization": f"Bearer {self.api_key}",
                "Accept": "application/json",
                "User-Agent": "Business-OS/GumroadManagerV2/1.0",
            })
        return self._session

    def _throttle(self):
        """Ensure minimum interval between requests to avoid rate limits."""
        elapsed = time.time() - self._last_request_time
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_request_time = time.time()

    def _request(
        self,
        method: str,
        path: str,
        params: Optional[dict] = None,
        data: Optional[dict] = None,
    ) -> dict:
        """Make an authenticated request to the Gumroad API."""
        url = f"{self.BASE_URL}{path}"
        self._throttle()

        for attempt in range(self.MAX_RETRIES):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    params=params,
                    data=data,
                    timeout=30,
                )
                response.raise_for_status()
                body = response.json()

                if not body.get("success", True):
                    raise GumroadAPIError(
                        f"API returned success=false for {method} {path}: "
                        f"{body.get('message', 'Unknown error')}",
                        response=body,
                    )
                return body

            except requests.exceptions.RequestException as exc:
                if attempt < self.MAX_RETRIES - 1:
                    time.sleep(self.RETRY_DELAY * (attempt + 1))
                    continue
                raise GumroadAPIError(
                    f"Request failed after {self.MAX_RETRIES} retries: {exc}"
                ) from exc

    # ── Products ────────────────────────────────────────────────────────────

    def list_products(self) -> list[dict]:
        """Fetch all products from the Gumroad store.

        Returns:
            List of product dicts with fields: id, name, price, url, tags,
            sales_count, sales_usd_cents, published, etc.
        """
        body = self._request("GET", "/products")
        return body.get("products", [])

    def get_product(self, product_id: str) -> Optional[dict]:
        """Get a single product by its Gumroad ID.

        Args:
            product_id: The Gumroad product ID (e.g. "bCmzbdWNTVTwJeTFHYExvA==")

        Returns:
            Product dict, or None if not found.
        """
        try:
            body = self._request("GET", f"/products/{product_id}")
            return body.get("product")
        except GumroadAPIError:
            return None

    def update_product(
        self,
        product_id: str,
        *,
        name: Optional[str] = None,
        description: Optional[str] = None,
        price: Optional[int] = None,
        custom_permalink: Optional[str] = None,
        tags: Optional[list[str]] = None,
        custom_summary: Optional[str] = None,
        custom_receipt: Optional[str] = None,
        preview_url: Optional[str] = None,
        **extra_fields,
    ) -> dict:
        """Update a product's properties on Gumroad.

        Args:
            product_id: The Gumroad product ID to update.
            name: New product name/title.
            description: New HTML description.
            price: New price in cents (e.g. 1700 for $17.00).
            custom_permalink: New URL slug.
            tags: New list of tag strings (max 5).
            custom_summary: Short SEO summary.
            custom_receipt: Custom receipt note.
            preview_url: Publicly accessible URL for the product cover/preview image.
            **extra_fields: Any other Gumroad API fields.

        Returns:
            Updated product dict.
        """
        payload: dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if description is not None:
            payload["description"] = description
        if price is not None:
            payload["price"] = price
        if custom_permalink is not None:
            payload["custom_permalink"] = custom_permalink
        if tags is not None:
            payload["tags"] = ",".join(tags[:5])
        if custom_summary is not None:
            payload["custom_summary"] = custom_summary
        if custom_receipt is not None:
            payload["custom_receipt"] = custom_receipt
        if preview_url is not None:
            payload["preview_url"] = preview_url
        payload.update(extra_fields)

        body = self._request("PUT", f"/products/{product_id}", data=payload)
        return body.get("product", body)

    def create_product(
        self,
        *,
        name: str,
        description: str = "",
        price: int = 0,
        tags: Optional[list[str]] = None,
        preview_url: Optional[str] = None,
    ) -> dict:
        """Create a new product on Gumroad.

        Args:
            name: Product title (required).
            description: HTML product description.
            price: Price in cents (e.g. 1700 for $17.00).
            tags: Up to 5 tag strings.
            preview_url: Publicly accessible URL for the product cover/preview image.

        Returns:
            Created product dict.
        """
        payload: dict[str, Any] = {
            "name": name,
        }
        if description:
            payload["description"] = description
        if price > 0:
            payload["price"] = price
        if tags:
            payload["tags"] = ",".join(tags[:5])
        if preview_url:
            payload["preview_url"] = preview_url

        body = self._request("POST", "/products", data=payload)
        return body.get("product", body)

    # ── Sales & Subscribers ─────────────────────────────────────────────────

    def list_sales(
        self,
        *,
        page: int = 1,
        per_page: int = 50,
        after: Optional[str] = None,
        before: Optional[str] = None,
        product_id: Optional[str] = None,
    ) -> list[dict]:
        """Fetch sales from the Gumroad store.

        Args:
            page: Page number (1-indexed).
            per_page: Results per page (max 100).
            after: ISO date string — only sales after this date.
            before: ISO date string — only sales before this date.
            product_id: Filter to a specific product.

        Returns:
            List of sale dicts with fields: id, email, price_cents,
            product_name, created_at, etc.
        """
        params: dict[str, Any] = {"page": page}
        if per_page:
            params["per_page"] = min(per_page, 100)
        if after:
            params["after"] = after
        if before:
            params["before"] = before
        if product_id:
            params["product_id"] = product_id

        body = self._request("GET", "/sales", params=params)
        return body.get("sales", [])

    def list_all_sales(self, **kwargs) -> list[dict]:
        """Fetch ALL sales by paginating through all pages.

        Args:
            **kwargs: Same as list_sales() but page/per_page are auto-managed.

        Returns:
            Complete list of all sales.
        """
        all_sales = []
        page = 1
        while True:
            batch = self.list_sales(page=page, per_page=100, **kwargs)
            if not batch:
                break
            all_sales.extend(batch)
            page += 1
            if len(batch) < 100:
                break
        return all_sales

    def list_subscriptions(self, *args, **kwargs) -> list[dict]:
        """Fetch subscriptions (for membership/tiered products)."""
        body = self._request("GET", "/resource/subscriptions")
        return body.get("subscriptions", [])

    # ── Utility ─────────────────────────────────────────────────────────────

    def find_product_by_permalink(self, permalink: str) -> Optional[dict]:
        """Find a product by its custom permalink (URL slug).

        Args:
            permalink: The custom_permalink field (e.g. "the-calm-mind-blueprint").

        Returns:
            Product dict or None.
        """
        for p in self.list_products():
            if p.get("custom_permalink") == permalink:
                return p
        return None

    def find_product_by_name(self, name: str) -> Optional[dict]:
        """Find a product by its name (case-insensitive partial match)."""
        name_lower = name.lower()
        for p in self.list_products():
            if name_lower in p.get("name", "").lower():
                return p
        return None

    def health_check(self) -> dict:
        """Verify API connectivity and return store overview.

        Returns:
            Dict with status, product_count, products, and timestamps.
        """
        try:
            products = self.list_products()
            return {
                "status": "connected",
                "product_count": len(products),
                "products": [
                    {
                        "id": p.get("id", ""),
                        "name": p.get("name", ""),
                        "price_cents": p.get("price", 0),
                        "price_dollars": p.get("price", 0) / 100,
                        "sales": p.get("sales_count", 0),
                        "permalink": p.get("custom_permalink", ""),
                        "published": p.get("published", False),
                    }
                    for p in products
                ],
                "sales_total": sum(p.get("sales_count", 0) for p in products),
                "checked_at": _now_iso(),
            }
        except Exception as exc:
            return {
                "status": "error",
                "error": str(exc),
                "checked_at": _now_iso(),
            }


# ═══════════════════════════════════════════════════════════════════════════════
# EXCEPTIONS
# ═══════════════════════════════════════════════════════════════════════════════


class GumroadAPIError(Exception):
    """Raised when the Gumroad API returns an error or request fails."""

    def __init__(self, message: str, response: Optional[dict] = None):
        super().__init__(message)
        self.response = response


# ═══════════════════════════════════════════════════════════════════════════════
# CLI — Quick API Check
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Gumroad API Client — Quick operations")
    parser.add_argument("--mode", choices=["health", "products", "sales", "product"],
                        default="health", help="Operation mode")
    parser.add_argument("--product-id", type=str, default="",
                        help="Product ID for --mode product")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")

    args = parser.parse_args()
    client = GumroadClient()

    if args.mode == "health":
        result = client.health_check()
        if args.json:
            print(json.dumps(result, indent=2))
        else:
            status = result["status"]
            count = result.get("product_count", 0)
            sales = result.get("sales_total", 0)
            print(f"\n[GUMROAD API] Status: {status}")
            print(f"  Products: {count}")
            print(f"  Total sales (all products): {sales}")
            print(f"  Checked at: {result.get('checked_at', '?')}")
            for p in result.get("products", []):
                icon = "[PUB]" if p["published"] else "[DRF]"
                print(f"  {icon} ${p['price_dollars']:.2f}  {p['name'][:55]:<55}  {p['id'][:12]}...")

    elif args.mode == "products":
        products = client.list_products()
        if args.json:
            print(json.dumps(products, indent=2, default=str))
        else:
            print(f"\nGumroad Products ({len(products)}):")
            for p in products:
                pub = "PUB" if p.get("published") else "DRF"
                print(f"  [{pub}] ${p.get('price', 0)/100:.2f}  {p.get('name','')[:60]:<60} "
                      f"sales={p.get('sales_count',0)}  {p.get('id','')[:12]}...")

    elif args.mode == "sales":
        sales = client.list_all_sales()
        if args.json:
            print(json.dumps(sales, indent=2, default=str))
        else:
            print(f"\nGumroad Sales ({len(sales)}):")
            for s in sales:
                print(f"  ${s.get('price_cents',0)/100:.2f}  {s.get('product_name','')[:45]:<45}  "
                      f"{s.get('email','?')}  {s.get('created_at','?')}")
            if not sales:
                print("  (no sales yet)")

    elif args.mode == "product":
        if not args.product_id:
            parser.error("--product-id is required for mode=product")
        product = client.get_product(args.product_id)
        if args.json:
            print(json.dumps(product, indent=2, default=str))
        elif product:
            print(f"\nProduct: {product.get('name', '?')}")
            print(f"  Price: ${product.get('price',0)/100:.2f}")
            print(f"  URL: {product.get('short_url', '?')}")
            print(f"  Sales: {product.get('sales_count', 0)}")
            print(f"  Tags: {', '.join(product.get('tags', []))}")
        else:
            print(f"\nProduct not found: {args.product_id}")
