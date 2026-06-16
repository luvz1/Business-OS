# ⚡ Runtime — Task Scheduler

## Purpose

The **Task Scheduler** manages the lifecycle of every task in the Business-OS — from creation through scheduling, dispatch, execution, completion, and archival — with support for immediate, delayed, cron, and event-driven scheduling.

---

## Scheduling Architecture

```
                    ┌─────────────────────────────────────┐
│           TASK SCHEDULER              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Task Creation             │   │
│  │  (agent, cron, event, API)  │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │ Schedule│    │ Dependency │     │
│  │  Engine │    │  Resolver  │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Priority Assigner       │    │
│  │  (P0-P4 based on type)    │    │
│  └────┬───────────────────────┘    │
│       │                            │
│       ▼                            │
│  ┌──────────┐                      │
│  │  Queue   │                      │
│  │  Dispatch│                      │
│  └──────────┘                      │
└─────────────────────────────────────┘
```

---

## Task Lifecycle

```
CREATED → SCHEDULED → DISPATCHED → EXECUTING → COMPLETED
    │          │            │           │
    │          │            │           ├→ FAILED → RETRY → DISPATCHED
    │          │            │           │         │
    │          │            │           │         └→ DEAD_LETTER
    │          │            │           │
    │          │            │           └→ CANCELLED
    │          │            │
    │          │            └→ TIMEOUT → FAILED
    │          │
    │          └→ CANCELLED (pre-execution)
    │
    └→ REJECTED (validation failure)
```

---

## Scheduling Triggers

| Trigger Type | Source | Latency | Example |
|---|---|---|---|
| **Immediate** | Agent or system call | < 100ms | Research request |
| **Delayed** | Scheduled offset | Configurable | Send follow-up in 48h |
| **Cron** | Time-based schedule | Cron precision | Weekly report generation |
| **Event-Driven** | System event | < 1s | New lead → enrichment task |
| **Dependency** | Parent task completion | < 100ms | Analysis after data load |
| **Batch** | Scheduled window | Configurable | Nightly data sync |

---

## Scheduling Rules

| Rule | Condition | Action |
|---|---|---|
| **Priority Scheduling** | Higher priority tasks | Schedule before lower priority |
| **Dependency Ordering** | Task depends on another | Schedule only after dependency completes |
| **Cron Validation** | Invalid cron expression | Reject task creation |
| **Deadline Enforcement** | Task past deadline | Cancel or escalate |
| **Duplicate Prevention** | Duplicate task detected | Return existing task ID |
| **Rate Limiting** | Per-agent limit exceeded | Queue or throttle |

---

## Cron Schedule Definitions

| Schedule | Cron | Purpose | Owner |
|---|---|---|---|
| **Weekly Report** | 0 8 * * 1 | Weekly system health report | Operations-Agent |
| **Daily Digest** | 0 7 * * * | Daily activity summary | Operations-Agent |
| **Credential Rotation** | 0 2 * * 0 | Weekly credential rotation | Automation-Agent |
| **Data Cleanup** | 0 3 * * * | Daily data archival | Automation-Agent |
| **Performance Review** | 0 9 1 * * | Monthly performance review | Operations-Agent |
| **Compliance Audit** | 0 10 1 * * | Monthly compliance check | Operations-Agent |
| **Health Check** | */15 * * * * | Every 15 min system health | Automation-Agent |
| **Integration Sync** | */30 * * * * | Every 30 min data sync | Automation-Agent |

---

## Governance

1. **Task Uniqueness** — Every task has a unique ID. No duplicate task IDs permitted.
2. **Scheduling Fairness** — No single agent's tasks can consume more than 40% of scheduling capacity.
3. **Deadline Transparency** — Every task has a deadline. Deadline violations trigger escalation.
4. **Cron Accuracy** — Scheduled tasks execute within 60 seconds of their scheduled time.
5. **Dependency Loops** — Circular dependencies are detected at creation time. Rejected immediately.
6. **Task Audit** — Every state transition is logged: task ID, previous state, new state, timestamp.
7. **Scheduling Backpressure** — When schedule queue exceeds capacity, backpressure signals upstream.
8. **Task Archival** — Completed tasks are archived after 30 days. Archived tasks are read-only.
