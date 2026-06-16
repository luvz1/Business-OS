# ⚡ Runtime — Recovery Controller

## Purpose

The **Recovery Controller** handles system recovery after crashes, failures, and degradation — restoring state, re-queuing lost tasks, and orchestrating graceful recovery with minimal data loss.

---

## Recovery Architecture

```
                    ┌─────────────────────────────────────┐
│          RECOVERY CONTROLLER         │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Failure Detector          │   │
│  │  (crash, hang, degradation)  │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  State  │    │  Task      │     │
│  │ Restore │    │  Recovery  │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Verification            │    │
│  │  (consistency, integrity)  │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Recovery Scenarios

| Scenario | Detection | Recovery Strategy | RTO | RPO |
|---|---|---|---|---|
| **Process Crash** | Missing heartbeat | Restore from WAL + checkpoint | < 30s | < 60s |
| **Node Failure** | Health check timeout | Spare node activation | < 2 min | < 60s |
| **State Corruption** | Checksum mismatch | Restore from last good checkpoint | < 5 min | < 5 min |
| **Queue Loss** | Queue empty unexpectedly | Rebuild from task store | < 1 min | None |
| **Data Loss** | Consistency scan | Restore from backup | < 30 min | < 6 hours |
| **Full Outage** | Complete unavailability | DR site activation | < 1 hour | < 15 min |

---

## Recovery Process SOP

```
Step 1: Assess Damage
  ├─ Determine failure scope (process, node, data)
  ├─ Check last good checkpoint
  └─ Identify affected components

Step 2: Stop Further Damage
  ├─ Isolate failed component
  ├─ Activate circuit breakers
  └─ Redirect traffic to healthy instances

Step 3: Restore State
  ├─ Load latest checkpoint
  ├─ Replay WAL for uncommitted changes
  └─ Validate restored state consistency

Step 4: Recover Tasks
  ├─ Identify in-flight tasks at time of failure
  ├─ Re-queue uncompleted tasks
  └─ Mark ambiguous tasks for review

Step 5: Verify System Health
  ├─ Run health checks on all components
  ├─ Validate queue state
  └─ Confirm all agents are responsive

Step 6: Resume Operations
  ├─ Remove circuit breakers
  ├─ Restore normal traffic routing
  └─ Log recovery summary
```

---

## Task Recovery Matrix

| Task State at Crash | Recovery Action | Data Loss Risk |
|---|---|---|
| **CREATED** (not queued) | Re-create and queue | None |
| **QUEUED** (not dispatched) | Re-queue from WAL | None |
| **DISPATCHED** (not started) | Re-dispatch | None |
| **EXECUTING** | Re-queue (at-least-once) | Potential duplicate |
| **COMPLETED** (not persisted) | Re-play from WAL | None (if in WAL) |
| **COMPLETED** (persisted) | No action | None |

---

## Graceful Degradation Levels

| Level | Description | Services Affected | Recovery |
|---|---|---|---|
| **0 — Normal** | Full operation | All | N/A |
| **1 — Degraded** | Non-critical features disabled | Reporting, archival | Automatic |
| **2 — Limited** | P3/P4 tasks queued, not executed | Background tasks | Automatic when capacity returns |
| **3 — Critical** | P2 tasks also queued | Standard operations | Manual intervention |
| **4 — Survival** | Only P0/P1 tasks served | All non-critical | Emergency recovery |
| **5 — Down** | No services | All | Full DR activation |

---

## Governance

1. **Automatic Recovery** — Crash recovery is automatic. No manual intervention required for standard crashes.
2. **Recovery Priority** — Recovery restores critical tasks first (P0), then high (P1), then normal (P2).
3. **No Data Finality** — Until recovery completes, data is not guaranteed final. Ambiguous states are flagged.
4. **Recovery Escalation** — If recovery exceeds RTO by 2x, Operations-Agent is notified. If 5x, DR activated.
5. **Recovery Testing** — Full recovery drills run monthly. Process crash recovery tested weekly.
6. **Recovery Logging** — Every recovery event is logged: trigger, actions taken, duration, tasks recovered, tasks lost.
7. **Post-Mortem** — Every unplanned recovery requires a post-mortem within 48 hours.
8. **Continuous Improvement** — Recovery procedures reviewed after each event. Gaps addressed within 7 days.
