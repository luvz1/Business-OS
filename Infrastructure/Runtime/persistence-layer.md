# ⚡ Runtime — Persistence Layer

## Purpose

The **Persistence Layer** provides durable storage for all runtime data — ensuring crash safety, data integrity, and reliable recovery through write-ahead logging, checkpointing, and archival.

---

## Persistence Architecture

```
                    ┌─────────────────────────────────────┐
│           PERSISTENCE LAYER            │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Write-Ahead Log (WAL)    │   │
│  │  ┌──────┐ ┌──────┐ ┌──────┐│   │
│  │  │ WAL  │ │ WAL  │ │ WAL  ││   │
│  │  │ Seg1 │ │ Seg2 │ │ Seg3 ││   │
│  │  └──────┘ └──────┘ └──────┘│   │
│  └───────────┬──────────────────┘   │
│              │                       │
│  ┌───────────▼──────────────────┐   │
│  │    Checkpoint Store          │   │
│  │  (full state snapshots)      │   │
│  └───────────┬──────────────────┘   │
│              │                       │
│  ┌───────────▼──────────────────┐   │
│  │    Archive Store             │   │
│  │  (completed tasks, logs)     │   │
│  └──────────────────────────────┘   │
└─────────────────────────────────────┘
```

---

## Storage Tiers

| Tier | Content | Retention | Access Pattern | Performance |
|---|---|---|---|---|
| **Hot (In-Memory)** | Active state, current tasks | Seconds to hours | Read/write intensive | < 1ms |
| **Warm (Disk)** | WAL, checkpoints, recent history | 7 days | Write-heavy, occasional read | < 10ms |
| **Cold (Object Store)** | Archives, completed tasks | 90 days | Read rare | Seconds |
| **Glacier (Backup)** | Full backups | 1 year | Restore only on DR | Minutes |

---

## Write-Ahead Log Protocol

```
1. State change initiated
2. Write change to WAL (fsync)
3. Apply change to in-memory state
4. Acknowledge success to caller
5. (Background) Create checkpoint → rotate WAL segment
6. (Periodic) Archive old WAL segments

WAL Entry Structure:
├─ Sequence number
├─ Transaction ID
├─ State type and key
├─ Old value (for rollback)
├─ New value
├─ Timestamp
└─ Checksum
```

---

## Checkpoint Schedule

| Frequency | Type | Content |
|---|---|---|
| **Every 60s** | Incremental | Changes since last checkpoint |
| **Every 30 min** | Full | Complete state snapshot |
| **On graceful shutdown** | Final | Full state + drain signal |
| **On crash recovery** | Recovery | Latest checkpoint + WAL replay |

---

## Data Integrity

| Mechanism | Purpose | Frequency |
|---|---|---|
| **Checksum** | Detect corruption | Every write |
| **CRC Verification** | Validate WAL segments | Every read |
| **Consistency Scan** | Full data integrity check | Every 24 hours |
| **Replication** | Cross-region redundancy | Continuous |
| **Backup** | Full system backup | Every 6 hours |

---

## Archival Process

```
1. Task completes → mark as completed
2. After 7 days → move to archive
3. Archive structure:
   ├─ Task metadata (ID, type, agent, timestamps)
   ├─ Task inputs
   ├─ Task outputs
   └─ Task logs
4. After 90 days → compress archive
5. After 1 year → delete (or backup only)
```

---

## Governance

1. **Durability First** — WAL is fsynced before acknowledgment. No acknowledgment without durability.
2. **No Data Loss** — Every committed state change survives process crash. WAL replay ensures recovery.
3. **Consistency Checks** — Full consistency scan runs daily. Corruption triggers immediate recovery.
4. **Retention Compliance** — Data retention follows policy. No data kept beyond its retention period.
5. **Backup Testing** — Backup restore tested monthly. Restore must succeed within 1 hour.
6. **Storage Limits** — WAL segments limited to 1GB. Older segments rotated to checkpoint store.
7. **Encryption at Rest** — All persisted data is encrypted at rest (AES-256-GCM).
8. **Audit Trail** — Every write is logged: operation, size, checksum, timestamp.
