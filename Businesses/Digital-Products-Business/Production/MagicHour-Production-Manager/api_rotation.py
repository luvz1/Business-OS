"""API Rotation — Multi-Account Segment Rotation System.

Single source of truth for ALL platform rotation configuration.
production_manager.py imports PLATFORM_ROTATION from here.

Part 14 upgrade:
  - Dynamic health-based account weighting (prefers healthier accounts
    over preferred-but-exhausted ones)
  - Takes dispatch_id for Decision Engine traceability
  - Quality tracking for rotation decisions
  - Config is now the single source of truth — no duplication in
    production_manager.py
  - Structured logging

Usage:
    rotation = APIRotation()
    plan = rotation.build_rotation_plan("youtube_short")
    # Returns: [("Segment-A", "5"), ("Segment-B", "6"), ("Segment-C", "7")]
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from .account_pool import AccountPool

logger = logging.getLogger("factory.api_rotation")


# ── Platform Rotation Configs (SINGLE SOURCE OF TRUTH) ──────────────────────
#
# These are the canonical definitions. production_manager.py imports them.
# Any change to segment count, account assignment, or duration MUST be made
# here and only here.

PLATFORM_ROTATION = {
    "tiktok": {
        "segments": 2,
        "accounts": ["1", "2"],
        "total_s": 8,
        "segment_s": 4,
    },
    "instagram_reel": {
        "segments": 2,
        "accounts": ["3", "4"],
        "total_s": 8,
        "segment_s": 4,
    },
    "youtube_short": {
        "segments": 3,
        "accounts": ["5", "6", "7"],
        "total_s": 12,
        "segment_s": 4,
    },
    "pinterest": {
        "segments": 2,
        "accounts": ["1", "8"],
        "total_s": 8,
        "segment_s": 4,
    },
    # ── Expanded platforms (Phase C) ─────────────────────────────────────────
    "facebook": {
        "segments": 2,
        "accounts": ["9", "10"],
        "total_s": 8,
        "segment_s": 4,
    },
    "x": {
        "segments": 1,
        "accounts": ["11"],
        "total_s": 4,
        "segment_s": 4,
    },
}

SEGMENT_LABELS = ["Segment-A", "Segment-B", "Segment-C", "Segment-D", "Segment-E"]

# Fallback accounts for when primaries are exhausted — ordered by preference
FALLBACK_CHAIN = ["11", "10", "9", "8", "7", "6", "5", "4", "3", "2", "1"]


class APIRotation:
    """Manages multi-account API rotation per platform.

    Part 14: Dynamic health-based assignment. Accounts are sorted by
    health (credits remaining, call success rate) so the healthiest
    available account is preferred, not just the statically configured one.
    """

    def __init__(self, account_pool: Optional[AccountPool] = None):
        self.account_pool = account_pool or AccountPool()
        self._last_dispatch_id: Optional[str] = None

    @property
    def last_dispatch_id(self) -> Optional[str]:
        return self._last_dispatch_id

    def build_rotation_plan(
        self,
        platform: str,
        dispatch_id: str = "",
        quality_tracker: Any = None,
    ) -> list[dict]:
        """Build a rotation plan for a platform.

        Assigns accounts to segments using dynamic health-based sorting,
        not the static account list. The healthiest available account
        gets assigned first.

        Args:
            platform: Target platform key ("tiktok", "youtube_short", etc.)
            dispatch_id: Optional Decision Engine dispatch ID.
            quality_tracker: Optional DecisionQualityTracker for scoring.

        Returns:
            List of dicts: [{"label": "Segment-A", "account": "1",
                             "duration_s": 4, "segment_index": 0,
                             "preferred": "1", "health_score": 1.0}, ...]
        """
        if dispatch_id:
            self._last_dispatch_id = dispatch_id

        config = PLATFORM_ROTATION.get(platform, PLATFORM_ROTATION["tiktok"])
        plan = []

        # Part 14: Build a sorted pool of healthy accounts
        healthy_candidates = self._get_healthy_sorted()

        for i, preferred_account in enumerate(config["accounts"]):
            label = SEGMENT_LABELS[i] if i < len(SEGMENT_LABELS) else f"Segment-{chr(65 + i)}"
            used_accounts = [p["account"] for p in plan if p.get("account")]

            # Try preferred account first if it's healthy
            assigned_account = preferred_account
            health_score = 1.0

            preferred_health = self._get_account_health(preferred_account)
            if preferred_health is not None:
                health_score = preferred_health
                # Check if preferred is actually available
                account = self.account_pool.next_healthy(
                    preferred_account=preferred_account,
                    exclude=used_accounts,
                )
                if not account:
                    # Preferred exhausted — use healthiest unused
                    assigned_account, health_score = self._find_healthiest_unused(
                        healthy_candidates, used_accounts + [preferred_account]
                    )
            else:
                # Preferred doesn't exist in pool — use fallback
                assigned_account, health_score = self._find_healthiest_unused(
                    healthy_candidates, used_accounts
                )

            if not assigned_account:
                logger.warning("No healthy accounts left",
                               extra={"platform": platform, "segment": label})
                assigned_account = ""
                health_score = 0.0

            entry = {
                "label": label,
                "account": assigned_account,
                "preferred": preferred_account,
                "duration_s": config["segment_s"],
                "segment_index": i,
                "health_score": round(health_score, 2),
            }
            plan.append(entry)

        logger.info("Rotation plan built",
                     extra={"platform": platform, "segments": len(plan),
                            "dispatch_id": dispatch_id})

        # Create quality record if tracker available
        self._record_quality(plan, quality_tracker, dispatch_id)

        return plan

    # ── Dynamic Health-Based Assignment (Part 14) ──────────────────────────

    def _get_account_health(self, account_id: str) -> Optional[float]:
        """Get a health score [0, 1] for a single account.

        Returns None if the account doesn't exist in the pool.
        Score blends: remaining credits (0-1) × success rate (0-1).
        A maxed-out account with 100% success gets 1.0.
        An exhausted account or one with 0% success gets 0.0.
        """
        state = self.account_pool.state.get(account_id)
        if not state:
            return None

        # Success rate (avoid division by zero)
        total_calls = state.get("total_calls", 0)
        success_rate = (
            state.get("successful_calls", 0) / total_calls
            if total_calls > 0 else 1.0
        )

        # Credits remaining (1 = full, 0 = exhausted)
        max_credits = state.get("max_credits", 1000)
        used_credits = state.get("total_credits_used", 0)
        credits_remaining = max(0.0, 1.0 - (used_credits / max_credits))

        # Also penalise exhausted or failing accounts
        if state.get("exhausted"):
            return 0.0

        return success_rate * credits_remaining

    def _get_healthy_sorted(self) -> list[tuple[str, float]]:
        """Return all accounts sorted by health (healthiest first).

        Returns:
            List of (account_id, health_score) tuples.
        """
        candidates = []
        for aid in FALLBACK_CHAIN:
            health = self._get_account_health(aid)
            if health is not None and health > 0:
                candidates.append((aid, health))

        candidates.sort(key=lambda x: x[1], reverse=True)
        return candidates

    def _find_healthiest_unused(
        self, healthy_candidates: list[tuple[str, float]],
        exclude: list[str],
    ) -> tuple[str, float]:
        """Find the healthiest account not in the exclude list."""
        for aid, health in healthy_candidates:
            if aid not in exclude:
                return aid, health
        return "", 0.0

    # ── Quality Tracking (Part 14) ─────────────────────────────────────────

    def _record_quality(self, plan: list[dict], quality_tracker: Any,
                         dispatch_id: str):
        """Create a quality record if a tracker is available."""
        if not quality_tracker or not dispatch_id:
            return
        try:
            quality_tracker.score_dispatch(dispatch_id)
            logger.debug("Quality record created", extra={"dispatch_id": dispatch_id})
        except Exception as e:
            logger.warning("Quality scoring failed", extra={"error": str(e)})

    # ── Reports ────────────────────────────────────────────────────────────

    def get_rotation_report(self, plan: list[dict]) -> dict:
        """Generate a rotation plan report."""
        return {
            "total_segments": len(plan),
            "total_accounts_used": len(set(p["account"] for p in plan if p["account"])),
            "rotation_sequence": plan,
            "preferred_vs_actual": [
                {
                    "label": p["label"],
                    "preferred": p["preferred"],
                    "actual": p["account"],
                    "match": p["preferred"] == p["account"],
                    "health_score": p.get("health_score", 1.0),
                }
                for p in plan
            ],
        }

    @staticmethod
    def get_platforms() -> dict:
        """Return all supported platforms and their configs."""
        return PLATFORM_ROTATION

    @staticmethod
    def get_labels() -> list[str]:
        """Return the canonical segment label list."""
        return SEGMENT_LABELS
