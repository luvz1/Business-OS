# ⚡ Runtime — Work Queue

## Purpose

The **Work Queue** manages the queue of pending tasks — organizing tasks by priority, handling backpressure, managing burst capacity, and ensuring fair task distribution across agents and workers.

---

## Queue Architecture

```
                    ┌─────────────────────────────────────┐
│               WORK QUEUE MANAGER        │
│                                      │
│  ┌──────────────────────────────┐   │
│  │      Priority Tiers          │   │
│  │  P0: ██████████░░░░  (8)    │   │
│  │  P1: ██████░░░░░░░  (15)   │   │
│  │  P2: ████░░░░░░░░░  (42)   │   │
│  │  P3: ██░░░░░░░░░░░  (23)   │   │
│  │  P4: ░░░░░░░░░░░░░  (4)    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Queue  │    │  Back-     │     │
│  │  Router │    │  pressure  │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Queue Monitoring        │    │
│  │  (depth, wait time,        │    │
│  │   throughput, errors)      │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Priority Tiers

| Tier | Max Queue Depth | Max Wait Time | Preemption | Examples |
|---|---|---|---|---|
| **P0 — Critical** | 50 | 5 min | Preempts all lower | Security alerts, system failures |
| **P1 — High** | 200 | 30 min | Preempts P2-P4 | Client requests, campaign deadlines |
| **P2 — Normal** | 500 | 2 hours | None | Standard operations, content |
| **P3 — Low** | 1,000 | 24 hours | None | Backlog, maintenance |
| **P4 — Batch** | Unlimited | Best effort | None | Data syncs, cleanup |

---

## Queue Storage Structure

```
Queue Root
├── P0 (Critical)
│   ├── Task_001 → Task_002 → Task_003
│   └── Max: 50 | Current: 3
├── P1 (High)
│   ├── Task_010 → Task_011 → Task_012
│   └── Max: 200 | Current: 15
├── P2 (Normal)
│   ├── Task_050 → Task_051 → ...
│   └── Max: 500 | Current: 42
├── P3 (Low)
│   ├── Task_100 → Task_101 → ...
│   └── Max: 1000 | Current: 23
└── P4 (Batch)
    ├── Task_200 → Task_201 → ...
    └── Max: ∞ | Current: 4
```

---

## Backpressure Signals

| Signal | Threshold | Action |
|---|---|---|
| **P0 depth > 80%** | > 40 tasks | Activate burst workers, alert Operations |
| **P1 wait > 15 min** | > 15 min avg | Scale up worker pool |
| **Total depth > 1000** | > 1000 tasks | Throttle task creation, alert Ops |
| **P0-P1 preemption > 50%** | > 50% of capacity | Review P0/P1 task volume |
| **Queue growth rate** | > 10% per min | Pin as scaling trigger |

---

## Queue Rules

| Rule | Description |
|---|---|
| **FIFO Within Priority** | Tasks at same priority execute in arrival order |
| **Preemption** | Higher priority tasks jump the queue when workers become available |
| **No Starvation** | P4 tasks get at least 5% of worker time if waiting > 1 hour |
| **Bounded Queues** | Each priority tier has a hard capacity limit |
| **Overflow Handling** | Queue overflow → reject with "try later" or route to fallback |
| **Poison Message** | Task that fails > 3 times → dead letter queue |

---

## Governance

1. **Queue Depth Monitoring** — Queue depths monitored in real-time. Departures from baseline trigger alerts.
2. **Fair Scheduling** — No agent can occupy more than 30% of any priority tier simultaneously.
3. **Queue Persistence** — Queue state is persisted every 30 seconds. Crash recovery restores from last checkpoint.
4. **Dead Letter Processing** — Dead letter queue reviewed daily by Operations-Agent.
5. **Queue Metrics** — Queue emits metrics: depth, enqueue rate, dequeue rate, avg wait time, avg service time.
6. **Preemption Accounting** — Preemption events are tracked. Excessive preemption triggers capacity review.
7. **Queue Drain** — On system shutdown, queue drains in priority order. P4 tasks may be lost.
8. **Dynamic Tuning** — Queue limits are reviewed and adjusted weekly based on traffic patterns.
