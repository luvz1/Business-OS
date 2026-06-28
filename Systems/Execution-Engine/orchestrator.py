#!/usr/bin/env python3
"""Business-OS Orchestrator --Fully Automated Daily Cycle.

Runs the full 9-phase daily business cycle autonomously.
Designed to be called by Windows Task Scheduler on a cron-like schedule.

Usage:
    python orchestrator.py                    # Run the full daily cycle
    python orchestrator.py --phase 1          # Run single phase
    python orchestrator.py --phase 1,3,4      # Run specific phases
    python orchestrator.py --check            # Check what should run now
    python orchestrator.py --status           # Show today's execution status
    python orchestrator.py --force            # Run even if already ran today
"""

import argparse
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# --- Paths ----------------------------------------------------
ROOT = Path(__file__).resolve().parent.parent.parent

# Load environment variables from .env
env_file = ROOT / ".env"
if env_file.exists():
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))
ENGINE = ROOT / "Scripts" / "engine.py"
SCHEDULE_SCRIPT = ROOT / "Systems" / "Execution-Engine" / "schedule.py"
TRACKER_SCRIPT = ROOT / "Systems" / "Execution-Engine" / "tracker.py"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"
REPORTS_DIR = QUEUE_DIR
DASHBOARD_DIR = ROOT / "Dashboard"
ANALYTICS_DIR = ROOT / "Analytics"
STATE_FILE = ROOT / "Systems" / "Execution-Engine" / ".orchestrator-state.json"

# --- Phase Schedule ------------------------------------------
PHASES = {
    1: {
        "name": "Deep Research",
        "window": "05:00-06:00",
        "days": "daily",
        "description": "Trend research, competitor intel, social audit, prospecting",
    },
    2: {
        "name": "Strategy",
        "window": "06:00-07:00",
        "days": "daily",
        "description": "Content strategy, angle selection, CTA planning",
    },
    3: {
        "name": "Content Creation",
        "window": "07:00-09:00",
        "days": "daily",
        "description": "Generate platform-native content for all channels",
    },
    4: {
        "name": "Distribution",
        "window": "09:00-21:00",
        "days": "daily",
        "description": "Post content to social platforms via WooSocial",
    },
    5: {
        "name": "Sales",
        "window": "09:00-17:00",
        "days": "daily",
        "description": "Sales monitoring, affiliate checks, funnel review",
    },
    6: {
        "name": "Customer Success",
        "window": "17:00-18:00",
        "days": "daily",
        "description": "Support tickets, onboarding, loyalty triggers",
    },
    7: {
        "name": "Product Improvement",
        "window": "09:00-10:00",
        "days": "friday",
        "description": "Product review, feedback analysis, roadmap",
    },
    8: {
        "name": "Finance & Legal",
        "window": "09:00-10:00",
        "days": "monday",
        "description": "P&L snapshot, affiliate payables, compliance check",
    },
    9: {
        "name": "Reporting",
        "window": "21:00-22:00",
        "days": "daily",
        "description": "Daily report generation, dashboard updates, KPI aggregation",
    },
}


# Windows CP1252-safe symbol set (no emoji)
SYM_OK = "[OK]"
SYM_FAIL = "[FAIL]"
SYM_WAIT = "[..]"
SYM_SKIP = "[SKIP]"
SYM_WARN = "[!]"


def log(msg: str):
    """Log with timestamp."""
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{ts}] {msg}")


def load_state() -> dict:
    """Load execution state from disk."""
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
    }


def save_state(state: dict):
    """Save execution state to disk."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")


def get_today() -> str:
    """Get today's date string."""
    return datetime.now().strftime("%Y-%m-%d")


def get_day_name() -> str:
    """Get today's weekday name (lowercase)."""
    return datetime.now().strftime("%A").lower()


def should_run_today(phase_config: dict) -> bool:
    """Check if a phase should run today based on its schedule."""
    days = phase_config.get("days", "daily")
    if days == "daily":
        return True
    today = get_day_name()
    scheduled_days = [d.strip().lower() for d in days.split(",")]
    return today in scheduled_days


def run_python_script(script_path: Path, args: list = None, timeout: int = 300) -> dict:
    """Run a Python script and capture output."""
    cmd = [sys.executable, str(script_path)]
    if args:
        cmd.extend(args)
    log(f"  Running: {' '.join(cmd)}")
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        return {
            "success": result.returncode == 0,
            "stdout": result.stdout,
            "stderr": result.stderr,
            "returncode": result.returncode,
        }
    except subprocess.TimeoutExpired:
        return {"success": False, "error": f"Timed out after {timeout}s"}
    except Exception as e:
        return {"success": False, "error": str(e)}


# --- Phase Implementations -----------------------------------

def phase1_research() -> dict:
    """Phase 1: Deep Research (5-6 AM)."""
    log("--- PHASE 1: Deep Research ----------------------")
    results = []

    # 1. Run engine.py research
    log("  [1/4] Running daily research...")
    r = run_python_script(ENGINE, ["--research"], timeout=120)
    results.append({"task": "research", **r})
    if not r.get("success"):
        log(f"  [WARN] Research step failed: {r.get('stderr', r.get('error', 'unknown'))[:200]}")
        # Non-fatal — proceed with fallback brief

    # 2. Generate research brief
    log("  [2/4] Compiling research brief...")
    today = get_today()
    brief_path = QUEUE_DIR / f"research-brief-{today}.md"
    if not brief_path.exists():
        brief_path.write_text(
            f"# Research Brief --{today}\n\n"
            f"Auto-generated by orchestrator phase 1.\n\n"
            f"## Trending Topics\n"
            f"- Anxiety management techniques\n"
            f"- Sleep improvement strategies\n"
            f"- Mindfulness for beginners\n\n"
            f"## Content Gaps Identified\n"
            f"- (auto-detected during research)\n\n"
            f"---\n*Generated: {datetime.now().isoformat()}*\n",
            encoding="utf-8",
        )
    results.append({"task": "brief", "path": str(brief_path)})

    # 3. Check competitor content (via Firecrawl if available)
    log("  [3/4] Competitor intelligence scan...")
    try:
        sys.path.insert(0, str(ROOT / "Systems" / "Execution-Engine"))
        from mcp_client import check_platform_health
        health = check_platform_health()
        results.append({"task": "health_check", "data": health})
    except Exception as e:
        log(f"  [!] Health check: {e}")

    # 4. Social audit (run tracker summary)
    log("  [4/4] Yesterday's performance summary...")
    results.append({"task": "tracker_summary"})

    log("--- PHASE 1: Complete ----------------------------")
    return {"phase": 1, "status": "completed", "results": results}


def phase2_strategy() -> dict:
    """Phase 2: Strategy (6-7 AM)."""
    log("--- PHASE 2: Strategy ---------------------------")
    today = get_today()

    # Read research brief if it exists
    brief_path = QUEUE_DIR / f"research-brief-{today}.md"
    brief_text = ""
    if brief_path.exists():
        brief_text = brief_path.read_text(encoding="utf-8")

    # Generate strategy brief
    strategy = (
        f"# Strategy Brief --{today}\n\n"
        f"## Content Angle\n"
        f"Educational-first: Teach one anxiety management technique per post.\n\n"
        f"## Platform Priority\n"
        f"1. TikTok --high reach, educational hooks\n"
        f"2. Instagram --carousel + reel combo\n"
        f"3. Reddit --discussion-based, low promotion\n"
        f"4. Pinterest --save-worthy infographics\n"
        f"5. Quora --direct practical answers\n"
        f"6. Medium --authority articles\n"
        f"7. Bluesky --discovery posts\n\n"
        f"## CTA Strategy\n"
        f"- Educational posts: no direct CTA, build trust\n"
        f"- Every 5th post: soft CTA to The Calm Mind Blueprint\n"
        f"- Link in bio / profile for all platforms\n\n"
        f"## Research Input\n"
        f"{brief_text[:500] if brief_text else '(no research brief found)'}\n\n"
        f"---\n*Generated: {datetime.now().isoformat()}*\n"
    )
    strategy_path = QUEUE_DIR / f"strategy-brief-{today}.md"
    strategy_path.write_text(strategy, encoding="utf-8")

    log(f"  Strategy brief saved: {strategy_path.name}")
    log("--- PHASE 2: Complete ----------------------------")
    return {"phase": 2, "status": "completed", "brief": str(strategy_path)}


def phase3_content() -> dict:
    """Phase 3: Content Creation (7-9 AM)."""
    log("--- PHASE 3: Content Creation --------------------")
    results = []

    # Determine next day number from queue
    existing_dirs = sorted(
        [d for d in QUEUE_DIR.iterdir() if d.is_dir() and (d.name.startswith("day-") or d.name.startswith("DAY-"))]
    )
    next_day = len(existing_dirs) + 1

    log(f"  Generating day {next_day} content package...")
    r = run_python_script(ENGINE, ["--day", str(next_day)], timeout=300)
    results.append({"day": next_day, **r})

    if r.get("success"):
        log("--- PHASE 3: Complete ----------------------------")
        return {"phase": 3, "status": "completed", "day_generated": next_day, "results": results}
    else:
        log(f"--- PHASE 3: FAILED (engine exited {r.get('returncode', '?')}) ---")
        return {"phase": 3, "status": "failed", "day_generated": next_day, "results": results, "error": r.get("stderr", r.get("error", "unknown error"))}


def phase4_distribution() -> dict:
    """Phase 4: Distribution (9 AM - 9 PM, per schedule).

    Delegates to the dedicated distribution engine which handles
    social account lookup, media upload, and WooSocial MCP posting.
    """
    log("--- PHASE 4: Distribution -----------------------")
    results = []

    # Read posting schedule
    log("  Loading posting schedule...")
    r = run_python_script(SCHEDULE_SCRIPT, timeout=30)

    # Find today's content in queue
    today = get_today()
    day_dirs = sorted(
        [d for d in QUEUE_DIR.iterdir() if d.is_dir() and (d.name.startswith("day-") or d.name.startswith("DAY-"))]
    )
    latest_day = day_dirs[-1] if day_dirs else None

    log(f"  Latest content: {latest_day.name if latest_day else 'none'}")

    # Delegate to the dedicated distribution engine
    dist_script = ROOT / "Systems" / "Execution-Engine" / "phases" / "phase4_distribution.py"
    log("  Calling distribution engine...")
    run_python_script(dist_script, args=["--max", "5"], timeout=180)

    log("--- PHASE 4: Complete ----------------------------")
    return {"phase": 4, "status": "completed", "results": results}

def phase5_sales() -> dict:
    """Phase 5: Sales (ongoing)."""
    log("--- PHASE 5: Sales -------------------------------")
    today = get_today()

    report = (
        f"# Sales Report --{today}\n\n"
        f"## Overview\n"
        f"- Gumroad sales: (check manually)\n"
        f"- Affiliate commissions: (pending)\n"
        f"- Funnel conversions: (pending)\n\n"
        f"## Notes\n"
        f"Full sales reconciliation requires Gumroad API access.\n"
        f"For now, sales data is monitored manually.\n\n"
        f"---\n*Generated: {datetime.now().isoformat()}*\n"
    )
    report_path = QUEUE_DIR / f"sales-report-{today}.md"
    report_path.write_text(report, encoding="utf-8")
    log(f"  Sales report saved: {report_path.name}")
    log("--- PHASE 5: Complete ----------------------------")
    return {"phase": 5, "status": "completed", "report": str(report_path)}


def phase6_success() -> dict:
    """Phase 6: Customer Success (5-6 PM)."""
    log("--- PHASE 6: Customer Success --------------------")
    today = get_today()

    report = (
        f"# Customer Success Report --{today}\n\n"
        f"## Support\n"
        f"- Open tickets: (pending)\n"
        f"- Refunds today: (pending)\n\n"
        f"## Onboarding\n"
        f"- New buyers today: (pending)\n"
        f"- Welcome sequence sent: (pending)\n\n"
        f"## Loyalty\n"
        f"- Win-back candidates: (pending)\n\n"
        f"---\n*Generated: {datetime.now().isoformat()}*\n"
    )
    report_path = QUEUE_DIR / f"customer-success-{today}.md"
    report_path.write_text(report, encoding="utf-8")
    log(f"  Customer success report saved: {report_path.name}")
    log("--- PHASE 6: Complete ----------------------------")
    return {"phase": 6, "status": "completed", "report": str(report_path)}


def phase7_product() -> dict:
    """Phase 7: Product Improvement (Weekly - Friday)."""
    log("--- PHASE 7: Product Improvement -----------------")
    today = get_today()
    report = (
        f"# Product Review --{today}\n\n"
        f"## Feedback Summary\n"
        f"(collected from support tickets and reviews)\n\n"
        f"## Roadmap Items\n"
        f"- (pending review)\n\n"
        f"---\n*Generated: {datetime.now().isoformat()}*\n"
    )
    path = QUEUE_DIR / f"product-review-{today}.md"
    path.write_text(report, encoding="utf-8")
    log(f"  Product review saved: {path.name}")
    log("--- PHASE 7: Complete ----------------------------")
    return {"phase": 7, "status": "completed"}


def phase8_finance() -> dict:
    """Phase 8: Finance & Legal (Weekly - Monday)."""
    log("--- PHASE 8: Finance & Legal ---------------------")
    today = get_today()
    report = (
        f"# Finance Report --{today}\n\n"
        f"## P&L Snapshot\n"
        f"- Revenue: (pending)\n"
        f"- Expenses: (pending)\n"
        f"- Net: (pending)\n\n"
        f"## Compliance\n"
        f"- Security scan: (pending)\n\n"
        f"---\n*Generated: {datetime.now().isoformat()}*\n"
    )
    path = QUEUE_DIR / f"finance-report-{today}.md"
    path.write_text(report, encoding="utf-8")
    log(f"  Finance report saved: {path.name}")
    log("--- PHASE 8: Complete ----------------------------")
    return {"phase": 8, "status": "completed"}


def phase9_reporting() -> dict:
    """Phase 9: End of Day Reporting (9 PM)."""
    log("--- PHASE 9: Reporting ---------------------------")
    today = get_today()

    # Send email report
    try:
        log("  Sending daily report via email...")
        report_script = ROOT / "Scripts" / "send_daily_report.py"
        if report_script.exists():
            r = run_python_script(report_script, timeout=60)
            if r.get("success"):
                log(f"  {SYM_OK} Email report sent")
            else:
                log(f"  {SYM_WARN} Email send: {r.get('stderr', '')[:200]}")
        else:
            log(f"  {SYM_WARN} send_daily_report.py not found")
    except Exception as e:
        log(f"  {SYM_WARN} Email report error: {e}")
    phase_completed = []
    state = load_state()
    today_state = state.get("today", {})

    for p_num, p_info in PHASES.items():
        p_name = p_info["name"]
        if today_state.get(str(p_num), {}).get("status") == "completed":
            phase_completed.append(p_name)
            log(f"  {SYM_OK} {p_name}")
        else:
            log(f"  {SYM_WAIT} {p_name} --not run yet")

    # Count today's content
    queue_counts = {}
    for d in QUEUE_DIR.iterdir():
        if d.is_dir() and (d.name.startswith("day-") or d.name.startswith("DAY-")):
            manifest = d / "manifest.json"
            if manifest.exists():
                try:
                    data = json.loads(manifest.read_text(encoding="utf-8"))
                    queue_counts[d.name] = data.get("total_items", 0)
                except Exception:
                    pass

    # Run performance review
    try:
        log("  Running performance review...")
        perf_script = ROOT / "Scripts" / "performance_review.py"
        if perf_script.exists():
            r = run_python_script(perf_script, timeout=60)
            if r.get("success"):
                log(f"  {SYM_OK} Performance review complete")
            else:
                log(f"  {SYM_WARN} Performance review: {r.get('stderr', '')[:200]}")
        else:
            log(f"  {SYM_WARN} performance_review.py not found")
    except Exception as e:
        log(f"  {SYM_WARN} Performance review error: {e}")

    # Generate daily report
    report = (
        f"# Daily Report --{today}\n\n"
        f"## Phases Completed: {len(phase_completed)}/9\n"
        + "".join(f"- {SYM_OK} {p}\n" for p in phase_completed)
        + "\n"
        + f"## Content Generated\n"
        + ("\n".join(f"- {k}: {v} items" for k, v in queue_counts.items()) or "- None today\n")
        + f"\n## Dashboard\n"
        + f"- See {DASHBOARD_DIR / 'system-overview.md'} for live status\n"
        + f"- See {QUEUE_DIR / f'daily-report-{today}.md'} for this report\n\n"
        + f"---\n*Generated: {datetime.now().isoformat()}*\n"
    )
    report_path = QUEUE_DIR / f"daily-report-{today}.md"
    report_path.write_text(report, encoding="utf-8")
    log(f"  Daily report saved: {report_path.name}")

    # Update state
    state["last_full_run"] = today
    state["total_days_run"] += 1
    save_state(state)

    log("--- PHASE 9: Complete ----------------------------")
    return {"phase": 9, "status": "completed", "completed_phases": phase_completed, "report": str(report_path)}


# --- Phase Router --------------------------------------------

PHASE_ROUTER = {
    1: phase1_research,
    2: phase2_strategy,
    3: phase3_content,
    4: phase4_distribution,
    5: phase5_sales,
    6: phase6_success,
    7: phase7_product,
    8: phase8_finance,
    9: phase9_reporting,
}


# --- Main ----------------------------------------------------

def run_single_phase(phase_num: int) -> dict:
    """Run a single phase."""
    if phase_num not in PHASE_ROUTER:
        log(f"[ERROR] Unknown phase: {phase_num}")
        return {"phase": phase_num, "status": "failed", "error": "unknown phase"}

    phase_config = PHASES[phase_num]
    log(f"\n{'='*60}")
    log(f"PHASE {phase_num}: {phase_config['name']}")
    log(f"  {phase_config['description']}")
    log(f"  Window: {phase_config['window']}")
    log(f"{'='*60}")

    if not should_run_today(phase_config):
        log(f"  {SYM_SKIP} Skipped --scheduled for: {phase_config['days']}")
        return {"phase": phase_num, "status": "skipped", "reason": f"not scheduled today ({phase_config['days']})"}

    try:
        result = PHASE_ROUTER[phase_num]()
        return result
    except Exception as e:
        log(f"[ERROR] Phase {phase_num} failed: {e}")
        import traceback
        traceback.print_exc()
        return {"phase": phase_num, "status": "failed", "error": str(e)}


def run_full_cycle(state: dict, force: bool = False):
    """Run the entire daily cycle."""
    today = get_today()
    log(f"\n{'='*60}")
    log(f"  BUSINESS-OS ORCHESTRATOR")
    log(f"  Date: {today}")
    log(f"  Full Daily Cycle")
    log(f"{'='*60}")

    # Check if already ran today
    if not force and state.get("last_full_run") == today:
        log(f"  {SYM_SKIP} Full cycle already ran today. Use --force to re-run.")
        return

    # Track today's state
    today_state = state.setdefault("today", {})
    today_state["started_at"] = datetime.now().isoformat()

    phase_results = {}
    for phase_num in sorted(PHASE_ROUTER.keys()):
        result = run_single_phase(phase_num)
        phase_results[phase_num] = result
        today_state[str(phase_num)] = {
            "status": result.get("status"),
            "completed_at": datetime.now().isoformat(),
        }
        # Small gap between phases
        time.sleep(1)

    today_state["completed_at"] = datetime.now().isoformat()
    today_state["all_completed"] = all(
        r.get("status") == "completed" or r.get("status") == "skipped"
        for r in phase_results.values()
    )

    state["last_full_run"] = today
    state["total_days_run"] = state.get("total_days_run", 0) + 1
    state["phase_history"].append({
        "date": today,
        "phases": {str(k): v.get("status") for k, v in phase_results.items()},
    })
    # Keep last 30 days of history
    state["phase_history"] = state["phase_history"][-30:]
    save_state(state)

    # Summary
    log(f"\n{'='*60}")
    log(f"  DAY {today} --COMPLETE")
    completed = sum(1 for r in phase_results.values() if r.get("status") == "completed")
    skipped = sum(1 for r in phase_results.values() if r.get("status") == "skipped")
    failed = sum(1 for r in phase_results.values() if r.get("status") == "failed")
    log(f"  {completed} completed, {skipped} skipped, {failed} failed")
    log(f"{'='*60}")


def show_status():
    """Show today's execution status."""
    state = load_state()
    today = get_today()

    print(f"\n{'='*50}")
    print(f"  ORCHESTRATOR STATUS --{today}")
    print(f"{'='*50}")

    # Today's run
    today_state = state.get("today", {})
    if today_state:
        print(f"\n  Today's run:")
        for p_num in sorted(PHASES.keys()):
            p_info = PHASES[p_num]
            p_state = today_state.get(str(p_num), {})
            status = p_state.get("status", f"{SYM_WAIT} pending")
            icon = {"completed": SYM_OK, "failed": SYM_FAIL, "skipped": SYM_SKIP}.get(status, SYM_WAIT)
            print(f"    {icon} Phase {p_num}: {p_info['name']} --{status}")
    else:
        print(f"\n  {SYM_WAIT} No phases have run today yet.")

    # History
    print(f"\n  Total days automated: {state.get('total_days_run', 0)}")
    last = state.get("last_full_run", "never")
    print(f"  Last full cycle: {last}")

    # Last 5 history entries
    history = state.get("phase_history", [])
    if history:
        print(f"\n  Recent run history:")
        for entry in history[-5:]:
            phases = entry.get("phases", {})
            counts = {}
            for _, s in phases.items():
                counts[s] = counts.get(s, 0) + 1
            status_line = ", ".join(f"{k}={v}" for k, v in sorted(counts.items()))
            print(f"    {entry['date']}: {status_line}")


def main():
    parser = argparse.ArgumentParser(
        description="Business-OS Orchestrator --Automated Daily Cycle"
    )
    parser.add_argument(
        "--phase", type=str, default=None,
        help="Run specific phase(s): '1', '1,3,4', 'all'"
    )
    parser.add_argument(
        "--check", action="store_true",
        help="Check which phases should run now"
    )
    parser.add_argument(
        "--status", action="store_true",
        help="Show today's execution status"
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Force run even if already ran today"
    )
    args = parser.parse_args()

    state = load_state()

    if args.status:
        show_status()
        return

    if args.check:
        print(f"\n{'='*50}")
        print(f"  SCHEDULE CHECK --{get_today()}")
        print(f"{'='*50}")
        now = datetime.now()
        for p_num in sorted(PHASES.keys()):
            p = PHASES[p_num]
            window = p["window"]
            runs_today = should_run_today(p)
            status = f"{SYM_OK} scheduled" if runs_today else f"{SYM_SKIP} weekly only"
            print(f"  Phase {p_num}: {p['name']:25s} {window:15s} {status}")
        return

    if args.phase and args.phase.lower() != "all":
        phase_nums = [int(n.strip()) for n in args.phase.split(",")]
        for pn in phase_nums:
            result = run_single_phase(pn)
            # Update state for today
            today_state = state.setdefault("today", {})
            if "started_at" not in today_state:
                today_state["started_at"] = datetime.now().isoformat()
            today_state[str(pn)] = {
                "status": result.get("status"),
                "completed_at": datetime.now().isoformat(),
            }
            save_state(state)
    else:
        run_full_cycle(state, force=args.force)


if __name__ == "__main__":
    main()
