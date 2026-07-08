"""API Rotation — Multi-Account Segment Rotation System.

Automatically assigns accounts to segments per platform:

  Instagram / TikTok (8s):
    Scene A → Account 1 → 4s
    Scene B → Account 2 → 4s
    → Merge → 8s master

  YouTube Shorts (12s):
    Scene A → Account 1 → 4s
    Scene B → Account 2 → 4s
    Scene C → Account 3 → 4s
    → Merge → 12s master

  Pinterest (8s):
    Scene A → Account 1 → 4s
    Scene B → Account 8 → 4s
    → Merge → 8s master

Usage:
    rotation = APIRotation()
    plan = rotation.build_rotation_plan("youtube_short")
    # Returns: [("Segment-A", "5"), ("Segment-B", "6"), ("Segment-C", "7")]
"""

from __future__ import annotations

from typing import Optional

from .account_pool import AccountPool


# Default account assignments per platform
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
}

# Fallback accounts for when primaries are exhausted
FALLBACK_CHAIN = ["9", "10", "8", "7", "6", "5", "4", "3", "2", "1"]


class APIRotation:
    """Manages multi-account API rotation per platform."""

    def __init__(self, account_pool: Optional[AccountPool] = None):
        self.account_pool = account_pool or AccountPool()

    def build_rotation_plan(self, platform: str) -> list[dict]:
        """Build a rotation plan for a platform.

        Returns:
            List of dicts: [{"label": "Segment-A", "account": "1", "duration_s": 4}, ...]
        """
        config = PLATFORM_ROTATION.get(platform, PLATFORM_ROTATION["tiktok"])
        plan = []

        for i, preferred_account in enumerate(config["accounts"]):
            label = f"Segment-{chr(65 + i)}"

            # Check if preferred account is healthy
            account = self.account_pool.next_healthy(
                preferred_account=preferred_account,
                exclude=[p["account"] for p in plan],
            )

            if account:
                account_id = str(account.get("account", ""))
            else:
                # Fallback: find any unused account
                account = self._fallback_account([p["account"] for p in plan])
                account_id = str(account.get("account", "")) if account else ""

            plan.append({
                "label": label,
                "account": account_id,
                "preferred": preferred_account,
                "duration_s": config["segment_s"],
                "segment_index": i,
            })

        return plan

    def _fallback_account(self, exclude: list[str]) -> Optional[dict]:
        """Find any unused account from the fallback chain."""
        for aid in FALLBACK_CHAIN:
            if aid not in exclude:
                acc = self.account_pool.next_healthy(preferred_account=aid, exclude=exclude)
                if acc:
                    return acc
        return None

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
                }
                for p in plan
            ],
        }

    @staticmethod
    def get_platforms() -> dict:
        """Return all supported platforms and their configs."""
        return PLATFORM_ROTATION
