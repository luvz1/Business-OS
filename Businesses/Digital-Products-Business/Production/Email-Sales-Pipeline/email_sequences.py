"""Email Sequences — Automated post-purchase and lead nurturing sequences.

Defines the sequence engine that manages:
  - Post-purchase sequences (Day 0: Welcome, Day 3: Tips, Day 7: Review + Upsell)
  - Lead magnet delivery
  - Abandoned checkout recovery

Each sequence is a list of steps with a delay, template, and data configuration.
The SequenceEngine processes steps that are due and updates their status.

Usage:
    from email_sequences import SequenceEngine

    engine = SequenceEngine()
    # Register a sequence for a new customer
    engine.register_post_purchase(
        email="customer@example.com",
        product_permalink="nsr-toolkit",
    )
    # Process due steps
    results = engine.process_due_steps()
"""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Optional

from email_client import EmailClient

logger = logging.getLogger(__name__)

# ── Paths ──────────────────────────────────────────────────────────────────────
PM_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = PM_DIR.parent.parent.parent.parent.parent / "output" / "email-sales"
SEQUENCES_FILE = OUTPUT_DIR / "sequences.json"
SEQUENCES_HISTORY_FILE = OUTPUT_DIR / "sequences_history.jsonl"
ERROR_LOG_FILE = OUTPUT_DIR / "logs" / "errors.jsonl"

for d in [OUTPUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ── Sequence Definitions ───────────────────────────────────────────────────────

SEQUENCE_DEFINITIONS = {
    "post_purchase_day_0": {
        "name": "Post-Purchase — Day 0 Welcome",
        "delay_hours": 0,  # Send immediately
        "template": "post_purchase_welcome",
        "subject_template": "Welcome to {product_name}! Your download is inside",
    },
    "post_purchase_day_3": {
        "name": "Post-Purchase — Day 3 Tips",
        "delay_hours": 72,  # 3 days
        "template": "post_purchase_tips",
        "subject_template": "Getting the most from {product_name}",
    },
    "post_purchase_day_7": {
        "name": "Post-Purchase — Day 7 Review",
        "delay_hours": 168,  # 7 days
        "template": "post_purchase_review",
        "subject_template": "How are you finding {product_name}?",
    },
    "lead_magnet": {
        "name": "Lead Magnet Delivery",
        "delay_hours": 0,  # Send immediately
        "template": "lead_magnet_delivery",
        "subject_template": "Your free guide is ready — {resource_name}",
    },
    "abandoned_checkout": {
        "name": "Abandoned Checkout Recovery",
        "delay_hours": 4,  # 4 hours after abandonment
        "template": "abandoned_checkout",
        "subject_template": "Did you forget something? {product_name} is still waiting",
    },
}

# Upsell mapping: some products have a natural upsell path
UPSELL_MAP = {
    "anxiety-reset-guide": {
        "permalink": "nsr-toolkit",
        "name": "Nervous System Regulation Toolkit",
    },
    "nsr-toolkit": {
        "permalink": "the-calm-mind-blueprint",
        "name": "The Calm Mind Blueprint",
    },
    "the-calm-mind-blueprint": {
        "permalink": "nsr-course",
        "name": "Nervous System Regulation Course",
    },
    "nsr-ebook": {
        "permalink": "nsr-toolkit",
        "name": "Nervous System Regulation Toolkit",
    },
}


# ── Sequence Engine ────────────────────────────────────────────────────────────

class SequenceEngine:
    """Email sequence engine that manages automated email flows.

    Manages:
      - Registering customers into sequences (post-purchase, lead magnet, etc.)
      - Tracking which steps have been sent
      - Processing due steps (called by scheduler or CLI)
      - Sequence history and completion tracking
    """

    def __init__(self):
        self._client = EmailClient()
        self._load_state()

    # ── State persistence ───────────────────────────────────────────────────

    def _load_state(self) -> None:
        """Load sequence state from disk."""
        if SEQUENCES_FILE.exists():
            try:
                with open(SEQUENCES_FILE, "r", encoding="utf-8") as f:
                    self._state: dict = json.load(f)
            except (json.JSONDecodeError, OSError):
                self._state = {}
        else:
            self._state = {}

        # Ensure top-level structure
        self._state.setdefault("sequences", [])
        self._state.setdefault("next_id", 1)
        self._state.setdefault("stats", {
            "total_registered": 0,
            "total_completed": 0,
            "total_sent": 0,
        })

    def _save_state(self) -> None:
        """Persist sequence state to disk."""
        SEQUENCES_FILE.parent.mkdir(parents=True, exist_ok=True)
        with open(SEQUENCES_FILE, "w", encoding="utf-8") as f:
            json.dump(self._state, f, indent=2, default=str)

    def _log_history(self, entry: dict) -> None:
        """Append a history entry to the JSONL file."""
        with open(SEQUENCES_HISTORY_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")

    # ── Registration ────────────────────────────────────────────────────────

    def register_post_purchase(
        self,
        email: str,
        product_permalink: str,
        customer_name: str = "",
    ) -> Optional[str]:
        """Register a new post-purchase sequence for a customer.

        Creates 3 steps (Day 0, Day 3, Day 7) to be processed automatically.

        Args:
            email: Customer email.
            product_permalink: Gumroad product permalink (e.g., "nsr-toolkit").
            customer_name: Optional customer name for personalisation.

        Returns:
            Sequence ID if registered, None if product unknown.
        """
        product_info = self._get_product_info(product_permalink)
        if not product_info:
            logger.warning(f"Unknown product permalink: {product_permalink}")
            return None

        now = datetime.now(timezone.utc)
        sequence_id = str(self._state["next_id"])
        self._state["next_id"] += 1

        # Build upsell info
        upsell = UPSELL_MAP.get(product_permalink, {})

        # Product name for templates
        product_name = product_info["name"]

        steps = [
            {
                "step_id": f"{sequence_id}_d0",
                "sequence_key": "post_purchase_day_0",
                "status": "pending",
                "scheduled_at": now.isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "download_link": self._gumroad_link(product_permalink),
                    "customer_name": customer_name,
                },
            },
            {
                "step_id": f"{sequence_id}_d3",
                "sequence_key": "post_purchase_day_3",
                "status": "pending",
                "scheduled_at": (now + timedelta(hours=72)).isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "customer_name": customer_name,
                },
            },
            {
                "step_id": f"{sequence_id}_d7",
                "sequence_key": "post_purchase_day_7",
                "status": "pending",
                "scheduled_at": (now + timedelta(hours=168)).isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "customer_name": customer_name,
                    "upsell_link": self._gumroad_link(upsell.get("permalink", "")) if upsell else "",
                    "upsell_name": upsell.get("name", ""),
                },
            },
        ]

        sequence = {
            "id": sequence_id,
            "type": "post_purchase",
            "email": email,
            "customer_name": customer_name,
            "product_permalink": product_permalink,
            "product_name": product_name,
            "created_at": now.isoformat(),
            "status": "active",  # active, completed, cancelled
            "steps": steps,
        }

        self._state["sequences"].append(sequence)
        self._state["stats"]["total_registered"] += 1
        self._save_state()

        log_entry = {
            "timestamp": now.isoformat(),
            "action": "sequence_registered",
            "sequence_id": sequence_id,
            "type": "post_purchase",
            "email": email,
            "product": product_permalink,
        }
        self._log_history(log_entry)

        logger.info(f"Registered post-purchase sequence {sequence_id} for {email}")
        return sequence_id

    def register_lead_magnet(
        self,
        email: str,
        resource_permalink: str,
        customer_name: str = "",
    ) -> Optional[str]:
        """Register a lead magnet delivery sequence.

        Args:
            email: Subscriber email.
            resource_permalink: Product permalink of the free resource.
            customer_name: Optional customer name.

        Returns:
            Sequence ID if registered, None if product unknown.
        """
        product_info = self._get_product_info(resource_permalink)
        if not product_info:
            logger.warning(f"Unknown resource permalink: {resource_permalink}")
            return None

        now = datetime.now(timezone.utc)
        sequence_id = str(self._state["next_id"])
        self._state["next_id"] += 1

        product_name = product_info["name"]

        steps = [
            {
                "step_id": f"{sequence_id}_lm",
                "sequence_key": "lead_magnet",
                "status": "pending",
                "scheduled_at": now.isoformat(),
                "sent_at": None,
                "template_data": {
                    "resource_name": product_name,
                    "download_link": self._gumroad_link(resource_permalink),
                    "customer_name": customer_name,
                },
            },
        ]

        sequence = {
            "id": sequence_id,
            "type": "lead_magnet",
            "email": email,
            "customer_name": customer_name,
            "product_permalink": resource_permalink,
            "product_name": product_name,
            "created_at": now.isoformat(),
            "status": "active",
            "steps": steps,
        }

        self._state["sequences"].append(sequence)
        self._state["stats"]["total_registered"] += 1
        self._save_state()

        log_entry = {
            "timestamp": now.isoformat(),
            "action": "sequence_registered",
            "sequence_id": sequence_id,
            "type": "lead_magnet",
            "email": email,
        }
        self._log_history(log_entry)

        logger.info(f"Registered lead magnet sequence {sequence_id} for {email}")
        return sequence_id

    def register_abandoned_checkout(
        self,
        email: str,
        product_permalink: str,
        customer_name: str = "",
    ) -> Optional[str]:
        """Register an abandoned checkout recovery sequence.

        Args:
            email: Customer email.
            product_permalink: Product permalink that was abandoned.
            customer_name: Optional customer name.

        Returns:
            Sequence ID if registered.
        """
        product_info = self._get_product_info(product_permalink)
        if not product_info:
            logger.warning(f"Unknown product: {product_permalink}")
            return None

        now = datetime.now(timezone.utc)
        sequence_id = str(self._state["next_id"])
        self._state["next_id"] += 1

        product_name = product_info["name"]

        steps = [
            {
                "step_id": f"{sequence_id}_ab",
                "sequence_key": "abandoned_checkout",
                "status": "pending",
                "scheduled_at": (now + timedelta(hours=4)).isoformat(),
                "sent_at": None,
                "template_data": {
                    "product_name": product_name,
                    "checkout_link": self._gumroad_link(product_permalink),
                    "customer_name": customer_name,
                },
            },
        ]

        sequence = {
            "id": sequence_id,
            "type": "abandoned_checkout",
            "email": email,
            "customer_name": customer_name,
            "product_permalink": product_permalink,
            "product_name": product_name,
            "created_at": now.isoformat(),
            "status": "active",
            "steps": steps,
        }

        self._state["sequences"].append(sequence)
        self._state["stats"]["total_registered"] += 1
        self._save_state()
        logger.info(f"Registered abandoned checkout sequence {sequence_id} for {email}")
        return sequence_id

    # ── Processing ──────────────────────────────────────────────────────────

    def process_due_steps(self) -> list[dict]:
        """Process all steps that are due (scheduled_at <= now) and send them.

        Returns:
            List of send result dicts for steps that were processed.
        """
        now = datetime.now(timezone.utc)
        results = []

        for seq in self._state["sequences"]:
            if seq.get("status") != "active":
                continue

            for step in seq.get("steps", []):
                if step.get("status") != "pending":
                    continue

                scheduled = step.get("scheduled_at", "")
                if not scheduled or self._parse_iso(scheduled) > now:
                    continue

                # Send the email
                step_def = SEQUENCE_DEFINITIONS.get(step["sequence_key"])
                if not step_def:
                    continue

                subject = step_def["subject_template"].format(**step.get("template_data", {}))
                result = self._client.send(
                    to=seq["email"],
                    subject=subject,
                    template=step_def["template"],
                    template_data=step.get("template_data", {}),
                )

                # Update step status
                step["status"] = "sent" if result.get("status") == "sent" else "failed"
                step["sent_at"] = datetime.now(timezone.utc).isoformat()
                result["sequence_id"] = seq["id"]
                result["step_id"] = step["step_id"]
                results.append(result)

                if result["status"] == "sent":
                    self._state["stats"]["total_sent"] += 1

        # Mark sequences as completed when all steps are done
        self._update_completion()

        self._save_state()
        return results

    def _update_completion(self) -> None:
        """Mark sequences as completed when all steps are sent/cancelled."""
        for seq in self._state["sequences"]:
            if seq.get("status") != "active":
                continue
            all_done = all(
                s.get("status") in ("sent", "failed", "cancelled")
                for s in seq.get("steps", [])
            )
            if all_done:
                seq["status"] = "completed"
                seq["completed_at"] = datetime.now(timezone.utc).isoformat()
                self._state["stats"]["total_completed"] += 1

                self._log_history({
                    "timestamp": seq["completed_at"],
                    "action": "sequence_completed",
                    "sequence_id": seq["id"],
                    "type": seq.get("type"),
                    "email": seq.get("email"),
                })

    # ── Sequence Listing ────────────────────────────────────────────────────

    def list_sequences(
        self,
        status: Optional[str] = None,
        seq_type: Optional[str] = None,
        email: Optional[str] = None,
        limit: int = 50,
    ) -> list[dict]:
        """List sequences with optional filters.

        Args:
            status: Filter by status (active, completed, cancelled).
            seq_type: Filter by type (post_purchase, lead_magnet, abandoned_checkout).
            email: Filter by customer email.
            limit: Max results.

        Returns:
            List of sequence summaries.
        """
        results = []
        for seq in self._state["sequences"]:
            if status and seq.get("status") != status:
                continue
            if seq_type and seq.get("type") != seq_type:
                continue
            if email and seq.get("email") != email:
                continue

            sent_count = sum(1 for s in seq.get("steps", []) if s.get("status") == "sent")
            results.append({
                "id": seq["id"],
                "type": seq["type"],
                "email": seq["email"],
                "customer_name": seq.get("customer_name", ""),
                "product_name": seq.get("product_name", ""),
                "status": seq["status"],
                "steps_total": len(seq.get("steps", [])),
                "steps_sent": sent_count,
                "created_at": seq["created_at"],
                "completed_at": seq.get("completed_at", ""),
            })

            if len(results) >= limit:
                break

        return results

    def get_stats(self) -> dict:
        """Return sequence engine statistics."""
        return {
            **self._state["stats"],
            "active_sequences": sum(
                1 for s in self._state["sequences"] if s.get("status") == "active"
            ),
            "post_purchase": sum(1 for s in self._state["sequences"] if s.get("type") == "post_purchase"),
            "lead_magnet": sum(1 for s in self._state["sequences"] if s.get("type") == "lead_magnet"),
            "abandoned_checkout": sum(
                1 for s in self._state["sequences"] if s.get("type") == "abandoned_checkout"
            ),
        }

    # ── Helpers ─────────────────────────────────────────────────────────────

    @staticmethod
    def _get_product_info(permalink: str) -> Optional[dict]:
        """Get product info from sales_tracker (lazy import to avoid circular deps)."""
        try:
            from sales_tracker import SalesTracker
            return SalesTracker.get_product_info(permalink)
        except ImportError:
            return None

    @staticmethod
    def _gumroad_link(permalink: str) -> str:
        """Build a Gumroad purchase link."""
        return f"https://blueprintstudios.gumroad.com/l/{permalink}"

    @staticmethod
    def _parse_iso(iso_str: str) -> datetime:
        """Parse ISO 8601 string to datetime, handling Z suffix."""
        if iso_str.endswith("Z"):
            iso_str = iso_str[:-1] + "+00:00"
        try:
            return datetime.fromisoformat(iso_str)
        except (ValueError, TypeError):
            return datetime.now(timezone.utc)
