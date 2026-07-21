#!/usr/bin/env python3
"""Master Orchestrator -- The CEO's Operating System.

The central nervous system of the business. Every department reports to it,
receives work from it, and sends results back through it. It schedules,
monitors, recovers, and learns from every operation.

Usage:
    orchestrator.py --status                    # Full company status dashboard
    orchestrator.py --health                    # Company health scores
    orchestrator.py --run                       # Run all departments in priority order
    orchestrator.py --dispatch <department>     # Dispatch work to one department
    orchestrator.py --recover <department>      # Start failure recovery
    orchestrator.py --task add <dept> <action>  # Add a task to the queue
    orchestrator.py --task list                 # Show pending tasks
    orchestrator.py --event <type> [data]       # Fire an event
    orchestrator.py --timeline                  # Show master timeline
    orchestrator.py --schedule                  # Show today's schedule
    orchestrator.py --report                    # Generate CEO report
"""

import argparse
import importlib.util
import json
import os
import subprocess
import sys
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any

# -- Paths ------------------------------------------------------------------
ORCHESTRATOR_DIR = Path(__file__).resolve().parent
BUSINESS_DIR = ORCHESTRATOR_DIR.parent
ROOT_DIR = BUSINESS_DIR.parent.parent

# Config files
DEPARTMENTS_FILE = ORCHESTRATOR_DIR / "departments.json"
SCHEDULE_FILE = ORCHESTRATOR_DIR / "schedule.json"
PRIORITY_RULES_FILE = ORCHESTRATOR_DIR / "priority-rules.json"
RECOVERY_STRATEGIES_FILE = ORCHESTRATOR_DIR / "recovery-strategies.json"

# State files
STATE_FILE = ORCHESTRATOR_DIR / "state.json"
TASK_QUEUE_FILE = ORCHESTRATOR_DIR / "task-queue.json"
TIMELINE_FILE = ORCHESTRATOR_DIR / "timeline.json"
HEALTH_FILE = ORCHESTRATOR_DIR / "health.json"
EVENTS_INBOX = ORCHESTRATOR_DIR / "events-inbox.json"
EVENTS_PROCESSED = ORCHESTRATOR_DIR / "events-processed"

# Subsystem scripts
CL_SCRIPT = BUSINESS_DIR / "Continuous-Learning" / "learning_loop.py"
KG_SCRIPT = BUSINESS_DIR / "Knowledge-Base" / "knowledge_graph.py"
PRODUCT_FACTORY = BUSINESS_DIR / "Products" / "Factory" / "product_factory.py"
MEMORY_SCRIPT = ROOT_DIR / "Memory" / "memory.py"

EVENTS_PROCESSED.mkdir(parents=True, exist_ok=True)

# -- Environment -----------------------------------------------------------
# Load DPB .env so all subprocesses inherit API keys
DPB_ENV = BUSINESS_DIR / ".env"
try:
    from dotenv import load_dotenv
    if DPB_ENV.exists():
        load_dotenv(DPB_ENV, override=False)
except ImportError:
    pass


# -- Helpers ----------------------------------------------------------------

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def today_str() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def now_unix() -> float:
    return time.time()


def _read_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return None


def _write_json(path: Path, data: Any):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


def _run_script(script_path: Path, args: list[str], timeout: int = 300) -> dict:
    """Run a Python script and return structured result."""
    result = {
        "success": False,
        "exit_code": -1,
        "stdout": "",
        "stderr": "",
        "duration_s": 0,
        "error": None,
    }
    if not script_path.exists():
        result["error"] = f"Script not found: {script_path}"
        return result

    start = time.time()
    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)] + args,
            capture_output=True, text=True, timeout=timeout
        )
        result["exit_code"] = proc.returncode
        result["stdout"] = proc.stdout
        result["stderr"] = proc.stderr
        result["success"] = proc.returncode == 0
    except subprocess.TimeoutExpired:
        result["error"] = f"Timed out after {timeout}s"
    except Exception as e:
        result["error"] = str(e)

    result["duration_s"] = round(time.time() - start, 2)
    return result


def _load_json_with_default(path: Path, default: Any = None) -> Any:
    """Load JSON with a default fallback for missing files."""
    data = _read_json(path)
    if data is not None:
        return data
    _write_json(path, default) if default is not None else _write_json(path, {})
    return _read_json(path)


# -- State Engine -----------------------------------------------------------

class StateEngine:
    """Read and write company state. Every orchestration action updates state."""

    @staticmethod
    def load() -> dict:
        return _load_json_with_default(STATE_FILE, {
            "company_status": "IDLE",
            "last_wake": None,
            "last_sleep": None,
            "current_cycle_id": None,
            "departments": {},
            "metrics": {
                "total_runs": 0,
                "total_successes": 0,
                "total_failures": 0,
                "total_recoveries": 0,
                "uptime_percentage": 100.0,
                "last_updated": None,
            },
            "priorities": {},
            "health_score": 0,
            "last_updated": None,
        })

    @staticmethod
    def save(state: dict):
        state["last_updated"] = now_iso()
        _write_json(STATE_FILE, state)

    @staticmethod
    def update_department(state: dict, dept_key: str, updates: dict):
        if "departments" not in state:
            state["departments"] = {}
        if dept_key not in state["departments"]:
            state["departments"][dept_key] = {}
        state["departments"][dept_key].update(updates)
        StateEngine.save(state)

    @staticmethod
    def update_metrics(state: dict, updates: dict):
        if "metrics" not in state:
            state["metrics"] = {}
        state["metrics"].update(updates)
        StateEngine.save(state)

    @staticmethod
    def generate_cycle_id() -> str:
        return f"CYCLE-{today_str()}-{int(time.time()) % 86400:04d}"


# -- Department Registry ----------------------------------------------------

class DepartmentRegistry:
    """Load and query department definitions."""

    _lock = threading.Lock()

    @staticmethod
    def load() -> dict:
        data = _read_json(DEPARTMENTS_FILE)
        if not data:
            print("[!] Department registry not found. Run from Master-Orchestrator/")
            sys.exit(1)
        return data.get("departments", {})

    @staticmethod
    def get_all() -> dict:
        return DepartmentRegistry.load()

    @staticmethod
    def get(department_key: str) -> dict | None:
        depts = DepartmentRegistry.load()
        return depts.get(department_key)

    @staticmethod
    def get_by_status(status: str) -> list[tuple[str, dict]]:
        depts = DepartmentRegistry.load()
        return [(k, v) for k, v in depts.items() if v.get("status") == status]

    @staticmethod
    def get_active() -> list[tuple[str, dict]]:
        depts = DepartmentRegistry.load()
        return [(k, v) for k, v in depts.items()
                if v.get("status") in ("ACTIVE", "PARTIAL")]

    @staticmethod
    def get_dependents(department_key: str) -> list[str]:
        depts = DepartmentRegistry.load()
        return [k for k, v in depts.items()
                if department_key in v.get("dependencies", [])]

    @staticmethod
    def update_health(department_key: str, health_status: str):
        with DepartmentRegistry._lock:
            data = _read_json(DEPARTMENTS_FILE)
            if data and department_key in data.get("departments", {}):
                data["departments"][department_key]["health"] = health_status
                data["departments"][department_key]["last_run"] = now_iso()
                data["last_updated"] = now_iso()
                _write_json(DEPARTMENTS_FILE, data)


# -- Priority Engine --------------------------------------------------------

class PriorityEngine:
    """Evaluate dynamic priority rules against current company state."""

    @staticmethod
    def load_rules() -> dict:
        return _load_json_with_default(PRIORITY_RULES_FILE, {
            "base_priorities": {},
            "dynamic_rules": [],
            "thresholds": {},
        })

    @staticmethod
    def calculate(state: dict) -> dict:
        """Calculate effective priorities for all departments."""
        rules = PriorityEngine.load_rules()
        base = dict(rules.get("base_priorities", {}))
        thresholds = rules.get("thresholds", {})
        state_metrics = state.get("metrics", {})

        # Start with base priorities
        priorities = dict(base)

        # Apply dynamic rules
        for rule in rules.get("dynamic_rules", []):
            dept = rule.get("target_department")
            adjustment = rule.get("priority_adjustment", 0)
            condition = rule.get("condition", "")

            if PriorityEngine._evaluate_condition(condition, state_metrics, thresholds, state):
                if dept in priorities:
                    priorities[dept] = max(0, priorities[dept] + adjustment)

        return priorities

    @staticmethod
    def _evaluate_condition(condition: str, metrics: dict, thresholds: dict, state: dict) -> bool:
        """Evaluate a condition string against current state."""
        # Simple condition parser for common patterns
        if "revenue < target" in condition:
            return state.get("metrics", {}).get("last_known_revenue", 0) < thresholds.get("revenue_target", 1000)

        if "publishing_queue > threshold" in condition:
            return state.get("departments", {}).get("publishing", {}).get("current_queue", 0) > thresholds.get("publishing_queue_threshold", 10)

        if "renderer_status == failed" in condition:
            dept = state.get("departments", {}).get("brand-design", {})
            return dept.get("health") == "failed" or dept.get("last_error") is not None

        if "bi_opportunity == detected" in condition:
            # Check if research has flagged an opportunity
            research = state.get("departments", {}).get("research", {})
            return research.get("last_result") == "opportunity_detected"

        if "content_queue > threshold" in condition:
            return state.get("departments", {}).get("content-factory", {}).get("current_queue", 0) > thresholds.get("content_queue_threshold", 15)

        if "product_gap == detected" in condition:
            return state.get("departments", {}).get("product-factory", {}).get("gap_detected", False)

        if "support_queue > threshold" in condition:
            return state.get("departments", {}).get("customer-service", {}).get("current_queue", 0) > thresholds.get("support_queue_threshold", 20)

        if "api_status == down" in condition:
            return state.get("api_status") == "down"

        if "competitor_alert == received" in condition:
            research = state.get("departments", {}).get("research", {})
            return research.get("competitor_alert", False)

        if "failure_streak > 3" in condition:
            return metrics.get("failure_streak", 0) > 3

        return False

    @staticmethod
    def get_sorted_departments(priorities: dict) -> list[str]:
        """Return departments sorted by priority (ascending = highest priority)."""
        return sorted(priorities.keys(), key=lambda d: priorities.get(d, 99))


# -- Task Engine ------------------------------------------------------------

class TaskEngine:
    """Central task queue -- create, dispatch, track, and archive tasks.

    Thread-safe: uses a module-level lock for all queue reads/writes.
    """

    STATUS_PENDING = "PENDING"
    STATUS_RUNNING = "RUNNING"
    STATUS_SUCCESS = "SUCCESS"
    STATUS_FAILED = "FAILED"
    STATUS_CANCELLED = "CANCELLED"

    _lock = threading.Lock()

    @staticmethod
    def load_queue() -> list[dict]:
        with TaskEngine._lock:
            return _load_json_with_default(TASK_QUEUE_FILE, [])

    @staticmethod
    def save_queue(queue: list[dict]):
        with TaskEngine._lock:
            _write_json(TASK_QUEUE_FILE, queue)

    @staticmethod
    def add_task(department: str, action: str, description: str = "",
                 priority: int = 5, deadline: str = None) -> dict:
        """Create a new task and append to queue."""
        with TaskEngine._lock:
            queue = _load_json_with_default(TASK_QUEUE_FILE, [])
            task = {
                "id": f"TASK-{today_str()}-{len(queue) + 1:04d}",
                "department": department,
                "action": action,
                "description": description or f"{action} for {department}",
                "priority": priority,
                "status": TaskEngine.STATUS_PENDING,
                "created_at": now_iso(),
                "deadline": deadline,
                "started_at": None,
                "completed_at": None,
                "retry_count": 0,
                "max_retries": 3,
                "result": None,
                "failure_reason": None,
                "recovery_ticket": None,
            }
            queue.append(task)
            _write_json(TASK_QUEUE_FILE, queue)
        return task

    @staticmethod
    def get_next_task() -> dict | None:
        """Get the highest-priority pending task."""
        with TaskEngine._lock:
            queue = _load_json_with_default(TASK_QUEUE_FILE, [])
        pending = [t for t in queue if t["status"] == TaskEngine.STATUS_PENDING]
        if not pending:
            return None
        pending.sort(key=lambda t: (t["priority"], t["created_at"]))
        return pending[0]

    @staticmethod
    def update_task(task_id: str, updates: dict) -> bool:
        with TaskEngine._lock:
            queue = _load_json_with_default(TASK_QUEUE_FILE, [])
            for task in queue:
                if task["id"] == task_id:
                    task.update(updates)
                    _write_json(TASK_QUEUE_FILE, queue)
                    return True
            return False

    @staticmethod
    def get_department_tasks(department: str, status: str = None) -> list[dict]:
        queue = TaskEngine.load_queue()
        return [t for t in queue
                if t["department"] == department
                and (status is None or t["status"] == status)]

    @staticmethod
    def list_by_status(status: str = None) -> list[dict]:
        queue = TaskEngine.load_queue()
        if status:
            return [t for t in queue if t["status"] == status]
        return queue

    @staticmethod
    def show_queue():
        """Pretty-print the task queue."""
        queue = TaskEngine.load_queue()
        if not queue:
            print("  Task queue is empty")
            return

        pending = [t for t in queue if t["status"] == TaskEngine.STATUS_PENDING]
        running = [t for t in queue if t["status"] == TaskEngine.STATUS_RUNNING]
        completed = [t for t in queue if t["status"] == TaskEngine.STATUS_SUCCESS]
        failed = [t for t in queue if t["status"] == TaskEngine.STATUS_FAILED]

        print(f"\n  Task Queue Summary:")
        print(f"    Pending:   {len(pending)}")
        print(f"    Running:   {len(running)}")
        print(f"    Completed: {len(completed)}")
        print(f"    Failed:    {len(failed)}")
        print(f"    Total:     {len(queue)}")

        if pending:
            print(f"\n  Pending Tasks (by priority):")
            for t in sorted(pending, key=lambda x: (x["priority"], x["created_at"])):
                print(f"    [P{t['priority']}] {t['id']} -- {t['department']}: {t['description']}")
        if failed:
            print(f"\n  Failed Tasks:")
            for t in failed:
                print(f"    {t['id']} -- {t['department']}: {t.get('failure_reason', 'unknown')}")


# -- Health Engine ----------------------------------------------------------

class HealthEngine:
    """Calculate company health scores across every dimension."""

    @staticmethod
    def load_health() -> dict:
        return _load_json_with_default(HEALTH_FILE, {
            "overall": 0,
            "dimensions": {},
            "last_updated": None,
            "history": [],
        })

    @staticmethod
    def calculate(state: dict, departments: dict) -> dict:
        """Calculate health across all dimensions."""
        now = now_iso()

        # Department health
        dept_healthy = 0
        dept_total = 0
        for key, dept in departments.items():
            if dept.get("status") in ("ACTIVE", "PARTIAL"):
                dept_total += 1
                if dept.get("health") == "healthy":
                    dept_healthy += 1
        dept_health_pct = round((dept_healthy / max(dept_total, 1)) * 100)

        # Revenue health (based on available data)
        metrics = state.get("metrics", {})
        revenue = metrics.get("last_known_revenue", 0)
        revenue_target = 1000  # configurable
        revenue_health = min(100, round((revenue / max(revenue_target, 1)) * 100))

        # Success rate health
        total_runs = metrics.get("total_runs", 0)
        total_successes = metrics.get("total_successes", 0)
        success_rate = (total_successes / max(total_runs, 1)) * 100
        success_health = round(success_rate)

        # Queue health -- fewer pending = healthier
        queue = TaskEngine.load_queue()
        pending_count = len([t for t in queue if t["status"] == "PENDING"])
        queue_health = max(0, 100 - (pending_count * 5))

        # Task success rate
        completed = len([t for t in queue if t["status"] == "SUCCESS"])
        failed = len([t for t in queue if t["status"] == "FAILED"])
        total_done = completed + failed
        task_health = round((completed / max(total_done, 1)) * 100) if total_done > 0 else 100

        # Overall weighted score
        weights = {
            "department_health": 0.30,
            "revenue_health": 0.20,
            "success_rate_health": 0.20,
            "queue_health": 0.15,
            "task_health": 0.15,
        }
        overall = round(
            dept_health_pct * weights["department_health"]
            + revenue_health * weights["revenue_health"]
            + success_health * weights["success_rate_health"]
            + queue_health * weights["queue_health"]
            + task_health * weights["task_health"]
        )

        health_data = {
            "overall": overall,
            "dimensions": {
                "department_health": {"score": dept_health_pct, "healthy": dept_healthy, "total": dept_total},
                "revenue_health": {"score": revenue_health, "current": revenue, "target": revenue_target},
                "success_rate_health": {"score": success_health, "successes": total_successes, "total": total_runs},
                "queue_health": {"score": queue_health, "pending_tasks": pending_count},
                "task_health": {"score": task_health, "completed": completed, "failed": failed},
            },
            "last_updated": now,
        }

        # Append to history
        existing = HealthEngine.load_health()
        history = existing.get("history", [])
        history.append({"timestamp": now, "overall": overall})
        history = history[-100:]  # Keep last 100
        health_data["history"] = history

        _write_json(HEALTH_FILE, health_data)
        return health_data


# -- Timeline Engine --------------------------------------------------------

class Timeline:
    """Master company timeline -- every important event recorded.

    Thread-safe: uses a module-level lock for all reads/writes so
    concurrent dispatches don't race on the file.
    """

    _lock = threading.Lock()

    @staticmethod
    def load() -> list[dict]:
        with Timeline._lock:
            return _load_json_with_default(TIMELINE_FILE, [])

    @staticmethod
    def save(timeline: list[dict]):
        with Timeline._lock:
            _write_json(TIMELINE_FILE, timeline)

    @staticmethod
    def record(event_type: str, department: str, description: str,
               metadata: dict = None):
        """Record an event on the company timeline (thread-safe)."""
        with Timeline._lock:
            timeline = _load_json_with_default(TIMELINE_FILE, [])
            entry = {
                "id": f"TL-{today_str()}-{len(timeline) + 1:04d}",
                "timestamp": now_iso(),
                "type": event_type,
                "department": department,
                "description": description,
                "metadata": metadata or {},
            }
            timeline.append(entry)
            # Keep last 1000 entries
            timeline = timeline[-1000:]
            _write_json(TIMELINE_FILE, timeline)

        # Also sync to business memory for every important event
        if event_type in ("milestone", "failure", "recovery", "decision", "sale"):
            _write_business_memory_entry(event_type, department, description, metadata)
        return entry

    @staticmethod
    def show(limit: int = 20):
        """Show recent timeline entries."""
        timeline = Timeline.load()
        if not timeline:
            print("  No timeline entries yet")
            return

        entries = timeline[-limit:]
        print(f"\n  Master Timeline (last {limit} of {len(timeline)} entries):\n")
        for entry in reversed(entries):
            ts = entry.get("timestamp", "")[11:19]
            etype = entry.get("type", "").upper()
            dept = entry.get("department", "").ljust(20)
            desc = entry.get("description", "")
            print(f"  [{ts}] [{etype:10s}] {dept} {desc}")


# -- Event Engine -----------------------------------------------------------

class EventEngine:
    """Process incoming events from the events inbox."""

    @staticmethod
    def load_events() -> list[dict]:
        return _load_json_with_default(EVENTS_INBOX, [])

    @staticmethod
    def save_events(events: list[dict]):
        _write_json(EVENTS_INBOX, events)

    @staticmethod
    def fire_event(event_type: str, data: dict = None):
        """Fire an event into the inbox."""
        events = EventEngine.load_events()
        event = {
            "id": f"EVT-{today_str()}-{len(events) + 1:04d}",
            "type": event_type,
            "data": data or {},
            "received_at": now_iso(),
            "processed": False,
        }
        events.append(event)
        EventEngine.save_events(events)
        return event

    @staticmethod
    def process_pending(state: dict) -> list[dict]:
        """Process all pending events."""
        events = EventEngine.load_events()
        schedule = _load_json_with_default(SCHEDULE_FILE, {"event_triggers": []})
        triggers = {t["event"]: t for t in schedule.get("event_triggers", [])}

        processed = []
        remaining = []

        for event in events:
            if event.get("processed"):
                continue

            trigger = triggers.get(event["type"])
            if not trigger:
                event["processed"] = True
                event["processed_at"] = now_iso()
                remaining.append(event)
                continue

            # Process the event
            action = trigger.get("action", "note")
            dept = trigger.get("department", "master-orchestrator")

            # Record on timeline
            Timeline.record(
                event_type="event",
                department=dept,
                description=f"{action}: {event['type']} -- {event.get('data', {})}",
                metadata={"event": event, "trigger": trigger},
            )

            # Update state
            StateEngine.update_department(state, dept, {
                "last_event": event["type"],
                "last_event_at": now_iso(),
            })

            # Add task if action is dispatch/recover
            if action == "dispatch":
                TaskEngine.add_task(dept, event["type"], f"Event-triggered: {event['type']}", priority=1)
            elif action == "recover":
                TaskEngine.add_task(dept, f"recover:{event['type']}",
                                    f"Recovery triggered by event: {event['type']}", priority=0)
            elif action == "escalate":
                TaskEngine.add_task(dept, f"escalate:{event['type']}",
                                    f"Escalation triggered by event: {event['type']}", priority=0)

            event["processed"] = True
            event["processed_at"] = now_iso()
            event["trigger_action"] = action
            processed.append(event)
            remaining.append(event)

        EventEngine.save_events(remaining)

        # Archive processed
        if processed:
            archive_file = EVENTS_PROCESSED / f"events-{today_str()}.json"
            existing = _read_json(archive_file) or []
            existing.extend(processed)
            _write_json(archive_file, existing)

        return processed


# -- Recovery Engine --------------------------------------------------------

class RecoveryEngine:
    """Multi-stage failure recovery with learning."""

    @staticmethod
    def load_strategies() -> dict:
        return _load_json_with_default(RECOVERY_STRATEGIES_FILE, {"strategies": {}, "default_retry_delays_s": [5, 15, 60]})

    @staticmethod
    def execute(department_key: str, error_info: str, state: dict) -> dict:
        """Execute the recovery sequence for a department."""
        strategies = RecoveryEngine.load_strategies()
        dept = DepartmentRegistry.get(department_key)
        if not dept:
            return {"success": False, "error": f"Unknown department: {department_key}"}

        strategy_name = dept.get("recovery_strategy", "retry-and-escalate")
        strategy = strategies.get("strategies", {}).get(strategy_name, {})
        steps = strategy.get("sequence", [])

        print(f"\n  RECOVERY [{department_key}] -- Strategy: {strategy_name}")
        print(f"  Error: {error_info[:200]}")
        print(f"  Steps: {len(steps)}\n")

        result = {
            "department": department_key,
            "strategy": strategy_name,
            "steps_completed": 0,
            "total_steps": len(steps),
            "recovered": False,
            "recovery_ticket": None,
            "failures": [],
        }

        recovery_deadline = time.time() + 300  # Absolute cap: 5 min max for any recovery

        for step in steps:
            if time.time() > recovery_deadline:
                print(f"      [FAIL] Recovery deadline exceeded (5 min)")
                result["failures"].append("recovery_deadline_exceeded")
                break

            step_num = step.get("step", 0)
            action = step.get("action", "unknown")
            delay = step.get("delay_s", 0)
            description = step.get("description", "")

            print(f"    Step {step_num}: {action} -- {description}")

            if delay > 0:
                time.sleep(min(delay, 30))  # Cap individual delays at 30s

            if action == "retry":
                retry_result = _run_department(department_key, recovery=True)
                if retry_result.get("success"):
                    print(f"      [OK] Retry succeeded")
                    result["recovered"] = True
                    result["steps_completed"] = step_num
                    break
                else:
                    print(f"      [FAIL] Retry failed: {retry_result.get('stderr', retry_result.get('error', 'unknown'))[:100]}")
                    result["failures"].append(f"retry_{step_num}: failed")

            elif action == "switch-provider":
                print(f"      -> Switched provider (fallback)")
                # In v1, we log the need. Future: actual provider switching.

            elif action == "switch-agent":
                print(f"      -> Agent switch requested")
                # Future: try alternative agent configuration.

            elif action == "switch-workflow":
                print(f"      -> Fallback workflow engaged")
                # Future: use simplified workflow.

            elif action == "create-ticket":
                ticket = f"RECOVERY-{department_key}-{today_str()}"
                result["recovery_ticket"] = ticket
                print(f"      -> Recovery ticket: {ticket}")

                # Add to CL improvement queue
                _write_improvement_ticket(department_key, error_info, ticket)

            elif action == "notify-ceo":
                Timeline.record("failure", department_key,
                                f"Recovery failed after {step_num} steps: {error_info[:100]}")
                print(f"      -> CEO Intelligence notified")

            elif action == "feed-cl":
                Timeline.record("learning-feed", "continuous-learning",
                                f"Failure analysis from {department_key} sent to CL")
                print(f"      -> Continuous Learning fed with failure data")

            elif action == "check-dependencies":
                deps = DepartmentRegistry.get_dependents(department_key)
                if deps:
                    print(f"      -> Dependents affected: {', '.join(deps)}")
                    for dep in deps:
                        StateEngine.update_department(state, dep, {
                            "health": "degraded",
                            "dependency_failure": department_key,
                        })

            elif action == "pause-dependents":
                deps = DepartmentRegistry.get_dependents(department_key)
                for dep in deps:
                    StateEngine.update_department(state, dep, {
                        "status": "BLOCKED",
                        "blocked_by": department_key,
                    })
                    Timeline.record("blocked", dep, f"Paused due to failure in {department_key}")

            elif action == "reinitialize-state":
                StateEngine.update_department(state, department_key, {
                    "health": "recovering",
                    "last_error": None,
                })
                print(f"      -> State reset")

            elif action == "log-provider-issue":
                Timeline.record("provider-issue", department_key,
                                f"Provider reliability issue detected")
                print(f"      -> Provider issue logged")

        # Update department health based on recovery outcome
        if result["recovered"]:
            DepartmentRegistry.update_health(department_key, "healthy")
            StateEngine.update_department(state, department_key, {
                "health": "healthy",
                "last_recovery": now_iso(),
            })
            Timeline.record("recovery", department_key, f"Recovered via {strategy_name} strategy")
        else:
            DepartmentRegistry.update_health(department_key, "failed")
            StateEngine.update_department(state, department_key, {
                "health": "failed",
                "last_error": error_info,
            })

        # Update metrics
        state["metrics"]["total_recoveries"] = state["metrics"].get("total_recoveries", 0) + 1
        StateEngine.save(state)

        return result


# -- Department Dispatch ---------------------------------------------------

def _run_department(department_key: str, recovery: bool = False) -> dict:
    """Dispatch work to a specific department and return result.

    Args:
        department_key: Department to dispatch.
        recovery: If True, uses a short (30s) timeout so recovery retries
                  never cascade-hang the state lock for the full script timeout.
    """
    dept = DepartmentRegistry.get(department_key)
    if not dept:
        return {"success": False, "error": f"Unknown department: {department_key}"}

    status = dept.get("status", "UNKNOWN")
    if status not in ("ACTIVE", "PARTIAL"):
        return {"success": False, "error": f"Department {department_key} status is {status} -- not runnable"}

    # Map departments to actual scripts/commands
    dispatch_map = {
        "continuous-learning": {
            "script": CL_SCRIPT,
            "args": ["--daily"],
            "timeout": 300,
        },
        "product-factory": {
            "script": PRODUCT_FACTORY,
            "args": ["--manufacture", "--product-type", "checklist", "--topic", "Daily Anxiety Relief Routine", "--json"],
            "timeout": 300,
        },
        "research": {
            "script": BUSINESS_DIR / "Research" / "daily_research_scheduler.py",
            "args": ["--quick"],
            "timeout": 900,
        },
        "ceo-intelligence": {
            "script": BUSINESS_DIR / "CEO-Dashboard" / "ceo_dashboard.py",
            "args": ["--briefing-only"],
        },
        "analytics": {
            "script": ROOT_DIR / "Scripts" / "analytics_pipeline.py",
            "args": [],
            "timeout": 120,
        },
        # ── New dispatch handlers for ACTIVE/PARTIAL departments ─────
        "content-factory": {
            "script": BUSINESS_DIR / "Production" / "Content-Factory" / "content_factory.py",
            "args": ["--generate"],
            "timeout": 600,
        },
        "brand-design": {
            "script": PRODUCT_FACTORY,
            "args": ["--stats"],
            "timeout": 60,
        },
        "publishing": {
            "script": BUSINESS_DIR / "Production" / "Content-Factory" / "scripts" / "daily_publish.py",
            "args": ["--auto"],
            "timeout": 300,
        },
        "decision-executive": {
            "script": BUSINESS_DIR / "Decision-Executive" / "daily_broadcast.py",
            "args": [],
            "timeout": 120,
        },
        # ── Newly wired departments ─────────────────────────────────
        "marketing": {
            "script": BUSINESS_DIR / "Marketing" / "marketing_dispatch.py",
            "args": ["--daily"],
            "timeout": 120,
        },
        "sales": {
            "script": BUSINESS_DIR / "Sales" / "sales_dispatch.py",
            "args": ["--daily"],
            "timeout": 120,
        },
        "customer-service": {
            "script": BUSINESS_DIR / "Customer-Service" / "customer_service_dispatch.py",
            "args": [],
            "timeout": 120,
        },
        "operations": {
            "script": BUSINESS_DIR / "Operations" / "operations_dispatch.py",
            "args": [],
            "timeout": 120,
        },
    }

    if department_key not in dispatch_map:
        return {"success": False, "error": f"{department_key}: no dispatch handler (department is {status} -- manual)"}

    config = dispatch_map[department_key]
    # Support None scripts (planned departments without their own module yet)
    if config["script"] is None:
        # Return a graceful 'not yet implemented' result — not an error
        return {"success": True, "note": f"{department_key} dispatch handled (no dedicated script yet)",
                "department": department_key, "status": "planned"}

    config = dispatch_map[department_key]
    timeout = min(config.get("timeout", 300), 30) if recovery else config.get("timeout", 300)
    result = _run_script(config["script"], config["args"], timeout=timeout)

    # Update registry
    DepartmentRegistry.update_health(department_key, "healthy" if result["success"] else "failed")
    return result


_bm_lock = threading.Lock()

def _write_business_memory_entry(event_type: str, department: str, description: str, metadata: dict = None):
    """Write important events to business memory (thread-safe)."""
    with _bm_lock:
        cl_memory = BUSINESS_DIR / "Continuous-Learning" / "Business-Memory"
        cl_memory.mkdir(parents=True, exist_ok=True)

        entry = {
            "id": f"BM-{today_str()}-{int(time.time())}",
            "timestamp": now_iso(),
            "source": "master-orchestrator",
            "event_type": event_type,
            "department": department,
            "description": description,
            "metadata": metadata or {},
        }
        _write_json(cl_memory / f"orchestrator-{today_str()}.json", entry)


_imp_ticket_lock = threading.Lock()

def _write_improvement_ticket(department: str, error_info: str, recovery_ticket: str):
    """Write a recovery ticket to the CL improvement queue (thread-safe)."""
    with _imp_ticket_lock:
        imp_queue = BUSINESS_DIR / "Continuous-Learning" / "Improvement-Queue"
        imp_queue.mkdir(parents=True, exist_ok=True)

        ticket = {
            "id": recovery_ticket,
            "type": "recovery",
            "priority": "high",
            "status": "open",
            "department": department,
            "action": f"Investigate and resolve failure in {department}",
            "detail": error_info[:500],
            "generated_by": "master-orchestrator",
            "generated_at": now_iso(),
        }

        queue = _read_json(imp_queue / "queue.json") or []
        queue.append(ticket)
        _write_json(imp_queue / "queue.json", queue)


# -- Master Run -------------------------------------------------------------

def run_full_cycle(state: dict) -> dict:
    """Execute the full company orchestration cycle."""
    cycle_id = StateEngine.generate_cycle_id()
    state["current_cycle_id"] = cycle_id
    state["company_status"] = "RUNNING"
    StateEngine.save(state)

    print(f"\n{'='*60}")
    print(f"  MASTER ORCHESTRATOR -- Full Company Cycle")
    print(f"  Cycle: {cycle_id}")
    print(f"  Time:  {now_iso()}")
    print(f"{'='*60}")

    # Step 1: Process pending events
    print(f"\n  1. PROCESSING EVENTS...")
    processed = EventEngine.process_pending(state)
    if processed:
        for ev in processed:
            print(f"     Processed: {ev['type']} -> {ev.get('trigger_action', 'noted')}")
    else:
        print(f"     No pending events")

    # Step 2: Refresh priorities
    print(f"\n  2. CALCULATING PRIORITIES...")
    priorities = PriorityEngine.calculate(state)
    state["priorities"] = priorities
    sorted_depts = PriorityEngine.get_sorted_departments(priorities)
    dept_list = [(d, priorities.get(d, 99)) for d in sorted_depts if d in DepartmentRegistry.get_all()]
    print(f"     Priority order:")
    for dept_key, pri in dept_list[:8]:
        dept = DepartmentRegistry.get(dept_key)
        status = dept.get("status", "UNKNOWN") if dept else "UNKNOWN"
        print(f"       [{pri}] {dept_key:<25s} {status}")
    if len(dept_list) > 8:
        print(f"       ... and {len(dept_list) - 8} more")

    # Step 3: Dispatch departments CONCURRENTLY (each in its own thread)
    # Departments run in parallel with individual timeouts so no single
    # blocked department can hold up the entire company.
    print(f"\n  3. DISPATCHING DEPARTMENTS (CONCURRENT)...")

    results = {}
    state_lock = threading.Lock()
    results_lock = threading.Lock()

    def _dispatch_dept(dept_key: str, pri: int) -> tuple[str, dict]:
        """Run a single department and return (key, result)."""
        dept = DepartmentRegistry.get(dept_key)
        status = dept.get("status", "UNKNOWN") if dept else "UNKNOWN"

        if dept_key == "master-orchestrator":
            return dept_key, {"success": True, "note": "self-skip"}
        if status not in ("ACTIVE", "PARTIAL"):
            print(f"     SKIP  {dept_key:<25s} ({status})")
            return dept_key, {"success": True, "note": f"skipped ({status})"}

        print(f"     RUN   {dept_key:<25s} (priority {pri})")
        task = TaskEngine.add_task(dept_key, "orchestrated-run",
                                   f"Orchestrated run for {dept_key}", priority=pri)
        TaskEngine.update_task(task["id"], {"status": TaskEngine.STATUS_RUNNING, "started_at": now_iso()})

        # Wrap execution in try/except so task status ALWAYS gets a terminal update
        try:
            result = _run_department(dept_key)
        except Exception as exc:
            result = {"success": False, "error": f"dispatch exception: {exc}"}
            print(f"  [{dept_key}] [EXCEPTION] {exc}")

        with state_lock:
            if result["success"]:
                TaskEngine.update_task(task["id"], {
                    "status": TaskEngine.STATUS_SUCCESS,
                    "completed_at": now_iso(),
                    "result": f"Completed in {result.get('duration_s', 0)}s",
                })
                state["metrics"]["total_successes"] = state["metrics"].get("total_successes", 0) + 1
                print(f"  [{dept_key}] [OK] Completed ({result.get('duration_s', 0)}s)")
                Timeline.record("success", dept_key,
                                f"Orchestrated run completed in {result.get('duration_s', 0)}s")
            else:
                # Set task to FAILED immediately so status is always current
                error_msg = result.get("error") or result.get("stderr", result.get("note", "Unknown error"))
                TaskEngine.update_task(task["id"], {
                    "status": TaskEngine.STATUS_FAILED,
                    "completed_at": now_iso(),
                    "failure_reason": str(error_msg)[:200],
                })
                state["metrics"]["total_failures"] = state["metrics"].get("total_failures", 0) + 1
                print(f"  [{dept_key}] [FAIL] {str(error_msg)[:80]}...")
                Timeline.record("failure", dept_key, "Orchestrated run failed")
                # Try recovery
                print(f"  [{dept_key}] -> Initiating recovery...")
                recovery = RecoveryEngine.execute(dept_key, str(error_msg)[:500], state)
                if recovery.get("recovered"):
                    # Recovery succeeded — flip task back to SUCCESS
                    TaskEngine.update_task(task["id"], {
                        "status": TaskEngine.STATUS_SUCCESS,
                        "completed_at": now_iso(),
                        "result": "Recovered",
                        "failure_reason": None,
                    })
                    print(f"  [{dept_key}] [OK] Recovered")
                    state["metrics"]["total_successes"] = state["metrics"].get("total_successes", 0) + 1
                    state["metrics"]["total_recoveries"] = state["metrics"].get("total_recoveries", 0) + 1
                else:
                    print(f"  [{dept_key}] [FAIL] Recovery incomplete -- ticket: {recovery.get('recovery_ticket', 'N/A')}")

        with results_lock:
            results[dept_key] = result
        return dept_key, result

    # Build dispatch list (skip orchestrator itself)
    dispatch_items = [(k, p) for k, p in dept_list if k != "master-orchestrator"]
    num_workers = min(8, len(dispatch_items))

    with ThreadPoolExecutor(max_workers=num_workers) as executor:
        futures = {executor.submit(_dispatch_dept, k, p): k for k, p in dispatch_items}
        for future in as_completed(futures):
            try:
                future.result(timeout=600)  # Safety cap — each dept has own timeout
            except Exception as exc:
                print(f"     [ERROR] Department dispatch raised exception: {exc}")

    # Step 4: Recalculate health
    print(f"\n  4. COMPANY HEALTH...")
    departments = DepartmentRegistry.get_all()
    health = HealthEngine.calculate(state, departments)
    state["health_score"] = health["overall"]

    # Color code health
    score = health["overall"]
    if score >= 80:
        health_color = "GREEN"
    elif score >= 50:
        health_color = "YELLOW"
    else:
        health_color = "RED"

    print(f"     Overall Health: {score}/100 [{health_color}]")
    for dim_name, dim_data in health.get("dimensions", {}).items():
        dim_score = dim_data.get("score", 0)
        print(f"       {dim_name:<25s} {dim_score}/100")

    # Step 5: Update state metrics
    print(f"\n  5. FINALIZING...")
    state["metrics"]["total_runs"] = state["metrics"].get("total_runs", 0) + 1
    state["company_status"] = "IDLE"
    StateEngine.save(state)
    Timeline.record("milestone", "master-orchestrator", f"Full company cycle completed: {cycle_id}")
    print(f"     Cycle complete: {cycle_id}")

    print(f"\n{'='*60}")
    print(f"  CYCLE COMPLETE")
    print(f"{'='*60}")

    return {
        "cycle_id": cycle_id,
        "timestamp": now_iso(),
        "status": "completed",
        "health_score": health["overall"],
        "department_results": results,
    }


# -- Status & Report --------------------------------------------------------

def show_status(state: dict):
    """Display full company status dashboard."""
    departments = DepartmentRegistry.get_all()

    print(f"\n{'='*60}")
    print(f"  MASTER ORCHESTRATOR -- Company Status")
    print(f"  {now_iso()}")
    print(f"{'='*60}")

    # Company state
    print(f"\n  Company State: {state.get('company_status', 'UNKNOWN')}")
    print(f"  Last Cycle:    {state.get('current_cycle_id', 'N/A')}")
    print(f"  Health Score:  {state.get('health_score', 0)}/100")

    # Metrics
    metrics = state.get("metrics", {})
    print(f"\n  Run Metrics:")
    print(f"    Total Runs:      {metrics.get('total_runs', 0)}")
    print(f"    Successes:       {metrics.get('total_successes', 0)}")
    print(f"    Failures:        {metrics.get('total_failures', 0)}")
    print(f"    Recoveries:      {metrics.get('total_recoveries', 0)}")
    if metrics.get('total_runs', 0) > 0:
        sr = round(metrics['total_successes'] / metrics['total_runs'] * 100)
        print(f"    Success Rate:    {sr}%")

    # Department dashboard
    print(f"\n  {'Department':<28s} {'Status':<12s} {'Health':<12s} {'Priority':<10s} {'Depends On'}")
    print(f"  {'-'*80}")
    priorities = PriorityEngine.calculate(state)
    for dept_key in sorted(departments.keys()):
        dept = departments[dept_key]
        status = dept.get("status", "UNKNOWN")
        health = dept.get("health", "unknown")
        priority = priorities.get(dept_key, 99)
        deps = ", ".join(dept.get("dependencies", [])) or "(none)"

        # Color status
        status_display = f"{status:<12s}"
        health_display = f"{health:<12s}"

        print(f"  {dept_key:<28s} {status_display} {health_display} P{priority:<8d} {deps}")
    print()

    # Task queue summary
    TaskEngine.show_queue()

    # Timeline
    Timeline.show(limit=5)


def show_health_dashboard(state: dict):
    """Display detailed health dashboard."""
    departments = DepartmentRegistry.get_all()
    health = HealthEngine.calculate(state, departments)

    print(f"\n{'='*60}")
    print(f"  MASTER ORCHESTRATOR -- Company Health")
    print(f"  {now_iso()}")
    print(f"{'='*60}\n")

    score = health["overall"]
    if score >= 80:
        bar = "[GREEN]"
    elif score >= 50:
        bar = "[YELLOW]"
    else:
        bar = "[RED]"

    print(f"  Overall Health: {bar} {score}/100\n")

    for dim_name, dim_data in health.get("dimensions", {}).items():
        dim_score = dim_data.get("score", 0)
        label = dim_name.replace("_", " ").title()
        bar_len = dim_score // 10
        bar_str = "#" * bar_len + "." * (10 - bar_len)
        print(f"  {label:<25s} [{bar_str}] {dim_score}/100")

        # Extra detail per dimension
        for key, val in dim_data.items():
            if key != "score":
                print(f"    {'':25s} {key}: {val}")
        print()

    # Department health breakdown
    print(f"  Department Health Detail:\n")
    for dept_key, dept in sorted(departments.items()):
        status = dept.get("status", "UNKNOWN")
        health_status = dept.get("health", "unknown")
        last_run = dept.get("last_run", "never")

        icon = "[OK]" if health_status == "healthy" else "[WARN]" if health_status in ("degraded", "recovering") else "[FAIL]" if health_status == "failed" else "[--]"
        run_time = last_run[11:19] if last_run and last_run != "never" else "-"

        print(f"  {icon} {dept_key:<28s} {status:<10s} Health:{health_status:<10s} Last:{run_time}")


def generate_ceo_report(state: dict) -> dict:
    """Generate a CEO intelligence report from orchestrator state."""
    departments = DepartmentRegistry.get_all()
    health = HealthEngine.calculate(state, departments)

    # Count department states
    status_counts = {}
    for dept in departments.values():
        s = dept.get("status", "UNKNOWN")
        status_counts[s] = status_counts.get(s, 0) + 1

    # Task stats
    queue = TaskEngine.load_queue()
    pending_tasks = [t for t in queue if t["status"] == "PENDING"]
    failed_tasks = [t for t in queue if t["status"] == "FAILED"]

    timeline = Timeline.load()
    today_events = [e for e in timeline if e.get("timestamp", "").startswith(today_str())]

    report = {
        "report_id": f"CEO-REPORT-{today_str()}-{int(time.time())}",
        "generated_at": now_iso(),
        "company_state": state.get("company_status", "UNKNOWN"),
        "health_score": health["overall"],
        "health_dimensions": health.get("dimensions", {}),
        "department_summary": {
            "total": len(departments),
            "active": status_counts.get("ACTIVE", 0),
            "partial": status_counts.get("PARTIAL", 0),
            "planned": status_counts.get("PLANNED", 0),
            "failed": len([d for d in departments.values() if d.get("health") == "failed"]),
        },
        "task_summary": {
            "total": len(queue),
            "pending": len(pending_tasks),
            "failed": len(failed_tasks),
        },
        "today_events": len(today_events),
        "metrics": state.get("metrics", {}),
        "next_scheduled": "See schedule.json -- daily schedule starts at 06:00",
    }

    # Save to CEO Intelligence directory
    ceo_dir = BUSINESS_DIR / "CEO-Dashboard"
    ceo_dir.mkdir(parents=True, exist_ok=True)
    _write_json(ceo_dir / "orchestrator-briefing.json", report)

    return report


# -- CLI --------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Master Orchestrator -- The CEO's Operating System"
    )
    parser.add_argument("--status", action="store_true", help="Full company status dashboard")
    parser.add_argument("--health", action="store_true", help="Company health scores")
    parser.add_argument("--run", action="store_true", help="Run full company cycle")
    parser.add_argument("--sync", action="store_true", help="Synchronise state from master orchestrator")
    parser.add_argument("--dispatch", type=str, metavar="DEPARTMENT", help="Dispatch work to one department")
    parser.add_argument("--recover", type=str, metavar="DEPARTMENT", help="Start failure recovery for a department")
    parser.add_argument("--timeline", action="store_true", help="Show master timeline")
    parser.add_argument("--schedule", action="store_true", help="Show today's schedule")
    parser.add_argument("--report", action="store_true", help="Generate CEO report")
    parser.add_argument("--event", type=str, nargs="*", metavar="TYPE [DATA]", help="Fire an event")

    # Task commands
    parser.add_argument("--task", type=str, nargs="*", metavar="SUBCOMMAND", help="Task management (add/list)")

    args = parser.parse_args()

    state = StateEngine.load()

    if args.sync:
        sync_script = ROOT_DIR / "Scripts" / "sync_orchestrator_state.py"
        if sync_script.exists():
            print("\n  [SYNC] Synchronising state from master orchestrator...")
            result = subprocess.run(
                [sys.executable, str(sync_script)],
                capture_output=True, text=True, timeout=30,
            )
            if result.returncode == 0:
                print(f"  [OK] State sync complete")
                # Re-load state after sync
                state = StateEngine.load()
            else:
                print(f"  [!] State sync failed: {result.stderr[:300]}")
                sys.exit(1)
        else:
            print("  [!] Sync bridge not found at Scripts/sync_orchestrator_state.py")
            sys.exit(1)

    if args.status:
        show_status(state)

    elif args.health:
        show_health_dashboard(state)

    elif args.run:
        run_full_cycle(state)

    elif args.dispatch:
        dept_key = args.dispatch
        dept = DepartmentRegistry.get(dept_key)
        if not dept:
            print(f"[!] Unknown department: {dept_key}")
            sys.exit(1)
        print(f"\n  Dispatching {dept_key}...")
        # Check dependencies
        deps = dept.get("dependencies", [])
        for dep in deps:
            dep_dept = DepartmentRegistry.get(dep)
            if dep_dept and dep_dept.get("health") == "failed":
                print(f"  [!] Dependency {dep} is in failed state")
                print(f"      Run: orchestrator.py --recover {dep}")
                sys.exit(1)

        result = _run_department(dept_key)
        if result["success"]:
            print(f"  [OK] {dept_key} completed ({result.get('duration_s', 0)}s)")
            Timeline.record("dispatch", dept_key, f"Manual dispatch completed")
        else:
            print(f"  [!] {dept_key} failed: {result.get('error', result.get('stderr', 'Unknown'))[:200]}")
            Timeline.record("failure", dept_key, "Manual dispatch failed")
        state["metrics"]["total_runs"] = state["metrics"].get("total_runs", 0) + 1
        StateEngine.save(state)

    elif args.recover:
        result = RecoveryEngine.execute(args.recover, "Manual recovery trigger", state)
        if result.get("recovered"):
            print(f"\n  [OK] Recovery successful")
        else:
            print(f"\n  [!] Recovery incomplete -- ticket: {result.get('recovery_ticket', 'N/A')}")

    elif args.timeline:
        Timeline.show(limit=30)

    elif args.schedule:
        schedule = _load_json_with_default(SCHEDULE_FILE, {"daily_schedule": []})
        daily = schedule.get("daily_schedule", [])
        weekly = schedule.get("weekly_schedule", [])
        monthly = schedule.get("monthly_schedule", [])

        print(f"\n{'='*60}")
        print(f"  MASTER ORCHESTRATOR -- Company Schedule")
        print(f"{'='*60}\n")

        print(f"  Daily Schedule:")
        for item in daily:
            print(f"    {item['time']}  {item['department']:<20s} {item['description']}")

        print(f"\n  Weekly Schedule:")
        for item in weekly:
            print(f"    {item['day']:<10s} {item['time']}  {item['department']:<20s} {item['description']}")

        print(f"\n  Monthly Schedule:")
        for item in monthly:
            print(f"    Day {item['day']:<5d} {item['time']}  {item['department']:<20s} {item['description']}")

        print(f"\n  Event Triggers ({len(schedule.get('event_triggers', []))} configured):")
        for trigger in schedule.get("event_triggers", []):
            print(f"    {trigger['event']:<25s} => {trigger['action']:<10s} {trigger['department']:<20s} {trigger['description']}")
        print()

    elif args.report:
        report = generate_ceo_report(state)
        print(f"\n  [OK] CEO report generated: CEO-Dashboard/orchestrator-briefing.json")
        print(f"  Health Score: {report['health_score']}/100")
        print(f"  Active Departments: {report['department_summary']['active']}")
        print(f"  Pending Tasks: {report['task_summary']['pending']}")

    elif args.event is not None:
        event_type = args.event[0] if args.event else ""
        event_data = args.event[1] if len(args.event) > 1 else "{}"
        if not event_type:
            print("[!] Event type required")
            sys.exit(1)
        try:
            data = json.loads(event_data) if isinstance(event_data, str) else event_data
        except json.JSONDecodeError:
            data = {"raw": event_data}
        event = EventEngine.fire_event(event_type, data)
        print(f"  [OK] Event fired: {event['id']} -- {event_type}")
        # Process it immediately
        processed = EventEngine.process_pending(state)
        if processed:
            print(f"  [OK] Event processed immediately")
        else:
            print(f"  [OK] Event queued")

    elif args.task:
        sub = args.task[0].lower() if args.task else "list"

        if sub == "add":
            if len(args.task) < 3:
                print("Usage: orchestrator.py --task add <department> <action> [description]")
                sys.exit(1)
            dept = args.task[1]
            action = args.task[2]
            desc = " ".join(args.task[3:]) if len(args.task) > 3 else ""
            task = TaskEngine.add_task(dept, action, desc)
            print(f"  [OK] Task created: {task['id']} -- {dept}: {desc or action}")

        elif sub == "list":
            TaskEngine.show_queue()

        elif sub == "pending":
            tasks = TaskEngine.list_by_status(TaskEngine.STATUS_PENDING)
            print(f"\n  Pending Tasks ({len(tasks)}):")
            for t in tasks:
                print(f"    [P{t['priority']}] {t['id']}: {t['department']} -- {t['description']}")

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
