#!/usr/bin/env python3
"""Business-OS Daemon -- Persistent background runner for real-time automation.

Runs continuously and handles:
  - PHASE CHAINING: Runs phases back-to-back as soon as each completes,
    not just at scheduled times. Catches up on missed phases at startup.
  - Every 15 min: Health check + dashboard update
  - Distribution check every 30 min during window (9 AM - 9 PM)
  - Writes live heartbeat file for dashboard to consume instantly

Modes:
    python daemon.py --daemon         # Continuous loop (default)
    python daemon.py --oneshot        # Single pass (for Task Scheduler)
    python daemon.py --stop           # Stop a running daemon
"""

import argparse
import csv
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

# -- Paths
ROOT = Path(__file__).resolve().parent.parent.parent
ORCHESTRATOR = Path(__file__).resolve().parent / "orchestrator.py"
MONITOR = Path(__file__).resolve().parent / "monitor.py"
DISTRIBUTION = Path(__file__).resolve().parent / "phases" / "phase4_distribution.py"
STATE_FILE = Path(__file__).resolve().parent / ".orchestrator-state.json"
HEARTBEAT_FILE = Path(__file__).resolve().parent / ".daemon-heartbeat.json"
POST_LOG = ROOT / "Tracking" / "post-log.csv"
QUEUE_DIR = ROOT / "Businesses" / "Digital-Products-Business" / "Queue"

# Phase schedule in order: (hour, minute, phase_number, phase_name)
PHASE_SCHEDULE = [
    (5,  0,  "1", "Research"),
    (6,  0,  "2", "Strategy"),
    (7,  0,  "3", "Content"),
    (10, 0,  "4", "Distribution"),
    (17, 0,  "6", "Customer Success"),
    (21, 0,  "9", "Reporting"),
]
PHASE_ORDER = [p[2] for p in PHASE_SCHEDULE]  # ["1","2","3","4","6","9"]


# -- Helpers

def log(msg: str):
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[DAEMON][{ts}] {msg}")


def load_state() -> dict:
    try:
        if STATE_FILE.exists():
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        pass
    return {"today": {}, "total_days_run": 0, "last_full_run": None}


def get_today() -> str:
    return datetime.now().strftime("%Y-%m-%d")


def run_script(script: Path, args: list = None, timeout: int = 120) -> bool:
    try:
        result = subprocess.run(
            [sys.executable, str(script), *(args or [])],
            capture_output=True, text=True, timeout=timeout,
        )
        if result.returncode != 0:
            log(f"  [WARN] {script.name} exited {result.returncode}")
            if result.stderr:
                for line in result.stderr.split("\n")[-3:]:
                    if line.strip():
                        log(f"    stderr: {line.strip()[:100]}")
        return result.returncode == 0
    except subprocess.TimeoutExpired:
        log(f"  [WARN] {script.name} timed out")
        return False
    except Exception as e:
        log(f"  [WARN] {script.name} error: {e}")
        return False


def write_heartbeat(phase: str = None, action: str = "heartbeat"):
    """Write live data for the dashboard to consume instantly."""
    now = datetime.now()
    state = load_state()
    today_state = state.get("today", {})
    today = get_today()

    # Count queue items live
    queue_total = 0
    queue_days = 0
    if QUEUE_DIR.exists():
        for d in sorted(QUEUE_DIR.iterdir()):
            if d.is_dir() and (d.name.startswith("day-") or d.name.startswith("DAY-")):
                queue_days += 1
                manifest = d / "manifest.json"
                if manifest.exists():
                    try:
                        data = json.loads(manifest.read_text(encoding="utf-8"))
                        queue_total += data.get("total_items", 0)
                    except Exception:
                        pass

    # Count posts today live
    posts_today = 0
    posts_all = 0
    if POST_LOG.exists():
        try:
            with open(POST_LOG, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    posts_all += 1
                    if row.get("date") == today:
                        posts_today += 1
        except Exception:
            pass

    heartbeat = {
        "timestamp": now.isoformat(),
        "today": today,
        "daemon_action": action,
        "daemon_phase": phase,
        "queue_total": queue_total,
        "queue_days": queue_days,
        "posts_today": posts_today,
        "posts_all_time": posts_all,
        "today_completed": sum(
            1 for v in today_state.values()
            if isinstance(v, dict) and v.get("status") == "completed"
        ),
        "total_days_run": state.get("total_days_run", 0),
        "last_full_run": state.get("last_full_run"),
        "daemon_pid": os.getpid(),
        "daemon_uptime": str(datetime.now() - _daemon_start_time).split(".")[0] if _daemon_start_time else "unknown",
    }
    try:
        HEARTBEAT_FILE.parent.mkdir(parents=True, exist_ok=True)
        HEARTBEAT_FILE.write_text(json.dumps(heartbeat, indent=2), encoding="utf-8")
    except Exception:
        pass


# -- Phase Chaining Logic

def get_completed_today() -> set:
    """Return set of phase numbers completed today."""
    state = load_state()
    today_state = state.get("today", {})
    return {
        k for k, v in today_state.items()
        if k.isdigit() and isinstance(v, dict) and v.get("status") == "completed"
    }


def get_next_phase() -> Optional[str]:
    """Find the next phase in chain order, regardless of scheduled time.

    Rules:
      - No phase runs before 5 AM (first scheduled start).
      - Once a phase completes, the next phase in order runs immediately.
      - Phases 5,7,8 are not in the automated chain but can be triggered via webhook.
    """
    completed = get_completed_today()
    now = datetime.now()

    # Never run before 5 AM
    if now.hour < 5:
        return None

    # Find the first uncompleted phase in chain order
    # Once the daemon runs, it cascades through all remaining phases
    for phase_num in PHASE_ORDER:
        if phase_num not in completed:
            return phase_num
    return None


def run_chained_phases():
    """Run all pending phases in order, chaining immediately after each completes.

    The chain is:
      1 (Research) -> 2 (Strategy) -> 3 (Content) -> 4 (Distribution)
      -> 6 (Customer Success) -> 9 (Reporting)

    Phases 5, 7, 8 (Sales, Product, Finance) are not automated but
    can be triggered via webhook or the trigger server.
    """
    now = datetime.now()
    log(f"Phase chain check at {now.strftime('%H:%M')}")

    pending = get_next_phase()
    if pending is None:
        log("All scheduled phases completed for today.")
        return

    while pending:
        log(f"Chaining Phase {pending}...")
        success = run_script(ORCHESTRATOR, ["--phase", pending], timeout=300)
        status = "completed" if success else "failed"
        log(f"Phase {pending} -> {status}")

        # Write heartbeat immediately after phase completes
        write_heartbeat(phase=pending, action="phase_completed")

        # If phase succeeded, check for the next one
        if success:
            pending = get_next_phase()
        else:
            log(f"Phase {pending} failed. Will retry next cycle.")
            break

        # Small gap between phases for state to flush
        time.sleep(2)


# -- Main Loop

_daemon_start_time: Optional[datetime] = None


def daemon_loop():
    """Main continuous loop with phase chaining and periodic checks."""
    global _daemon_start_time
    _daemon_start_time = datetime.now()

    log("=" * 50)
    log("BUSINESS-OS DAEMON STARTED (with phase chaining)")
    log(f"PID: {os.getpid()}")
    log(f"Time: {_daemon_start_time.strftime('%Y-%m-%d %H:%M:%S')}")
    log("=" * 50)

    last_health = datetime.min
    last_distro_check = datetime.min
    chain_interval = 0  # run chain immediately on first loop

    # Write initial heartbeat
    write_heartbeat(action="startup")

    try:
        while True:
            now = datetime.now()

            # === Phase chaining: check every minute ===
            if (now - _daemon_start_time).seconds >= chain_interval:
                run_chained_phases()
                chain_interval = int(now.timestamp()) + 60  # next chain check in 60s

            # === Health check every 15 min ===
            if (now - last_health).seconds >= 900:
                log("Health check cycle")
                run_script(MONITOR, timeout=60)
                write_heartbeat(action="health_check")
                last_health = now

            # === Distribution check every 30 min during window ===
            h = now.hour
            in_distro_window = 9 <= h < 21
            if in_distro_window and (now - last_distro_check).seconds >= 1800:
                log("Distribution check")
                run_script(DISTRIBUTION, ["--max", "3"], timeout=180)
                write_heartbeat(action="distribution_check")
                last_distro_check = now

            # Write heartbeat every 2 min for liveness
            if (now - _daemon_start_time).seconds % 120 < 30:
                write_heartbeat(action="alive")

            time.sleep(30)

    except KeyboardInterrupt:
        log("Shutting down (SIGINT)")
    except Exception as e:
        log(f"Fatal error: {e}")
        raise


# -- CLI

PID_FILE = Path(__file__).resolve().parent / ".daemon.pid"


def write_pid():
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")


def cleanup_pid():
    try:
        if PID_FILE.exists():
            PID_FILE.unlink()
    except Exception:
        pass


def main():
    parser = argparse.ArgumentParser(description="Business-OS Daemon")
    parser.add_argument("--daemon", action="store_true", help="Run persistent daemon")
    parser.add_argument("--oneshot", action="store_true", help="Single pass")
    parser.add_argument("--stop", action="store_true", help="Stop a running daemon")
    args = parser.parse_args()

    if args.stop:
        if PID_FILE.exists():
            pid = int(PID_FILE.read_text().strip())
            try:
                os.kill(pid, 9)
                print(f"[DAEMON] Killed daemon PID {pid}")
                cleanup_pid()
            except Exception as e:
                print(f"[DAEMON] Error killing PID {pid}: {e}")
                cleanup_pid()
        else:
            print("[DAEMON] No running daemon found (no PID file)")
        return

    if args.oneshot:
        log("One-shot mode")
        run_chained_phases()
    else:
        write_pid()
        try:
            daemon_loop()
        finally:
            cleanup_pid()


if __name__ == "__main__":
    main()
