"""API Rotation — Single-Account Platform Config.

Single source of truth for ALL platform rotation configuration.
production_manager.py imports PLATFORM_ROTATION from here.

Phase 1.9+ changes:
  - Each platform uses exactly 1 account per render (no multi-segment)
  - Single account runs until credits exhausted, THEN fallback chain
  - New durations: tiktok 7s, instagram_reel 7s, youtube_short 10s
  - Pinterest removed (image-only via Pollinations)
  - Facebook/X removed (not active yet)

Usage:
    rotation = APIRotation()
    plan = rotation.build_rotation_plan("tiktok")
    # Returns: [{"label": "Video", "account": "1", "duration_s": 7, ...}]
"""

from __future__ import annotations

import logging
from typing import Any, Optional

from .account_pool import AccountPool

logger = logging.getLogger("factory.api_rotation")


# ── Platform Rotation Configs (SINGLE SOURCE OF TRUTH) ──────────────────────
#
# Phase 3 — Three explicit API pools, one per platform:
#   Instagram Pool   → accounts 1-3  (dedicated to Instagram)
#   TikTok Pool      → accounts 4-7  (dedicated to TikTok)
#   YouTube Pool     → accounts 8-11 (YouTube V1 + V2)
#
# Each pool has its own dedicated accounts. When a pool's primary account
# exhausts its credits, rotation picks the next healthy account within
# that pool before falling back to the global pool.
#
# Video specifications per platform:
#   Instagram   → 6s  (410p → upscale to 720p)
#   TikTok      → 6s  (410p → upscale to 720p)
#   YouTube V1  → 10s (MagicHour, cinematic, 410p → upscale to 720p)
#   YouTube V2  → 20s (MoneyPrinter Turbo, educational, 720p native)

PLATFORM_ROTATION = {
    "tiktok": {
        "segments": 1,
        "accounts": ["4"],
        "pool_accounts": ["4", "5", "6", "7"],
        "total_s": 6,
        "segment_s": 6,
        "pool_name": "tiktok",
        "render_mode": "magichour",
        "upscale_to": "720p",
    },
    "instagram_reel": {
        "segments": 1,
        "accounts": ["1"],
        "pool_accounts": ["1", "2", "3"],
        "total_s": 6,
        "segment_s": 6,
        "pool_name": "instagram",
        "render_mode": "magichour",
        "upscale_to": "720p",
    },
    "youtube_short": {
        "segments": 1,
        "accounts": ["8"],
        "pool_accounts": ["8", "9"],
        "total_s": 10,
        "segment_s": 10,
        "pool_name": "youtube",
        "render_mode": "magichour",
        "upscale_to": "720p",
    },
    "youtube_v2": {
        "segments": 1,
        "accounts": ["10"],
        "pool_accounts": ["10", "11"],
        "total_s": 20,
        "segment_s": 20,
        "pool_name": "youtube",
        "render_mode": "moneyprinter",
        "upscale_to": "720p",
        "aspect_ratio": "16:9",
        "resolution": "720p",
        "model": "moneyprinter-turbo",
    },
}

SEGMENT_LABELS = ["Video"]

# Per-pool account assignments for PlatformPoolManager
PLATFORM_POOLS = {
    "instagram": {
        "accounts": ["1", "2", "3"],
        "primary": "1",
        "platforms": ["instagram_reel"],
    },
    "tiktok": {
        "accounts": ["4", "5", "6", "7"],
        "primary": "4",
        "platforms": ["tiktok"],
    },
    "youtube": {
        "accounts": ["8", "9", "10", "11"],
        "primary": "8",
        "platforms": ["youtube_short", "youtube_v2"],
    },
}

# Global fallback chain — used only when all accounts in a pool are exhausted
GLOBAL_FALLBACK_CHAIN = ["11", "10", "9", "8", "7", "6", "5", "4", "3", "2", "1"]


class APIRotation:
    """Manages single-account API rotation per platform.

    Each platform uses 1 account until credit exhaustion, then the
    fallback chain provides the next healthy account. Accounts track
    their own credit usage via AccountPool (persisted to disk).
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

        Returns a single-entry plan with the healthiest available account
        for this platform. If the preferred account is exhausted, falls
        back to the next healthy account from the pool.

        Args:
            platform: Target platform key ("tiktok", "youtube_short", etc.)
            dispatch_id: Optional Decision Engine dispatch ID.
            quality_tracker: Optional DecisionQualityTracker for scoring.

        Returns:
            List with one dict: {
                "label": "Video",
                "account": "3",
                "preferred": "3",
                "duration_s": 7,
                "segment_index": 0,
                "health_score": 1.0,
            }
        """
        if dispatch_id:
            self._last_dispatch_id = dispatch_id

        config = PLATFORM_ROTATION.get(platform, PLATFORM_ROTATION["tiktok"])
        plan = []

        # Build a sorted pool of healthy candidates
        healthy_candidates = self._get_healthy_sorted()

        # Single segment — pick the best account
        preferred_account = config["accounts"][0]
        assigned_account = preferred_account
        health_score = 1.0

        preferred_health = self._get_account_health(preferred_account)
        if preferred_health is not None:
            health_score = preferred_health
            # Check if preferred is available
            account = self.account_pool.next_healthy(
                preferred_account=preferred_account,
            )
            if not account:
                # Preferred exhausted — use healthiest available
                assigned_account, health_score = self._find_healthiest_unused(
                    healthy_candidates, [preferred_account]
                )
        else:
            # Preferred doesn't exist in pool — use healthiest
            assigned_account, health_score = self._find_healthiest_unused(
                healthy_candidates, []
            )

        if not assigned_account:
            logger.warning("No healthy accounts left",
                           extra={"platform": platform})
            assigned_account = ""
            health_score = 0.0

        entry = {
            "label": "Video",
            "account": assigned_account,
            "preferred": preferred_account,
            "duration_s": config["segment_s"],
            "segment_index": 0,
            "health_score": round(health_score, 2),
        }
        plan.append(entry)

        logger.info("Rotation plan built",
                     extra={"platform": platform, "account": assigned_account,
                            "preferred": preferred_account,
                            "dispatch_id": dispatch_id})

        # Create quality record if tracker available
        self._record_quality(plan, quality_tracker, dispatch_id)

        return plan

    # ── Dynamic Health-Based Assignment ─────────────────────────────────────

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
        for aid in GLOBAL_FALLBACK_CHAIN:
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

    # ── Quality Tracking ───────────────────────────────────────────────────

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


# ── Platform Pool Manager (Phase 3 — Three Explicit Pools) ─────────────────────

class PlatformPoolManager:
    """Three explicit API pools, one per platform.

    Instagram Pool  → accounts 1-3
    TikTok Pool     → accounts 4-7
    YouTube Pool    → accounts 8-11

    Each pool tracks its own rotation state. When a pool's primary account
    exhausts its credits, rotation picks the next healthy account within the
    pool before falling back to the global pool.

    Usage:
        ppm = PlatformPoolManager()
        account = ppm.get_account("tiktok")
        ppm.record_usage("tiktok", "4", success=True, credits_used=144)
    """

    def __init__(self, account_pool: Optional[AccountPool] = None):
        self.account_pool = account_pool or AccountPool()
        self._pool_index: dict[str, int] = {name: 0 for name in PLATFORM_POOLS}
        self._rotation_log: list[dict] = []

    def get_account(self, pool_name: str) -> Optional[dict]:
        """Get the next healthy account from a platform pool.

        Args:
            pool_name: "instagram", "tiktok", or "youtube".

        Returns:
            Account dict with 'account' and 'api_token' keys, or None.
        """
        pool = PLATFORM_POOLS.get(pool_name)
        if not pool:
            logger.warning("Unknown pool: %s", pool_name)
            return None

        pool_accounts = pool["accounts"]
        start_idx = self._pool_index.get(pool_name, 0)

        # Rotate within the pool
        for offset in range(len(pool_accounts)):
            idx = (start_idx + offset) % len(pool_accounts)
            aid = pool_accounts[idx]
            acc = self.account_pool._find_account(aid)
            if acc and self.account_pool._is_healthy(aid):
                self._pool_index[pool_name] = (idx + 1) % len(pool_accounts)
                return acc

        # Pool exhausted — try global fallback
        logger.warning("Pool '%s' fully exhausted — falling back to global chain", pool_name)
        for aid in GLOBAL_FALLBACK_CHAIN:
            if aid in pool_accounts:
                continue  # Already tried within pool
            acc = self.account_pool._find_account(aid)
            if acc and self.account_pool._is_healthy(aid):
                self._rotation_log.append({
                    "timestamp": self._now(),
                    "pool": pool_name,
                    "fallback": aid,
                    "reason": f"All {len(pool_accounts)} pool accounts exhausted",
                })
                return acc

        logger.error("No healthy accounts available — all pools exhausted")
        return None

    def record_usage(
        self,
        pool_name: str,
        account_id: str,
        success: bool = True,
        credits_used: int = 0,
        status_code: int = 200,
        error: str = "",
    ):
        """Record usage and update pool rotation state.

        Logs a rotation event when an account becomes exhausted.
        """
        self.account_pool.record_usage(
            account_id, credits_used=credits_used,
            success=success, status_code=status_code, error=error,
        )

        # Log rotation if account just got exhausted
        if not success or status_code in (402, 429):
            pool = PLATFORM_POOLS.get(pool_name, {})
            pool_accounts = pool.get("accounts", [])

            # Only log pool-internal rotation
            if account_id in pool_accounts:
                next_aid = self._next_healthy_in_pool(pool_name)
                reason = (
                    "credit_exhaustion" if status_code == 402 else
                    "rate_limited" if status_code == 429 else
                    "failure"
                )
                self._rotation_log.append({
                    "timestamp": self._now(),
                    "pool": pool_name,
                    "from": account_id,
                    "to": next_aid or "global_fallback",
                    "reason": reason,
                })

    def _next_healthy_in_pool(self, pool_name: str) -> Optional[str]:
        """Return the next healthy account ID within a pool, or None."""
        pool = PLATFORM_POOLS.get(pool_name)
        if not pool:
            return None
        for aid in pool["accounts"]:
            if self.account_pool._is_healthy(aid):
                return aid
        return None

    def get_pool_summary(self, pool_name: str) -> dict:
        """Get health summary for a single platform pool."""
        pool = PLATFORM_POOLS.get(pool_name)
        if not pool:
            return {"pool": pool_name, "status": "unknown"}

        accounts_info = []
        healthy = 0
        for aid in pool["accounts"]:
            state = self.account_pool.state.get(aid, {})
            is_healthy = self.account_pool._is_healthy(aid)
            if is_healthy:
                healthy += 1
            accounts_info.append({
                "account": aid,
                "healthy": is_healthy,
                "total_calls": state.get("total_calls", 0),
                "total_credits_used": state.get("total_credits_used", 0),
                "exhausted": state.get("exhausted", False),
                "last_error": state.get("last_error", ""),
            })

        return {
            "pool": pool_name,
            "primary": pool["primary"],
            "total_accounts": len(pool["accounts"]),
            "healthy_accounts": healthy,
            "status": "healthy" if healthy > 0 else "exhausted",
            "rotation_count": len([r for r in self._rotation_log if r["pool"] == pool_name]),
            "accounts": accounts_info,
        }

    def get_all_summaries(self) -> dict:
        """Get health summaries for all three pools."""
        return {
            pool_name: self.get_pool_summary(pool_name)
            for pool_name in PLATFORM_POOLS
        }

    def get_rotation_report(self) -> dict:
        """Return structured rotation history for reporting."""
        return {
            "total_rotations": len(self._rotation_log),
            "rotations": self._rotation_log[-50:],  # Last 50 only
            "pool_states": self.get_all_summaries(),
            "timestamp": self._now(),
        }

    @staticmethod
    def _now() -> str:
        from datetime import datetime, timezone
        return datetime.now(timezone.utc).isoformat()
