# ⚙️ Execution Engine

> **Purpose:** Run the Business-OS automation pipeline daily.
> **Runtime:** Python 3.10+ (scripts run outside Claude Code for file ops).
> **MCP-dependent steps:** Executed via Claude Code using the daily-cycle workflow.
>
> **Status:** 🟢 Core scripts ready · Workflow documented

---

## What's Here

| File | Purpose | Runs Where |
|------|---------|------------|
| `daily-cycle.md` | Full 9-phase daily pipeline — step-by-step | Claude Code |
| `schedule.py` | Parse posting schedule, find next task | Terminal |
| `tracker.py` | Log and track all posted content | Terminal |

## How to Run the Daily Cycle

### 1. Morning Briefing
```bash
python Systems/Execution-Engine/schedule.py
python Systems/Execution-Engine/tracker.py
```

### 2. Execute Phases (via Claude Code)
Open Claude Code in Business-OS and run:
```
Run the daily execution cycle
```

This starts Phase 1 (Research) → Phase 2 (Strategy) → Phase 3 (Content) → etc.

### 3. Log Posts
After each distribution:
```python
from Systems.Execution_Engine.tracker import log_post
log_post("instagram", "Reel", "Anxiety tip #3: box breathing", status="posted")
```

## Automation Scripts (runs without Claude Code)

```bash
# Show today's posting schedule
python Systems/Execution-Engine/schedule.py

# Show posting stats
python Systems/Execution-Engine/tracker.py
```
