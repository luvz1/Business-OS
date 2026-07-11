#!/usr/bin/env python3
"""
Daily Research Scheduler — runs Research Department agents on a schedule.

Execution flow:
  1. Run the full pipeline (stages 6-19: analysis + reports)
  2. Dispatch intelligence reports to all 13 departments
  3. Update the 8 knowledge stores with new data
  4. Backup all stores
  5. Log execution results to Analytics

Usage:
    python daily_research_scheduler.py                     # Full daily run
    python daily_research_scheduler.py --quick             # Quick: pipeline only, no agents
    python daily_research_scheduler.py --topic "anxiety"   # Custom topic
    python daily_research_scheduler.py --last-7-days       # Log status for last 7 days

Schedule (recommended crontab):
    0 6 * * * cd /path/to/Business-OS && python Businesses/Digital-Products-Business/Research/daily_research_scheduler.py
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

ROOT = Path(__file__).resolve().parent.parent.parent.parent  # Business-OS
BUSINESS_DIR = ROOT / "Businesses" / "Digital-Products-Business"
RESEARCH_DIR = BUSINESS_DIR / "Research"
ANALYTICS_DIR = BUSINESS_DIR / "Analytics"
LOG_DIR = ANALYTICS_DIR / "research-logs"
REPORTS_DIR = ANALYTICS_DIR / "reports"

LOG_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_TOPIC = "nervous system regulation anxiety relief"

# Agents to run (template agents — fast, synchronous, no MCP)
QUICK_AGENTS = [
    "market-research", "customer-research", "product-opportunity",
    "trend-research", "keyword-research", "question-research",
    "pain-point-research",
]

# Full agent set (all 25, slowly)
FULL_AGENTS = None  # Means run all registered agents


def now_iso() -> str:
    return datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def log_result(entry: dict):
    """Append a log entry to today's scheduler log."""
    log_path = LOG_DIR / f"scheduler-{today_str()}.json"
    log_data = []
    if log_path.exists():
        try:
            log_data = json.loads(log_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    log_data.append(entry)
    log_path.write_text(json.dumps(log_data, indent=2), encoding="utf-8")


def run_pipeline(topic: str, quick: bool = True) -> dict:
    """Run the 19-stage research pipeline and return status."""
    print(f"\n{'='*60}")
    print(f"  RESEARCH PIPELINE")
    print(f"  Topic: {topic}")
    print(f"  Mode:  {'Quick (stages 6-19)' if quick else 'Full (stages 1-19)'}")
    print(f"{'='*60}")

    start = time.time()
    pipeline_script = RESEARCH_DIR / "pipeline_orchestrator.py"
    if not pipeline_script.exists():
        return {"status": "error", "error": "pipeline_orchestrator.py not found"}

    cmd = [sys.executable, str(pipeline_script), "--topic", topic]
    if quick:
        cmd.append("--quick")
    else:
        cmd.append("--full")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
        elapsed = time.time() - start
        output = (result.stdout + result.stderr)[-2000:]
        ok = result.returncode == 0
        print(f"  Pipeline {'completed' if ok else 'failed'} in {elapsed:.1f}s")
        if not ok:
            print(f"  STDERR: {result.stderr[-500:]}")
        return {
            "status": "ok" if ok else "error",
            "elapsed": elapsed,
            "returncode": result.returncode,
            "output_snippet": output,
        }
    except subprocess.TimeoutExpired:
        elapsed = time.time() - start
        print(f"  Pipeline TIMEOUT after {elapsed:.1f}s")
        return {"status": "timeout", "elapsed": elapsed}
    except Exception as e:
        elapsed = time.time() - start
        print(f"  Pipeline FAILED: {e}")
        return {"status": "error", "error": str(e), "elapsed": elapsed}


def run_agents(topic: str, agents: list) -> dict:
    """Run a list of research agents via agent_runner.py."""
    if not agents:
        return {"status": "skipped", "results": []}

    print(f"\n{'='*60}")
    print(f"  RESEARCH AGENTS ({len(agents)})")
    print(f"{'='*60}")

    runner_script = RESEARCH_DIR / "agent_runner.py"
    if not runner_script.exists():
        return {"status": "error", "error": "agent_runner.py not found"}

    start = time.time()
    results = []

    for i, agent in enumerate(agents, 1):
        print(f"\n  [{i}/{len(agents)}] {agent}")
        agent_start = time.time()
        cmd = [sys.executable, str(runner_script), "--agent", agent, "--topic", topic, "--skip-mcp"]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
            elapsed = time.time() - agent_start
            ok = result.returncode == 0
            status = "ok" if ok else "error"
            print(f"    -> {status} ({elapsed:.1f}s)")
            results.append({"agent": agent, "status": status, "elapsed": elapsed})
        except subprocess.TimeoutExpired:
            elapsed = time.time() - agent_start
            print(f"    -> timeout ({elapsed:.1f}s)")
            results.append({"agent": agent, "status": "timeout", "elapsed": elapsed})
        except Exception as e:
            elapsed = time.time() - agent_start
            print(f"    -> error: {e}")
            results.append({"agent": agent, "status": "error", "error": str(e), "elapsed": elapsed})

    total_elapsed = time.time() - start
    ok_count = sum(1 for r in results if r["status"] == "ok")
    print(f"\n  Agents: {ok_count}/{len(results)} successful ({total_elapsed:.1f}s total)")
    return {"status": "ok", "results": results, "total_elapsed": total_elapsed}


def update_knowledge_stores() -> dict:
    """Call knowledge_stores.py init/backup to refresh stores."""
    print(f"\n  Updating knowledge stores...")
    try:
        from knowledge_stores import backup_all
        backup_all()
        print(f"  [OK] Knowledge stores backed up")
        return {"status": "ok", "action": "backup"}
    except Exception as e:
        print(f"  [!] Knowledge store backup failed: {e}")
        return {"status": "error", "error": str(e)}


def count_new_observations() -> int:
    """Count observations in evidence store."""
    evidence_path = RESEARCH_DIR / "evidence-store.json"
    if evidence_path.exists():
        try:
            data = json.loads(evidence_path.read_text(encoding="utf-8"))
            return len(data.get("observations", []))
        except Exception:
            pass
    return 0


def daily_run(topic: str, quick_agents: bool = True, run_full_pipeline: bool = True):
    """Execute the complete daily research cycle.

    1. Run pipeline (quick = stages 6-19, full = stages 1-19)
    2. Run quick template agents
    3. Update knowledge stores
    4. Generate reports
    5. Log everything
    """
    print(f"\n{'#'*60}")
    print(f"#  DAILY RESEARCH SCHEDULER")
    print(f"#  {now_iso()}")
    print(f"#  Topic: {topic}")
    print(f"{'#'*60}")

    start = time.time()
    obs_before = count_new_observations()
    results = {"pipeline": None, "agents": None, "stores": None, "web_context": None}
    errors = []

    # Step 0: Niche context + live web data (auto-injected into all LLM calls)
    try:
        from research_base import set_niche_context, set_web_context
        set_niche_context()
        ctx = set_web_context(topic, extra_queries=[
            f"{topic} latest trends 2026",
            f"{topic} customer pain points reviews",
            f"{topic} digital products best sellers",
        ])
        results["web_context"] = {"status": "ok", "chars": len(ctx)} if ctx else {"status": "no_data"}
        if ctx:
            print(f"  [WEB] Live context injected into all agent LLM calls ({len(ctx)} chars)")
    except Exception as e:
        print(f"  [WEB] Context setup skipped: {e}")
        results["web_context"] = {"status": "error", "error": str(e)}

    # Step 1: Pipeline
    if run_full_pipeline:
        pipeline_result = run_pipeline(topic, quick=True)
        results["pipeline"] = pipeline_result
        if pipeline_result.get("status") != "ok":
            errors.append(f"pipeline: {pipeline_result.get('status')}")

    # Step 2: Quick template agents
    if quick_agents:
        agent_result = run_agents(topic, QUICK_AGENTS)
        results["agents"] = agent_result
        if agent_result.get("status") == "error":
            errors.append("agent-runner failed")

    # Step 3: Knowledge stores
    store_result = update_knowledge_stores()
    results["stores"] = store_result

    # Summary
    obs_after = count_new_observations()
    total_elapsed = time.time() - start
    new_obs = obs_after - obs_before

    summary = {
        "timestamp": now_iso(),
        "date": today_str(),
        "topic": topic,
        "total_elapsed_seconds": round(total_elapsed, 1),
        "observations_before": obs_before,
        "observations_after": obs_after,
        "new_observations": new_obs,
        "errors": len(errors),
        "error_details": errors,
        "results": results,
        "status": "ok" if not errors else "partial",
    }

    log_result(summary)

    print(f"\n{'#'*60}")
    print(f"#  DAILY RUN COMPLETE")
    print(f"#  Elapsed:  {total_elapsed:.0f}s")
    print(f"#  Errors:   {len(errors)}")
    print(f"#  New obs:  {new_obs}")
    print(f"#  Status:   {summary['status']}")
    print(f"{'#'*60}")

    return summary


def show_last_7_days():
    """Show scheduler status for the last 7 days."""
    print(f"\n  Daily Scheduler Status — Last 7 Days\n")
    print(f"  {'Date':<15} {'Status':<12} {'Elapsed':<10} {'Errors':<8} {'New Obs':<8}")
    print(f"  {'-'*15} {'-'*12} {'-'*10} {'-'*8} {'-'*8}")

    for i in range(7):
        d = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
        log_path = LOG_DIR / f"scheduler-{d}.json"
        if log_path.exists():
            try:
                logs = json.loads(log_path.read_text(encoding="utf-8"))
                last = logs[-1] if logs else {}
                status = last.get("status", "?")
                elapsed = last.get("total_elapsed_seconds", "?")
                errors = last.get("errors", "?")
                new_obs = last.get("new_observations", "?")
                print(f"  {d:<15} {status:<12} {str(elapsed)+'s':<10} {str(errors):<8} {str(new_obs):<8}")
            except Exception:
                print(f"  {d:<15} {'corrupt':<12}")
        else:
            print(f"  {d:<15} {'no run':<12}")
    print()


def main():
    parser = argparse.ArgumentParser(
        description="Daily Research Scheduler — runs Research Department agents on schedule",
    )
    parser.add_argument("--topic", "-t", default=DEFAULT_TOPIC, help="Research topic")
    parser.add_argument("--quick", "-q", action="store_true",
                        help="Quick mode: pipeline only, no agents")
    parser.add_argument("--last-7-days", action="store_true",
                        help="Show scheduler status for last 7 days")
    args = parser.parse_args()

    if args.last_7_days:
        show_last_7_days()
        return

    daily_run(
        topic=args.topic,
        quick_agents=not args.quick,
        run_full_pipeline=True,
    )


if __name__ == "__main__":
    main()
