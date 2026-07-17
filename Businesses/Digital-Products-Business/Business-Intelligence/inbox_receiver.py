"""Business Intelligence — Inbox Receiver for Executive Directives.

The BI department receives directives from the Executive Decision department
and processes them. Supported directive actions:

  - generate_report:  Trigger an ad-hoc intelligence report
  - investigate:      Investigate a specific metric, anomaly, or trend
  - check_health:     Run a data source health check
  - research:         Perform a research query via available data sources
  - reindex:          Rebuild intelligence indices from raw data

Usage:
    python inbox_receiver.py --process       # Process all pending directives
    python inbox_receiver.py --list           # List pending directives
    python inbox_receiver.py --status         # Show department status
    python inbox_receiver.py --process --json # Machine-readable output
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Optional

# ── Ensure parent paths are on sys.path ─────────────────────────────────────
_THIS_DIR = Path(__file__).resolve().parent
_BUSINESS_DIR = _THIS_DIR.parent
_COMMS_DIR = _BUSINESS_DIR / "Department-Communication"
_REPO_ROOT = _BUSINESS_DIR.parent.parent  # Business-OS/
for p in [str(_REPO_ROOT), str(_BUSINESS_DIR), str(_COMMS_DIR), str(_THIS_DIR)]:
    if p not in sys.path:
        sys.path.insert(0, p)

# ── Imports ─────────────────────────────────────────────────────────────────
# Department-Communication is not a valid Python package name (contains hyphens)
# so we import by file path directly
import importlib.util as _importlib_util
_SPEC = _importlib_util.spec_from_file_location(
    "department_receiver",
    _COMMS_DIR / "department_receiver.py"
)
_dept_receiver = _importlib_util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_dept_receiver)
DepartmentReceiver = _dept_receiver.DepartmentReceiver

# Import BI functions at module level for all handlers
import business_intelligence as _bi

# ── Paths ───────────────────────────────────────────────────────────────────
REPORTS_DIR = _THIS_DIR / "reports"
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
LATEST_INTEL = _THIS_DIR / "latest-intelligence.json"
INTEL_LOG = _THIS_DIR / "master-intelligence.jsonl"
SCHEMAS_DIR = _THIS_DIR / "schemas"

# ── Helpers ─────────────────────────────────────────────────────────────────

def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _short_id() -> str:
    import uuid
    return uuid.uuid4().hex[:12]


def _safe_read_json(path: Path) -> dict:
    """Read and parse a JSON file safely."""
    try:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        pass
    return {}


# ═════════════════════════════════════════════════════════════════════════════
# PROCESSING FUNCTIONS
# ═════════════════════════════════════════════════════════════════════════════

def handle_generate_report(directive: dict) -> dict:
    """Generate an intelligence report on demand by collecting all data live."""
    params = directive.get("parameters", {})

    # Collect data from all sources (mirrors main() in business_intelligence.py)
    ceo_data = _bi.collect_ceo_dashboard()
    exec_data = _bi.collect_decision_executive()
    analytics_data = _bi.collect_analytics_data()
    comms_data = _bi.collect_department_comms()
    anomalies = _bi.detect_anomalies(
        ceo_data=ceo_data,
        analytics_data=analytics_data,
        exec_data=exec_data,
    )

    report = _bi.generate_intelligence_report(
        ceo_data=ceo_data,
        exec_data=exec_data,
        analytics_data=analytics_data,
        comms_data=comms_data,
        anomalies=anomalies,
    )

    report_id = report.get("report_id", f"INTEL-{_today_str()}-{_short_id()[:6].upper()}")

    # Save report
    report_path = REPORTS_DIR / f"{report_id}.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Update latest
    LATEST_INTEL.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    # Append to master log
    with open(INTEL_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(report) + "\n")

    return {
        "status": "completed",
        "output": {
            "report_id": report_id,
            "report_path": str(report_path),
            "anomalies": len(report.get("anomalies", [])),
            "data_sources": len(report.get("data_sources", [])),
        },
        "message": f"Intelligence report {report_id} generated on demand.",
    }


def handle_investigate(directive: dict) -> dict:
    """Investigate a specific metric, anomaly, or trend."""
    params = directive.get("parameters", {})
    target = params.get("target", "")
    metric = params.get("metric", "")
    date_range = params.get("date_range", "7d")

    # Load latest intelligence for context
    latest = _safe_read_json(LATEST_INTEL)

    findings = {
        "investigation_id": f"INV-{_today_str()}-{_short_id()[:6].upper()}",
        "target": target,
        "metric": metric,
        "date_range": date_range,
        "commissioned_by": directive.get("directive_id", ""),
        "findings": {},
        "sources_consulted": [],
    }

    # Route investigation based on target
    if target == "revenue" or metric == "revenue":
        findings["findings"]["revenue"] = {
            "current": latest.get("revenue", {}),
            "decision_context": _bi.collect_decision_executive(),
            "analytics_context": _bi.collect_analytics_data(),
        }
        findings["sources_consulted"] = ["Decision Executive", "Analytics"]

    elif target == "publishing" or metric == "publishing":
        ceo = _bi.collect_ceo_dashboard()
        findings["findings"]["publishing"] = {
            "successful": ceo.get("publishing_successful", 0),
            "total_attempts": ceo.get("publishing_total_attempts", 0),
            "platforms": ceo.get("publishing_platforms", []),
            "days_since_last_post": ceo.get("publishing_days_since_post", 0),
            "content_engine_status": ceo.get("mcp_content_engine", "unknown"),
        }
        findings["sources_consulted"] = ["CEO Dashboard"]

    elif target == "products" or metric == "products":
        ceo = _bi.collect_ceo_dashboard()
        findings["findings"]["products"] = {
            "total": ceo.get("products_total", 0),
            "by_status": ceo.get("products_by_status", {}),
            "total_value": ceo.get("products_total_value", 0),
            "avg_price": ceo.get("products_avg_price", 0),
        }
        findings["sources_consulted"] = ["CEO Dashboard"]

    elif target == "directives" or metric == "directives":
        findings["findings"]["directives"] = {
            "dispatches": _bi.collect_decision_executive(),
            "dept_comms": _bi.collect_department_comms(),
        }
        findings["sources_consulted"] = ["Decision Executive", "Department Communication"]

    else:
        # Generic investigation — collect everything available
        findings["findings"] = {
            "dashboard": _bi.collect_ceo_dashboard(),
            "analytics": _bi.collect_analytics_data(),
            "decisions": _bi.collect_decision_executive(),
            "comms": _bi.collect_department_comms(),
        }
        findings["sources_consulted"] = [
            "CEO Dashboard", "Analytics", "Decision Executive", "Department Communication",
        ]

    # Save investigation report
    inv_path = _THIS_DIR / "investigations" / f"{findings['investigation_id']}.json"
    inv_path.parent.mkdir(parents=True, exist_ok=True)
    inv_path.write_text(json.dumps(findings, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "status": "completed",
        "output": {
            "investigation_id": findings["investigation_id"],
            "investigation_path": str(inv_path),
            "target": target,
            "sources_consulted": findings["sources_consulted"],
        },
        "message": f"Investigation of '{target or metric}' complete. {len(findings['sources_consulted'])} sources consulted.",
    }


def handle_check_health(directive: dict) -> dict:
    """Run a data source health check."""
    params = directive.get("parameters", {})
    report = _bi.check_health()

    # Extract the nested sources dict (contains only dict values)
    sources = report.get("sources", {})
    healthy_count = sum(
        1 for s in sources.values()
        if isinstance(s, dict) and s.get("status") == "healthy"
    )

    result = {
        "health_check_id": f"HC-{_today_str()}-{_short_id()[:4].upper()}",
        "timestamp": _now_iso(),
        "sources": report,
        "healthy_count": healthy_count,
        "total_count": len(sources),
        "overall": report.get("overall_health", "unknown"),
    }

    # Save
    hc_path = _THIS_DIR / "health-checks" / f"health-{_today_str()}.json"
    hc_path.parent.mkdir(parents=True, exist_ok=True)
    hc_path.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "status": "completed",
        "output": result,
        "message": f"Health check complete: {result['healthy_count']}/{result['total_count']} sources healthy.",
    }


def handle_research(directive: dict) -> dict:
    """Perform a research query using available data."""
    params = directive.get("parameters", {})
    query = params.get("query", "")
    scope = params.get("scope", "internal")

    # Load latest intelligence for context
    latest = _safe_read_json(LATEST_INTEL)

    # Search through available intelligence data
    findings = []
    summary_text = latest.get("summary", "")

    if query.lower() in summary_text.lower():
        findings.append({
            "source": "Latest Intelligence Report",
            "finding": summary_text[:500],
            "relevance": "direct",
        })

    # Scan reports directory for relevant content
    if REPORTS_DIR.exists():
        for f in sorted(REPORTS_DIR.iterdir(), reverse=True)[:10]:
            if f.suffix == ".json":
                data = _safe_read_json(f)
                text = json.dumps(data)
                if query.lower() in text.lower():
                    findings.append({
                        "source": f.name,
                        "date": data.get("date", ""),
                        "finding": data.get("summary", "")[:300],
                        "relevance": "keyword_match",
                    })

    result = {
        "research_id": f"RSRCH-{_today_str()}-{_short_id()[:6].upper()}",
        "query": query,
        "scope": scope,
        "findings_count": len(findings),
        "findings": findings,
        "sources_searched": ["Latest Intelligence", "Historical Reports"],
    }

    return {
        "status": "completed",
        "output": result,
        "message": f"Research on '{query}' returned {len(findings)} findings across {len(result['sources_searched'])} sources.",
    }


def handle_reindex(directive: dict) -> dict:
    """Rebuild intelligence indices from raw data."""
    params = directive.get("parameters", {})
    full_rebuild = params.get("full", False)

    # Collect all data sources and generate fresh report
    ceo_data = _bi.collect_ceo_dashboard()
    exec_data = _bi.collect_decision_executive()
    analytics_data = _bi.collect_analytics_data()
    comms_data = _bi.collect_department_comms()
    anomalies = _bi.detect_anomalies(
        ceo_data=ceo_data,
        analytics_data=analytics_data,
        exec_data=exec_data,
    )
    report = _bi.generate_intelligence_report(
        ceo_data=ceo_data,
        exec_data=exec_data,
        analytics_data=analytics_data,
        comms_data=comms_data,
        anomalies=anomalies,
    )

    report_id = f"REINDEX-{_today_str()}-{_short_id()[:6].upper()}"

    # Save
    report_path = REPORTS_DIR / f"{report_id}.json"
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    LATEST_INTEL.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "status": "completed",
        "output": {
            "report_id": report_id,
            "report_path": str(report_path),
            "full_rebuild": full_rebuild,
            "data_sources_collected": len(report.get("data_sources", [])),
        },
        "message": f"Intelligence reindexed. Report {report_id} saved.",
    }


# ── Action Router ───────────────────────────────────────────────────────────

ACTION_HANDLERS = {
    "generate_report": handle_generate_report,
    "investigate": handle_investigate,
    "check_health": handle_check_health,
    "research": handle_research,
    "reindex": handle_reindex,
}


def process_directive(directive: dict) -> dict:
    """Route a directive to the appropriate handler based on its action."""
    action = directive.get("action", "")
    handler = ACTION_HANDLERS.get(action)

    if handler is None:
        return {
            "status": "failed",
            "error": f"Unknown action: '{action}'",
            "output": None,
            "message": f"Business-Intelligence does not support action '{action}'. "
                       f"Supported actions: {', '.join(sorted(ACTION_HANDLERS.keys()))}",
        }

    return handler(directive)


# ═════════════════════════════════════════════════════════════════════════════
# CLI
# ═════════════════════════════════════════════════════════════════════════════

def main():
    import argparse

    parser = argparse.ArgumentParser(
        description="Business Intelligence — Inbox Receiver & Directive Processor"
    )
    parser.add_argument("--process", action="store_true",
                        help="Process all pending directives")
    parser.add_argument("--list", action="store_true",
                        help="List pending directives in inbox")
    parser.add_argument("--status", action="store_true",
                        help="Show department status report")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")

    args = parser.parse_args()

    receiver = DepartmentReceiver("Business-Intelligence")

    if args.list:
        pending = receiver.list_pending()
        if args.json:
            print(json.dumps(pending, indent=2))
        else:
            print(f"\nPending directives for Business-Intelligence: {len(pending)}")
            for p in pending:
                print(f"  [{p['priority'].upper()}] {p['directive_id']}")
                print(f"    Action: {p['action']}")
                print(f"    Issued: {p['issued_at']}")
            if not pending:
                print("  (none — inbox is empty)")
        return

    if args.status:
        report = receiver.get_status_report()
        # Extend with BI-specific metrics
        report["bi_metrics"] = {
            "reports_generated": len(list(REPORTS_DIR.glob("*.json"))),
            "latest_report": LATEST_INTEL.exists(),
        }
        if args.json:
            print(json.dumps(report, indent=2, default=str))
        else:
            print(f"\n=== Business-Intelligence Status ===")
            print(f"  Status: {report['status']}")
            print(f"  Pending directives: {report['metrics']['pending_directives']}")
            print(f"  Reports generated: {report['bi_metrics']['reports_generated']}")
            print(f"  Latest report: {'yes' if report['bi_metrics']['latest_report'] else 'no'}")
        return

    if args.process:
        results = receiver.process_inbox(process_func=process_directive)
        if args.json:
            print(json.dumps(results, indent=2, default=str))
        else:
            print(f"\nProcessing {len(results)} directives for Business-Intelligence:")
            for r in results:
                status = r.get("status", "?")
                did = r.get("directive_id", "?")
                msg = r.get("message", "")[:120]
                print(f"  [{status.upper()}] {did}: {msg}")
                if r.get("errors"):
                    for e in r["errors"]:
                        print(f"    Error: {e}")
        return

    parser.print_help()


if __name__ == "__main__":
    main()
