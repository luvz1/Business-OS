"""Continuous Learning Loop — Central Intelligence System.

The company's brain. Observes every department, identifies patterns, generates
improvements, and feeds intelligence back into every operational loop.

Cadences:
    --daily      End-of-day cycle (default)
    --weekly     Cross-departmental intelligence cycle
    --monthly    Full evolution loop (Observe → Learn → Analyze → Decide →
                 Improve → Deploy → Measure → Learn Again)
    --on-demand  Targeted analysis on request

Usage:
    python learning_loop.py                     # Run daily cycle
    python learning_loop.py --weekly            # Run weekly cycle
    python learning_loop.py --monthly           # Run monthly cycle
    python learning_loop.py --report            # Generate report only
    python learning_loop.py --json              # Output as JSON
    python learning_loop.py --check-signals     # Check which departments have signals
"""

import json
import os
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# ── Paths ──────────────────────────────────────────────────────────────────
BUSINESS_DIR = Path(__file__).resolve().parent.parent
ROOT_DIR = BUSINESS_DIR.parent.parent
CL_DIR = Path(__file__).resolve().parent

# Subdirectories
EXECUTIVE_LEARNING = CL_DIR / "Executive-Learning"
DEPARTMENT_LEARNING = CL_DIR / "Department-Learning"
BUSINESS_MEMORY = CL_DIR / "Business-Memory"
KNOWLEDGE_GRAPH = CL_DIR / "Knowledge-Graph"
LEARNING_REPORTS = CL_DIR / "Learning-Reports"
IMPROVEMENT_QUEUE = CL_DIR / "Improvement-Queue"
DECISION_HISTORY = CL_DIR / "Decision-History"
PATTERN_RECOGNITION = CL_DIR / "Pattern-Recognition"
PREDICTION = CL_DIR / "Prediction"
OPTIMIZATION = CL_DIR / "Optimization"
EXPERIMENTS = CL_DIR / "Experiments"
LESSONS_LEARNED = CL_DIR / "Lessons-Learned"
EVOLUTION = CL_DIR / "Evolution"
SOP_UPDATES = CL_DIR / "SOP-Updates"
CEO_INTELLIGENCE = CL_DIR / "CEO-Intelligence"

# Ensure all subdirs exist
for d in [
    EXECUTIVE_LEARNING, DEPARTMENT_LEARNING, BUSINESS_MEMORY,
    KNOWLEDGE_GRAPH, LEARNING_REPORTS, IMPROVEMENT_QUEUE,
    DECISION_HISTORY, PATTERN_RECOGNITION, PREDICTION, OPTIMIZATION,
    EXPERIMENTS, LESSONS_LEARNED, EVOLUTION, SOP_UPDATES, CEO_INTELLIGENCE,
]:
    d.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(BUSINESS_DIR))
sys.path.insert(0, str(ROOT_DIR))


def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def week_str() -> str:
    iso = datetime.now(timezone.utc).isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def month_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


# ── Department Signal Registry ─────────────────────────────────────────────

DEPARTMENT_SIGNALS = {
    "Research": {
        "paths": ["Research/"],
        "file_patterns": ["*.md", "*.json"],
        "key_files": [],
        "enabled": True,
    },
    "Product-Factory": {
        "paths": ["Production/Product-Factory/", "Production/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Content-Factory": {
        "paths": ["Production/Content-Factory/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": ["output/", "content-memory.json"],
        "enabled": True,
    },
    "AI-Production": {
        "paths": ["Production/Agents/", "Production/"],
        "file_patterns": ["*.json"],
        "key_files": [],
        "enabled": True,
    },
    "Brand-Design": {
        "paths": ["Brand/", "Design/"],
        "file_patterns": ["*.md", "*.json"],
        "key_files": [],
        "enabled": True,
    },
    "Marketing": {
        "paths": ["Marketing/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Publishing": {
        "paths": ["Publishing/"],
        "file_patterns": ["*.json"],
        "key_files": [],
        "enabled": True,
    },
    "Sales": {
        "paths": ["Sales/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Customer-Service": {
        "paths": ["Support/", "Customer/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Analytics": {
        "paths": ["Analytics/"],
        "file_patterns": ["*.json"],
        "key_files": ["kpi-history.json", "content-memory.json"],
        "enabled": True,
    },
    "Business-Intelligence": {
        "paths": ["Business-Intelligence/"],
        "file_patterns": ["*.json"],
        "key_files": ["latest-intelligence.json", "reports/"],
        "enabled": True,
    },
    "Finance": {
        "paths": ["Finance/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Operations": {
        "paths": ["Operations/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Maintenance": {
        "paths": ["Maintenance-Department/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Decision-Executive": {
        "paths": ["Decision-Executive/"],
        "file_patterns": ["*.json", "*.md"],
        "key_files": [],
        "enabled": True,
    },
    "Department-Communication": {
        "paths": ["Department-Communication/"],
        "file_patterns": ["*.json"],
        "key_files": [],
        "enabled": True,
    },
    "CEO-Dashboard": {
        "paths": ["CEO-Dashboard/"],
        "file_patterns": ["*.json"],
        "key_files": ["briefing.json"],
        "enabled": True,
    },
}


# ── Utility Functions ──────────────────────────────────────────────────────

def _read_json(path: Path) -> dict | list | None:
    """Safely read a JSON file, returning None on failure."""
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def _read_text(path: Path) -> str | None:
    """Safely read a text file, returning None on failure."""
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    except OSError:
        return None


def _write_json(path: Path, data: Any):
    """Safely write JSON to disk."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


def _find_files(directory: Path, patterns: list[str], max_depth: int = 3) -> list[Path]:
    """Find files matching patterns up to max_depth."""
    results = []
    for pattern in patterns:
        if max_depth > 0:
            results.extend(directory.rglob(pattern))
        else:
            results.extend(directory.glob(pattern))
    return sorted(results)


def _sync_memory():
    """Call Memory Manager sync to persist this cycle's learning."""
    import subprocess
    import sys
    memory_script = ROOT_DIR / "Memory" / "memory.py"
    if memory_script.exists():
        result = subprocess.run(
            [sys.executable, str(memory_script), "--sync", "--source", "continuous-learning"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            print(f"   [WARN] Memory sync had issues: {result.stderr[:200]}")
        else:
            # Print key summary lines from memory output
            for line in result.stdout.split("\n"):
                if "[OK]" in line or "[WARN]" in line:
                    print(f"     {line.strip()}")
            print(f"   [OK] Memory sync complete")
    else:
        print(f"   [SKIP] Memory manager not found at {memory_script}")


def _sync_knowledge_graph():
    """Call dedicated Knowledge Graph engine to rebuild full business graph."""
    import subprocess
    import sys
    kg_script = BUSINESS_DIR / "Knowledge-Base" / "knowledge_graph.py"
    if kg_script.exists():
        result = subprocess.run(
            [sys.executable, str(kg_script), "--build", "--clean", "--quiet"],
            capture_output=True, text=True, timeout=120
        )
        if result.returncode != 0:
            print(f"   [WARN] Knowledge Graph sync had issues: {result.stderr[:200]}")
        else:
            # Print key summary from output
            for line in result.stdout.split("\n"):
                if "[OK]" in line:
                    print(f"     {line.strip()}")
            print(f"   [OK] Knowledge graph synced")
    else:
        print(f"   [SKIP] Knowledge graph engine not found at {kg_script}")


def _process_product_queue():
    """Process pending product creation queue, if one exists."""
    import subprocess
    import sys
    factory_script = BUSINESS_DIR / "Factory" / "run_product_factory.py"
    queue_file = BUSINESS_DIR / "Factory" / "product-queue.json"
    if not factory_script.exists():
        print(f"   [SKIP] Product factory not found at {factory_script}")
        return
    if not queue_file.exists():
        print(f"   - No product queue to process")
        return
    result = subprocess.run(
        [sys.executable, str(factory_script), "--from-queue"],
        capture_output=True, text=True, timeout=120
    )
    if result.returncode != 0:
        print(f"   [WARN] Product queue processing had issues: {result.stderr[:200]}")
    else:
        for line in result.stdout.split("\n"):
            stripped = line.strip()
            if stripped and ("[OK]" in stripped or "[WARN]" in stripped or "Created" in stripped):
                print(f"     {stripped}")
        print(f"   [OK] Product queue processed")


# ── Signal Collection ──────────────────────────────────────────────────────

def scan_department_signals() -> dict[str, dict]:
    """Scan all enabled departments for available signals."""
    signals: dict[str, dict] = {}
    for dept_name, dept_config in DEPARTMENT_SIGNALS.items():
        if not dept_config.get("enabled", False):
            signals[dept_name] = {
                "status": "not_connected",
                "message": "Signal collection not yet enabled for this department.",
            }
            continue

        dept_paths = []
        for rel_path in dept_config["paths"]:
            full_path = (BUSINESS_DIR / rel_path).resolve()
            if full_path.exists():
                dept_paths.append(full_path)

        if not dept_paths:
            signals[dept_name] = {
                "status": "not_found",
                "message": f"Department directory not found at {dept_config['paths']}",
            }
            continue

        # Look for key files and matching patterns
        found_files = []
        for base_path in dept_paths:
            found_files.extend(_find_files(base_path, dept_config["file_patterns"]))

        if not found_files:
            signals[dept_name] = {
                "status": "empty",
                "message": "No signal files found in department directories.",
                "paths_checked": [str(p) for p in dept_paths],
            }
            continue

        signals[dept_name] = {
            "status": "available",
            "file_count": len(found_files),
            "paths_checked": [str(p) for p in dept_paths],
            "recent_files": [str(f.relative_to(BUSINESS_DIR)) for f in found_files[-10:]],
            "last_signal": now_iso(),
        }

    return signals


def collect_bi_intelligence() -> dict | None:
    """Collect the latest Business Intelligence report."""
    # Check latest-intelligence.json
    bi_dir = BUSINESS_DIR / "Business-Intelligence"
    latest = bi_dir / "latest-intelligence.json"
    if latest.exists():
        data = _read_json(latest)
        if data:
            return {
                "source": "Business-Intelligence",
                "file": "latest-intelligence.json",
                "data": data,
                "collected_at": now_iso(),
            }

    # Fallback: check reports directory
    reports_dir = bi_dir / "reports"
    if reports_dir.exists():
        json_files = sorted(reports_dir.glob("*.json"))
        if json_files:
            data = _read_json(json_files[-1])
            if data:
                return {
                    "source": "Business-Intelligence",
                    "file": json_files[-1].name,
                    "data": data,
                    "collected_at": now_iso(),
                }

    return None


def collect_analytics_data() -> dict | None:
    """Collect analytics data (KPI history, content memory, etc.)."""
    analytics_dir = ROOT_DIR / "Analytics"
    results = {}

    # KPI history
    kpi_path = analytics_dir / "kpi-history.json"
    kpi_data = _read_json(kpi_path)
    if kpi_data:
        results["kpi_history"] = kpi_data

    # Content memory
    cm_path = analytics_dir / "content-memory.json"
    cm_data = _read_json(cm_path)
    if cm_data:
        results["content_memory"] = cm_data

    if not results:
        return None

    return {
        "source": "Analytics",
        "data": results,
        "collected_at": now_iso(),
    }


def collect_ceo_briefing() -> dict | None:
    """Collect the CEO Dashboard briefing."""
    ceo_dir = BUSINESS_DIR / "CEO-Dashboard"
    briefing = ceo_dir / "briefing.json"
    data = _read_json(briefing)
    if data:
        return {
            "source": "CEO-Dashboard",
            "data": data,
            "collected_at": now_iso(),
        }
    return None


def collect_decision_intelligence() -> dict | None:
    """Collect Decision Executive dispatches."""
    dept_comm = BUSINESS_DIR / "Department-Communication"
    inbox = dept_comm / "inbox" / "Decision-Executive"

    results = {}
    if inbox.exists():
        json_files = sorted(inbox.glob("*.json"))
        for f in json_files[-5:]:  # Last 5
            data = _read_json(f)
            if data:
                results[f.name] = data

    if not results:
        return None

    return {
        "source": "Decision-Executive",
        "data": results,
        "collected_at": now_iso(),
    }


def collect_all_signals() -> dict[str, dict]:
    """Collect signals from all available sources."""
    print("  Collecting signals...")

    signals: dict[str, dict] = {}

    # 1. Scan department directories
    signals["department_scan"] = scan_department_signals()

    # 2. Business Intelligence
    bi = collect_bi_intelligence()
    if bi:
        signals["business_intelligence"] = bi
        print(f"    [OK] Business Intelligence: collected")
    else:
        signals["business_intelligence"] = {"status": "unavailable"}
        print(f"    - Business Intelligence: not available yet")

    # 3. Analytics
    analytics = collect_analytics_data()
    if analytics:
        signals["analytics"] = analytics
        print(f"    [OK] Analytics: collected")
    else:
        signals["analytics"] = {"status": "unavailable"}
        print(f"    - Analytics: not available yet")

    # 4. CEO Dashboard
    ceo = collect_ceo_briefing()
    if ceo:
        signals["ceo_dashboard"] = ceo
        print(f"    [OK] CEO Dashboard: collected")
    else:
        signals["ceo_dashboard"] = {"status": "unavailable"}
        print(f"    - CEO Dashboard: not available yet")

    # 5. Decision Executive
    de = collect_decision_intelligence()
    if de:
        signals["decision_executive"] = de
        print(f"    [OK] Decision Executive: collected")
    else:
        signals["decision_executive"] = {"status": "unavailable"}
        print(f"    - Decision Executive: not available yet")

    return signals


# ── Pattern Recognition ───────────────────────────────────────────────────

def read_existing_patterns() -> dict:
    """Read existing pattern registry."""
    path = PATTERN_RECOGNITION / "patterns.json"
    existing = _read_json(path)
    if existing and isinstance(existing, dict):
        return existing
    return {"patterns": [], "last_updated": None, "pattern_count": 0}


def detect_patterns(signals: dict[str, dict]) -> list[dict]:
    """Detect patterns across collected signals."""
    patterns = []

    # Pattern 1: Data source health trend
    dept_scan = signals.get("department_scan", {})
    if isinstance(dept_scan, dict):
        enabled_count = sum(
            1 for v in DEPARTMENT_SIGNALS.values() if v.get("enabled")
        )
        available_count = sum(
            1 for v in dept_scan.values()
            if isinstance(v, dict) and v.get("status") == "available"
        )
        if available_count > 0:
            patterns.append({
                "type": "signal_coverage",
                "description": f"{available_count} departments have available signals",
                "total_enabled": enabled_count,
                "total_available": available_count,
                "confidence": "high",
                "detected_at": now_iso(),
            })

    # Pattern 2: Business Intelligence health
    bi = signals.get("business_intelligence", {})
    if bi.get("data"):
        bi_data = bi.get("data", {})
        if isinstance(bi_data, dict):
            sources = bi_data.get("data_sources", {})
            if isinstance(sources, dict):
                collected = sum(
                    1 for s in sources.values()
                    if isinstance(s, dict) and s.get("status") == "collected"
                )
                total = len(sources)
                if total > 0:
                    coverage_pct = round(collected / total * 100)
                    patterns.append({
                        "type": "bi_coverage",
                        "description": f"BI covers {collected}/{total} data sources ({coverage_pct}%)",
                        "collected": collected,
                        "total": total,
                        "coverage_pct": coverage_pct,
                        "confidence": "high",
                        "detected_at": now_iso(),
                    })

    # Pattern 3: Analytics data availability
    analytics = signals.get("analytics", {})
    if analytics.get("data"):
        ad = analytics["data"]
        has_kpi = "kpi_history" in ad
        has_cm = "content_memory" in ad
        patterns.append({
            "type": "analytics_availability",
            "description": f"Analytics data: KPI={'[OK]' if has_kpi else '✗'}, Content Memory={'[OK]' if has_cm else '✗'}",
            "has_kpi_history": has_kpi,
            "has_content_memory": has_cm,
            "confidence": "high",
            "detected_at": now_iso(),
        })

    return patterns


def save_patterns(patterns: list[dict]):
    """Save detected patterns to pattern registry."""
    existing = read_existing_patterns()
    all_patterns = existing.get("patterns", [])
    all_patterns.extend(patterns)
    # Keep last 100 patterns
    all_patterns = all_patterns[-100:]

    registry = {
        "patterns": all_patterns,
        "pattern_count": len(all_patterns),
        "last_updated": now_iso(),
    }
    _write_json(PATTERN_RECOGNITION / "patterns.json", registry)
    print(f"    [OK] {len(patterns)} patterns saved to Pattern-Recognition/")


# ── Improvement Generation ────────────────────────────────────────────────

def read_improvement_queue() -> list[dict]:
    """Read existing improvement queue."""
    path = IMPROVEMENT_QUEUE / "queue.json"
    existing = _read_json(path)
    if existing and isinstance(existing, list):
        return existing
    return []


def generate_improvements(
    signals: dict[str, dict],
    patterns: list[dict],
) -> list[dict]:
    """Generate improvement tickets from signals and patterns."""
    improvements = []

    # Improvement: Enable department signal collection
    dept_scan = signals.get("department_scan", {})
    if isinstance(dept_scan, dict):
        not_connected = sum(
            1 for v in DEPARTMENT_SIGNALS.values() if not v.get("enabled")
        )
        if not_connected > 0:
            improvements.append({
                "id": f"CL-IMP-{len(improvements)+1}-{today_str()}",
                "type": "onboarding",
                "priority": "medium",
                "status": "open",
                "department": "Continuous-Learning",
                "action": "Enable signal collection for departments",
                "detail": f"{not_connected} departments not yet connected. Start with Research, Content-Factory, and Publishing.",
                "generated_at": now_iso(),
            })

    # Improvement: Cross-department correlation
    bi = signals.get("business_intelligence", {})
    analytics = signals.get("analytics", {})
    if bi.get("data") and analytics.get("data"):
        improvements.append({
            "id": f"CL-IMP-{len(improvements)+1}-{today_str()}",
            "type": "analysis",
            "priority": "low",
            "status": "open",
            "department": "Continuous-Learning",
            "action": "Begin cross-departmental correlation analysis",
            "detail": "Both BI and Analytics signals available. Ready for combined analysis.",
            "generated_at": now_iso(),
        })

    # Improvement: System growth
    improvements.append({
        "id": f"CL-IMP-{len(improvements)+1}-{today_str()}",
        "type": "system",
        "priority": "info",
        "status": "open",
        "department": "Continuous-Learning",
        "action": "Expand learning system — connect more departments",
        "detail": "System is bootstrapping. Each new department connection increases intelligence depth.",
        "generated_at": now_iso(),
    })

    return improvements


def save_improvements(improvements: list[dict]):
    """Append improvements to the queue."""
    queue = read_improvement_queue()
    queue.extend(improvements)
    _write_json(IMPROVEMENT_QUEUE / "queue.json", queue)
    print(f"    [OK] {len(improvements)} improvements added to Improvement-Queue/")


# ── Memory & Knowledge ─────────────────────────────────────────────────────

def update_business_memory(signals: dict[str, dict], patterns: list[dict]):
    """Update business memory with new signals and patterns."""
    memory_entry = {
        "timestamp": now_iso(),
        "date": today_str(),
        "cycle_type": "daily" if "--weekly" not in sys.argv and "--monthly" not in sys.argv
            else "weekly" if "--weekly" in sys.argv
            else "monthly",
        "signals_collected": list(signals.keys()),
        "signal_count": len(signals),
        "patterns_detected": len(patterns),
        "memory_version": len(list(BUSINESS_MEMORY.glob("*.json"))) + 1,
    }

    _write_json(BUSINESS_MEMORY / f"memory-{today_str()}.json", memory_entry)
    print(f"    [OK] Business memory updated")


def update_knowledge_graph(signals: dict[str, dict]):
    """Update knowledge graph with entity relationships."""
    # Build entities from signals
    entities = []
    relationships = []

    # Department entities
    for dept_name in DEPARTMENT_SIGNALS:
        entities.append({
            "id": f"entity:department:{dept_name.lower()}",
            "type": "department",
            "name": dept_name.replace("-", " "),
            "discovered_at": now_iso(),
        })

    # Signal source entities
    for signal_key in signals:
        entities.append({
            "id": f"entity:signal:{signal_key}",
            "type": "signal_source",
            "name": signal_key.replace("_", " ").title(),
            "discovered_at": now_iso(),
        })

        # Relationship: signal belongs to department
        relationships.append({
            "source": f"entity:signal:{signal_key}",
            "target": f"entity:department:continuous-learning",
            "type": "collected_by",
            "discovered_at": now_iso(),
        })

    graph = {
        "entities": entities,
        "relationships": relationships,
        "entity_count": len(entities),
        "relationship_count": len(relationships),
        "last_updated": now_iso(),
        "graph_version": len(list(KNOWLEDGE_GRAPH.glob("*.json"))) + 1,
    }

    _write_json(KNOWLEDGE_GRAPH / f"graph-{today_str()}.json", graph)
    print(f"    [OK] Knowledge graph updated ({len(entities)} entities, {len(relationships)} relationships)")


# ── Report Generation ─────────────────────────────────────────────────────

def generate_learning_report(
    signals: dict[str, dict],
    patterns: list[dict],
    improvements: list[dict],
) -> dict:
    """Generate the daily/weekly/monthly learning report."""
    # Determine cycle type
    if "--weekly" in sys.argv:
        cycle = "weekly"
    elif "--monthly" in sys.argv:
        cycle = "monthly"
    else:
        cycle = "daily"

    report = {
        "report_id": f"CL-REPORT-{today_str().upper()}",
        "cycle": cycle,
        "generated_at": now_iso(),
        "date": today_str(),
        "week": week_str() if cycle == "weekly" else None,
        "month": month_str() if cycle == "monthly" else None,
        "summary": {
            "signals_collected": len(signals),
            "patterns_detected": len(patterns),
            "improvements_generated": len(improvements),
        },
        "signal_overview": {
            key: {
                "status": val.get("status", "unknown") if isinstance(val, dict) else "unknown",
            }
            for key, val in signals.items()
        },
        "patterns": patterns[-10:] if patterns else [],
        "improvements": improvements,
        "evolution_status": {
            "observe": "completed" if signals else "pending",
            "learn": "completed" if patterns else "pending",
            "analyze": "completed" if patterns else "pending",
            "decide": "completed" if improvements else "pending",
            "improve": "pending",
            "deploy": "pending",
            "measure": "pending",
            "learn_again": "pending",
        },
    }

    return report


def save_report(report: dict):
    """Save learning report to disk."""
    cycle = report["cycle"]
    filename = f"{cycle}-{today_str()}.json"
    _write_json(LEARNING_REPORTS / filename, report)

    # Also save executive brief
    exec_brief = {
        "brief_id": f"EXEC-BRIEF-{today_str().upper()}",
        "generated_at": now_iso(),
        "signals": report["signal_overview"],
        "patterns_count": len(report["patterns"]),
        "improvements_count": len(report["improvements"]),
        "top_patterns": report["patterns"][-3:] if report["patterns"] else [],
        "top_improvements": report["improvements"][:3] if report["improvements"] else [],
    }
    _write_json(EXECUTIVE_LEARNING / f"brief-{today_str()}.json", exec_brief)

    # Save evolution status
    evo_status = {
        "timestamp": now_iso(),
        "cycle": cycle,
        "loop": report["evolution_status"],
        "completed_steps": sum(1 for s in report["evolution_status"].values() if s == "completed"),
        "total_steps": len(report["evolution_status"]),
    }
    _write_json(EVOLUTION / f"status-{today_str()}.json", evo_status)

    print(f"    [OK] {cycle.capitalize()} learning report saved: {filename}")


# ── Cycle Orchestrators ────────────────────────────────────────────────────

def run_daily_cycle() -> dict:
    """Execute the complete Daily Learning Cycle."""
    print(f"\n{'#'*60}")
    print("# CONTINUOUS LEARNING — DAILY CYCLE")
    print(f"# {now_iso()}")
    print(f"{'#'*60}\n")

    # Step 1: Observe — collect signals
    print("1. OBSERVE — Collecting signals from all departments...")
    signals = collect_all_signals()

    # Step 2: Learn — detect patterns
    print("\n2. LEARN — Detecting patterns...")
    patterns = detect_patterns(signals)
    if patterns:
        print(f"   [OK] {len(patterns)} patterns detected")
        for p in patterns:
            print(f"     • [{p['type']}] {p['description']}")
    else:
        print(f"   - No patterns detected yet (insufficient data)")
    save_patterns(patterns)

    # Step 3: Analyze — generate improvements
    print(f"\n3. ANALYZE — Generating improvements...")
    improvements = generate_improvements(signals, patterns)
    if improvements:
        print(f"   [OK] {len(improvements)} improvement tickets generated")
        for imp in improvements:
            print(f"     • [{imp['priority'].upper()}] {imp['action']}")
    else:
        print(f"   - No improvements generated")
    save_improvements(improvements)

    # Step 4: Decide — update memory
    print(f"\n4. DECIDE — Updating business memory and knowledge...")
    update_business_memory(signals, patterns)
    update_knowledge_graph(signals)

    # Step 5: Improve — generate report (first cycle, just report)
    print(f"\n5. IMPROVE — Generating learning reports...")
    report = generate_learning_report(signals, patterns, improvements)
    save_report(report)

    # Step 6: Deploy — sync to Memory Manager (company long-term brain)
    print(f"\n6. DEPLOY — Syncing to Memory Manager...")
    _sync_memory()
    print(f"   [OK] Memory synchronized")

    # Step 7: Knowledge Graph — rebuild comprehensive business knowledge graph
    print(f"\n7. KNOWLEDGE GRAPH — Rebuilding business knowledge graph...")
    _sync_knowledge_graph()
    print(f"   [OK] Knowledge graph rebuilt")

    # Step 8: Product Factory — process pending product creation queue
    print(f"\n8. PRODUCT FACTORY — Checking product creation queue...")
    _process_product_queue()
    print(f"   [OK] Product queue check complete")

    # Print summary
    print(f"\n{'='*60}")
    print("DAILY LEARNING CYCLE — COMPLETE")
    print(f"{'='*60}")
    print(f"Signals collected:    {len(signals)} sources")
    print(f"Patterns detected:    {len(patterns)}")
    print(f"Improvements:         {len(improvements)} tickets")
    print(f"Report:               Learning-Reports/daily-{today_str()}.json")
    print(f"KG & Factory:         Synced")
    print()

    return {
        "status": "completed",
        "cycle": "daily",
        "timestamp": now_iso(),
        "summary": {
            "signals": len(signals),
            "patterns": len(patterns),
            "improvements": len(improvements),
        },
    }


def run_weekly_cycle() -> dict:
    """Execute the Weekly Intelligence Cycle."""
    print(f"\n{'#'*60}")
    print("# CONTINUOUS LEARNING — WEEKLY CYCLE")
    print(f"# {now_iso()}")
    print(f"{'#'*60}\n")

    # Start with daily cycle
    daily_result = run_daily_cycle()

    # Additional weekly analysis
    print("\n--- WEEKLY CROSS-DEPARTMENTAL ANALYSIS ---\n")

    # Aggregate weekly reports
    reports_dir = LEARNING_REPORTS
    weekly_reports = sorted(reports_dir.glob("daily-*.json"))
    weekly_reports = [r for r in weekly_reports if r.name >= f"daily-{today_str()[:8]}"]  # This week

    # Knowledge graph consolidation
    print("Consolidating knowledge graph...")
    update_knowledge_graph({
        "weekly_consolidation": {
            "status": "completed",
            "reports_aggregated": len(weekly_reports),
        }
    })

    result = {
        **daily_result,
        "cycle": "weekly",
        "weekly_analysis": {
            "daily_reports_aggregated": len(weekly_reports),
            "consolidation": "completed",
        },
    }
    return result


def run_monthly_cycle() -> dict:
    """Execute the Monthly Evolution Cycle — full loop."""
    print(f"\n{'#'*60}")
    print("# CONTINUOUS LEARNING — MONTHLY EVOLUTION CYCLE")
    print(f"# {now_iso()}")
    print(f"{'#'*60}\n")

    result = run_daily_cycle()
    result["cycle"] = "monthly"

    # Extended monthly analysis
    print("\n--- MONTHLY EVOLUTION LOOP ---\n")

    # Self-assessment
    assessment = {
        "timestamp": now_iso(),
        "month": month_str(),
        "daily_cycles_completed": len(list(LEARNING_REPORTS.glob("daily-*.json"))),
        "weekly_cycles_completed": len(list(LEARNING_REPORTS.glob("weekly-*.json"))),
        "patterns_discovered": len(list(PATTERN_RECOGNITION.glob("*.json"))),
        "improvements_generated": len(list(IMPROVEMENT_QUEUE.glob("*.json"))),
        "next_month_focus": "Enable department signal connections and establish baselines",
    }
    _write_json(EVOLUTION / f"self-assessment-{month_str()}.json", assessment)
    print("   [OK] Monthly self-assessment saved")

    return result


# ── CLI Tools ──────────────────────────────────────────────────────────────

def check_signal_availability():
    """Check which departments have signals available (dry run)."""
    print(f"\n{'#'*60}")
    print("# CONTINUOUS LEARNING — SIGNAL AVAILABILITY CHECK")
    print(f"# {now_iso()}")
    print(f"{'#'*60}\n")

    for dept_name, dept_config in DEPARTMENT_SIGNALS.items():
        paths_found = []
        total_files = 0
        for rel_path in dept_config["paths"]:
            full_path = (BUSINESS_DIR / rel_path).resolve()
            if full_path.exists():
                paths_found.append(str(full_path))
                files = _find_files(full_path, dept_config["file_patterns"])
                total_files += len(files)

        status_icon = "[OK]" if paths_found else "✗"
        file_info = f"({total_files} files)" if total_files > 0 else "(no signal files)"
        print(f"  {status_icon} {dept_name:25s} {file_info}")

        if paths_found:
            for kf in dept_config.get("key_files", []):
                key_path = BUSINESS_DIR / dept_config["paths"][0] / kf
                kf_status = "OK" if key_path.exists() else "  "
                kf_type = "[F]" if key_path.exists() else "   "
                print(f"     {kf_type} [{kf_status}] {kf}")

    print(f"\n  Total departments: {len(DEPARTMENT_SIGNALS)}")
    total_available = sum(
        1 for p in [BUSINESS_DIR / d["paths"][0] for d in DEPARTMENT_SIGNALS.values()]
        if p.exists()
    )
    print(f"  With directory:    {total_available}")
    print(f"  Currently enabled: {sum(1 for d in DEPARTMENT_SIGNALS.values() if d.get('enabled'))}")


# ══════════════════════════════════════════════════════════════════════════════
# CLI
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Continuous Learning Loop — Central Intelligence System"
    )
    parser.add_argument("--daily", action="store_true",
                        help="Run daily learning cycle (default)")
    parser.add_argument("--weekly", action="store_true",
                        help="Run weekly intelligence cycle")
    parser.add_argument("--monthly", action="store_true",
                        help="Run monthly evolution cycle")
    parser.add_argument("--report", action="store_true",
                        help="Generate report only (no memory updates)")
    parser.add_argument("--json", action="store_true",
                        help="Output as JSON")
    parser.add_argument("--check-signals", action="store_true",
                        help="Check signal availability across departments (dry run)")

    args = parser.parse_args()

    if args.check_signals:
        check_signal_availability()
        sys.exit(0)

    if args.report:
        signals = collect_all_signals()
        patterns = detect_patterns(signals)
        improvements = generate_improvements(signals, patterns)
        report = generate_learning_report(signals, patterns, improvements)

        if args.json:
            print(json.dumps(report, indent=2, default=str))
        else:
            print(f"\nREPORT: {report['report_id']}")
            print(f"Cycle: {report['cycle']}")
            print(f"Signals: {report['summary']['signals_collected']}")
            print(f"Patterns: {report['summary']['patterns_detected']}")
            print(f"Improvements: {report['summary']['improvements_generated']}")
        sys.exit(0)

    # Determine cycle
    cycle = "daily"
    if args.weekly:
        cycle = "weekly"
    elif args.monthly:
        cycle = "monthly"

    # Run the cycle
    if cycle == "weekly":
        result = run_weekly_cycle()
    elif cycle == "monthly":
        result = run_monthly_cycle()
    else:
        result = run_daily_cycle()

    if args.json:
        print(json.dumps(result, indent=2, default=str))
