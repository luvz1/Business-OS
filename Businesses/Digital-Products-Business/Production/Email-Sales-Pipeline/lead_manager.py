"""Lead Manager — Customer and lead list management.

Maintains a local registry of leads and customers, with segmentation
by product purchased, lead magnet downloads, and engagement status.

Usage:
    from lead_manager import LeadManager

    manager = LeadManager()
    manager.add_lead("subscriber@example.com", source="lead_magnet", product="anxiety-reset-guide")
    customers = manager.list_leads(status="customer")
    stats = manager.get_stats()
"""

from __future__ import annotations

import json
import logging
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional, Literal

logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "email-sales"
LEADS_FILE = OUTPUT_DIR / "leads.json"
LEADS_HISTORY_FILE = OUTPUT_DIR / "leads_history.jsonl"
ERROR_LOG_FILE = OUTPUT_DIR / "logs" / "errors.jsonl"

for d in [OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Lead Manager ───────────────────────────────────────────────────────────────

class LeadManager:
    """Customer and lead list management.

    Maintains a local lead/customer database with:
      - Segmentation by product and status
      - Source tracking (gumroad, lead_magnet, manual)
      - Engagement scoring
      - List export for email campaigns
      - Sync from Gumroad sales data
    """

    def __init__(self):
        self._load_state()

    # ── State persistence ───────────────────────────────────────────────────

    def _load_state(self) -> None:
        """Load leads from disk."""
        if LEADS_FILE.exists():
            try:
                with open(LEADS_FILE, "r", encoding="utf-8") as f:
                    self._state: dict = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._state = {}
        else:
            self._state = {}

        self._state.setdefault("leads", {})  # email -> lead record
        self._state.setdefault("lists", {})
        self._state.setdefault("stats", {
            "total_leads": 0,
            "total_customers": 0,
            "total_subscribers": 0,
        })

    def _save_state(self) -> None:
        """Persist state to disk."""
        LEADS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(LEADS_FILE, "w", encoding="utf-8") as f:
            json.dump(self._state, f, indent=2, default=str)

    # ── Lead Management ─────────────────────────────────────────────────────

    def add_lead(
        self,
        email: str,
        source: str = "manual",
        product: Optional[str] = None,
        name: str = "",
        status: Literal["lead", "customer", "subscriber"] = "lead",
        tags: Optional[list[str]] = None,
    ) -> dict:
        """Add or update a lead in the database.

        Args:
            email: Lead email address.
            source: Acquisition source (gumroad, lead_magnet, manual, etc.).
            product: Product permalink associated with this lead.
            name: Optional display name.
            status: Lead status (lead, customer, subscriber).
            tags: Optional list of tags for segmentation.

        Returns:
            The lead record.
        """
        email = email.lower().strip()
        now = datetime.now(timezone.utc).isoformat()

        if email in self._state["leads"]:
            # Update existing
            lead = self._state["leads"][email]
            lead["updated_at"] = now
            if name:
                lead["name"] = name
            if status:
                lead["status"] = status
            if product and product not in lead.get("products", []):
                lead.setdefault("products", []).append(product)
            if tags:
                lead.setdefault("tags", [])
                for t in tags:
                    if t not in lead["tags"]:
                        lead["tags"].append(t)
            if source and source not in lead.get("sources", []):
                lead.setdefault("sources", []).append(source)
        else:
            # Create new
            lead = {
                "email": email,
                "name": name,
                "status": status,
                "source": source,
                "sources": [source] if source else [],
                "products": [product] if product else [],
                "tags": tags or [],
                "created_at": now,
                "updated_at": now,
                "last_contacted": "",
                "engagement_score": 0,
                "notes": "",
            }
            self._state["leads"][email] = lead

        self._update_stats()
        self._save_state()

        self._log_history({
            "timestamp": now,
            "action": "lead_upserted",
            "email": email,
            "status": status,
            "source": source,
        })

        return lead

    def get_lead(self, email: str) -> Optional[dict]:
        """Get a single lead by email.

        Args:
            email: Lead email address.

        Returns:
            Lead record or None.
        """
        return self._state["leads"].get(email.lower().strip())

    def list_leads(
        self,
        status: Optional[str] = None,
        source: Optional[str] = None,
        product: Optional[str] = None,
        tag: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[dict]:
        """List leads with optional filters.

        Args:
            status: Filter by status (lead, customer, subscriber).
            source: Filter by acquisition source.
            product: Filter by product purchased/downloaded.
            tag: Filter by tag.
            limit: Max results per page.
            offset: Pagination offset.

        Returns:
            Filtered list of lead records.
        """
        results = []
        for lead in self._state["leads"].values():
            if status and lead.get("status") != status:
                continue
            if source and source not in lead.get("sources", []):
                continue
            if product and product not in lead.get("products", []):
                continue
            if tag and tag not in lead.get("tags", []):
                continue
            results.append(lead)

            if len(results) >= offset + limit:
                break

        return results[offset:offset + limit]

    def remove_lead(self, email: str) -> bool:
        """Remove a lead from the database.

        Args:
            email: Lead email to remove.

        Returns:
            True if removed, False if not found.
        """
        email = email.lower().strip()
        if email in self._state["leads"]:
            del self._state["leads"][email]
            self._update_stats()
            self._save_state()
            self._log_history({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "action": "lead_removed",
                "email": email,
            })
            return True
        return False

    def update_engagement(self, email: str, score_delta: int = 1) -> Optional[dict]:
        """Update a lead's engagement score.

        Args:
            email: Lead email.
            score_delta: Points to add/subtract.

        Returns:
            Updated lead or None.
        """
        lead = self.get_lead(email)
        if not lead:
            return None

        lead["engagement_score"] = lead.get("engagement_score", 0) + score_delta
        lead["updated_at"] = datetime.now(timezone.utc).isoformat()
        self._save_state()
        return lead

    # ── List Management ─────────────────────────────────────────────────────

    def create_list(self, name: str, description: str = "") -> dict:
        """Create a named list (segment) for bulk email sending.

        Args:
            name: List name.
            description: Optional description.

        Returns:
            List config dict.
        """
        list_id = name.lower().replace(" ", "-")
        lst = {
            "id": list_id,
            "name": name,
            "description": description,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "member_count": 0,
        }
        self._state["lists"][list_id] = lst
        self._save_state()
        return lst

    def get_list_members(self, list_id: str) -> list[dict]:
        """Get all members of a named list.

        A list can be defined as a query (e.g., all customers, all
        lead_magnet subscribers) rather than explicit membership.
        """
        lst = self._state["lists"].get(list_id)
        if not lst:
            return []

        query = lst.get("query", {})
        return self.list_leads(**query)

    # ── Sync from Gumroad ───────────────────────────────────────────────────

    def sync_from_gumroad(self, sales: list[dict]) -> int:
        """Import customers from Gumroad sales data.

        Args:
            sales: List of Gumroad sale dicts.

        Returns:
            Number of leads added/updated.
        """
        count = 0
        for sale in sales:
            email = sale.get("email", "")
            if not email:
                continue

            permalink = sale.get("permalink", "")
            name = sale.get("full_name", "") or sale.get(" purchaser", "")

            is_free = sale.get("formatted_price", "$0") == "$0"
            status = "subscriber" if is_free else "customer"
            tags = ["gumroad-sync"]

            self.add_lead(
                email=email,
                source="gumroad",
                product=permalink,
                name=name,
                status=status,
                tags=tags,
            )
            count += 1

        return count

    # ── Stats ───────────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        """Return aggregate lead statistics."""
        self._update_stats()
        return dict(self._state["stats"])

    def _update_stats(self) -> None:
        """Recalculate stats from current leads."""
        leads = self._state["leads"]
        customers = sum(1 for l in leads.values() if l.get("status") == "customer")
        subscribers = sum(1 for l in leads.values() if l.get("status") == "subscriber")
        leads_count = sum(1 for l in leads.values() if l.get("status") == "lead")

        self._state["stats"] = {
            "total_leads": len(leads),
            "total_customers": customers,
            "total_subscribers": subscribers,
            "total_leads_pure": leads_count,
            "by_source": dict(self._count_by("source")),
            "by_product": dict(self._count_by_product()),
            "avg_engagement": round(
                sum(l.get("engagement_score", 0) for l in leads.values()) / len(leads), 1
            ) if leads else 0,
        }

    def _count_by(self, field: str) -> dict[str, int]:
        """Count leads grouped by a field value."""
        counts: dict[str, int] = defaultdict(int)
        for lead in self._state["leads"].values():
            val = lead.get(field, "unknown")
            if isinstance(val, list):
                for v in val:
                    counts[v] += 1
            else:
                counts[val] += 1
        return dict(counts)

    def _count_by_product(self) -> dict[str, int]:
        """Count leads by product."""
        counts: dict[str, int] = defaultdict(int)
        for lead in self._state["leads"].values():
            for product in lead.get("products", []):
                counts[product] += 1
        return dict(counts)

    # ── Logging ─────────────────────────────────────────────────────────────

    def _log_history(self, entry: dict) -> None:
        """Append to history JSONL."""
        with open(LEADS_HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")
