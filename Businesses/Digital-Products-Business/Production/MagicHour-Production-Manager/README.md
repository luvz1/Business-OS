# MagicHour Execution System

> **Purpose:** Layered control plane for MagicHour.ai video rendering.
> **Owner:** Content Factory / Production
> **Status:** Part 9 — Complete

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLI (cli.py)                            │
│       render | batch | schedule | budget | history | stats     │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│                    MagicHour Scheduler (scheduler.py)           │
│  Time-based queuing  │  Priority ordering  │  Retry windows    │
│  Platform cooldowns  │  Staggered batches  │  History archive  │
└─────────────────────────┬───────────────────────────────────────┘
                          │ get_ready_jobs()
┌─────────────────────────▼───────────────────────────────────────┐
│                   MagicHour Executor (executor.py)              │
│  Batch submission  │  Concurrent execution  │  Webhooks        │
│  Queue persistence │  ThreadPool dispatch   │  Batch archiving │
└─────────────────────────┬───────────────────────────────────────┘
                          │ submit_and_execute()
              ┌───────────┴───────────┐
              │                       │
┌─────────────▼──────────┐  ┌────────▼──────────────┐
│   Credit Manager       │  │  Production Manager    │
│   (credit_manager.py)  │  │  (production_manager)  │
│  ─ Budget enforcement │  │  ─ Segment management  │
│  ─ Daily/weekly limits│  │  ─ Job polling         │
│  ─ Consumption logs   │  │  ─ FFmpeg merge/upscale│
│  ─ Forecast / warning │  │  ─ Account rotation    │
└────────────────────────┘  └────────┬──────────────┘
                                     │
                          ┌──────────▼──────────┐
                          │  AccountPool         │
                          │  (account_pool.py)   │
                          │  ─ 11 API accounts   │
                          │  ─ Health tracking   │
                          │  ─ State persistence │
                          └─────────────────────┘
                                     │
                          ┌──────────▼──────────┐
                          │  Execution Log       │
                          │  (execution_log.py)  │
                          │  ─ JSONL render log  │
                          │  ─ Error categories  │
                          │  ─ Daily stats       │
                          │  ─ Analytics export  │
                          └─────────────────────┘
```

## Component Overview

| Component | File | Responsibility |
|-----------|------|----------------|
| Production Manager | `production_manager.py` | Segment rendering, job polling, FFmpeg merge/upscale |
| Account Pool | `account_pool.py` | API key management, health tracking, state persistence |
| API Rotation | `api_rotation.py` | Platform→account mapping, fallback chains |
| **Executor** | `executor.py` | Batch orchestration, concurrent jobs, webhooks |
| **Credit Manager** | `credit_manager.py` | Budget enforcement, consumption tracking |
| **Scheduler** | `scheduler.py` | Time-based queuing, retry windows, cooldowns |
| **Execution Log** | `execution_log.py` | Render history, error categories, analytics export |
| **CLI** | `cli.py` | Unified command-line interface |

## Usage

### Single Render

```bash
python cli.py render \
    --topic "Nervous System Regulation" \
    --platform tiktok \
    --label "nervous-system-v1"
```

### Batch Render

```bash
python cli.py batch \
    --topics "Nervous System,Morning Routine,Sleep Hygiene" \
    --platforms "tiktok,instagram_reel,pinterest"
```

### Schedule for Later

```bash
# Schedule
python cli.py schedule \
    --topic "Nervous System" \
    --platform tiktok \
    --at "2026-07-07T14:00:00Z" \
    --label "daily-tiktok"

# Check upcoming
python cli.py schedule-list

# Execute ready jobs
python cli.py schedule-ready --execute
```

### Credit Budget

```bash
# Check budget for a platform
python cli.py budget --check --platform tiktok

# Set account limits
python cli.py budget --set --account 1 --daily 500 --weekly 3000

# View all account summaries
python cli.py budget
```

### History and Stats

```bash
# View recent renders
python cli.py history --days 7

# Aggregated statistics
python cli.py stats --days 7

# Export to Analytics/ directory
python cli.py export-analytics

# Execution queue status
python cli.py queue
```

### Programmatic Usage

```python
from magic_hour_execution.executor import MagicHourExecutor

executor = MagicHourExecutor()
result = executor.submit_and_execute(
    jobs=[
        {"scene_plan": plan, "topic": "Nervous System", "platform": "tiktok"},
        {"scene_plan": plan, "topic": "Nervous System", "platform": "instagram_reel"},
    ],
    webhook_url="https://hooks.example.com/render-complete",
)
print(f"Completed: {result['progress']['completed']}/{result['progress']['total']}")

# With credit check
from magic_hour_execution.credit_manager import CreditManager
cm = CreditManager()
ok, msg = cm.check_budget(platform="tiktok")
if ok:
    result = executor.submit_and_execute(jobs=[{...}])
    for job in result["jobs"]:
        if job.get("result", {}).get("success"):
            cm.record_consumption(account_id=job["result"]["accounts_used"][0], credits=96)
```

## Platform Configuration

| Platform | Segments | Accounts | Duration | Credits |
|----------|----------|----------|----------|---------|
| TikTok | 2 | 1, 2 | 8s | ~192 |
| Instagram Reel | 2 | 3, 4 | 8s | ~192 |
| YouTube Short | 3 | 5, 6, 7 | 12s | ~288 |
| Pinterest | 2 | 1, 8 | 8s | ~192 |

## Related Files

| File | Purpose |
|------|---------|
| `__init__.py` | Package exports |
| `production_manager.py` | Core render engine |
| `account_pool.py` | API key management |
| `api_rotation.py` | Account rotation |
| `executor.py` | Batch execution engine |
| `credit_manager.py` | Credit budget management |
| `scheduler.py` | Time-based scheduling |
| `execution_log.py` | Render history and analytics |
| `cli.py` | Command-line interface |
| `README.md` | This file |
| `certification_part3.md` | Production Manager certification |

## Data Storage

| Path | Content |
|------|---------|
| `output/magichour/` | Rendered video files |
| `output/magichour/executor/batches/` | Archived batch records |
| `output/magichour/executor/queue.json` | Live execution queue |
| `output/magichour/budgets/credit_budget.json` | Budget configuration |
| `output/magichour/budgets/consumption_log.jsonl` | Credit consumption log |
| `output/magichour/scheduler/schedule.json` | Scheduled jobs |
| `output/magichour/scheduler/history.jsonl` | Schedule history |
| `output/magichour/logs/renders.jsonl` | Render event log |
| `output/magichour/logs/errors.jsonl` | Error event log |
| `output/magichour/logs/daily/YYYY-MM-DD.json` | Daily aggregations |
| `Analytics/revenue/magichour-stats.json` | Analytics export |
