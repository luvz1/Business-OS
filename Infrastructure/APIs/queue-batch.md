# 🔌 APIs — Queue & Batch Processing

## Purpose

The **Queue & Batch** system handles asynchronous API operations — queuing requests that exceed rate limits, batching operations for efficiency, scheduling recurring syncs, and processing bulk operations.

---

## Batch Architecture

```
                    ┌─────────────────────────────────────┐
│        QUEUE & BATCH SYSTEM           │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Async Queue               │   │
│  │  (rate-limited, FCFS)       │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Batch  │    │  Schedule  │     │
│  │  Engine │    │  Manager   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Bulk Processor          │    │
│  │  (chunked, parallel)      │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Batch Operations

| Operation | API | Batch Size | Frequency | Parallelism |
|---|---|---|---|---|
| **Email Send** | SendGrid | 1,000 | As needed | 5 concurrent |
| **Contact Sync** | HubSpot | 100 | Every 30 min | 3 concurrent |
| **Deal Update** | Salesforce | 100 | Every 15 min | 3 concurrent |
| **Enrichment** | Clearbit | 10 | Daily | 2 concurrent |
| **Content Gen** | OpenAI | 20 | As needed | 3 concurrent |
| **Notification** | Slack | 50 | As needed | 5 concurrent |
| **Data Export** | Various | 10,000 | On demand | 1 (sequential) |

---

## Queue Structure

```
Async Queue
├── Integration Queues
│   ├── sendgrid/
│   │   ├── pending:    23
│   │   ├── processing: 5
│   │   ├── completed:  1,234
│   │   └── failed:     2
│   ├── hubspot/
│   │   ├── pending:    145
│   │   ├── processing: 3
│   │   ├── completed:  4,567
│   │   └── failed:     7
│   └── clearbit/
│       ├── pending:    89
│       ├── processing: 2
│       ├── completed:  876
│       └── failed:     1
├── Priority Queues
│   ├── high/default/low per integration
└── Schedule Queue
    └── Repetitive jobs
```

---

## Batch Processing SOP

```
Step 1: Collect
  ├─ Aggregate pending requests for batch window
  ├─ Group by operation type
  ├─ Sort by priority
  └─ Cap at max batch size

Step 2: Prepare
  ├─ Validate each item in batch
  ├─ Remove invalid items (log + skip)
  ├─ Build batch payload
  └─ Attach idempotency batch key

Step 3: Execute
  ├─ Send batch request via API
  ├─ Monitor for partial failures
  └─ Log batch execution

Step 4: Process Results
  ├─ Map results back to individual requests
  ├─ Success: mark as completed
  ├─ Failure: retry individual item or skip
  └─ Log per-item results

Step 5: Handle Errors
  ├─ Batch-level failure → retry as smaller batches
  ├─ Item-level failure → retry individual
  └─ Persistent failure → dead letter
```

---

## Schedule Definitions

| Schedule | Operation | Batch Window | Max Items | Priority |
|---|---|---|---|---|
| Every 30 min | HubSpot contact sync | 5 min | 1,000 | High |
| Every 15 min | Salesforce deal sync | 5 min | 500 | High |
| Daily at 2am | Clearbit enrichment | 30 min | 500 | Low |
| Hourly | OpenAI content gen | 10 min | 100 | Normal |
| On demand | Email campaign send | 60 min | 10,000 | Normal |

---

## Governance

1. **Rate Limit Aware** — Batch size and parallelism are constrained by API rate limits. No batch exceeds limits.
2. **Partial Success Handling** — Batch operations return per-item results. Partial success is not total failure.
3. **Graceful Backpressure** — If batch processing falls behind, system signals upstream to throttle requests.
4. **Queue Persistence** — Queued items are persisted. Crash recovery restores the queue.
5. **Max Retry per Item** — Individual items retried max 3 times, then dead letter.
6. **Batch Audit Trail** — Every batch operation is logged: batch ID, item count, duration, success rate, errors.
7. **Bulk Operation Limits** — No single bulk operation exceeds 10,000 items. Larger operations are chunked.
8. **Schedule Compliance** — Scheduled batch operations execute within 10 minutes of scheduled time.
