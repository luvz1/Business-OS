# ⚡ Runtime — State Manager

## Purpose

The **State Manager** maintains and manages the state of every agent, task, and system in the Business-OS — providing consistent state snapshots, context hydration, and recovery capabilities.

---

## State Architecture

```
                    ┌─────────────────────────────────────┐
│             STATE MANAGER               │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    State Store               │   │
│  │  ┌──────────────────────┐   │   │
│  │  │  Agent State         │   │   │
│  │  │  Task State          │   │   │
│  │  │  System State        │   │   │
│  │  └──────────────────────┘   │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │ State   │    │  Context   │     │
│  │  Logger │    │  Hydrator  │     │
│  └─────────┘    └────────────┘     │
└─────────────────────────────────────┘
```

---

## State Types

| State Type | Scope | Persistence | Recovery |
|---|---|---|---|
| **Agent State** | Per-agent session | Memory + periodic snapshot | Hydrate from last snapshot |
| **Task State** | Per-task lifecycle | Write-ahead log + final state | Re-queue uncompleted tasks |
| **System State** | Global system | Persistent store | Recover from last consistent state |
| **Context State** | Per-execution context | Memory (transient) | Lost on crash (recreated) |
| **Checkpoint State** | Periodic system snapshot | Persistent | Full state recovery |

---

## State Transitions

```
Agent State:
  INITIALIZED → IDLE → PROCESSING → IDLE
                            │
                            └→ ERROR → RECOVERING → IDLE

Task State:
  CREATED → QUEUED → DISPATCHED → EXECUTING → COMPLETED
                              │            │
                              │            ├→ FAILED
                              │            └→ CANCELLED
                              │
                              └→ TIMEOUT → FAILED

System State:
  STARTING → RUNNING → DEGRADED → RECOVERING → RUNNING
       │         │          │
       │         └→ SHUTTING_DOWN → STOPPED
       │                      │
       └──────────────────────┘
```

---

## Snapshot Protocol

```
Snapshot Trigger:
├─ Timer: Every 60 seconds
├─ State change: Critical state transitions
├─ Manual: Operations-Agent command
└─ Pre-shutdown: Graceful shutdown sequence

Snapshot Contents:
├─ All agent states
├─ Queue state (task IDs and positions)
├─ Active task states
├─ System configuration version
└─ Timestamp and checksum

Recovery:
├─ Restore from latest snapshot
├─ Replay write-ahead log for uncommitted changes
└─ Validate consistency
```

---

## State Consistency Rules

| Rule | Description |
|---|---|
| **Atomic Writes** | All state changes are atomic — partial writes are rolled back |
| **Write-Ahead Log** | State changes are logged before they are applied |
| **Optimistic Locking** | Concurrent state updates use optimistic locking with version checks |
| **State Validation** | State is validated on read and write — invalid state triggers recovery |
| **Snapshots** | Full state snapshots persisted every 60 seconds |
| **Crash Recovery** | On restart, recover from last snapshot + replay WAL |

---

## Governance

1. **State Visibility** — Every state is observable. No hidden state that cannot be inspected.
2. **State Ownership** — Each state is owned by exactly one component. No shared mutable state.
3. **State Duration** — Session state expires after 24 hours of inactivity. Recreated on next activity.
4. **State Size Limits** — Agent state limited to 1MB. Task state limited to 100KB.
5. **State Audit Trail** — All state transitions are logged immutably: state, previous, new, timestamp, actor.
6. **State Cleanup** — Stale state (no access for 7 days) is archived. Archived state is read-only.
7. **Consistency over Availability** — In split-brain scenarios, consistency is preferred over availability.
8. **State Encryption** — Sensitive state fields are encrypted at rest. Only decrypted during active use.
