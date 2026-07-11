"""Sales Tracker — Gumroad sales fetching and local sales store.

Fetches sales data from Gumroad API (recent sales, product sales) and
maintains a local JSON store for fast access and historic tracking.

Usage:
    from sales_tracker import SalesTracker

    tracker = SalesTracker()
    sales = tracker.fetch_recent_sales()
    product_sales = tracker.fetch_product_sales(permalinks=["nsr-toolkit"])
    summary = tracker.get_summary()
"""

from __future__ import annotations

import json
import logging
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional

logger = logging.getLogger(__name__)

# ── Load .env ─────────────────────────────────────────────────────────────────
_ENV_PATH = Path(__file__).resolve().parent.parent.parent.parent.parent / ".env"
try:
    from dotenv import load_dotenv
    if _ENV_PATH.exists():
        load_dotenv(str(_ENV_PATH))
except ImportError:
    pass

# ── Paths ──────────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent / "output" / "email-sales"
SALES_DIR = OUTPUT_DIR / "sales"
SALES_CACHE_FILE = SALES_DIR / "sales_cache.json"
DAILY_SALES_FILE = SALES_DIR / "daily_sales.json"
ERROR_LOG_FILE = OUTPUT_DIR / "logs" / "errors.jsonl"

for d in [SALES_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Product Registry ───────────────────────────────────────────────────────────

PRODUCTS = {
    "the-calm-mind-blueprint": {
        "name": "The Calm Mind Blueprint",
        "price": 25.0,
        "variable": True,  # Pay-what-you-want
    },
    "nsr-toolkit": {
        "name": "Nervous System Regulation Toolkit",
        "price": 17.0,
        "variable": False,
    },
    "anxiety-reset-guide": {
        "name": "5-Minute Anxiety Reset Guide",
        "price": 0.0,
        "variable": False,
    },
    "nsr-course": {
        "name": "Nervous System Regulation Course",
        "price": 27.0,
        "variable": False,
    },
    "nsr-ebook": {
        "name": "Nervous System Regulation eBook",
        "price": 0.0,
        "variable": False,
    },
}

PRODUCT_CATEGORIES = {
    "paid": ["the-calm-mind-blueprint", "nsr-toolkit", "nsr-course"],
    "free": ["anxiety-reset-guide", "nsr-ebook"],
}

SALES_ENDPOINT_OFFSET = timedelta(hours=2)  # Gumroad updates with some delay


# ── Sales Tracker ──────────────────────────────────────────────────────────────

class SalesTracker:
    """Gumroad sales data fetcher and local store.

    Manages:
      - Fetching recent sales from Gumroad API
      - Aggregating sales per product
      - Maintaining a local sales cache (append-only)
      - Daily sales summaries
      - Revenue calculations
    """

    def __init__(self):
        self._api_key = os.getenv("GUMROAD_API_KEY", "")

    @property
    def configured(self) -> bool:
        """Check if the Gumroad API key is configured."""
        return bool(self._api_key) and self._api_key != "your-gumroad-api-key-here"

    # ── API Helpers ─────────────────────────────────────────────────────────

    def _api_get(self, endpoint: str, params: Optional[dict] = None) -> dict:
        """Make a GET request to the Gumroad API."""
        if not self.configured:
            return {"success": False, "error": "GUMROAD_API_KEY not configured"}

        url = f"https://api.gumroad.com/v2/{endpoint}"
        data = urllib.parse.urlencode({"access_token": self._api_key, **(params or {})}).encode()
        req = urllib.request.Request(url, data=data, method="GET")
        req.add_header("User-Agent", "blueprint-studios/1.0")

        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode("utf-8", errors="replace")[:500]
            logger.error(f"Gumroad API HTTP {e.code}: {error_body}")
            return {"success": False, "error": f"HTTP {e.code}: {error_body}"}
        except Exception as e:
            logger.error(f"Gumroad API error: {e}")
            return {"success": False, "error": str(e)[:500]}

    # ── Sales Fetching ──────────────────────────────────────────────────────

    def fetch_recent_sales(self, limit: int = 50) -> list[dict]:
        """Fetch the most recent sales from Gumroad.

        Args:
            limit: Number of sales to fetch (max 100 per page).

        Returns:
            List of sale dicts with keys: id, email, product_name, permalink,
            price, currency, created_at, refunded, etc.
        """
        result = self._api_get("sales", {"after": limit})
        if not result.get("success"):
            logger.warning(f"Failed to fetch sales: {result.get('error')}")
            return []
        sales = result.get("sales", [])
        self._cache_sales(sales)
        return sales

    def fetch_product_sales(self, permalinks: Optional[list[str]] = None) -> dict[str, list[dict]]:
        """Fetch sales grouped by product permalink.

        Args:
            permalinks: List of product permalinks to fetch. Fetches all products if None.

        Returns:
            Dict mapping permalink -> list of sale dicts.
        """
        targets = permalinks or list(PRODUCTS.keys())
        grouped: dict[str, list[dict]] = {}
        for permalink in targets:
            result = self._api_get(f"products/{permalink}/sales")
            if result.get("success"):
                sales = result.get("sales", [])
                grouped[permalink] = sales
                self._cache_sales(sales)
            else:
                logger.warning(f"Failed to fetch sales for {permalink}: {result.get('error')}")
                grouped[permalink] = []
        return grouped

    # ── Local Cache ─────────────────────────────────────────────────────────

    def _cache_sales(self, sales: list[dict]) -> None:
        """Append new sales to the local cache file (deduplicated by id)."""
        if not sales:
            return
        existing = self._load_cache()
        seen = {s.get("id") for s in existing}
        new = [s for s in sales if s.get("id") and s["id"] not in seen]
        if not new:
            return
        all_sales = existing + new
        SALES_CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(SALES_CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(all_sales, f, indent=2, default=str)

    def _load_cache(self) -> list[dict]:
        """Load all cached sales from disk."""
        if SALES_CACHE_FILE.exists():
            try:
                with open(SALES_CACHE_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return []
        return []

    # ── Summaries ───────────────────────────────────────────────────────────

    def get_product_totals(self) -> dict[str, dict]:
        """Return aggregate sales per product from local cache.

        Returns:
            Dict mapping permalink -> {
                total_sales, total_revenue, unique_customers, last_sale
            }
        """
        cache = self._load_cache()
        totals: dict = {}

        for permalink, info in PRODUCTS.items():
            product_sales = [s for s in cache if s.get("permalink") == permalink]
            paid = [s for s in product_sales if not s.get("refunded")]
            totals[permalink] = {
                "name": info["name"],
                "total_sales": len(product_sales),
                "paid_sales": len(paid),
                "total_revenue": sum(float(s.get("formatted_price", "0").replace("$", "").replace(",", "")) for s in paid),
                "unique_customers": len({s.get("email") for s in paid if s.get("email")}),
                "last_sale": max(
                    (s.get("created_at", "") for s in paid if s.get("created_at")),
                    default="",
                ),
            }

        return totals

    def get_daily_sales(self, days: int = 30) -> list[dict]:
        """Return daily sales aggregates for the last N days."""
        cache = self._load_cache()
        daily: dict[str, dict] = {}

        for sale in cache:
            created = sale.get("created_at", "")
            day = created[:10] if created else ""
            if not day:
                continue
            if day not in daily:
                daily[day] = {"date": day, "sales": 0, "revenue": 0.0, "refunds": 0}
            if sale.get("refunded"):
                daily[day]["refunds"] += 1
            else:
                price = float(sale.get("formatted_price", "0").replace("$", "").replace(",", ""))
                daily[day]["sales"] += 1
                daily[day]["revenue"] += price

        # Sort by date descending, limit to N days
        cutoff = (datetime.now(timezone.utc) - timedelta(days=days)).strftime("%Y-%m-%d")
        result = sorted(
            [v for v in daily.values() if v["date"] >= cutoff],
            key=lambda x: x["date"],
            reverse=True,
        )

        # Persist daily file
        DAILY_SALES_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(DAILY_SALES_FILE, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)

        return result

    def get_summary(self) -> dict:
        """Return an overall sales summary."""
        prod_totals = self.get_product_totals()
        total_revenue = sum(p["total_revenue"] for p in prod_totals.values())
        total_sales = sum(p["paid_sales"] for p in prod_totals.values())
        total_customers = sum(p["unique_customers"] for p in prod_totals.values())

        # Revenue breakdown by category
        paid_revenue = sum(
            p["total_revenue"]
            for permalink, p in prod_totals.items()
            if permalink in PRODUCT_CATEGORIES["paid"]
        )
        free_downloads = sum(
            p["total_sales"]
            for permalink, p in prod_totals.items()
            if permalink in PRODUCT_CATEGORIES["free"]
        )

        return {
            "total_sales": total_sales,
            "total_revenue": round(total_revenue, 2),
            "total_unique_customers": total_customers,
            "avg_revenue_per_customer": round(total_revenue / total_customers, 2) if total_customers else 0.0,
            "paid_revenue": round(paid_revenue, 2),
            "free_downloads": free_downloads,
            "products": prod_totals,
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }

    # ── Product helpers ─────────────────────────────────────────────────────

    @staticmethod
    def get_product_info(permalink: str) -> Optional[dict]:
        """Get product metadata by permalink."""
        return PRODUCTS.get(permalink)

    @staticmethod
    def list_products(category: Optional[str] = None) -> dict[str, dict]:
        """List all products, optionally filtered by category (paid/free)."""
        if category:
            permalinks = PRODUCT_CATEGORIES.get(category, [])
            return {p: PRODUCTS[p] for p in permalinks if p in PRODUCTS}
        return dict(PRODUCTS)

    @staticmethod
    def get_gumroad_link(permalink: str) -> str:
        """Get the Gumroad purchase link for a product."""
        return f"https://blueprintstudios.gumroad.com/l/{permalink}"


def validate_gumroad_config() -> dict:
    """Validate Gumroad configuration and return status."""
    tracker = SalesTracker()
    if not tracker.configured:
        return {"configured": False, "error": "GUMROAD_API_KEY not configured"}

    # Test connection with a lightweight call
    test = tracker._api_get("sales", {"after": 1})
    return {
        "configured": True,
        "api_reachable": test.get("success", False),
        "products_available": len(PRODUCTS),
        "paid_products": len(PRODUCT_CATEGORIES["paid"]),
        "free_products": len(PRODUCT_CATEGORIES["free"]),
    }
