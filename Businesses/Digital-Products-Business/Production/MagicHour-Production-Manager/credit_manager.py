"""MagicHour Credit Budget Manager.

Tracks credit consumption across accounts, enforces daily/weekly budgets,
prevents overspend, and forecasts credit needs for queued renders.

Each MagicHour.ai account has a credit balance that depletes with each
text-to-video render.  The CreditManager reads actual consumption from
the AccountPool and enforces soft (warning) and hard (block) limits.

Usage:
    manager = CreditManager()
    ok, msg = manager.check_budget(platform="tiktok", estimated_credits=96)
    if ok:
        manager.record_consumption(account_id="1", credits=96)
    else:
        print(f"Budget check failed: {msg}")
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent.parent.parent))
from config import OUTPUT_DIR, now_iso, safe

from .account_pool import AccountPool


# ── Constants ───────────────────────────────────────────────────────────────────

BUDGET_DIR = OUTPUT_DIR / "magichour" / "budgets"
BUDGET_DIR.mkdir(parents=True, exist_ok=True)

BUDGET_FILE = BUDGET_DIR / "credit_budget.json"
CONSUMPTION_LOG = BUDGET_DIR / "consumption_log.jsonl"

# Default budgets (per account per period)
DEFAULT_DAILY_BUDGET = 500       # credits per account per day
DEFAULT_WEEKLY_BUDGET = 3000     # credits per account per week
DEFAULT_WARN_THRESHOLD = 0.8     # warn when 80% of budget consumed

# Estimated credit cost per segment
# MagicHour free tier: ~1 credit per frame at 24fps → ~96 credits per 4s segment
CREDITS_PER_SEGMENT = 96

# Platform segment costs
PLATFORM_CREDITS = {
    "tiktok":          CREDITS_PER_SEGMENT * 2,    # 2 segments
    "instagram_reel":  CREDITS_PER_SEGMENT * 2,    # 2 segments
    "youtube_short":   CREDITS_PER_SEGMENT * 3,    # 3 segments
    "pinterest":       CREDITS_PER_SEGMENT * 2,    # 2 segments
    "facebook":        CREDITS_PER_SEGMENT * 2,    # 2 segments
    "x":               CREDITS_PER_SEGMENT * 1,    # 1 segment
}


class CreditManager:
    """Manages credit budgets across MagicHour accounts.

    State:
      - Per-account budgets (daily, weekly)
      - Per-platform budgets (optional, overrides per-account if set)
      - Consumption history (JSONL)
      - Warning thresholds
    """

    def __init__(self):
        self.account_pool = AccountPool()
        self._budgets: dict = self._load_budgets()
        self._consumption: dict[str, dict] = self._build_consumption_index()

    # ── Public API ──────────────────────────────────────────────────────────

    def check_budget(
        self,
        platform: str,
        estimated_credits: Optional[int] = None,
        account_id: Optional[str] = None,
    ) -> tuple[bool, str]:
        """Check whether a render can proceed within budget.

        Args:
            platform: Target platform (tiktok, instagram_reel, etc.).
            estimated_credits: Override for default credit estimate.
            account_id: Specific account to check (checks all if None).

        Returns:
            (allowed: bool, message: str)
        """
        credits = estimated_credits or PLATFORM_CREDITS.get(platform, CREDITS_PER_SEGMENT)
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        if account_id:
            return self._check_single_account(account_id, credits, today)

        # Check all accounts for this platform
        from .api_rotation import PLATFORM_ROTATION
        config = PLATFORM_ROTATION.get(platform, {})
        accounts = config.get("accounts", [])

        warnings = []
        can_proceed = True

        for aid in accounts:
            ok, msg = self._check_single_account(aid, credits, today)
            if not ok:
                can_proceed = False
                warnings.append(msg)
            elif "warn" in msg:
                warnings.append(msg)

        if not can_proceed:
            return False, "; ".join(warnings)
        if warnings:
            return True, "; ".join(warnings)
        return True, "budget_ok"

    def record_consumption(
        self,
        account_id: str,
        credits: int,
        platform: str = "",
        batch_id: str = "",
    ) -> None:
        """Record credit consumption after a successful render."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        week = self._week_key(datetime.now(timezone.utc))

        # Update in-memory
        acc = self._consumption.setdefault(account_id, {})
        daily = acc.setdefault("daily", {})
        daily[today] = daily.get(today, 0) + credits
        weekly = acc.setdefault("weekly", {})
        weekly[week] = weekly.get(week, 0) + credits
        acc["total"] = acc.get("total", 0) + credits

        # Append to consumption log
        entry = {
            "timestamp": now_iso(),
            "account_id": account_id,
            "credits": credits,
            "platform": platform,
            "batch_id": batch_id,
            "running_daily": daily[today],
            "running_weekly": weekly[week],
            "running_total": acc["total"],
        }
        try:
            with open(CONSUMPTION_LOG, "a", encoding="utf-8") as f:
                f.write(json.dumps(entry, default=str) + "\n")
        except OSError as exc:
            print(f"[CREDIT] Could not log consumption: {exc}")

    def get_account_summary(self, account_id: str) -> dict:
        """Get credit summary for a single account."""
        acc = self._consumption.get(account_id, {})
        daily = acc.get("daily", {})
        weekly = acc.get("weekly", {})
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        week = self._week_key(datetime.now(timezone.utc))

        return {
            "account_id": account_id,
            "today": daily.get(today, 0),
            "this_week": weekly.get(week, 0),
            "total_all_time": acc.get("total", 0),
            "daily_limit": self._get_daily_budget(account_id),
            "weekly_limit": self._get_weekly_budget(account_id),
            "daily_remaining": max(0, self._get_daily_budget(account_id) - daily.get(today, 0)),
            "weekly_remaining": max(0, self._get_weekly_budget(account_id) - weekly.get(week, 0)),
            "exhausted": self.account_pool.state.get(account_id, {}).get("exhausted", False),
        }

    def get_all_summaries(self) -> list[dict]:
        """Get credit summaries for all accounts with activity."""
        summaries = []
        for aid in self._consumption:
            summaries.append(self.get_account_summary(aid))
        return sorted(summaries, key=lambda s: s["total_all_time"], reverse=True)

    def get_forecast(
        self,
        queued_renders: list[dict],
    ) -> dict:
        """Forecast credit consumption for a list of queued renders.

        Args:
            queued_renders: List of dicts with ``platform`` and count.

        Returns:
            Forecast with total, per-platform, and account-level estimates.
        """
        total = 0
        by_platform: dict[str, int] = {}
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        for item in queued_renders:
            platform = item.get("platform", "tiktok")
            count = item.get("count", 1)
            credits_per = PLATFORM_CREDITS.get(platform, CREDITS_PER_SEGMENT)
            consumed = credits_per * count
            total += consumed
            by_platform[platform] = by_platform.get(platform, 0) + consumed

        # Check if any account would exceed budget
        accounts_ok = True
        warnings = []
        for aid, acc_summary in self._consumption.items():
            daily_limit = self._get_daily_budget(aid)
            daily_used = acc_summary.get("daily", {}).get(today, 0)
            daily_remaining = daily_limit - daily_used
            if daily_remaining < total and total > 0:
                accounts_ok = False
                warnings.append(f"Account {aid}: {daily_remaining} credits remaining vs {total} needed")

        return {
            "total_estimated": total,
            "by_platform": by_platform,
            "accounts_ok": accounts_ok,
            "warnings": warnings,
            "timestamp": now_iso(),
        }

    def set_budget(
        self,
        account_id: str,
        daily: Optional[int] = None,
        weekly: Optional[int] = None,
    ) -> None:
        """Override budget limits for a specific account."""
        acc_budget = self._budgets.setdefault("accounts", {}).setdefault(account_id, {})
        if daily is not None:
            acc_budget["daily"] = daily
        if weekly is not None:
            acc_budget["weekly"] = weekly
        self._save_budgets()
        print(f"[CREDIT] Budget updated for account {account_id}: daily={daily}, weekly={weekly}")

    def reset_daily_counts(self) -> None:
        """Reset daily consumption counters (typically called at midnight)."""
        today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        for aid in self._consumption:
            self._consumption[aid].setdefault("daily", {})[today] = 0
        print(f"[CREDIT] Daily counters reset for {today}")

    # ── Internal Checks ────────────────────────────────────────────────────

    def _check_single_account(self, account_id: str, credits: int, today: str) -> tuple[bool, str]:
        """Check budget for a single account."""
        acc = self._consumption.get(account_id, {})
        daily = acc.get("daily", {}).get(today, 0)
        weekly = acc.get("weekly", {}).get(self._week_key(datetime.now(timezone.utc)), 0)

        daily_limit = self._get_daily_budget(account_id)
        weekly_limit = self._get_weekly_budget(account_id)

        # Hard block
        if daily + credits > daily_limit:
            return False, f"Account {account_id}: daily budget {daily_limit} exceeded ({daily + credits} needed)"
        if weekly + credits > weekly_limit:
            return False, f"Account {account_id}: weekly budget {weekly_limit} exceeded"

        # Soft warning
        warnings = []
        daily_ratio = (daily + credits) / daily_limit if daily_limit > 0 else 1
        if daily_ratio >= DEFAULT_WARN_THRESHOLD:
            warnings.append(f"Account {account_id}: {daily + credits}/{daily_limit} daily credits used ({daily_ratio:.0%})")

        # Check exhaustion
        state = self.account_pool.state.get(account_id, {})
        if state.get("exhausted", False):
            return False, f"Account {account_id} is marked exhausted"

        if warnings:
            return True, "warn: " + "; ".join(warnings)
        return True, "ok"

    def _get_daily_budget(self, account_id: str) -> int:
        """Get daily budget for an account (with fallback to default)."""
        acc_budget = self._budgets.get("accounts", {}).get(account_id, {})
        return acc_budget.get("daily", DEFAULT_DAILY_BUDGET)

    def _get_weekly_budget(self, account_id: str) -> int:
        """Get weekly budget for an account (with fallback to default)."""
        acc_budget = self._budgets.get("accounts", {}).get(account_id, {})
        return acc_budget.get("weekly", DEFAULT_WEEKLY_BUDGET)

    @staticmethod
    def _week_key(dt: datetime) -> str:
        """Return ISO week key like '2026-W27'."""
        iso = dt.isocalendar()
        return f"{iso[0]}-W{iso[1]:02d}"

    # ── Persistence ─────────────────────────────────────────────────────────

    def _load_budgets(self) -> dict:
        """Load budget configuration from disk."""
        if not BUDGET_FILE.exists():
            return {"accounts": {}}
        try:
            return json.loads(BUDGET_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {"accounts": {}}

    def _save_budgets(self) -> None:
        """Persist budget configuration to disk."""
        try:
            BUDGET_FILE.write_text(json.dumps(self._budgets, indent=2, default=str), encoding="utf-8")
        except OSError as exc:
            print(f"[CREDIT] Could not save budgets: {exc}")

    def _build_consumption_index(self) -> dict[str, dict]:
        """Rebuild in-memory consumption index from the log file."""
        index: dict[str, dict] = {}
        if not CONSUMPTION_LOG.exists():
            return index

        try:
            with open(CONSUMPTION_LOG, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        entry = json.loads(line)
                    except json.JSONDecodeError:
                        continue

                    aid = entry.get("account_id", "?")
                    credits = entry.get("credits", 0)
                    ts = entry.get("timestamp", "")
                    date = ts[:10] if ts else ""
                    week = self._week_key(
                        datetime.fromisoformat(ts) if ts else datetime.now(timezone.utc)
                    )

                    acc = index.setdefault(aid, {"daily": {}, "weekly": {}, "total": 0})
                    if date:
                        daily = acc.setdefault("daily", {})
                        daily[date] = daily.get(date, 0) + credits
                    weekly = acc.setdefault("weekly", {})
                    weekly[week] = weekly.get(week, 0) + credits
                    acc["total"] = acc.get("total", 0) + credits
        except OSError:
            pass

        return index

    def __repr__(self) -> str:
        total = sum(a.get("total", 0) for a in self._consumption.values())
        return f"<CreditManager accounts={len(self._consumption)} total_credits={total}>"
