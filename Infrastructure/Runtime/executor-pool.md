# ⚡ Runtime — Executor Pool

## Purpose

The **Executor Pool** manages the worker processes that pick up and execute tasks from the work queue — handling concurrency, lifecycle, health monitoring, and graceful scaling.

---

## Pool Architecture

```
                    ┌─────────────────────────────────────┐
│             EXECUTOR POOL MANAGER      │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Worker Pool               │   │
│  │  ┌────┐ ┌────┐ ┌────┐     │   │
│  │  │ W1 │ │ W2 │ │ W3 │ ... │   │
│  │  └──┬─┘ └──┬─┘ └──┬─┘     │   │
│  │     │      │      │        │   │
│  │  ┌──▼──────▼──────▼──┐    │   │
│  │  │ Task Assignment   │    │   │
│  │  └───────────────────┘    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Health │    │  Scaling   │     │
│  │  Check  │    │  Manager   │     │
│  └─────────┘    └────────────┘     │
└─────────────────────────────────────┘
```

---

## Worker Types

| Worker Type | Capacity | Lifecycle | Best For |
|---|---|---|---|
| **Standard** | 1 task at a time | Long-lived | Normal task execution |
| **Burst** | 1 task at a time | TTL: 10 min | Load spikes |
| **Dedicated** | 1 task at a time | Per-task | Long-running critical tasks |
| **Background** | 3 tasks at a time | Long-lived | Batch processing |

---

## Pool Configuration

| Parameter | Default | Min | Max |
|---|---|---|---|
| **Standard Workers** | 8 | 4 | 20 |
| **Burst Workers** | 4 | 0 | 10 |
| **Dedicated Workers** | 2 | 1 | 5 |
| **Background Workers** | 2 | 1 | 4 |
| **Total Capacity** | 16 | 6 | 39 |

---

## Worker Lifecycle

```
CREATED → IDLE → ASSIGNED → EXECUTING → COMPLETED → IDLE
                             │            │
                             │            ├→ FAILED → RECOVER → IDLE
                             │            │          │
                             │            │          └→ TERMINATED
                             │            │
                             │            └→ TERMINATED (if unhealthy)
                             │
                             └→ TIMEOUT → TERMINATED → RECREATE
```

---

## Task Assignment Algorithm

```
1. Worker becomes IDLE
2. Pool checks queue (highest priority first)
3. If task available:
   ├─ Match task to best-fit worker type
   ├─ Assign task to worker
   └─ Mark worker as EXECUTING
4. If no task available:
   ├─ Mark worker as IDLE
   └─ Return to pool

Best-Fit Logic:
├─ Task duration > 10 min → Dedicated worker
├─ Task is batch → Background worker
├─ P0-P1 task → Standard or Burst
└─ Default → Standard worker
```

---

## Health Check Protocol

| Check | Frequency | Failure Action |
|---|---|---|
| **Heartbeat** | Every 5s | Missing 3 heartbeats → terminate |
| **Memory Usage** | Every 30s | > 500MB → restart worker |
| **Task Progress** | Every 60s | No progress for 5 min → terminate |
| **Error Rate** | Per-task | > 5% error rate → quarantine worker |

---

## Governance

1. **Worker Isolation** — No two tasks share a worker. Worker failure only affects its assigned task.
2. **Graceful Shutdown** — Workers complete their current task before accepting shutdown signal.
3. **Hard Kill** — Workers exceeding task timeout by 2x are hard-killed.
4. **Pool Drain** — On scale-down, idle workers are released first, then the least recently used active workers.
5. **Worker Health** — Unhealthy workers are terminated and recreated. No manual recovery.
6. **Concurrency Limits** — No single agent can occupy more than 40% of the pool.
7. **Burst TTL** — Burst workers are terminated after 10 minutes of idle time.
8. **Pool Monitoring** — Pool emits metrics: active count, idle count, utilization %, avg task duration, error rate.
