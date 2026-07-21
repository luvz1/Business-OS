#!/usr/bin/env python3
"""
Orchestrator State Sync Bridge — unifies state tracking across orchestrator layers.

Reads state from all three orchestrators and aligns their metrics so every
layer reports consistent run counts, success rates, and health data.

Usage:
    python Scripts/sync_orchestrator_state.py              # Full sync (read + write)
    python Scripts/sync_orchestrator_state.py --check       # Read-only comparison only
    python Scripts/sync_orchestrator_state.py --repair      # Sync + repair corrupted states
"""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent

# Master Operations Orchestrator
MASTER_STATE_FILE = ROOT / "Operations" / "Orchestrator" / ".orchestrator-state.json"

# Business-Level Orchestrator
BUSINESS_STATE_FILE = (
    ROOT / "Businesses" / "Digital-Products-Business" / "Master-Orchestrator" / "state.json"
)
BUSINESS_DEPARTMENTS_FILE = (
    ROOT / "Businesses" / "Digital-Products-Business" / "Master-Orchestrator" / "departments.json"
)

# Engine Orchestrator (pipeline state)
ENGINE_STATE_FILE = ROOT / "Queue" / "_pipeline_state.json"


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, Exception):
        return {}


def write_json(path: Path, data: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, default=str), encoding="utf-8")


def read_master_state() -> dict:
    """Read the Operations-level master orchestrator state."""
    return read_json(MASTER_STATE_FILE)


def read_business_state() -> dict:
    """Read the business-level orchestrator state (state.json)."""
    return read_json(BUSINESS_STATE_FILE)


def read_engine_state() -> dict:
    """Read the Engine (pipeline) state."""
    return read_json(ENGINE_STATE_FILE)


def read_departments() -> dict:
    """Read the department registry."""
    return read_json(BUSINESS_DEPARTMENTS_FILE)


def get_department_run_status(master_state: dict) -> dict[str, str]:
    """Derive per-department run status from master orchestrator phase history.

    Maps master orchestrator phases to business orchestrator departments:
      Phase 1  (Research)         → research
      Phase 2  (Strategy)         → continuous-learning / decision-executive
      Phase 3  (Content Creation) → content-factory
      Phase 4  (Distribution)     → publishing
      Phase 5  (Sales)            → sales
      Phase 6  (Customer Success) → customer-service
      Phase 7  (Product Improve)  → product-factory
      Phase 8  (Finance & Legal)  → operations
      Phase 9  (Reporting)        → ceo-intelligence / analytics
    """
    PHASE_TO_DEPARTMENT = {
        "1": "research",
        "2": "decision-executive",
        "3": "content-factory",
        "4": "publishing",
        "5": "sales",
        "6": "customer-service",
        "7": "product-factory",
        "8": "operations",
        "9": "ceo-intelligence",
    }
    results: dict[str, str] = {}
    today = master_state.get("today", {})
    for phase_num, dept_key in PHASE_TO_DEPARTMENT.items():
        phase_data = today.get(phase_num, {})
        status = phase_data.get("status", "unknown")
        results[dept_key] = status

    # Map phase 2 also to continuous-learning
    phase2_data = today.get("2", {})
    results["continuous-learning"] = phase2_data.get("status", "unknown")
    results["analytics"] = today.get("9", {}).get("status", "unknown")

    return results


def sync() -> dict:
    """Synchronise state between orchestrators.

    Returns a report of what was read and what was written.
    """
    report = {
        "timestamp": now_iso(),
        "master_state": {"found": False, "totals": {}},
        "business_state": {"found": False, "totals": {}},
        "engine_state": {"found": False, "totals": {}},
        "sync_actions": [],
        "inconsistencies_resolved": 0,
    }

    master = read_master_state()
    business = read_business_state()
    engine = read_engine_state()

    # ── 1. Capture master state summary ──
    master_exists = bool(master)
    report["master_state"]["found"] = master_exists
    if master_exists:
        report["master_state"]["totals"] = {
            "total_days_run": master.get("total_days_run", 0),
            "total_failures": master.get("total_failures", 0),
            "last_full_run": master.get("last_full_run"),
            "today_phases": len(master.get("today", {})),
            "phase_history_count": len(master.get("phase_history", [])),
        }

    # ── 2. Capture business state summary ──
    business_exists = bool(business)
    report["business_state"]["found"] = business_exists
    if business_exists:
        metrics = business.get("metrics", {})
        report["business_state"]["totals"] = {
            "total_runs": metrics.get("total_runs", 0),
            "total_successes": metrics.get("total_successes", 0),
            "total_failures": metrics.get("total_failures", 0),
            "total_recoveries": metrics.get("total_recoveries", 0),
            "uptime_percentage": metrics.get("uptime_percentage", 100.0),
            "health_score": business.get("health_score", 0),
            "company_status": business.get("company_status", "IDLE"),
            "departments_tracked": len(business.get("departments", {})),
        }

    # ── 3. Capture engine state summary ──
    engine_exists = bool(engine)
    report["engine_state"]["found"] = engine_exists
    if engine_exists:
        report["engine_state"]["totals"] = {
            "day": engine.get("day"),
            "date": engine.get("date"),
            "completed_steps": list(engine.get("completed_steps", {}).keys()),
            "failed_steps": list(engine.get("failed_steps", {}).keys()),
        }

    # ── 4. Align: master → business metrics ──
    if master_exists and business_exists:
        metrics = business.get("metrics", {})
        master_runs = master.get("total_days_run", 0)
        master_failures = master.get("total_failures", 0)

        changes = False

        # If master has more runs recorded, update business metrics
        if master_runs > metrics.get("total_runs", 0):
            metrics["total_runs"] = master_runs
            report["sync_actions"].append(
                f"Updated business.state.metrics.total_runs: {metrics.get('total_runs', 0)} → {master_runs}"
            )
            changes = True

        if master_failures > metrics.get("total_failures", 0):
            metrics["total_failures"] = master_failures
            report["sync_actions"].append(
                f"Updated business.state.metrics.total_failures: {metrics.get('total_failures', 0)} → {master_failures}"
            )
            changes = True

        # Derive successes: total_runs - total_failures
        implied_successes = max(0, master_runs - master_failures)
        if implied_successes > metrics.get("total_successes", 0):
            metrics["total_successes"] = implied_successes
            report["sync_actions"].append(
                f"Updated business.state.metrics.total_successes: {metrics.get('total_successes', 0)} → {implied_successes}"
            )
            changes = True

        # Update last_wake from master's last_full_run
        master_last_run = master.get("last_full_run")
        if master_last_run and not business.get("last_wake"):
            business["last_wake"] = master_last_run + "T00:00:00Z"
            report["sync_actions"].append(
                f"Set business.state.last_wake from master.last_full_run: {master_last_run}"
            )
            changes = True

        # Set company status based on last completion
        today = master.get("today", {})
        if today.get("all_completed"):
            business["company_status"] = "OPERATIONAL"
            changes = True
            report["sync_actions"].append("Set company_status to OPERATIONAL (all phases completed)")

        # Update per-department status from phase results
        dept_statuses = get_department_run_status(master)
        business_depts = business.get("departments", {})
        for dept_key, status in dept_statuses.items():
            if dept_key not in business_depts:
                business_depts[dept_key] = {}
            if status != "unknown":
                old_status = business_depts[dept_key].get("last_phase_status")
                if old_status != status:
                    business_depts[dept_key]["last_phase_status"] = status
                    business_depts[dept_key]["last_updated"] = now_iso()
                    changes = True

        if changes:
            business["metrics"] = metrics
            business["departments"] = business_depts
            business["last_synced"] = now_iso()
            write_json(BUSINESS_STATE_FILE, business)
            report["inconsistencies_resolved"] += 1

    # ── 5. Align: master → department health in departments.json ──
    if master_exists:
        departments_data = read_departments()
        depts = departments_data.get("departments", {})
        dept_statuses = get_department_run_status(master)
        dept_changes = False

        for dept_key, status in dept_statuses.items():
            if dept_key in depts and status != "unknown":
                if status == "completed":
                    depts[dept_key]["health"] = "healthy"
                    depts[dept_key]["last_run"] = now_iso()
                    dept_changes = True
                    report["sync_actions"].append(
                        f"Set departments.{dept_key}.health → healthy (phase completed)"
                    )
                elif status == "failed":
                    depts[dept_key]["health"] = "degraded"
                    dept_changes = True
                    report["sync_actions"].append(
                        f"Set departments.{dept_key}.health → degraded (phase failed)"
                    )

        if dept_changes:
            departments_data["last_updated"] = now_iso()
            write_json(BUSINESS_DEPARTMENTS_FILE, departments_data)

    # ── 6. Summary ──
    return report


def check_only() -> dict:
    """Read-only comparison — report inconsistencies without writing."""
    report = {
        "timestamp": now_iso(),
        "master": {},
        "business": {},
        "engine": {},
        "gaps": [],
    }

    master = read_master_state()
    business = read_business_state()

    if master:
        report["master"] = {
            "total_days_run": master.get("total_days_run", 0),
            "total_failures": master.get("total_failures", 0),
            "last_full_run": master.get("last_full_run"),
            "phase_count": len(master.get("phase_history", [])),
        }

    if business:
        metrics = business.get("metrics", {})
        report["business"] = {
            "total_runs": metrics.get("total_runs", 0),
            "total_successes": metrics.get("total_successes", 0),
            "total_failures": metrics.get("total_failures", 0),
            "company_status": business.get("company_status", "IDLE"),
            "departments": len(business.get("departments", {})),
            "last_wake": business.get("last_wake"),
        }
    else:
        report["business"] = {"status": "not_found — never initialised"}

    engine_data = read_engine_state()
    if engine_data:
        report["engine"] = {
            "day": engine_data.get("day"),
            "date": engine_data.get("date"),
            "completed": len(engine_data.get("completed_steps", {})),
            "failed": len(engine_data.get("failed_steps", {})),
        }
    else:
        report["engine"] = {"status": "not_found — never initialised"}

    # Detect gaps
    if master and business:
        m_runs = master.get("total_days_run", 0)
        b_runs = business.get("metrics", {}).get("total_runs", 0)
        if m_runs != b_runs and b_runs == 0:
            report["gaps"].append(
                f"Business state metrics never updated (total_runs=0 vs master total_days_run={m_runs})"
            )

        m_fails = master.get("total_failures", 0)
        b_fails = business.get("metrics", {}).get("total_failures", 0)
        if m_fails != b_fails and b_fails == 0:
            report["gaps"].append(
                f"Business state never recorded failures (total_failures=0 vs master total_failures={m_fails})"
            )

        if not business.get("last_wake") and master.get("last_full_run"):
            report["gaps"].append(
                f"Business state.last_wake not set (master last_full_run={master['last_full_run']})"
            )

    return report


def repair() -> dict:
    """Reset any corrupted state to safe defaults."""
    report = {"timestamp": now_iso(), "repaired": []}

    for label, path in [
        ("master orchestrator", MASTER_STATE_FILE),
        ("business orchestrator", BUSINESS_STATE_FILE),
    ]:
        data = read_json(path)
        if not data:
            report["repaired"].append(f"{label}: {path.name} empty or missing — skipping")
            continue

        # Check for NaN or Infinity in float fields
        repaired = False
        for key, value in list(data.items()):
            if isinstance(value, float) and (value != value or value == float("inf")):
                data[key] = 0
                repaired = True
                report["repaired"].append(f"{label}: reset invalid float {key}")

        # For business state: ensure metrics structure
        if "metrics" in data:
            metrics = data["metrics"]
            for field in ["total_runs", "total_successes", "total_failures"]:
                val = metrics.get(field)
                if val is None or not isinstance(val, (int, float)) or val < 0:
                    metrics[field] = 0
                    repaired = True
                    report["repaired"].append(f"{label}: reset invalid metrics.{field}")

        if repaired:
            write_json(path, data)

    return report


def main():
    args = sys.argv[1:]

    if "--check" in args:
        print(json.dumps(check_only(), indent=2))
    elif "--repair" in args:
        print(json.dumps(repair(), indent=2))
    else:
        result = sync()
        print(json.dumps(result, indent=2))
        if result.get("inconsistencies_resolved", 0) > 0:
            print(f"\n✅ Resolved {result['inconsistencies_resolved']} inconsistency/ies")
        else:
            print("\n✓ State already consistent — no changes needed")


if __name__ == "__main__":
    main()
