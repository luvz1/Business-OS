"""Account Pool — Manages all 11 MagicHour API accounts.

Responsibilities:
  - Load accounts from magichour_keys.json
  - Track health (last status, credits remaining, rate limits)
  - Auto-rotate to next healthy account
  - Detect exhausted/rate-limited accounts
  - Track credit usage per account
  - Provide next available account for rendering

Usage:
    pool = AccountPool()
    account = pool.next_healthy()
    pool.record_usage(account["account"], credits_used=192, success=True)
    pool.mark_exhausted("3")
"""

from __future__ import annotations

import json
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional


# MagicHour keys file lives at the repo root
KEYS_FILE = Path(__file__).resolve().parent.parent.parent.parent.parent / "magichour_keys.json"
STATE_FILE = Path(__file__).resolve().parent / "account_state.json"


class AccountPool:
    """Manages API accounts with health tracking and auto-rotation."""

    def __init__(self):
        self.accounts: list[dict] = []
        self.state: dict = {}  # account_id -> health state
        self._load_accounts()
        self._load_state()
        self._index = 0

    # ── Loading ────────────────────────────────────────────────────────────

    def _load_accounts(self):
        """Load all API token entries from magichour_keys.json."""
        if not KEYS_FILE.exists():
            print(f"[ACCOUNT POOL] Keys file not found: {KEYS_FILE}")
            return
        try:
            data = json.loads(KEYS_FILE.read_text(encoding="utf-8"))
            self.accounts = data if isinstance(data, list) else []
            print(f"[ACCOUNT POOL] Loaded {len(self.accounts)} accounts")
        except (json.JSONDecodeError, OSError) as e:
            print(f"[ACCOUNT POOL] Failed to load keys: {e}")
            self.accounts = []

    def _load_state(self):
        """Load persisted account health state."""
        if STATE_FILE.exists():
            try:
                self.state = json.loads(STATE_FILE.read_text(encoding="utf-8"))
            except (json.JSONDecodeError, OSError):
                self.state = {}

    def _save_state(self):
        """Persist account health state to disk."""
        STATE_FILE.write_text(
            json.dumps(self.state, indent=2, default=str), encoding="utf-8"
        )

    # ── Account Selection ─────────────────────────────────────────────────

    def next_healthy(self, preferred_account: Optional[str] = None,
                      exclude: Optional[list[str]] = None) -> Optional[dict]:
        """Get the next healthy account.

        Args:
            preferred_account: Try this account first if healthy.
            exclude: List of account IDs to skip (already used this session).

        Returns:
            Account dict with 'account' and 'api_token' keys, or None.
        """
        exclude = exclude or []

        # Try preferred account first
        if preferred_account and preferred_account not in exclude:
            acc = self._find_account(preferred_account)
            if acc and self._is_healthy(preferred_account):
                return acc

        # Rotate through all accounts
        for _ in range(len(self.accounts)):
            if self._index >= len(self.accounts):
                self._index = 0
            acc = self.accounts[self._index]
            self._index += 1

            aid = str(acc.get("account", ""))
            if aid in exclude:
                continue
            if self._is_healthy(aid):
                return acc

        # Fallback: return any account with a token
        for acc in self.accounts:
            aid = str(acc.get("account", ""))
            if aid not in exclude and acc.get("api_token"):
                print(f"[ACCOUNT POOL] Fallback to account {aid} (may be degraded)")
                return acc

        print("[ACCOUNT POOL] NO healthy accounts available!")
        return None

    def _find_account(self, account_id: str) -> Optional[dict]:
        """Find an account by ID."""
        for acc in self.accounts:
            if str(acc.get("account", "")) == account_id:
                return acc
        return None

    def get_token(self, account_id: str) -> str:
        """Get API token for a specific account."""
        acc = self._find_account(account_id)
        return acc.get("api_token", "") if acc else ""

    # ── Health Management ─────────────────────────────────────────────────

    def _is_healthy(self, account_id: str) -> bool:
        """Check if an account is healthy."""
        state = self.state.get(account_id, {})
        if state.get("exhausted", False):
            return False
        if state.get("rate_limited_until", 0) > time.time():
            return False
        return True

    def record_usage(self, account_id: str, credits_used: int = 0,
                      success: bool = True, status_code: int = 200,
                      error: str = ""):
        """Record API usage for an account.

        Updates health state: credits, rate limits, exhaustion.
        """
        if account_id not in self.state:
            self.state[account_id] = {
                "total_credits_used": 0,
                "total_calls": 0,
                "successful_calls": 0,
                "failed_calls": 0,
                "exhausted": False,
                "rate_limited_until": 0,
                "last_error": "",
                "last_used": "",
            }

        s = self.state[account_id]
        s["total_credits_used"] += credits_used
        s["total_calls"] += 1

        if success:
            s["successful_calls"] += 1
        else:
            s["failed_calls"] += 1

        s["last_used"] = datetime.now(timezone.utc).isoformat()
        s["last_status_code"] = status_code
        s["last_error"] = error[:200] if error else ""

        # Handle specific error conditions
        if status_code == 402:
            # Payment required / credit exhausted
            s["exhausted"] = True
            print(f"[ACCOUNT POOL] Account {account_id} EXHAUSTED — marking unavailable")
        elif status_code == 429:
            # Rate limited
            retry_after = 60  # Default 60s backoff
            s["rate_limited_until"] = time.time() + retry_after
            print(f"[ACCOUNT POOL] Account {account_id} rate-limited — "
                  f"cooling down for {retry_after}s")
        elif status_code in (500, 502, 503, 504):
            # Server error — brief backoff
            s["rate_limited_until"] = time.time() + 30
            print(f"[ACCOUNT POOL] Account {account_id} server error ({status_code})")

        self._save_state()

    def mark_exhausted(self, account_id: str):
        """Manually mark an account as exhausted (credit limit reached)."""
        if account_id not in self.state:
            self.state[account_id] = {}
        self.state[account_id]["exhausted"] = True
        self._save_state()

    def mark_healthy(self, account_id: str):
        """Reset an account's health (e.g., after credit reset)."""
        if account_id in self.state:
            self.state[account_id]["exhausted"] = False
            self.state[account_id]["rate_limited_until"] = 0
            self._save_state()

    def reset_all_health(self):
        """Reset health for all accounts (monthly credit cycle reset)."""
        for acc in self.accounts:
            aid = str(acc.get("account", ""))
            if aid in self.state:
                self.state[aid]["exhausted"] = False
                self.state[aid]["rate_limited_until"] = 0
        self._save_state()
        print("[ACCOUNT POOL] All accounts reset to healthy")

    # ── Status / Reporting ────────────────────────────────────────────────

    def get_health_summary(self) -> str:
        """Return a human-readable health summary of all accounts."""
        lines = ["=== MagicHour Account Pool ==="]
        lines.append(f"{'ID':>4} {'Status':<12} {'Calls':>6} {'Credits':>8} {'Last Error':<30}")
        lines.append("-" * 60)

        for acc in self.accounts:
            aid = str(acc.get("account", ""))
            s = self.state.get(aid, {})
            status = "HEALTHY"
            if s.get("exhausted", False):
                status = "EXHAUSTED"
            elif s.get("rate_limited_until", 0) > time.time():
                status = "COOLDOWN"
            elif s.get("failed_calls", 0) > 3:
                status = "DEGRADED"

            err = s.get("last_error", "")[:28] if s.get("last_error") else ""
            lines.append(
                f"{aid:>4} {status:<12} "
                f"{s.get('total_calls', 0):>6} "
                f"{s.get('total_credits_used', 0):>8} "
                f"{err:<30}"
            )

        return "\n".join(lines)

    def get_health_report(self) -> dict:
        """Return structured health data for reporting."""
        return {
            "total_accounts": len(self.accounts),
            "accounts": {
                str(acc.get("account", "")): {
                    "status": "healthy" if self._is_healthy(str(acc.get("account", "")))
                               else "degraded",
                    "state": self.state.get(str(acc.get("account", "")), {}),
                    "has_token": bool(acc.get("api_token", "")),
                }
                for acc in self.accounts
            },
            "healthy_count": sum(
                1 for acc in self.accounts
                if self._is_healthy(str(acc.get("account", "")))
            ),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
