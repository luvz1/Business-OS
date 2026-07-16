"""Department Status Generator — Upward Reporting Utility.

Generates department-status.json reports per the Executive Decision schema,
aggregating live state from dispatch logs, evidence files, and department
memory to give the Executive layer a real-time picture of each department.

Usage:
    python department_status_generator.py --list
    python department_status_generator.py --department Content-Factory
    python department_status_generator.py --all --out reports/
    python department_status_generator.py --summary

Schema: schemas/department-status.json
"""

import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# ── Paths ──────────────────────────────────────────────────────────────────

BASE = Path(__file__).resolve().parent
DISPATCHES_DIR = BASE / "dispatches"
EVIDENCE_DIR = BASE / "dispatches" / "evidence"
SCHEMAS_DIR = BASE / "schemas"
DISPATCH_ENGINE = BASE / "dispatch_engine.py"

DIGITAL_PRODUCTS = BASE.parent  # Businesses/Digital-Products-Business
PRODUCTION = DIGITAL_PRODUCTS / "Production"

# ── Known Departments ──────────────────────────────────────────────────────

ALL_DEPARTMENTS: list[dict[str, str]] = [
    {"id": "Product-Factory-Decision-Engine",  "name": "Product Factory Decision Engine",  "chain": "product_create, product_improve, product_bundle, product_discontinue, product_update"},
    {"id": "Design",                            "name": "Design Department",                "chain": "product_create, product_improve, product_update"},
    {"id": "Content-Factory",                   "name": "Content Factory",                  "chain": "product_create, product_improve, content_priority, content_topic"},
    {"id": "Quality-Gate",                      "name": "Testing / Quality Gate",           "chain": "product_create, product_improve, content_priority"},
    {"id": "Sales",                             "name": "Sales Department",                 "chain": "product_create, product_bundle"},
    {"id": "Publishing",                        "name": "Multi-Platform Publishing",        "chain": "product_create, content_priority, publishing_priority"},
    {"id": "Analytics",                         "name": "Business Intelligence (Analytics)","chain": "product_create, content_priority, publishing_priority"},
    {"id": "Reports",                           "name": "Business Intelligence (Reports)",  "chain": "product_create, content_priority, publishing_priority"},
    {"id": "Maintenance-Department",            "name": "Maintenance Department",           "chain": "product_discontinue"},
    {"id": "Experiment-Department",             "name": "Experiment Department",            "chain": "experiment_authorization"},
    {"id": "Finance",                           "name": "Finance Department",               "chain": "budget_allocation"},
    {"id": "Business-Intelligence",             "name": "Business Intelligence",            "chain": "strategic_direction"},
    {"id": "Creative-Director",                 "name": "Creative Direction (ViMax)",       "chain": "product_create, content_priority"},
    {"id": "Image-Generation",                  "name": "Image Generation",                 "chain": "content_priority, publishing_priority"},
    {"id": "Email-Sales-Pipeline",              "name": "Email Sales Pipeline",             "chain": "sales, publishing"},
    {"id": "Executive",                         "name": "Executive Decision Department",    "chain": "all (owner)"},
]


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ── Scanners ────────────────────────────────────────────────────────────────


def _scan_dispatch_logs() -> dict[str, list[dict]]:
    """Read all dispatch JSON files and index directives by department."""
    by_dept: dict[str, list[dict]] = {d["id"]: [] for d in ALL_DEPARTMENTS}
    if not DISPATCHES_DIR.exists():
        return by_dept

    for fpath in sorted(DISPATCHES_DIR.glob("DSP-*.json")):
        try:
            data = json.loads(fpath.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        directives = data.get("directives", [])
        for d in directives:
            dept_id = d.get("department", "")
            if dept_id in by_dept:
                by_dept[dept_id].append({
                    "dispatch_id": data.get("dispatch_id", fpath.stem),
                    "decision_type": data.get("decision_type", "?"),
                    "decision": data.get("decision", "")[:120],
                    "directive_id": d.get("directive_id", "?"),
                    "status": d.get("status", "?"),
                    "issued_at": d.get("issued_at", ""),
                })
    return by_dept


def _scan_evidence(dept_id: str) -> list[dict]:
    """Find evidence files that mention this department."""
    results = []
    if not EVIDENCE_DIR.exists():
        return results
    pattern = re.compile(re.escape(dept_id), re.IGNORECASE)
    for fpath in sorted(EVIDENCE_DIR.glob("*.json")):
        try:
            text = fpath.read_text(encoding="utf-8")
        except OSError:
            continue
        if pattern.search(text):
            results.append({
                "file": fpath.name,
                "modified": datetime.fromtimestamp(
                    fpath.stat().st_mtime, tz=timezone.utc
                ).strftime("%Y-%m-%d %H:%M"),
            })
    return results


def _check_dept_directory(dept_id: str) -> str | None:
    """Check if a department directory exists under Production."""
    dept_dir = PRODUCTION / dept_id
    if dept_dir.exists() and dept_dir.is_dir():
        return str(dept_dir)
    # Check Digital-Products-Business root for dept dirs
    for child in DIGITAL_PRODUCTS.iterdir():
        if child.is_dir() and child.name == dept_id:
            return str(child)
    return None


def _count_evidence_for_dept(dept_id: str) -> int:
    """Count evidence files referencing this department."""
    count = 0
    if not EVIDENCE_DIR.exists():
        return 0
    pattern = re.compile(re.escape(dept_id), re.IGNORECASE)
    for fpath in EVIDENCE_DIR.glob("*.json"):
        try:
            if pattern.search(fpath.read_text(encoding="utf-8")):
                count += 1
        except OSError:
            continue
    return count


# ── Status Generator ────────────────────────────────────────────────────────


def generate_department_status(dept_id: str) -> dict:
    """Produce a department-status.json report for one department."""
    dept_info = next((d for d in ALL_DEPARTMENTS if d["id"] == dept_id), None)
    if dept_info is None:
        return {
            "department": dept_id,
            "date": _today_str(),
            "status": "not_started",
            "metrics": {"known": False},
            "blocking_issues": [{"id": "UNKNOWN-DEPT", "description": f"Department '{dept_id}' is not in the registry", "severity": "high"}],
            "pending_decisions": [],
        }

    directive_log = _scan_dispatch_logs()
    my_directives = directive_log.get(dept_id, [])
    dept_dir = _check_dept_directory(dept_id)
    evidence_count = _count_evidence_for_dept(dept_id)

    # Determine operational status
    status: str = "not_started"
    blocking: list[dict] = []
    work_completed: list[str] = []
    work_planned: list[str] = []

    if dept_dir:
        if my_directives:
            # Has received dispatches AND has a directory → operational or degraded
            # Check if any directives failed
            failures = [d for d in my_directives if d.get("status") == "failed"]
            if failures:
                status = "degraded"
                for f in failures[:3]:
                    blocking.append({
                        "id": f"FAIL-{f['directive_id']}",
                        "description": f"Failed directive: {f['decision'][:80]}",
                        "severity": "high",
                        "needs_decision": True,
                    })
            else:
                status = "operational"

            work_completed = [
                f"{d['decision_type']}: {d['decision'][:60]}"
                for d in my_directives[-5:]
            ]
        else:
            # Exists but no directives yet → not_started or degraded
            status = "not_started"
            blocking.append({
                "id": "NO-DIRECTIVES",
                "description": f"{dept_info['name']} exists but has not received any directives yet",
                "severity": "medium",
                "needs_decision": False,
            })
    else:
        if my_directives:
            # Has received directives but no directory → degraded (can't execute)
            status = "degraded"
            blocking.append({
                "id": "NO-DIRECTORY",
                "description": f"{dept_info['name']} has received directives but has no implementation directory",
                "severity": "high",
                "needs_decision": True,
            })
        else:
            status = "not_started"

    # Pending decisions — check if department typically blocks on executive
    pending: list[dict] = []
    if status == "not_started" and dept_dir:
        pending.append({
            "id": f"INIT-{dept_id[:16]}",
            "question": f"Should {dept_info['name']} be activated?",
            "options": ["activate", "deprioritize", "merge"],
            "deadline": "",
        })

    # Gather metrics
    metrics: dict = {
        "directives_received": len(my_directives),
        "evidence_files": evidence_count,
        "has_directory": dept_dir is not None,
    }
    # Add latest dispatch info if available
    if my_directives:
        latest = my_directives[-1]
        metrics["last_directive_type"] = latest["decision_type"]
        metrics["last_directive_date"] = latest.get("issued_at", "")[:10]

    return {
        "department": dept_id,
        "date": _today_str(),
        "status": status,
        "metrics": metrics,
        "blocking_issues": blocking,
        "pending_decisions": pending,
        "work_completed": work_completed,
        "work_planned": work_planned,
    }


def generate_all_statuses() -> dict[str, dict]:
    """Generate status reports for every known department."""
    return {d["id"]: generate_department_status(d["id"]) for d in ALL_DEPARTMENTS}


def generate_summary(statuses: dict[str, dict]) -> dict:
    """Aggregate statuses into an executive summary."""
    counts = {"operational": 0, "degraded": 0, "down": 0, "not_started": 0}
    blocking_total = 0
    pending_total = 0
    for s in statuses.values():
        s_status = s.get("status", "not_started")
        if s_status in counts:
            counts[s_status] += 1
        blocking_total += len(s.get("blocking_issues", []))
        pending_total += len(s.get("pending_decisions", []))

    return {
        "generated_at": _now_iso(),
        "total_departments": len(statuses),
        "operational": counts["operational"],
        "degraded": counts["degraded"],
        "down": counts["down"],
        "not_started": counts["not_started"],
        "total_blocking_issues": blocking_total,
        "total_pending_decisions": pending_total,
        "health": "healthy" if counts["degraded"] + counts["down"] == 0 else (
            "attention" if counts["degraded"] > 0 else "critical" if counts["down"] > 0 else "healthy"
        ),
    }


# ── CLI ─────────────────────────────────────────────────────────────────────


def _print_summary_table(statuses: dict[str, dict]) -> None:
    """Print a human-readable summary table."""
    summary = generate_summary(statuses)
    print(f"\n{'='*60}")
    print(f"  DEPARTMENT STATUS REPORT — {_today_str()}")
    print(f"{'='*60}")
    print(f"\n  Health: {summary['health'].upper()}")
    print(f"  Total departments: {summary['total_departments']}")
    print(f"  {'Operational':16s}: {summary['operational']}")
    print(f"  {'Degraded':16s}: {summary['degraded']}")
    print(f"  {'Down':16s}: {summary['down']}")
    print(f"  {'Not started':16s}: {summary['not_started']}")
    print(f"  Blocking issues: {summary['total_blocking_issues']}")
    print(f"  Pending decisions: {summary['total_pending_decisions']}")
    print(f"\n{'─'*60}")
    print(f"  {'Department':30s} {'Status':14s} {'Directives':>10s}")
    print(f"{'─'*60}")
    for dept in ALL_DEPARTMENTS:
        s = statuses.get(dept["id"], {})
        status_str = s.get("status", "?").upper()
        n_dir = s.get("metrics", {}).get("directives_received", 0)
        print(f"  {dept['id']:30s} {status_str:14s} {n_dir:>10d}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Department Status Generator — Upward Reporting Utility"
    )
    parser.add_argument("--department", "-d", type=str, default="",
                        help="Generate status for a specific department ID")
    parser.add_argument("--all", "-a", action="store_true",
                        help="Generate status for all departments")
    parser.add_argument("--out", "-o", type=str, default="",
                        help="Output directory (writes <dept-id>-status.json per department)")
    parser.add_argument("--list", "-l", action="store_true",
                        help="List all known departments")
    parser.add_argument("--summary", "-s", action="store_true",
                        help="Print a summary table of all departments")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON (for --summary or --all)")
    args = parser.parse_args()

    if args.list:
        print(f"\nKnown Departments ({len(ALL_DEPARTMENTS)}):")
        for d in ALL_DEPARTMENTS:
            print(f"  {d['id']:32s} — {d['name']:35s}  [{d['chain'][:50]}]")
        print()
        return 0

    if args.summary:
        statuses = generate_all_statuses()
        if args.json:
            print(json.dumps({"summary": generate_summary(statuses), "departments": statuses}, indent=2))
        else:
            _print_summary_table(statuses)
        return 0

    if args.all:
        statuses = generate_all_statuses()
        if args.out:
            out_dir = Path(args.out)
            out_dir.mkdir(parents=True, exist_ok=True)
            for dept_id, report in statuses.items():
                fpath = out_dir / f"{dept_id}-status.json"
                fpath.write_text(json.dumps(report, indent=2), encoding="utf-8")
            # Write aggregate
            agg = out_dir / "aggregate-status.json"
            agg.write_text(json.dumps({
                "generated_at": _now_iso(),
                "summary": generate_summary(statuses),
                "departments": statuses,
            }, indent=2), encoding="utf-8")
            print(f"Wrote {len(statuses)} department reports + aggregate to {out_dir}/")
        elif args.json:
            print(json.dumps(statuses, indent=2))
        else:
            _print_summary_table(statuses)
        return 0

    if args.department:
        report = generate_department_status(args.department)
        if args.out:
            out_dir = Path(args.out)
            out_dir.mkdir(parents=True, exist_ok=True)
            fpath = out_dir / f"{args.department}-status.json"
            fpath.write_text(json.dumps(report, indent=2), encoding="utf-8")
            print(f"Wrote {fpath}")
        else:
            print(json.dumps(report, indent=2))
        return 0

    parser.print_help()
    return 1


if __name__ == "__main__":
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    import argparse
    sys.exit(main())
