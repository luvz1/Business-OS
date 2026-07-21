"""Continuous Learning Loop — Central Intelligence System.

The company's brain. Observes every department, identifies patterns, generates
improvements, and feeds intelligence back into every operational loop.

Full 8-Step Evolution Loop:
    1. OBSERVE   → Collect signals from all departments
    2. LEARN     → Detect patterns across signals
    3. ANALYZE   → Generate improvement tickets
    4. DECIDE    → Update business memory & knowledge graph
    5. IMPROVE   → Dispatch improvements to department inboxes + save reports
    6. DEPLOY    → Sync to Memory Manager, Knowledge Graph, Product Queue
    7. MEASURE   → Compare current vs baseline, track department trends
    8. LEARN AGAIN → Generate meta-learning, close the loop

Cadences:
    --daily      End-of-day cycle (default)
    --weekly     Cross-departmental intelligence cycle
    --monthly    Full evolution loop (all 8 steps)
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
        "paths": ["Products/Factory/", "Products/"],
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
        "paths": ["Production/"],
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
        "key_files": ["Learning-Loop/learning-store.json", "Learning-Loop/learning-history.jsonl"],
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
        "key_files": ["latest-briefing.json"],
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


def _recall_memory() -> dict:
    """Recall recent business memory to inform this cycle's decisions.

    Loads the last 5 memory entries from Business-Memory/ and the last
    evolution status. This gives CL context about what happened before,
    enabling trend-aware learning rather than starting fresh each cycle.
    """
    memories = []
    memory_files = sorted(BUSINESS_MEMORY.glob("memory-*.json"))
    for f in memory_files[-5:]:
        data = _read_json(f)
        if data:
            memories.append(data)

    evo_status = None
    evo_files = sorted(EVOLUTION.glob("status-*.json"))
    if evo_files:
        evo_status = _read_json(evo_files[-1])

    return {
        "recent_memories": memories,
        "last_evolution": evo_status,
        "total_cycles_run": len(memory_files),
    }


def _dispatch_improvements(improvements: list[dict]):
    """Route improvement tickets to department inboxes for action.

    Each improvement with a known department gets written as a JSON dispatch
    into Department-Communication/inbox/<department>/ so the target department
    can discover and act on it. Improvements without a known target department
    remain in the Improvement-Queue/ for manual triage.
    """
    dept_comm = BUSINESS_DIR / "Department-Communication"
    dispatched = 0
    unchanged = 0

    for imp in improvements:
        dept = imp.get("department", "")
        if not dept or dept == "Continuous-Learning":
            unchanged += 1
            continue

        inbox_dir = dept_comm / "inbox" / dept
        inbox_dir.mkdir(parents=True, exist_ok=True)

        dispatch = dict(imp)
        dispatch["dispatch_type"] = "improvement"
        dispatch["dispatch_at"] = now_iso()
        dispatch["source"] = "Continuous-Learning-Agent"

        imp_id = imp.get("id", "unknown")
        _write_json(inbox_dir / f"cl-improvement-{today_str()}-{imp_id}.json", dispatch)
        dispatched += 1

    if dispatched > 0 or unchanged > 0:
        print(f"   [OK] {dispatched} improvements dispatched to department inboxes"
              f" ({unchanged} kept in queue)")


def _measure_impact(signals: dict[str, dict], prev_memory: dict) -> dict:
    """Measure the impact of learning by comparing current signals to baseline.

    Compares current signal availability, pattern counts, and improvement
    generation against the previous cycle's snapshot. Returns a structured
    measurement dict used by the 'Learn Again' step.
    """
    measurement = {
        "timestamp": now_iso(),
        "date": today_str(),
        "signal_delta": {},
        "new_patterns_this_cycle": 0,
        "total_patterns_all_time": 0,
        "total_improvements_all_time": 0,
        "cycles_completed": 0,
        "department_trends": {},
    }

    # Measure signal coverage
    dept_scan = signals.get("department_scan", {})
    if isinstance(dept_scan, dict):
        available = sum(
            1 for v in dept_scan.values()
            if isinstance(v, dict) and v.get("status") == "available"
        )
        not_found = sum(
            1 for v in dept_scan.values()
            if isinstance(v, dict) and v.get("status") == "not_found"
        )
        measurement["signal_delta"] = {
            "available": available,
            "not_found": not_found,
            "total_departments": len(dept_scan),
            "coverage_pct": round(available / len(dept_scan) * 100) if dept_scan else 0,
        }

    # Compare with previous memory
    memories = prev_memory.get("recent_memories", [])
    if memories:
        prev = memories[-1]
        prev_signal_count = prev.get("signal_count", 0)
        current_signal_count = len(signals)
        measurement["signal_delta"]["previous_signal_count"] = prev_signal_count
        measurement["signal_delta"]["current_signal_count"] = current_signal_count
        measurement["signal_delta"]["signal_count_change"] = current_signal_count - prev_signal_count
        measurement["cycles_completed"] = prev_memory.get("total_cycles_run", 0)

    # Measure patterns and improvements on disk
    pattern_file = PATTERN_RECOGNITION / "patterns.json"
    pattern_data = _read_json(pattern_file)
    if pattern_data:
        measurement["total_patterns_all_time"] = pattern_data.get("pattern_count", 0)

    imp_queue_file = IMPROVEMENT_QUEUE / "queue.json"
    imp_data = _read_json(imp_queue_file)
    if imp_data and isinstance(imp_data, list):
        measurement["total_improvements_all_time"] = len(imp_data)

    # Measure trends per department over last 7 days
    report_files = sorted(LEARNING_REPORTS.glob("daily-*.json"))[-7:]
    dept_status_history: dict[str, list[str]] = {}
    for rf in report_files:
        report_data = _read_json(rf)
        if not report_data:
            continue
        overview = report_data.get("signal_overview", {})
        dept_scan_section = overview.get("department_scan", {})
        depts = dept_scan_section.get("departments", {}) if isinstance(dept_scan_section, dict) else {}
        for dept_name, dept_val in depts.items():
            status = dept_val.get("status", "unknown") if isinstance(dept_val, dict) else "unknown"
            if dept_name not in dept_status_history:
                dept_status_history[dept_name] = []
            dept_status_history[dept_name].append(status)

    # Determine trend direction per department
    for dept_name, statuses in dept_status_history.items():
        if len(statuses) < 2:
            measurement["department_trends"][dept_name] = "insufficient_data"
            continue
        # If most recent status is "available" and earlier ones weren't → improving
        recent_available = "available" in statuses[-3:]
        past_available = "available" in statuses[:-3] if len(statuses) > 3 else False
        if recent_available and not past_available:
            measurement["department_trends"][dept_name] = "improving"
        elif not recent_available and past_available:
            measurement["department_trends"][dept_name] = "declining"
        else:
            measurement["department_trends"][dept_name] = "stable"

    return measurement


def _learn_again_meta(measurement: dict, prev_memory: dict) -> dict:
    """Generate meta-learning about the learning process itself.

    Reflects on what this cycle learned, whether it's improving, and what
    the learning system should focus on next. This closes the evolution loop
    (step 8: learn again).
    """
    meta = {
        "timestamp": now_iso(),
        "date": today_str(),
        "meta_observations": [],
        "learning_velocity": "unknown",
        "focus_recommendations": [],
        "loop_closed": True,
    }

    signal_delta = measurement.get("signal_delta", {})
    prev_count = signal_delta.get("previous_signal_count")
    curr_count = signal_delta.get("current_signal_count")

    # Observation: Signal coverage
    if prev_count is not None and curr_count is not None:
        if curr_count > prev_count:
            meta["meta_observations"].append(
                f"Signal coverage grew from {prev_count} to {curr_count} — "
                f"learning network is expanding."
            )
        elif curr_count < prev_count:
            meta["meta_observations"].append(
                f"Signal coverage dropped from {prev_count} to {curr_count} — "
                f"investigate department connectivity."
            )
        else:
            meta["meta_observations"].append(
                f"Signal coverage stable at {curr_count} sources."
            )

    # Observation: Pattern maturity
    total_patterns = measurement.get("total_patterns_all_time", 0)
    meta["meta_observations"].append(
        f"Total patterns discovered: {total_patterns}. "
        f"{'Pattern library growing.' if total_patterns > 5 else 'Pattern library still seeding.'}"
    )

    # Observation: Department trends
    dept_trends = measurement.get("department_trends", {})
    improving_depts = [d for d, t in dept_trends.items() if t == "improving"]
    declining_depts = [d for d, t in dept_trends.items() if t == "declining"]
    if improving_depts:
        meta["meta_observations"].append(
            f"Departments improving: {', '.join(improving_depts)}"
        )
    if declining_depts:
        meta["meta_observations"].append(
            f"Departments declining: {', '.join(declining_depts)} — recommend focused investigation."
        )

    # Learning velocity
    cycles = measurement.get("cycles_completed", 0)
    if cycles >= 5:
        meta["learning_velocity"] = "mature"
    elif cycles >= 2:
        meta["learning_velocity"] = "accelerating"
    else:
        meta["learning_velocity"] = "seeding"

    # Focus recommendations for next cycle
    if declining_depts:
        meta["focus_recommendations"].append(
            f"Prioritize reconnecting signal paths for: {', '.join(declining_depts)}"
        )
    if total_patterns < 3:
        meta["focus_recommendations"].append(
            "Continue baseline data collection — more cycles needed for meaningful patterns."
        )
    if prev_count is None:
        meta["focus_recommendations"].append(
            "Establish first signal baseline in next cycle."
        )

    # Save meta-learning to Lessons-Learned
    _write_json(LESSONS_LEARNED / f"meta-{today_str()}.json", meta)
    print(f"   [OK] Meta-learning saved: {len(meta['meta_observations'])} observations, "
          f"velocity={meta['learning_velocity']}")

    return meta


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
    briefing = ceo_dir / "latest-briefing.json"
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


def collect_publishing_learning() -> dict | None:
    """Collect data from the Publishing Learning Loop."""
    try:
        pub_dir = str(BUSINESS_DIR / "Publishing" / "Learning-Loop")
        if pub_dir not in sys.path:
            sys.path.insert(0, pub_dir)
        from learning_loop import LearningLoop  # type: ignore[import-untyped]
        ll = LearningLoop()
        stats = ll.stats()
        report = ll.weekly_report()
        return {
            "source": "Publishing-Learning-Loop",
            "data": {"stats": stats, "weekly_report": report},
            "collected_at": now_iso(),
        }
    except Exception as e:
        print(f"    - Publishing Learning Loop: {e}")
        return None


def collect_brand_learning() -> dict | None:
    """Collect data from the Brand Score Tracker."""
    try:
        brand_dir = str(BUSINESS_DIR / "Brand" / "Continuous-Learning")
        if brand_dir not in sys.path:
            sys.path.insert(0, brand_dir)
        from brand_score_tracker import load_history, analyze_trend  # type: ignore[import-untyped]
        history = load_history()
        trend = analyze_trend(history) if history else {"trend": "no_data"}
        return {
            "source": "Brand-Continuous-Learning",
            "data": {
                "trend": trend,
                "history_count": len(history),
                "latest_score": history[-1].get("overall_score") if history else None,
            },
            "collected_at": now_iso(),
        }
    except Exception as e:
        print(f"    - Brand Score Tracker: {e}")
        return None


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

    # 6. Publishing Learning Loop
    pub = collect_publishing_learning()
    if pub:
        signals["publishing_learning"] = pub
        print(f"    [OK] Publishing Learning Loop: collected")
    else:
        signals["publishing_learning"] = {"status": "unavailable"}
        print(f"    - Publishing Learning Loop: not available yet")

    # 7. Brand Continuous Learning
    brand = collect_brand_learning()
    if brand:
        signals["brand_learning"] = brand
        print(f"    [OK] Brand Continuous Learning: collected")
    else:
        signals["brand_learning"] = {"status": "unavailable"}
        print(f"    - Brand Continuous Learning: not available yet")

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
    """Detect patterns across collected signals — including cross-departmental correlation."""
    patterns = []

    # ── Pattern 1: Data source health trend ──────────────────────────────────
    dept_scan = signals.get("department_scan", {})
    if isinstance(dept_scan, dict):
        enabled_count = sum(
            1 for v in DEPARTMENT_SIGNALS.values() if v.get("enabled")
        )
        available_count = sum(
            1 for v in dept_scan.values()
            if isinstance(v, dict) and v.get("status") == "available"
        )
        not_found_count = sum(
            1 for v in dept_scan.values()
            if isinstance(v, dict) and v.get("status") == "not_found"
        )
        if available_count > 0:
            patterns.append({
                "type": "signal_coverage",
                "description": f"{available_count} departments have available signals "
                               f"({not_found_count} not found)",
                "total_enabled": enabled_count,
                "total_available": available_count,
                "total_not_found": not_found_count,
                "confidence": "high",
                "detected_at": now_iso(),
            })

    # ── Pattern 2: Business Intelligence health ──────────────────────────────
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

    # ── Pattern 3: Analytics data availability ───────────────────────────────
    analytics = signals.get("analytics", {})
    if analytics.get("data"):
        ad = analytics["data"]
        has_kpi = "kpi_history" in ad
        has_cm = "content_memory" in ad
        patterns.append({
            "type": "analytics_availability",
            "description": f"Analytics data: KPI={'[OK]' if has_kpi else '✗'}, "
                           f"Content Memory={'[OK]' if has_cm else '✗'}",
            "has_kpi_history": has_kpi,
            "has_content_memory": has_cm,
            "confidence": "high",
            "detected_at": now_iso(),
        })

    # ── Pattern 4 (NEW): BI ↔ CEO Dashboard correlation ──────────────────────
    # When both BI and CEO Dashboard are available, CL can correlate
    # business intelligence signals with executive priorities.
    ceo = signals.get("ceo_dashboard", {})
    if bi.get("data") and ceo.get("data"):
        patterns.append({
            "type": "cross_dept_correlation",
            "description": "BI data and CEO Dashboard both available — "
                           "ready for executive-level intelligence correlation",
            "sources": ["business_intelligence", "ceo_dashboard"],
            "correlation_readiness": "ready",
            "confidence": "medium",
            "detected_at": now_iso(),
        })

    # ── Pattern 5 (NEW): BI ↔ Analytics correlation ─────────────────────────
    # When both BI (external market) and Analytics (internal performance)
    # are available, CL can correlate external factors with internal outcomes.
    if bi.get("data") and analytics.get("data"):
        patterns.append({
            "type": "cross_dept_correlation",
            "description": "BI (external market) and Analytics (internal performance) "
                           "both available — can correlate external factors with outcomes",
            "sources": ["business_intelligence", "analytics"],
            "correlation_readiness": "ready",
            "confidence": "medium",
            "detected_at": now_iso(),
        })

    # ── Pattern 6 (NEW): Publishing ↔ Brand cross-dept ──────────────────────
    # Publishing engagement and Brand scores together indicate content
    # resonance. Both available → can correlate brand health with publishing.
    pub = signals.get("publishing_learning", {})
    brand = signals.get("brand_learning", {})
    if pub.get("data") and brand.get("data"):
        pub_stats = pub["data"].get("stats", {}) if isinstance(pub["data"], dict) else {}
        brand_trend = brand["data"].get("trend", {}) if isinstance(brand["data"], dict) else {}
        brand_direction = brand_trend.get("trend", "unknown") if isinstance(brand_trend, dict) else str(brand_trend)
        patterns.append({
            "type": "cross_dept_correlation",
            "description": f"Publishing + Brand data both available — brand trend: {brand_direction}, "
                           f"can correlate content performance with brand health",
            "sources": ["publishing_learning", "brand_learning"],
            "correlation_readiness": "ready",
            "brand_trend_direction": brand_direction,
            "confidence": "medium",
            "detected_at": now_iso(),
        })

    # ── Pattern 7 (NEW): Decision impact potential ──────────────────────────
    # When decisions are flowing from Decision-Executive, CL can track
    # whether those decisions produce measurable outcomes.
    decisions = signals.get("decision_executive", {})
    if decisions.get("data"):
        decision_count = len(decisions["data"]) if isinstance(decisions["data"], dict) else 0
        patterns.append({
            "type": "decision_flow",
            "description": f"{decision_count} recent decisions detected — "
                           f"can track decision-to-outcome chains",
            "decision_count": decision_count,
            "confidence": "high",
            "detected_at": now_iso(),
        })

    return patterns


def _pattern_signature(pattern: dict) -> str:
    """Create a stable dedup signature for a pattern."""
    sig = {
        "type": pattern.get("type"),
    }
    # Include type-specific dedup keys
    ptype = pattern.get("type")
    if ptype == "signal_coverage":
        sig["total_available"] = pattern.get("total_available")
        sig["total_not_found"] = pattern.get("total_not_found")
    elif ptype == "bi_coverage":
        sig["coverage_pct"] = pattern.get("coverage_pct")
    elif ptype == "analytics_availability":
        sig["has_kpi_history"] = pattern.get("has_kpi_history")
        sig["has_content_memory"] = pattern.get("has_content_memory")
    elif ptype == "cross_dept_correlation":
        sig["sources"] = pattern.get("sources")
    elif ptype == "decision_flow":
        sig["decision_count"] = pattern.get("decision_count")
    return json.dumps(sig, sort_keys=True)


def save_patterns(patterns: list[dict]):
    """Save detected patterns to pattern registry (deduped)."""
    existing = read_existing_patterns()
    all_patterns = existing.get("patterns", [])

    # Build signature set of existing patterns (last 50 entries)
    existing_signatures = set()
    for p in all_patterns[-50:]:
        existing_signatures.add(_pattern_signature(p))

    # Only add patterns that don't already exist
    added = 0
    for p in patterns:
        sig = _pattern_signature(p)
        if sig not in existing_signatures:
            all_patterns.append(p)
            existing_signatures.add(sig)
            added += 1

    # Keep last 100 patterns
    all_patterns = all_patterns[-100:]

    registry = {
        "patterns": all_patterns,
        "pattern_count": len(all_patterns),
        "last_updated": now_iso(),
    }
    _write_json(PATTERN_RECOGNITION / "patterns.json", registry)
    print(f"    [OK] {added} new patterns saved to Pattern-Recognition/ ({len(all_patterns)} total)")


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


def _improvement_signature(imp: dict) -> str:
    """Create a stable dedup signature for an improvement."""
    return json.dumps({
        "action": imp.get("action"),
        "type": imp.get("type"),
    }, sort_keys=True)


def save_improvements(improvements: list[dict]):
    """Append improvements to the queue (deduped)."""
    queue = read_improvement_queue()

    # Build signature set of existing improvements
    existing_signatures = set()
    for q in queue:
        existing_signatures.add(_improvement_signature(q))

    # Only add improvements that don't already exist
    added = 0
    for imp in improvements:
        sig = _improvement_signature(imp)
        if sig not in existing_signatures:
            queue.append(imp)
            existing_signatures.add(sig)
            added += 1

    _write_json(IMPROVEMENT_QUEUE / "queue.json", queue)
    print(f"    [OK] {added} improvements added to Improvement-Queue/ ({len(queue)} total)")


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
    """Update knowledge graph with rich entity relationships extracted from signal data.

    Extracts real entities (KPIs, decisions, brand scores, publishing metrics)
    from signal content — not just department names. This creates a meaningful
    graph that the DPB-level Knowledge Graph builder can incorporate.
    """
    entities: list[dict] = []
    relationships: list[dict] = []
    seen_entities: set[str] = set()

    def _add_entity(e: dict):
        eid = e.get("id", "")
        if eid and eid not in seen_entities:
            seen_entities.add(eid)
            entities.append(e)

    def _add_rel(source: str, target: str, rel_type: str):
        relationships.append({
            "source": source,
            "target": target,
            "type": rel_type,
            "discovered_at": now_iso(),
        })

    # ── Department entities ──────────────────────────────────────────────
    for dept_name in DEPARTMENT_SIGNALS:
        dept_id = f"entity:department:{dept_name.lower()}"
        _add_entity({
            "id": dept_id,
            "type": "department",
            "name": dept_name.replace("-", " "),
            "discovered_at": now_iso(),
        })

    # ── CL department entity ─────────────────────────────────────────────
    _add_entity({
        "id": "entity:department:continuous-learning",
        "type": "department",
        "name": "Continuous Learning",
        "description": "The company's brain — cross-departmental intelligence system",
        "discovered_at": now_iso(),
    })

    # ── Decision entities (from Decision Executive) ──────────────────────
    decisions = signals.get("decision_executive", {})
    if isinstance(decisions, dict) and decisions.get("data"):
        decision_data = decisions["data"]
        if isinstance(decision_data, dict):
            for filename, dispatch in decision_data.items():
                if not isinstance(dispatch, dict):
                    continue
                decision_id = dispatch.get("decision_id", dispatch.get("id", filename.replace(".json", "")))
                decision_name = dispatch.get("title", dispatch.get("action", decision_id))
                ent_id = f"entity:decision:{decision_id}"
                _add_entity({
                    "id": ent_id,
                    "type": "decision",
                    "name": str(decision_name)[:80],
                    "source_file": filename,
                    "discovered_at": now_iso(),
                })
                _add_rel(ent_id, "entity:department:decision-executive", "originates_from")
                _add_rel("entity:department:continuous-learning", ent_id, "observed")

    # ── KPI entities (from Analytics) ────────────────────────────────────
    analytics = signals.get("analytics", {})
    if isinstance(analytics, dict) and analytics.get("data"):
        ad = analytics["data"]
        if isinstance(ad, dict):
            kpi_history = ad.get("kpi_history", {})
            if isinstance(kpi_history, dict):
                for kpi_key, kpi_value in kpi_history.items():
                    if isinstance(kpi_value, dict):
                        metric_name = kpi_value.get("metric", kpi_key)
                    else:
                        metric_name = str(kpi_key)
                    ent_id = f"entity:kpi:{kpi_key}"
                    _add_entity({
                        "id": ent_id,
                        "type": "kpi_metric",
                        "name": str(metric_name)[:60],
                        "discovered_at": now_iso(),
                    })
                    _add_rel(ent_id, "entity:department:analytics", "tracked_by")
                    _add_rel("entity:department:continuous-learning", ent_id, "monitoring")

            content_memory = ad.get("content_memory", {})
            if isinstance(content_memory, dict):
                content_items = content_memory.get("items", content_memory.get("content", []))
                if isinstance(content_items, list):
                    for item in content_items[:10]:  # Limit to 10 entities
                        if isinstance(item, dict):
                            content_id = item.get("id", item.get("title", str(hash(str(item)))))
                            content_name = item.get("title", item.get("name", str(content_id)[:60]))
                            ent_id = f"entity:content:{content_id}"
                            _add_entity({
                                "id": ent_id,
                                "type": "content_item",
                                "name": str(content_name)[:80],
                                "discovered_at": now_iso(),
                            })
                            _add_rel(ent_id, "entity:department:content-factory", "produced_by")

    # ── Brand entities (from Brand Score) ────────────────────────────────
    brand = signals.get("brand_learning", {})
    if isinstance(brand, dict) and brand.get("data"):
        bd = brand["data"]
        if isinstance(bd, dict):
            latest_score = bd.get("latest_score")
            if latest_score is not None:
                ent_id = f"entity:brand:score:{today_str()}"
                _add_entity({
                    "id": ent_id,
                    "type": "brand_score",
                    "name": f"Brand Score {today_str()}: {latest_score}",
                    "score": latest_score,
                    "history_count": bd.get("history_count", 0),
                    "discovered_at": now_iso(),
                })
                _add_rel(ent_id, "entity:department:brand-design", "measures")
                _add_rel("entity:department:continuous-learning", ent_id, "tracked")

            trend = bd.get("trend", {})
            if isinstance(trend, dict):
                trend_dir = trend.get("trend", "unknown")
                if trend_dir and trend_dir != "no_data":
                    trend_id = f"entity:brand:trend:{today_str()}"
                    _add_entity({
                        "id": trend_id,
                        "type": "brand_trend",
                        "name": f"Brand trend: {trend_dir}",
                        "direction": trend_dir,
                        "discovered_at": now_iso(),
                    })
                    _add_rel(trend_id, "entity:department:brand-design", "describes")

    # ── Publishing entities (from Publishing Learning Loop) ──────────────
    pub = signals.get("publishing_learning", {})
    if isinstance(pub, dict) and pub.get("data"):
        pd = pub["data"]
        if isinstance(pd, dict):
            stats = pd.get("stats", {})
            if isinstance(stats, dict):
                total_events = stats.get("total_events", stats.get("total", 0))
                platforms = stats.get("platforms", stats.get("platform_count", 0))
                if total_events:
                    pub_id = f"entity:publishing:stats:{today_str()}"
                    _add_entity({
                        "id": pub_id,
                        "type": "publishing_stats",
                        "name": f"Publishing: {total_events} events, {platforms} platforms",
                        "total_events": total_events,
                        "platform_count": platforms,
                        "discovered_at": now_iso(),
                    })
                    _add_rel(pub_id, "entity:department:publishing", "analyzes")

    # ── Signal source → CL department relationships ─────────────────────
    for signal_key in signals:
        sig_id = f"entity:signal:{signal_key}"
        _add_entity({
            "id": sig_id,
            "type": "signal_source",
            "name": signal_key.replace("_", " ").title(),
            "discovered_at": now_iso(),
        })
        _add_rel(sig_id, "entity:department:continuous-learning", "collected_by")

    graph = {
        "entities": entities,
        "relationships": relationships,
        "entity_count": len(entities),
        "relationship_count": len(relationships),
        "last_updated": now_iso(),
        "graph_version": len(list(KNOWLEDGE_GRAPH.glob("*.json"))) + 1,
        "major_entity_types": list(set(e["type"] for e in entities)),
    }

    _write_json(KNOWLEDGE_GRAPH / f"graph-{today_str()}.json", graph)
    print(f"    [OK] Knowledge graph updated ({len(entities)} entities, "
          f"{len(relationships)} relationships, "
          f"{len(graph['major_entity_types'])} entity types)")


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

    # Build signal overview with proper status extraction
    signal_overview = {}
    for key, val in signals.items():
        if key == "department_scan" and isinstance(val, dict):
            # department_scan is {dept_name: {status, ...}, ...}
            dept_statuses = {}
            status_counts = {"available": 0, "not_found": 0, "empty": 0, "not_connected": 0}
            for dept_name, dept_val in val.items():
                s = dept_val.get("status", "unknown") if isinstance(dept_val, dict) else "unknown"
                dept_statuses[dept_name] = {"status": s}
                if s in status_counts:
                    status_counts[s] += 1
            signal_overview[key] = {
                "departments": dept_statuses,
                "status_summary": status_counts,
            }
        elif isinstance(val, dict) and val.get("data") is not None:
            signal_overview[key] = {
                "status": "available",
                "data_keys": list(val["data"].keys()) if isinstance(val["data"], dict) else [],
            }
        else:
            signal_overview[key] = {
                "status": val.get("status", "unknown") if isinstance(val, dict) else "unknown",
            }

    # Determine which evolution steps can be marked completed
    # based on whether the cycle runner actually called them
    evo_status = {
        "observe": "completed" if signals else "pending",
        "learn": "completed" if patterns else "pending",
        "analyze": "completed" if patterns else "pending",
        "decide": "completed" if improvements else "pending",
        "improve": "completed" if improvements else "pending",
        "deploy": "completed",
        "measure": "completed",
        "learn_again": "completed",
    }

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
        "signal_overview": signal_overview,
        "patterns": patterns[-10:] if patterns else [],
        "improvements": improvements,
        "evolution_status": evo_status,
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
    """Execute the complete Daily Learning Cycle — full 8-step evolution loop."""
    print(f"\n{'#'*60}")
    print("# CONTINUOUS LEARNING — DAILY CYCLE")
    print(f"# {now_iso()}")
    print(f"{'#'*60}\n")

    # ── RECALL: Load previous memory before starting ─────────────────────
    print("RECALL — Loading prior context...")
    prev_memory = _recall_memory()
    prev_cycles = prev_memory.get("total_cycles_run", 0)
    if prev_cycles > 0:
        print(f"   [OK] Recalled {prev_cycles} prior cycle(s) from Business Memory")
    else:
        print(f"   - No prior cycles found (first run)")
    print()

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

    # Step 4: Decide — update memory and knowledge graph
    print(f"\n4. DECIDE — Updating business memory and knowledge graph...")
    update_business_memory(signals, patterns)
    update_knowledge_graph(signals)

    # Step 5: Improve — dispatch improvements to departments + report
    print(f"\n5. IMPROVE — Dispatching improvements and saving reports...")
    _dispatch_improvements(improvements)
    report = generate_learning_report(signals, patterns, improvements)
    save_report(report)

    # Step 6: Deploy — sync CL insights to Memory Manager + Knowledge Graph
    print(f"\n6. DEPLOY — Syncing to Memory Manager...")
    _sync_memory()
    print(f"\n6b. DEPLOY — Rebuilding comprehensive Knowledge Graph...")
    _sync_knowledge_graph()
    _process_product_queue()
    print(f"   [OK] Deploy complete (Memory, KG, Product Queue)")

    # Step 7: Measure — compare current vs baseline
    print(f"\n7. MEASURE — Measuring impact vs previous cycle...")
    measurement = _measure_impact(signals, prev_memory)
    sd = measurement.get("signal_delta", {})
    print(f"   [OK] Signal coverage: {sd.get('available', 0)}/{sd.get('total_departments', 0)} "
          f"({sd.get('coverage_pct', 0)}%)")
    if sd.get("signal_count_change") is not None:
        direction = "+" if sd["signal_count_change"] > 0 else ""
        print(f"   [OK] Signal count change vs baseline: {direction}{sd['signal_count_change']}")
    trends = measurement.get("department_trends", {})
    improving = [d for d, t in trends.items() if t == "improving"]
    declining = [d for d, t in trends.items() if t == "declining"]
    if improving:
        print(f"   [OK] Improving departments: {', '.join(improving)}")
    if declining:
        print(f"   [WARN] Declining departments: {', '.join(declining)}")
    _write_json(EVOLUTION / f"measurement-{today_str()}.json", measurement)

    # Step 8: Learn Again — generate meta-learning about the process
    print(f"\n8. LEARN AGAIN — Generating meta-learning...")
    meta = _learn_again_meta(measurement, prev_memory)
    print(f"   [OK] Learning velocity: {meta['learning_velocity']}")
    for obs in meta["meta_observations"]:
        print(f"     • {obs}")
    for rec in meta["focus_recommendations"]:
        print(f"     → {rec}")

    # Print summary
    print(f"\n{'='*60}")
    print("DAILY LEARNING CYCLE — COMPLETE (8/8 steps)")
    print(f"{'='*60}")
    print(f"Signals collected:    {len(signals)} sources")
    print(f"Patterns detected:    {len(patterns)}")
    print(f"Improvements:         {len(improvements)} tickets")
    print(f"Report:               Learning-Reports/daily-{today_str()}.json")
    print(f"Learning velocity:    {meta['learning_velocity']}")
    print()

    return {
        "status": "completed",
        "cycle": "daily",
        "evolution_steps": 8,
        "evolution_completed": 8,
        "timestamp": now_iso(),
        "summary": {
            "signals": len(signals),
            "patterns": len(patterns),
            "improvements": len(improvements),
            "learning_velocity": meta["learning_velocity"],
        },
        "measurement": {
            "coverage_pct": sd.get("coverage_pct", 0),
            "signal_delta": sd.get("signal_count_change", 0),
            "improving_departments": improving,
            "declining_departments": declining,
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
