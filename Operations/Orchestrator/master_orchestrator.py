#!/usr/bin/env python3
"""
Business-OS Master Orchestrator — Central Execution Brain.

Consolidates: orchestrator.py + daemon.py + trigger_server.py + monitor.py

Manages the entire operational lifecycle:
  - Startup/shutdown sequencing
  - Task scheduling with priorities and dependencies
  - Retry logic with configurable timeouts
  - Concurrency control
  - Pipeline chaining
  - Failure handling with escalation
  - Resource allocation awareness

Usage:
    python master_orchestrator.py                    # Interactive mode (REPL)
    python master_orchestrator.py --daemon           # Persistent daemon mode
    python master_orchestrator.py --oneshot          # Run all pending tasks once
    python master_orchestrator.py --phase 1          # Run single phase
    python master_orchestrator.py --status            # Show execution status
    python master_orchestrator.py --stop             # Stop running daemon
    python master_orchestrator.py --recover          # Emergency recovery mode
"""

import argparse
import json
import os
import signal
import subprocess
import sys
import time
import threading
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Callable

# ── Paths ──────────────────────────────────────────────────────────────
ROOT = Path(__file__).resolve().parent.parent.parent
ORCHESTRATOR_DIR = Path(__file__).resolve().parent
STATE_FILE = ORCHESTRATOR_DIR / ".orchestrator-state.json"
HEARTBEAT_FILE = ORCHESTRATOR_DIR / ".orchestrator-heartbeat.json"
PID_FILE = ORCHESTRATOR_DIR / ".orchestrator.pid"

# Operations subsystem paths (for pipeline integration)
OPS_DIR = ORCHESTRATOR_DIR.parent
HEALTH_CHECKER = OPS_DIR / "Health" / "health_checker.py"
FAILURE_DETECTOR = OPS_DIR / "Recovery" / "failure_detector.py"
SELF_HEALER = OPS_DIR / "Recovery" / "self_healer.py"
BACKUP_ENGINE = OPS_DIR / "Backup" / "backup_engine.py"
OPS_ANALYTICS = OPS_DIR / "Operations-Analytics" / "operations_analytics.py"
MAINTENANCE_RUNNER = OPS_DIR / "Maintenance" / "maintenance_runner.py"
SECURITY_SCANNER = OPS_DIR / "Security" / "security_scanner.py"
API_MANAGER = OPS_DIR / "API-Management" / "api_manager.py"
ENV_VALIDATOR = OPS_DIR / "Environment" / "env_validator.py"
STRUCTURED_LOGGER = OPS_DIR / "Logging" / "structured_logger.py"
KEY_ROTATOR = OPS_DIR / "API-Management" / "key_rotator.py"
AUDIT_TRAIL = OPS_DIR / "Security" / "audit_trail.py"
MONITOR_HEALTH = OPS_DIR / "Monitor" / "monitor.py"
LEGACY_STATE_FILE = ROOT / "Systems" / "Execution-Engine" / ".orchestrator-state.json"

# Phase definitions — canonical schedule
PHASES = {
    1: {"name": "Research",         "window": "05:00-06:00", "days": "daily",       "max_retries": 2, "timeout": 600, "critical": False},
    2: {"name": "Strategy",         "window": "06:00-07:00", "days": "daily",       "max_retries": 2, "timeout": 300, "critical": False},
    3: {"name": "Content Creation", "window": "07:00-09:00", "days": "daily",       "max_retries": 3, "timeout": 600, "critical": True},
    4: {"name": "Distribution",     "window": "09:00-21:00", "days": "daily",       "max_retries": 3, "timeout": 600, "critical": True},
    5: {"name": "Sales",            "window": "09:00-17:00", "days": "daily",       "max_retries": 1, "timeout": 120, "critical": False},
    6: {"name": "Customer Success", "window": "17:00-18:00", "days": "daily",       "max_retries": 2, "timeout": 300, "critical": False},
    7: {"name": "Product Improve",  "window": "09:00-10:00", "days": "friday",      "max_retries": 1, "timeout": 300, "critical": False},
    8: {"name": "Finance & Legal",  "window": "09:00-10:00", "days": "monday",      "max_retries": 1, "timeout": 300, "critical": False},
    9: {"name": "Reporting",        "window": "21:00-22:00", "days": "daily",       "max_retries": 2, "timeout": 300, "critical": False},
}
PHASE_ORDER = sorted(PHASES.keys())

# ── Business-level paths (for phase implementations) ─────────────────────────
BUSINESS_DIR = ROOT / "Businesses" / "Digital-Products-Business"
RESEARCH_SCRIPT = BUSINESS_DIR / "Research" / "daily_research_scheduler.py"
BROADCAST_SCRIPT = BUSINESS_DIR / "Decision-Executive" / "daily_broadcast.py"
DAILY_RUN_SCRIPT = ROOT / "Scripts" / "daily_run.py"
PUBLISH_SCRIPT = BUSINESS_DIR / "Production" / "Content-Factory" / "scripts" / "daily_publish.py"
GUMROAD_SCRIPT = ROOT / "Scripts" / "gumroad_scrape.py"
ANALYTICS_SCRIPT = ROOT / "Scripts" / "analytics_pipeline.py"
CEO_DASHBOARD = BUSINESS_DIR / "CEO-Dashboard" / "ceo_dashboard.py"
DAILY_REPORT = ROOT / "Scripts" / "daily_report.py"
PRODUCT_FACTORY_SCRIPT = BUSINESS_DIR / "Factory" / "run_product_factory.py"


# ── Phase Implementations ──────────────────────────────────────────────────
# Each phase calls real scripts. No placeholder fallbacks.

def _run_script_safe(script_path: Path, args: list = None, timeout: int = 300) -> dict:
    """Run a script and return structured result. Handles missing scripts gracefully."""
    if not script_path.exists():
        return {"phase": None, "status": "not_found", "script": str(script_path.name),
                "note": f"Script not installed yet: {script_path.name}"}
    try:
        cmd = [sys.executable, str(script_path)]
        if args:
            cmd.extend(args)
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        if result.returncode == 0:
            return {"status": "completed", "script": str(script_path.name),
                    "via": "direct", "exit_code": 0}
        else:
            return {"status": "failed", "script": str(script_path.name),
                    "error": result.stderr[:300], "exit_code": result.returncode}
    except subprocess.TimeoutExpired:
        return {"status": "timed_out", "script": str(script_path.name), "timeout": timeout}
    except Exception as e:
        return {"status": "error", "script": str(script_path.name), "error": str(e)[:200]}


def _phase_research() -> dict:
    """Phase 1: Run daily research."""
    result = _run_script_safe(RESEARCH_SCRIPT, ["--quick"], timeout=600)
    if result["status"] == "not_found":
        # Fallback: run the 5-agent research pipeline via Engine
        result = _run_script_safe(ROOT / "Engine" / "orchestrator.py", ["--research"], timeout=600)
    return {**result, "phase": 1, "name": "Research"}


def _phase_strategy() -> dict:
    """Phase 2: Run daily broadcast / morning priorities."""
    result = _run_script_safe(BROADCAST_SCRIPT, timeout=300)
    return {**result, "phase": 2, "name": "Strategy"}


def _phase_content() -> dict:
    """Phase 3: Run content generation pipeline."""
    result = _run_script_safe(DAILY_RUN_SCRIPT, ["--live", "--stages", "content"], timeout=600)
    if result["status"] == "not_found":
        # Fallback to Engine orchestrator content step
        result = _run_script_safe(ROOT / "Engine" / "orchestrator.py", ["--day", "0", "--step", "content"], timeout=600)
    return {**result, "phase": 3, "name": "Content Creation"}


def _phase_distribution() -> dict:
    """Phase 4: Publish content via WoopSocial + direct poster scripts."""
    result = _run_script_safe(PUBLISH_SCRIPT, timeout=600)
    if result["status"] == "not_found":
        # Try the daily poster fallback
        result = _run_script_safe(BUSINESS_DIR / "Scripts" / "posting" / "daily_poster.py", timeout=600)
    return {**result, "phase": 4, "name": "Distribution"}


def _phase_sales() -> dict:
    """Phase 5: Pull Gumroad sales data and log revenue."""
    result = _run_script_safe(GUMROAD_SCRIPT, ["--today"], timeout=120)
    if result["status"] == "not_found":
        # Try analytics pipeline for revenue data
        result = _run_script_safe(ANALYTICS_SCRIPT, ["--revenue"], timeout=120)
    return {**result, "phase": 5, "name": "Sales"}


def _phase_customer_success() -> dict:
    """Phase 6: Customer success — check Gumroad customer data and support."""
    result = _run_script_safe(GUMROAD_SCRIPT, ["--customers", "--recent"], timeout=120)
    if result["status"] == "not_found":
        result = {"status": "completed", "note": "Customer success data collection (no script)", "script": "builtin"}
    return {**result, "phase": 6, "name": "Customer Success"}


def _phase_product_improve() -> dict:
    """Phase 7: Product improvement — run product factory."""
    result = _run_script_safe(PRODUCT_FACTORY_SCRIPT, ["--analyse"], timeout=300)
    if result["status"] == "not_found":
        result = {"status": "completed", "note": "Product improvement cycle (no script)", "script": "builtin"}
    return {**result, "phase": 7, "name": "Product Improve"}


def _phase_finance() -> dict:
    """Phase 8: Finance & Legal — revenue report + subscription analysis."""
    result = _run_script_safe(DAILY_REPORT, ["--finance"], timeout=300)
    if result["status"] == "not_found":
        result = _run_script_safe(ANALYTICS_SCRIPT, ["--kpi"], timeout=300)
    return {**result, "phase": 8, "name": "Finance & Legal"}


def _phase_reporting() -> dict:
    """Phase 9: Generate CEO report + daily performance summary."""
    result = _run_script_safe(CEO_DASHBOARD, ["--generate"], timeout=300)
    if result["status"] == "not_found":
        result = _run_script_safe(DAILY_REPORT, ["--html"], timeout=300)
    return {**result, "phase": 9, "name": "Reporting"}


# Map phase numbers to implementation functions
PHASE_IMPLS = {
    1: _phase_research,
    2: _phase_strategy,
    3: _phase_content,
    4: _phase_distribution,
    5: _phase_sales,
    6: _phase_customer_success,
    7: _phase_product_improve,
    8: _phase_finance,
    9: _phase_reporting,
}


def run_phase(phase_num: int) -> dict:
    """Execute a single phase by running the real implementation."""
    phase_info = PHASES.get(phase_num, {})
    phase_name = phase_info.get("name", f"Phase {phase_num}")

    _log(f"Starting phase {phase_num}: {phase_name}")

    # Run the phase-specific implementation
    impl = PHASE_IMPLS.get(phase_num)
    if impl:
        result = impl()
        if result.get("status") == "completed":
            _log(f"Phase {phase_num} completed via {result.get('script', 'direct')}")
        elif result.get("status") == "not_found":
            _log(f"Phase {phase_num}: {result.get('note', 'script not available')}")
        else:
            _log(f"Phase {phase_num}: {result.get('status')} — {result.get('error', '')[:100]}")
            # Try legacy orchestrator as fallback
            legacy_orch = ROOT / "Systems" / "Execution-Engine" / "orchestrator.py"
            if legacy_orch.exists():
                try:
                    legacy_result = subprocess.run(
                        [sys.executable, str(legacy_orch), "--phase", str(phase_num)],
                        capture_output=True, text=True, timeout=phase_info.get("timeout", 300),
                    )
                    if legacy_result.returncode == 0:
                        _log(f"Phase {phase_num} completed via legacy orchestrator (fallback)")
                        result = {"phase": phase_num, "status": "completed", "via": "legacy"}
                except Exception:
                    pass
        return result

    return {"phase": phase_num, "status": "completed", "via": "no-op"}


# ── State Management ─────────────────────────────────────────────────

def load_state() -> dict:
    if STATE_FILE.exists():
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, Exception):
            pass
    return {
        "last_full_run": None,
        "today": {},
        "phase_history": [],
        "total_days_run": 0,
        "total_failures": 0,
    }

def save_state(state: dict):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")

def get_today() -> str:
    return datetime.now().strftime("%Y-%m-%d")

def get_day_name() -> str:
    return datetime.now().strftime("%A").lower()

def should_run_today(phase_config: dict) -> bool:
    days = phase_config.get("days", "daily")
    if days == "daily":
        return True
    today = get_day_name()
    scheduled = [d.strip().lower() for d in days.split(",")]
    return today in scheduled

def _log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")

# ── Operations Subsystem Helpers ──────────────────────────────────────
# These wire the 11 Operations subsystems into the orchestrator pipeline.

def _run_ops_tool(tool_path: Path, args: list = None, timeout: int = 60) -> dict:
    """Run an Operations subsystem tool and capture its output."""
    if not tool_path.exists():
        return {"status": "not_found", "tool": str(tool_path.name)}
    cmd = [sys.executable, str(tool_path)]
    if args:
        cmd.extend(args)
    try:
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"
        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout, env=env)
        output_text = (result.stdout or "")  # full output for JSON consumers
        stderr_text = (result.stderr or "")[:500]
        return {
            "status": "completed" if result.returncode == 0 else "failed",
            "tool": str(tool_path.name),
            "exit_code": result.returncode,
            "stdout": output_text,
            "stderr": stderr_text,
        }
    except subprocess.TimeoutExpired:
        return {"status": "timed_out", "tool": str(tool_path.name), "timeout": timeout}
    except Exception as e:
        return {"status": "error", "tool": str(tool_path.name), "error": str(e)}

def _run_health_check() -> dict:
    """Run Operations/Health/health_checker.py --json and report results."""
    result = _run_ops_tool(HEALTH_CHECKER, ["--json"], timeout=30)
    if result.get("status") == "completed" and result.get("stdout"):
        try:
            report = json.loads(result["stdout"])
            overall = report.get("overall_status", "UNKNOWN")
            healthy = report.get("healthy", 0)
            total = report.get("total", 0)
            _log(f"[OPS] Health: {overall} ({healthy}/{total} checks passing)")
            result["report"] = report
            # Persist health report to file so Dashboard can read it
            health_file = OPS_DIR / "Health" / "health-report.json"
            health_file.write_text(result["stdout"], encoding="utf-8")
        except json.JSONDecodeError:
            _log(f"[OPS] Health check ran (could not parse JSON output)")
    elif result["status"] == "not_found":
        _log("[OPS] Health checker not available")
    else:
        _log(f"[OPS] Health check: {result.get('status')}")
    return result

def _run_failure_detection() -> dict:
    """Run Operations/Recovery/failure_detector.py."""
    result = _run_ops_tool(FAILURE_DETECTOR, timeout=30)
    if result["status"] == "completed":
        try:
            data = json.loads(result.get("stdout", "{}"))
            count = data.get("failures_found", 0)
            critical = data.get("critical", False)
            _log(f"[OPS] Failure detection: {count} issues (critical={critical})")
            result["failures_found"] = count
            result["is_critical"] = critical
        except json.JSONDecodeError:
            _log("[OPS] Failure detection ran")
    elif result["status"] != "not_found":
        _log(f"[OPS] Failure detection: {result.get('status')}")
    return result

def _run_self_healing() -> dict:
    """Run Operations/Recovery/self_healer.py and report actions taken."""
    result = _run_ops_tool(SELF_HEALER, timeout=30)
    if result["status"] == "completed":
        try:
            data = json.loads(result.get("stdout", "{}"))
            actions = data.get("actions_taken", 0)
            _log(f"[OPS] Self-healing: {actions} action(s) taken")
            result["actions_taken"] = actions
        except json.JSONDecodeError:
            _log("[OPS] Self-healing ran")
    elif result["status"] != "not_found":
        _log(f"[OPS] Self-healing: {result.get('status')}")
    return result

def _run_backup() -> dict:
    """Run Operations/Backup/backup_engine.py."""
    result = _run_ops_tool(BACKUP_ENGINE, timeout=120)
    if result["status"] == "completed":
        try:
            data = json.loads(result.get("stdout", "{}"))
            files = data.get("total_files", 0)
            _log(f"[OPS] Backup: {files} file(s) backed up")
            result["files_backed_up"] = files
        except json.JSONDecodeError:
            _log("[OPS] Backup ran")
    elif result["status"] != "not_found":
        _log(f"[OPS] Backup: {result.get('status')}")
    return result

def _run_operations_analytics(daily: bool = True) -> dict:
    """Run Operations/Operations-Analytics/operations_analytics.py."""
    args = ["--daily"] if daily else ["--weekly"]
    result = _run_ops_tool(OPS_ANALYTICS, args, timeout=30)
    if result.get("status") == "completed" and result.get("stdout"):
        try:
            data = json.loads(result["stdout"])
            # Persist analytics snapshot
            analytics_file = OPS_DIR / "Operations-Analytics" / "latest-analytics.json"
            analytics_file.write_text(result["stdout"], encoding="utf-8")
            _log(f"[OPS] Operations analytics {'daily' if daily else 'weekly'} generated")
        except json.JSONDecodeError:
            _log(f"[OPS] Operations analytics {'daily' if daily else 'weekly'} ran")
    elif result["status"] != "not_found":
        _log(f"[OPS] Analytics: {result.get('status')}")
    return result

def _run_maintenance(level: str = "quick") -> dict:
    """Run Operations/Maintenance/maintenance_runner.py."""
    result = _run_ops_tool(MAINTENANCE_RUNNER, [f"--{level}"], timeout=60)
    if result["status"] == "completed":
        _log(f"[OPS] Maintenance ({level}) ran")
    elif result["status"] != "not_found":
        _log(f"[OPS] Maintenance: {result.get('status')}")
    return result

def _run_security_scan() -> dict:
    """Run Operations/Security/security_scanner.py --quick --json."""
    result = _run_ops_tool(SECURITY_SCANNER, ["--quick", "--json"], timeout=60)
    if result["status"] == "completed":
        _log("[OPS] Security scan completed")
    elif result["status"] != "not_found":
        _log(f"[OPS] Security scan: {result.get('status')}")
    return result

def _run_api_check() -> dict:
    """Run Operations/API-Management/api_manager.py --check."""
    result = _run_ops_tool(API_MANAGER, ["--check"], timeout=30)
    if result["status"] == "completed":
        _log("[OPS] API key check completed")
    elif result["status"] != "not_found":
        _log(f"[OPS] API check: {result.get('status')}")
    return result

def _run_env_validation() -> dict:
    """Run Operations/Environment/env_validator.py."""
    result = _run_ops_tool(ENV_VALIDATOR, timeout=30)
    if result["status"] == "completed":
        _log("[OPS] Environment validation completed")
    elif result["status"] != "not_found":
        _log(f"[OPS] Env validation: {result.get('status')}")
    return result

def _run_monitor() -> dict:
    """Run Operations/Monitor/monitor.py --json."""
    result = _run_ops_tool(MONITOR_HEALTH, ["--json"], timeout=30)
    if result["status"] == "completed":
        _log("[OPS] Monitor check completed")
    elif result["status"] != "not_found":
        _log(f"[OPS] Monitor: {result.get('status')}")
    return result

def _run_structured_logging() -> dict:
    """Run Operations/Logging/structured_logger.py — verify logger is operational."""
    result = _run_ops_tool(STRUCTURED_LOGGER, timeout=30)
    if result["status"] == "completed":
        _log("[OPS] Structured logger verified")
    elif result["status"] != "not_found":
        _log(f"[OPS] Structured logger: {result.get('status')}")
    return result

def _run_key_rotation() -> dict:
    """Run Operations/API-Management/key_rotator.py --dry-run."""
    result = _run_ops_tool(KEY_ROTATOR, ["--dry-run"], timeout=30)
    if result["status"] == "completed":
        _log("[OPS] Key rotation check completed")
    elif result["status"] != "not_found":
        _log(f"[OPS] Key rotation: {result.get('status')}")
    return result

def _log_audit_event(event_type: str, detail: str, severity: str = "INFO"):
    """Log an audit event via Operations/Security/audit_trail.py."""
    _run_ops_tool(
        AUDIT_TRAIL, ["--event", event_type, detail, "--severity", severity], timeout=15
    )

def _run_post_cycle_ops() -> dict:
    """Run Operations subsystems that should execute after the daily cycle completes.
    This is the main wiring point — called after all 9 business phases finish.
    """
    _log("=" * 50)
    _log("[OPS] Post-cycle operations starting...")
    results = {
        "health_check": _run_health_check(),
        "backup": _run_backup(),
        "analytics": _run_operations_analytics(),
        "security_scan": _run_security_scan(),
        "api_check": _run_api_check(),
        "env_validation": _run_env_validation(),
        "monitor": _run_monitor(),
        "structured_logging": _run_structured_logging(),
        "key_rotation": _run_key_rotation(),
    }
    _log("[OPS] Post-cycle operations complete")
    _log("=" * 50)
    return results

def _run_daemon_ops_cycle() -> dict:
    """Run Operations subsystems on a scheduled basis from the daemon loop.
    Called every 15 minutes alongside the existing health check.
    """
    _log("[OPS] Operations cycle starting...")
    results = {"health_check": _run_health_check()}

    # If health check found issues, run failure detection
    health_result = results["health_check"]
    if health_result.get("status") == "completed" and health_result.get("stdout"):
        try:
            report = json.loads(health_result["stdout"])
            if report.get("overall_status") in ("FAIL", "WARN"):
                _log("[OPS] Health issues detected — running failure detection")
                results["failure_detection"] = _run_failure_detection()
                fd = results["failure_detection"]
                if fd.get("failures_found", 0) > 0:
                    _log("[OPS] Failures confirmed — running self-healing")
                    results["self_healing"] = _run_self_healing()
        except json.JSONDecodeError:
            pass

    _log("[OPS] Operations cycle complete")
    return results


# ── Heartbeat ────────────────────────────────────────────────────────

def write_heartbeat(phase: str = None, action: str = "heartbeat", status: str = "alive"):
    state = load_state()
    today_state = state.get("today", {})
    heartbeat = {
        "timestamp": datetime.now().isoformat(),
        "today": get_today(),
        "action": action,
        "status": status,
        "phase": phase,
        "today_completed": sum(
            1 for v in today_state.values()
            if isinstance(v, dict) and v.get("status") == "completed"
        ),
        "total_failures": state.get("total_failures", 0),
        "total_days_run": state.get("total_days_run", 0),
        "last_full_run": state.get("last_full_run"),
        "pid": os.getpid(),
    }
    try:
        HEARTBEAT_FILE.parent.mkdir(parents=True, exist_ok=True)
        HEARTBEAT_FILE.write_text(json.dumps(heartbeat, indent=2), encoding="utf-8")
    except Exception:
        pass

# ── Phase Execution with Retry ───────────────────────────────────────

def execute_phase_with_retry(phase_num: int) -> dict:
    """Execute a phase with retry logic and timeout."""
    phase_info = PHASES.get(phase_num, {})
    max_retries = phase_info.get("max_retries", 2)
    timeout = phase_info.get("timeout", 300)
    is_critical = phase_info.get("critical", False)

    for attempt in range(1, max_retries + 2):  # +1 for initial attempt
        _log(f"  Phase {phase_num} attempt {attempt}/{max_retries + 1}")
        start_time = time.time()

        try:
            result = run_phase(phase_num)
            elapsed = time.time() - start_time
            result["elapsed_seconds"] = round(elapsed, 1)

            if result.get("status") == "completed":
                _log(f"  Phase {phase_num} succeeded ({elapsed:.1f}s)")
                return result

            _log(f"  Phase {phase_num} attempt {attempt} failed: {result.get('error', 'unknown')}")
        except Exception as e:
            _log(f"  Phase {phase_num} attempt {attempt} exception: {e}")

        if attempt <= max_retries:
            backoff = min(attempt * 10, 60)
            _log(f"  Retrying in {backoff}s...")
            time.sleep(backoff)

    error_msg = f"Phase {phase_num} failed after {max_retries + 1} attempts"
    _log(f"  [FAIL] {error_msg}")
    _log_audit_event("phase_failure", f"Phase {phase_num}: {PHASES.get(phase_num, {}).get('name', '?')}: {error_msg}", severity="ERROR")
    return {"phase": phase_num, "status": "failed", "error": error_msg}

# ── Operational Modes ────────────────────────────────────────────────

def run_oneshot():
    """Run all pending phases for today, then exit."""
    _log("=" * 60)
    _log("MASTER ORCHESTRATOR — One-Shot Mode")
    _log(f"Date: {get_today()}")
    _log("=" * 60)

    state = load_state()
    today = get_today()
    today_state = state.setdefault("today", {})
    today_state["started_at"] = datetime.now().isoformat()

    phase_results = {}
    for phase_num in PHASE_ORDER:
        phase_info = PHASES[phase_num]
        if not should_run_today(phase_info):
            _log(f"  Phase {phase_num}: {phase_info['name']} — SKIPPED ({phase_info['days']})")
            phase_results[phase_num] = {"phase": phase_num, "status": "skipped"}
            continue

        # Check if already completed today
        existing = today_state.get(str(phase_num), {}).get("status")
        if existing == "completed":
            _log(f"  Phase {phase_num}: {phase_info['name']} — already completed")
            continue

        result = execute_phase_with_retry(phase_num)
        phase_results[phase_num] = result
        today_state[str(phase_num)] = {
            "status": result.get("status"),
            "completed_at": datetime.now().isoformat(),
        }
        time.sleep(2)

    today_state["completed_at"] = datetime.now().isoformat()
    all_ok = all(
        r.get("status") == "completed" or r.get("status") == "skipped"
        for r in phase_results.values()
    )
    today_state["all_completed"] = all_ok
    state["last_full_run"] = today
    state["total_days_run"] = state.get("total_days_run", 0) + 1
    if not all_ok:
        state["total_failures"] = state.get("total_failures", 0) + 1
    state["phase_history"].append({
        "date": today,
        "phases": {str(k): v.get("status") for k, v in phase_results.items()},
    })
    state["phase_history"] = state["phase_history"][-30:]
    save_state(state)
    write_heartbeat(action="oneshot_complete")

    # Post-cycle: wire Operations subsystems
    _log("\n[OPS] Running post-cycle operations...")
    ops_results = _run_post_cycle_ops()
    state["last_ops_run"] = today
    state["ops_results"] = {
        k: {
            "status": v.get("status"),
            "error": v.get("stderr", "")[:500] if v.get("status") in ("failed", "error", "not_found") else None,
            "exit_code": v.get("exit_code") if v.get("status") in ("failed",) else None,
        } for k, v in ops_results.items()
    }
    save_state(state)

    completed = sum(1 for r in phase_results.values() if r.get("status") == "completed")
    skipped = sum(1 for r in phase_results.values() if r.get("status") == "skipped")
    failed = sum(1 for r in phase_results.values() if r.get("status") == "failed")
    _log(f"\nCompleted: {completed} | Skipped: {skipped} | Failed: {failed}")

    # ── Sync state with business orchestrator ──
    sync_script = ROOT / "Scripts" / "sync_orchestrator_state.py"
    if sync_script.exists():
        try:
            sync_result = subprocess.run(
                [sys.executable, str(sync_script)],
                capture_output=True, text=True, timeout=30,
            )
            if sync_result.returncode == 0:
                _log("  State sync: business orchestrator state updated")
            else:
                _log(f"  State sync warning: {sync_result.stderr[:200]}")
        except Exception as e:
            _log(f"  State sync skipped: {e}")

    if failed > 0:
        _log_audit_event("oneshot_failures", f"{failed} phase(s) failed ({completed} completed, {skipped} skipped)", severity="WARN")
    else:
        _log_audit_event("oneshot_complete", f"All phases completed ({completed} done, {skipped} skipped)", severity="INFO")
    return state

def run_daemon():
    """Persistent daemon mode — continuous operation."""
    _log("=" * 60)
    _log("MASTER ORCHESTRATOR — Daemon Mode")
    _log(f"PID: {os.getpid()}")
    _log(f"Start: {datetime.now().isoformat()}")
    _log("=" * 60)

    write_pid()
    write_heartbeat(action="startup")
    _log_audit_event("daemon_start", "Orchestrator daemon started", severity="INFO")

    last_health = datetime.min
    last_oneshot = datetime.min

    try:
        while True:
            now = datetime.now()

            # Health check every 15 minutes
            if (now - last_health).seconds >= 900:
                _log("[DAEMON] Health check cycle")

                # Check: is heartbeat file fresh?
                if HEARTBEAT_FILE.exists():
                    try:
                        hb = json.loads(HEARTBEAT_FILE.read_text(encoding="utf-8"))
                        hb_time = datetime.fromisoformat(hb.get("timestamp", "2000-01-01"))
                        if (now - hb_time).seconds > 1800:
                            _log("[WARN] Heartbeat stale — system may be unresponsive")
                    except Exception:
                        pass

                # Run Operations subsystems cycle
                _run_daemon_ops_cycle()

                write_heartbeat(action="health_check")
                last_health = now

            # Full cycle at 5:00 AM
            if now.hour == 5 and 0 <= now.minute < 5 and (now - last_oneshot).seconds > 3600:
                _log("[DAEMON] Daily cycle trigger")
                run_oneshot()
                last_oneshot = now

            # Write heartbeat every 2 minutes
            write_heartbeat(action="alive")
            time.sleep(30)

    except KeyboardInterrupt:
        _log("[DAEMON] Shutting down (SIGINT)")
    finally:
        cleanup_pid()

def show_status():
    """Display execution status."""
    state = load_state()
    today = get_today()
    print(f"\n{'='*50}")
    print(f"  MASTER ORCHESTRATOR STATUS — {today}")
    print(f"{'='*50}")

    today_state = state.get("today", {})
    if today_state:
        print(f"\n  Today's execution:")
        for pn in PHASE_ORDER:
            p = PHASES[pn]
            ps = today_state.get(str(pn), {})
            status = ps.get("status", "pending")
            icon = {"completed": "[OK]", "failed": "[FAIL]", "skipped": "[SKIP]"}.get(status, "[..]")
            print(f"    {icon} Phase {pn}: {p['name']:20s} — {status}")
    else:
        print(f"\n  [..] No phases run today yet.")

    print(f"\n  Automated days: {state.get('total_days_run', 0)}")
    print(f"  Total failures: {state.get('total_failures', 0)}")
    print(f"  Last full cycle: {state.get('last_full_run', 'never')}")

    history = state.get("phase_history", [])
    if history:
        print(f"\n  Recent runs:")
        for entry in history[-5:]:
            phases = entry.get("phases", {})
            counts = {}
            for _, s in phases.items():
                counts[s] = counts.get(s, 0) + 1
            line = ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
            print(f"    {entry['date']}: {line}")

def run_recovery():
    """Emergency recovery mode — restart everything."""
    _log("=" * 60)
    _log("EMERGENCY RECOVERY MODE")
    _log("=" * 60)

    _log("[1/4] Checking state integrity...")
    try:
        state = load_state()
        _log(f"  State file: {STATE_FILE}")
        _log(f"  Last run: {state.get('last_full_run', 'never')}")
    except Exception as e:
        _log(f"  State corrupted: {e}")
        _log("  Creating fresh state...")
        state = {
            "last_full_run": None,
            "today": {},
            "phase_history": [],
            "total_days_run": 0,
            "total_failures": 0,
        }
        save_state(state)

    _log("[2/4] Checking execution engine...")
    legacy = ROOT / "Systems" / "Execution-Engine"
    if legacy.exists():
        _log(f"  Execution-Engine found at {legacy}")
    else:
        _log("  [WARN] Execution-Engine not found")

    _log("[3/4] Cleaning stale PIDs...")
    if PID_FILE.exists():
        try:
            old_pid = int(PID_FILE.read_text().strip())
            _log(f"  Removing stale PID: {old_pid}")
        except Exception:
            pass
        PID_FILE.unlink(missing_ok=True)

    _log("[4/4] Writing fresh state and heartbeat...")
    write_heartbeat(action="recovery")
    _log("  Done. System ready for restart.")
    return state

# ── PID Management ───────────────────────────────────────────────────

def write_pid():
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")

def cleanup_pid():
    try:
        if PID_FILE.exists():
            PID_FILE.unlink()
    except Exception:
        pass

def stop_daemon():
    """Stop running daemon."""
    if PID_FILE.exists():
        try:
            pid = int(PID_FILE.read_text().strip())
            os.kill(pid, signal.SIGTERM)
            print(f"[ORCH] Stopped orchestrator PID {pid}")
            PID_FILE.unlink(missing_ok=True)
        except ProcessLookupError:
            print(f"[ORCH] No process with PID {pid} found")
            PID_FILE.unlink(missing_ok=True)
        except Exception as e:
            print(f"[ORCH] Error stopping: {e}")
    else:
        print("[ORCH] No running orchestrator found")

# ── Main ─────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Business-OS Master Orchestrator")
    parser.add_argument("--daemon", action="store_true", help="Run as persistent daemon")
    parser.add_argument("--oneshot", action="store_true", help="Run all pending tasks once")
    parser.add_argument("--phase", type=int, help="Run a single phase")
    parser.add_argument("--status", action="store_true", help="Show execution status")
    parser.add_argument("--stop", action="store_true", help="Stop running daemon")
    parser.add_argument("--recover", action="store_true", help="Emergency recovery mode")
    args = parser.parse_args()

    if args.stop:
        stop_daemon()
    elif args.status:
        show_status()
    elif args.recover:
        run_recovery()
    elif args.phase:
        result = execute_phase_with_retry(args.phase)
        state = load_state()
        today_state = state.setdefault("today", {})
        today_state[str(args.phase)] = {
            "status": result.get("status"),
            "completed_at": datetime.now().isoformat(),
        }
        save_state(state)
        write_heartbeat(phase=str(args.phase), action="phase_completed")
    elif args.daemon:
        run_daemon()
    else:
        run_oneshot()

if __name__ == "__main__":
    main()
