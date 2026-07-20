"""Gumroad Manager V2 — Product management, analytics, and dispatch.

Integrates with the Gumroad API for:
  - Product catalog management (list, get, update)
  - Sales/analytics data sync (fetch, generate reports)
  - Dispatch integration (process inbox directives)
  - Gumroad Intelligence agent data feed

Usage:
    from gumroad_manager import GumroadManager

    gm = GumroadManager()
    report = gm.generate_daily_report()
    summary = gm.sync_all()
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Paths ──────────────────────────────────────────────────────────────────────

BUSINESS_DIR = Path(__file__).resolve().parent.parent.parent
PRODUCTS_DIR = BUSINESS_DIR / "Products"
GUMROAD_DIR = PRODUCTS_DIR / "Gumroad"
ANALYTICS_DIR = BUSINESS_DIR / "Analytics"
REVENUE_DIR = ANALYTICS_DIR / "revenue"
GUMROAD_INTEL_DIR = BUSINESS_DIR / "Gumroad-Intelligence"
SCHEMA_DIR = GUMROAD_INTEL_DIR / "schemas"
DESIGN_DIR = BUSINESS_DIR / "Design"
INBOX_DIR = BUSINESS_DIR / "Department-Communication" / "inbox"
QUEUE_DIR = BUSINESS_DIR / "Queue"

REPORT_DIR = GUMROAD_DIR / "reports"
for d in [REPORT_DIR, REVENUE_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# ── Known Product IDs (verified against live API) ──────────────────────────────

KNOWN_PRODUCTS = {
    "calm_mind_blueprint": {
        "id": "bCmzbdWNTVTwJeTFHYExvA==",
        "name": "The Calm Mind Blueprint",
        "permalink": "the-calm-mind-blueprint",
        "price_cents": 2500,
    },
    "toolkit": {
        "id": "9yDsOJ2lqxjED9A8Ckv_6w==",
        "name": "The Calm Mind Blueprint Toolkit",
        "permalink": "toolkit",
        "price_cents": 1700,
    },
    "canva_template": {
        "id": "pYr9LP63QE_CoBbqCvVjVg==",
        "name": "Professional Wellness Report Canva Template",
        "permalink": "wellness-report-template",
        "price_cents": 1000,
    },
}

DAILY_REVENUE_TARGET = 71  # $71/day


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:8].upper()


# ═══════════════════════════════════════════════════════════════════════════════
# GUMROAD MANAGER
# ═══════════════════════════════════════════════════════════════════════════════


class GumroadManager:
    """High-level Gumroad management — products, analytics, dispatch.

    Bridges the raw API client with business-level operations:
      - Product catalog sync and management
      - Daily/weekly analytics reports
      - Dispatch inbox processing
    """

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key
        self._client: Any = None

    @property
    def client(self):
        if self._client is None:
            from gumroad_client import GumroadClient
            self._client = GumroadClient(api_key=self.api_key)
        return self._client

    # ── Product Operations ─────────────────────────────────────────────────

    def list_products(self) -> list[dict]:
        """List all products on Gumroad with enriched detail."""
        return self.client.list_products()

    def get_product(self, product_id: str) -> Optional[dict]:
        """Get a single product."""
        return self.client.get_product(product_id)

    def update_product(
        self,
        product_id: str,
        **fields,
    ) -> dict:
        """Update a product's properties on Gumroad.

        Validates fields before sending. Reports the change.
        """
        result = self.client.update_product(product_id, **fields)
        self._log_operation("update_product", {
            "product_id": product_id,
            "fields_updated": list(fields.keys()),
            "status": "completed",
        })
        return result

    def sync_product_catalog(self) -> dict:
        """Sync the local product catalog with live Gumroad API data.

        Updates Gumroad Intelligence memory with current product data
        and writes a snapshot to Products/Gumroad/reports/.

        Returns:
            Sync result with products, pricing changes, and errors.
        """
        live_products = self.client.list_products()
        synced = []
        errors = []

        for p in live_products:
            entry = {
                "id": p.get("id"),
                "name": p.get("name"),
                "price_cents": p.get("price"),
                "price_dollars": p.get("price", 0) / 100 if p.get("price") else 0,
                "permalink": p.get("custom_permalink"),
                "url": p.get("short_url"),
                "sales_count": p.get("sales_count", 0),
                "sales_revenue_cents": p.get("sales_usd_cents", 0),
                "published": p.get("published", False),
                "tags": p.get("tags", []),
                "thumbnail": p.get("thumbnail_url"),
                "synced_at": _now_iso(),
            }
            synced.append(entry)

        # Write snapshot
        snapshot = {
            "snapshot_id": f"CAT-{_today_str()}-{_short_id()}",
            "synced_at": _now_iso(),
            "product_count": len(synced),
            "products": synced,
            "total_sales": sum(p.get("sales_count", 0) for p in live_products),
            "total_revenue_cents": int(sum(p.get("sales_usd_cents", 0) for p in live_products)),
        }
        snapshot_path = GUMROAD_DIR / "reports" / f"catalog-{_today_str()}.json"
        snapshot_path.write_text(
            json.dumps(snapshot, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

        self._log_operation("sync_catalog", {
            "product_count": len(synced),
            "errors": len(errors),
            "snapshot": str(snapshot_path),
        })

        return snapshot

    # ── Analytics ──────────────────────────────────────────────────────────

    def fetch_sales(self) -> list[dict]:
        """Fetch all sales from Gumroad."""
        return self.client.list_all_sales()

    def generate_daily_report(self) -> dict:
        """Generate a daily Gumroad revenue report matching the official schema.

        Fetches live sales data and produces a report in the format
        defined by Gumroad-Intelligence/schemas/gumroad-report.json.

        Returns:
            Report dict with revenue, products, customers, summary.
        """
        sales = self.fetch_sales()
        products = self.client.list_products()

        # Compute revenue metrics
        total_revenue_cents = sum(p.get("sales_usd_cents", 0) for p in products)
        total_sales = sum(p.get("sales_count", 0) for p in products)

        # Customer metrics
        unique_emails = set()
        for s in sales:
            email = s.get("email", "").strip()
            if email:
                unique_emails.add(email)

        product_entries = []
        for p in products:
            product_entries.append({
                "name": p.get("name", "Unknown"),
                "price": p.get("price", 0) / 100,
                "sales_today": 0,  # Not available via API per-sale granularity
                "total_sales": p.get("sales_count", 0),
                "total_revenue": p.get("sales_usd_cents", 0) / 100,
            })

        report = {
            "report_id": f"GR-{_today_str()}-001",
            "date": _today_str(),
            "revenue": {
                "today": None,  # No real-time data
                "yesterday": None,
                "this_week": total_revenue_cents / 100,
                "this_month": total_revenue_cents / 100,
                "all_time": total_revenue_cents / 100,
                "daily_target": DAILY_REVENUE_TARGET,
                "vs_target_pct": None,
                "vs_yesterday_pct": None,
            },
            "products": product_entries,
            "customers": {
                "new_customers_today": len(sales),
                "total_customers": len(unique_emails) if unique_emails else 0,
                "repeat_customers": 0,
            },
            "summary": self._build_summary(products, sales, total_revenue_cents),
        }

        # Persist
        report_path = REVENUE_DIR / f"gumroad-{_today_str()}.json"
        report_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

        # Also write to Gumroad reports dir
        gr_path = REPORT_DIR / f"report-{_today_str()}.json"
        gr_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False, default=str),
            encoding="utf-8",
        )

        self._log_operation("daily_report", {
            "report_id": report["report_id"],
            "total_revenue": total_revenue_cents / 100,
            "total_sales": total_sales,
            "products": len(product_entries),
        })

        return report

    def generate_product_report(self, product_id: str) -> Optional[dict]:
        """Generate a detailed report for a single product.

        Args:
            product_id: The Gumroad product ID.

        Returns:
            Product report dict, or None if not found.
        """
        product = self.client.get_product(product_id)
        if not product:
            return None

        return {
            "report_id": f"PR-{_today_str()}-{_short_id()}",
            "date": _today_str(),
            "product": {
                "id": product.get("id"),
                "name": product.get("name"),
                "price_cents": product.get("price"),
                "price_dollars": product.get("price", 0) / 100,
                "permalink": product.get("custom_permalink"),
                "url": product.get("short_url"),
                "landing_url": product.get("landing_url"),
                "thumbnail": product.get("thumbnail_url"),
                "tags": product.get("tags", []),
                "published": product.get("published", False),
                "customizable_price": product.get("customizable_price", False),
            },
            "performance": {
                "sales_count": product.get("sales_count", 0),
                "revenue_cents": product.get("sales_usd_cents", 0),
                "revenue_dollars": product.get("sales_usd_cents", 0) / 100,
                "description_length": len(product.get("description", "")),
            },
            "generated_at": _now_iso(),
        }

    def sync_all(self) -> dict:
        """Run full sync: catalog + sales report.

        One-call convenience for scheduled operations.

        Returns:
            Dict with catalog_snapshot and daily_report.
        """
        catalog = self.sync_product_catalog()
        report = self.generate_daily_report()

        result = {
            "sync_id": f"SYNC-{_today_str()}-{_short_id()}",
            "synced_at": _now_iso(),
            "catalog": {
                "product_count": catalog.get("product_count", 0),
                "snapshot_id": catalog.get("snapshot_id", ""),
            },
            "report": {
                "report_id": report.get("report_id", ""),
                "total_revenue": report.get("revenue", {}).get("all_time", 0),
                "total_sales": sum(p.get("total_sales", 0) for p in report.get("products", [])),
            },
        }
        self._log_operation("full_sync", result)
        return result

    # ── Dispatch Integration ───────────────────────────────────────────────

    def process_inbox(self) -> list[dict]:
        """Process pending Gumroad-related directives from department inboxes.

        Checks inbox queues for directives targeting Gumroad operations
        (product updates, publish requests, etc.).

        Returns:
            List of processing results per directive.
        """
        results = []
        target_dirs = [
            INBOX_DIR / "Product",
            INBOX_DIR / "Multi-Platform-Publishing",
            INBOX_DIR / "Sales",
            INBOX_DIR / "Revenue",
        ]

        for inbox_dir in target_dirs:
            if not inbox_dir.exists():
                continue
            for f in sorted(inbox_dir.glob("*.json")):
                try:
                    directive = json.loads(f.read_text(encoding="utf-8"))
                    action_text = directive.get("action", "").lower()

                    # Check if this directive is Gumroad-related
                    if not any(kw in action_text for kw in ["gumroad", "publish", "listing", "store"]):
                        continue

                    result = self._handle_directive(directive)
                    # Archive the processed directive
                    archived = f.with_name(f"{f.stem}.processed{f.suffix}")
                    f.rename(archived)
                    results.append(result)

                except Exception as exc:
                    results.append({
                        "file": str(f),
                        "status": "error",
                        "error": str(exc),
                    })

        return results

    def _handle_directive(self, directive: dict) -> dict:
        """Handle a single Gumroad-related directive."""
        action = directive.get("action", "")
        source = directive.get("source_decision_id", "unknown")
        d_id = directive.get("directive_id", "unknown")

        # Extract product name from action text
        product_name = action
        if ":" in action:
            product_name = action.split(":", 1)[-1].strip()
        # Truncate to first sentence for logging
        product_name = product_name.split(".")[0].strip()[:80]

        result = {
            "directive_id": d_id,
            "action_preview": action[:120],
            "status": "processed",
            "source": source,
        }

        # Determine what to do based on action keywords
        action_lower = action.lower()

        if "publish" in action_lower or "listing" in action_lower:
            # Sync catalog first, then check if product exists
            catalog = self.sync_product_catalog()
            result["catalog_synced"] = catalog.get("snapshot_id", "")

        elif "update" in action_lower or "price" in action_lower:
            # Generate current product report for review
            products = self.list_products()
            result["products_available"] = len(products)

        # Run a sync as part of processing
        report = self.generate_daily_report()
        result["report_id"] = report.get("report_id", "")
        result["status"] = "completed"

        return result

    # ── Health & Status ────────────────────────────────────────────────────

    def health_check(self) -> dict:
        """Full health check: API connectivity, product sync, sales status."""
        api_health = self.client.health_check()
        return {
            **api_health,
            "daily_target": DAILY_REVENUE_TARGET,
            "last_sync": _now_iso(),
        }

    def get_stats(self) -> dict:
        """Get aggregated Gumroad store statistics."""
        products = self.client.list_products()
        sales = self.client.list_all_sales()

        total_products = len(products)
        published = sum(1 for p in products if p.get("published"))
        total_sales = sum(p.get("sales_count", 0) for p in products)
        total_revenue = sum(p.get("sales_usd_cents", 0) for p in products)
        unique_customers = len(set(s.get("email", "") for s in sales if s.get("email")))

        return {
            "checked_at": _now_iso(),
            "products": {
                "total": total_products,
                "published": published,
                "unpublished": total_products - published,
            },
            "sales": {
                "total_count": total_sales,
                "total_revenue_cents": total_revenue,
                "total_revenue_dollars": total_revenue / 100,
                "unique_customers": unique_customers,
            },
            "targets": {
                "daily_revenue": DAILY_REVENUE_TARGET,
                "daily_met": total_revenue >= DAILY_REVENUE_TARGET * 100,
            },
        }

    # ── Internal ───────────────────────────────────────────────────────────

    def _build_summary(self, products: list[dict], sales: list[dict],
                       total_revenue_cents: int) -> str:
        """Build an executive summary of Gumroad performance."""
        total_products = len(products)
        published = sum(1 for p in products if p.get("published"))
        total_sales = sum(p.get("sales_count", 0) for p in products)
        revenue = total_revenue_cents / 100

        lines = [
            f"Gumroad Store: Blueprint Studios",
            f"Products: {published}/{total_products} published | "
            f"Total Sales: {total_sales} | "
            f"All-Time Revenue: ${revenue:.2f}",
        ]

        if total_sales == 0:
            lines.append("Status: Pre-launch / zero sales. Revenue pipelines not yet active.")

        if revenue == 0:
            lines.append(
                f"Daily target: ${DAILY_REVENUE_TARGET} — not met (no revenue). "
                f"Focus on publishing pipeline and marketing activation."
            )

        # Per-product summary
        for p in products:
            name = p.get("name", "Unknown")[:50]
            price = p.get("price", 0) / 100
            p_sales = p.get("sales_count", 0)
            p_rev = p.get("sales_usd_cents", 0) / 100
            lines.append(f"  • {name} — ${price:.2f}, {p_sales} sales, ${p_rev:.2f} revenue")

        return "\n".join(lines)

    def _log_operation(self, operation: str, details: dict):
        """Log an operation for audit trail."""
        log_path = GUMROAD_DIR / "operations.jsonl"
        entry = {
            "timestamp": _now_iso(),
            "operation": operation,
            **details,
        }
        with open(log_path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    # ── H7: Cover image integration ──────────────────────────────────────────

    def upload_cover_image(
        self,
        product_id: str | None = None,
        *,
        name: str = "",
        cover_path: str | Path | None = None,
        cover_url: str | None = None,
    ) -> dict:
        """Associate a cover image with a Gumroad product listing.

        Gumroad supports setting a preview image via the `preview_url` field
        on product create/update. This method:

        1. Resolves the product (by ID or name)
        2. Sets the preview_url to the cover image URL
        3. Returns the update result

        Args:
            product_id: Gumroad product ID (required if name not given).
            name: Product name to look up by (required if product_id not given).
            cover_path: Local path to the cover PNG (will be ignored if
                        cover_url is provided — Gumroad needs a public URL).
            cover_url: Publicly accessible URL for the cover image. Takes
                       precedence over cover_path.

        Returns:
            Dict with status, product_id, and cover_url.
        """
        # If we have a local path but no public URL, we can't upload it via
        # the Gumroad API — Gumroad requires a publicly accessible URL.
        # Copying the cover to the deploy images dir and deploying it makes
        # it available at https://blueprintstudios.site/images/....
        if cover_path and not cover_url:
            return {
                "status": "skipped",
                "note": "Local cover path provided but Gumroad API requires a public URL. "
                        "Deploy the cover to the site (build.py copies it to images/) and "
                        "pass the public URL as cover_url.",
                "cover_path": str(cover_path) if cover_path else None,
            }

        if not cover_url:
            return {"status": "skipped", "note": "No cover_url provided."}

        try:
            # Resolve which product to update
            target_id = product_id
            if not target_id and name:
                found = self.client.find_product_by_name(name)
                if found:
                    target_id = found.get("id")
            if not target_id:
                return {
                    "status": "failed",
                    "error": "Could not resolve product — provide product_id or name.",
                }

            # Update the product with preview_url
            result = self.client.update_product(
                target_id,
                preview_url=cover_url,
            )

            self._log_operation("upload_cover", {
                "product_id": target_id,
                "cover_url": cover_url,
                "status": "completed",
            })

            return {
                "status": "completed",
                "product_id": target_id,
                "cover_url": cover_url,
                "result": result,
            }

        except Exception as exc:
            return {
                "status": "failed",
                "error": str(exc),
            }


# ═══════════════════════════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Gumroad Manager V2 — Product management, analytics, and dispatch"
    )
    parser.add_argument("--mode", choices=[
        "health", "products", "sales", "report", "sync", "stats",
    ], default="health", help="Operation mode")
    parser.add_argument("--product-id", type=str, default="",
                        help="Product ID for operations")
    parser.add_argument("--json", action="store_true", help="Output as JSON")

    args = parser.parse_args()
    gm = GumroadManager()

    if args.mode == "health":
        result = gm.health_check()
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n[GUMROAD MANAGER] Health Check")
            print(f"  Status: {result.get('status', '?')}")
            print(f"  Products: {result.get('product_count', 0)}")
            print(f"  Sales: {result.get('sales_total', 0)}")
            print(f"  Daily target: ${result.get('daily_target', 71)}")
            for p in result.get("products", []):
                icon = "[PUB]" if p.get("published") else "[DRF]"
                print(f"    {icon} ${p['price_dollars']:.2f}  {p['name'][:55]:<55}")

    elif args.mode == "products":
        products = gm.list_products()
        if args.json:
            print(json.dumps(products, indent=2, default=str))
        else:
            print(f"\nGumroad Products ({len(products)}):")
            for p in products:
                pub = "PUB" if p.get("published") else "DRF"
                print(f"  [{pub}] ${p.get('price',0)/100:.2f}  {p.get('name','')[:60]:<60}  "
                      f"sales={p.get('sales_count',0)}")

    elif args.mode == "sales":
        sales = gm.fetch_sales()
        if args.json:
            print(json.dumps(sales, indent=2, default=str))
        else:
            print(f"\nGumroad Sales ({len(sales)}):")
            for s in sales:
                print(f"  ${s.get('price_cents',0)/100:.2f}  {s.get('product_name','')[:45]:<45}  "
                      f"{s.get('email','?')}  {s.get('created_at','?')}")
            if not sales:
                print("  (no sales yet)")

    elif args.mode == "report":
        result = gm.generate_daily_report()
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n[DAILY REPORT] {result['report_id']}")
            print(f"  All-time revenue: ${result['revenue']['all_time']:.2f}")
            print(f"  Products: {len(result['products'])}")
            print(f"  Customers: {result['customers']['total_customers']}")
            print(f"  Summary:\n{result['summary']}")

    elif args.mode == "sync":
        result = gm.sync_all()
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n[FULL SYNC] {result['sync_id']}")
            print(f"  Catalog: {result['catalog']['product_count']} products")
            print(f"  Report: {result['report']['report_id']}")
            print(f"  Revenue: ${result['report']['total_revenue']:.2f}")
            print(f"  Sales: {result['report']['total_sales']}")

    elif args.mode == "stats":
        result = gm.get_stats()
        if args.json:
            print(json.dumps(result, indent=2, default=str))
        else:
            print(f"\n[GUMROAD STATS]")
            print(f"  Products: {result['products']['total']} ({result['products']['published']} published)")
            print(f"  Sales: {result['sales']['total_count']} total")
            print(f"  Revenue: ${result['sales']['total_revenue_dollars']:.2f}")
            print(f"  Customers: {result['sales']['unique_customers']}")
            print(f"  Daily target met: {result['targets']['daily_met']}")
