# 🧠 Knowledge — Archival System

## Purpose

The **Archival System** manages knowledge lifecycle — archiving stale knowledge, compressing historical data, maintaining compliance retention, and enabling historical analysis.

---

## Archival Architecture

```
                    ┌─────────────────────────────────────┐
│           ARCHIVAL SYSTEM             │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Archival Policy           │   │
│  │  (what, when, where)        │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Archive│    │  Compress  │     │
│  │  Executor│    │   Engine   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Archive Store           │    │
│  │  (object storage,         │    │
│  │   cold tier)              │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Knowledge Lifecycle

```
Active → Stale → Archived → Deleted

├─ Active: Recently accessed, current relevance
│   └─ TTL: Per memory type (observation: 90d, decision: permanent)
├─ Stale: No recent access, diminished relevance
│   └─ Grace period: 30 days before archival
├─ Archived: Compressed and moved to cold storage
│   └─ Retention: Per compliance policy
└─ Deleted: Beyond retention period, securely removed
    └─ Verification: Deletion confirmed
```

---

## Archival Triggers

| Trigger | Threshold | Action | Pre-Archive Check |
|---|---|---|---|
| **Age-based** | Memory TTL exceeded | Archive automatically | Verify no recent access |
| **Access-based** | Not accessed in 90 days | Flag as stale, then archive | Notify if confidence > 0.9 |
| **Size-based** | Storage > 80% capacity | Archive oldest 10% | Verify no active references |
| **Manual** | Operator decision | Archive immediately | Archive confirmation |
| **Compliance** | Regulatory requirement | Archive with retention metadata | Legal hold check |

---

## Archival Process

```
1. Select Data:
   ├─ Query for data matching archival criteria
   ├─ Exclude legal hold / compliance holds
   ├─ Batch: process in groups of 1,000 records
   └─ Log archival operation

2. Compress:
   ├─ Compress records (gzip, ratio target: 5:1)
   ├─ Batch index for later recall
   ├─ Generate manifest (what, when, source)
   └─ Checksum for integrity verification

3. Move to Cold Storage:
   ├─ Upload compressed archive to object store
   ├─ Cold tier (infrequent access)
   ├─ Replicate to second region
   └─ Verify upload integrity

4. Remove from Active Store:
   ├─ Remove from vector, inverted, and entity indexes
   ├─ Keep reference pointer (archive location)
   ├─ Verify removal completeness
   └─ Log removal
```

---

## Retention Schedule

| Memory Type | Active | Stale (grace) | Archived | Total |
|---|---|---|---|---|
| **Observation** | 90 days | 30 days | 3 years | 3 years + 120 days |
| **Decision** | Permanent | — | 7 years | 7 years |
| **Entity** | Permanent | — | 7 years | 7 years |
| **Pattern** | 180 days | 30 days | 2 years | 2 years + 210 days |
| **Error** | 90 days | 30 days | 2 years | 2 years + 120 days |
| **Preference** | Permanent | — | 7 years | 7 years |

---

## Archive Restoration

```
Restoration process:
1. Request archive restoration (full or partial)
2. Locate archive in cold storage (by manifest)
3. Download archive (may take minutes for large archives)
4. Decompress and validate checksum
5. Re-index into active store
6. Restore to original memory structure
7. Verify restoration completeness
8. Log restoration event

Restoration SLA:
├─ Single record: < 5 minutes
├─ Batch (up to 1,000 records): < 30 minutes
├─ Full archive restoration: < 4 hours
└─ Emergency restoration: < 1 hour (priority queue)
```

---

## Archive Storage

| Tier | Storage Type | Cost | Retrieval Time | Retention |
|---|---|---|---|---|
| **Standard Archive** | Object store (S3 Standard-IA) | Low | Minutes | 2-7 years |
| **Deep Archive** | Object store (S3 Glacier) | Very low | Hours | 7+ years |
| **Compliance Archive** | WORM storage | Medium | Minutes | Regulatory requirement |

---

## Governance

1. **Archival Policy Adherence** — Knowledge is archived per lifecycle policy. No arbitrary retention.
2. **Legal Hold Compliance** — Data under legal hold is never archived or deleted. Holds override all policies.
3. **Archive Integrity** — Archive checksums verified monthly. Corruption triggers re-archival.
4. **Restore Capability** — Archived knowledge is restorable. No permanent loss without explicit deletion.
5. **Archive Efficiency** — Archive compression targets 5:1 ratio. Inefficient compression triggers review.
6. **Archive Security** — Archived data is encrypted at rest. Access to archives is logged and authorized.
7. **Archive Cost** — Archive storage costs are monitored. Growth > 20% per quarter triggers review.
8. **Archive Documentation** — Every archive batch is documented: what, when, why, retention date.
