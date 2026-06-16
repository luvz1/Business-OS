# 🔌 APIs — Retry Engine

## Purpose

The **Retry Engine** handles transient API failures with configurable retry policies — exponential backoff with jitter, circuit breakers for persistent failures, and dead letter queues for unrecoverable requests.

---

## Retry Architecture

```
API REQUEST
       │
       ▼
┌──────────────────────┐
│  1. Execute Request   │  Send API request
└──────┬───────────────┘
       │
  Success ────→ Return result
       │
    Failure
       │
       ▼
┌──────────────────────┐
│  2. Classify Error    │  Determine if retryable
└──────┬───────────────┘
       │
    Retryable? ──No──→ Dead Letter Queue
       │
      Yes
       │
       ▼
┌──────────────────────┐
│  3. Check Retry       │  Check retry count and budget
│   Budget             │
└──────┬───────────────┘
       │
   Budget OK? ──No──→ Dead Letter Queue
       │
      Yes
       │
       ▼
┌──────────────────────┐
│  4. Wait & Backoff    │  Exponential backoff + jitter
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  5. Circuit Breaker   │  Check circuit state
│   Check              │
└──────┬───────────────┘
       │
   Closed? ──No──→ Wait for half-open
       │
      Yes
       │
       ▼
    RETRY (go to step 1)
```

---

## Retry Policies

| Policy | Max Attempts | Backoff | Max Backoff | Jitter |
|---|---|---|---|---|
| **Default** | 3 | 1s → 2s → 4s | 30s | ±10% |
| **Aggressive** | 5 | 500ms → 1s → 2s → 4s → 8s | 60s | ±20% |
| **Conservative** | 2 | 5s → 30s | 60s | ±5% |
| **Streaming** | ∞ | 1s constant | 5s | ±50% |
| **Batch** | 3 | 30s → 60s → 120s | 300s | ±10% |

---

## Retryable vs Non-Retryable Errors

| Error Type | Retryable? | Policy | Example |
|---|---|---|---|
| **429 Too Many Requests** | Yes | Conservative | Rate limited |
| **5xx Server Error** | Yes | Default | Server error |
| **Timeout** | Yes | Aggressive | Connection timeout |
| **DNS Failure** | Yes | Default | Temporary DNS issue |
| **Connection Reset** | Yes | Aggressive | Network issue |
| **401 Unauthorized** | No | — | Auth expired (refresh first) |
| **403 Forbidden** | No | — | Permission denied |
| **404 Not Found** | No | — | Resource doesn't exist |
| **400 Bad Request** | No | — | Client error |
| **422 Unprocessable** | No | — | Validation error |

---

## Circuit Breaker Configuration

| API Tier | Error Threshold | Cooldown | Half-Open Max |
|---|---|---|---|
| **Critical** | 5% error rate in 5 min | 30s | 3 requests |
| **Standard** | 10% error rate in 5 min | 60s | 2 requests |
| **Best Effort** | 20% error rate in 5 min | 120s | 1 request |

---

## Dead Letter Processing

```
Dead Letter Queue Structure:
├── Queue name: <integration>-dlq
├── Max messages: 1000
├── Retention: 7 days
└── Review cadence: Daily

DLQ Message Structure:
├── original_request (headers, body)
├── error (type, message, code)
├── retry_attempts (count, timestamps)
├── circuit_state (open/closed at failure)
└── classification (retryable/non-retryable)

Processing:
├── Retryable: Operations-Agent reviews and re-queues
├── Non-retryable: Root cause analysis then discard
└── Unknown: Classify, then handle accordingly
```

---

## Governance

1. **No Retry Storm** — Max 5 retry attempts per request. No unbounded retries.
2. **Backoff Discipline** — All retries use exponential backoff with jitter. No immediate retries.
3. **Circuit Breaker Protection** — Circuit breaker opens before retries overwhelm a failing API.
4. **Idempotency Keys** — All retries carry idempotency keys to prevent duplicate processing.
5. **Dead Letter Review** — Dead letter queue reviewed daily by Operations-Agent.
6. **Retry Audit Trail** — Every retry is logged: attempt number, backoff used, error, outcome.
7. **Budget Enforcement** — Per-integration retry budget (max 100 retries/hour). Budget excess goes to DLQ.
8. **Continuous Tuning** — Retry policies reviewed monthly. Adjustments based on error pattern analysis.
