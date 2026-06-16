# 📊 Monitoring — Log Pipeline

## Purpose

The **Log Pipeline** ingests, processes, and stores structured logs from all systems — enabling centralized search, pattern analysis, anomaly detection, compliance auditing, and operational debugging.

---

## Log Pipeline Architecture

```
                    ┌─────────────────────────────────────┐
│            LOG PIPELINE               │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Log Ingestion             │   │
│  │  (stream, batch, syslog)    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Parse  │    │  Enrich    │     │
│  │  Engine │    │  (tags,    │     │
│  │         │    │   context) │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Storage & Index         │    │
│  │  (search, retention,      │    │
│  │   archival)               │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Log Levels

| Level | Description | Use Case | Retention |
|---|---|---|---|
| **ERROR** | System failure | Service down, data loss | 90 days |
| **WARN** | Degraded behavior | High latency, retry exceeded | 30 days |
| **INFO** | Normal operations | State changes, task completion | 14 days |
| **DEBUG** | Detailed diagnostics | Development troubleshooting | 7 days |
| **TRACE** | Step-by-step execution | Deep debugging | 48 hours |

---

## Structured Log Format

```json
{
  "timestamp": "2025-06-09T14:30:00.123Z",
  "level": "INFO",
  "service": "runtime",
  "component": "task-scheduler",
  "message": "Task dispatched to executor",
  "trace_id": "trc_a1b2c3d4",
  "span_id": "spn_e5f6g7h8",
  "metadata": {
    "task_id": "task_abc123",
    "task_type": "data-sync",
    "priority": "P1",
    "retry_count": 0
  },
  "tags": {
    "environment": "prod",
    "region": "us-east-1",
    "version": "2.3.0+45"
  }
}
```

---

## Log Sources

| Source | Protocol | Volume (day) | Criticality |
|---|---|---|---|
| **API Gateway** | HTTP/JSON | 50 MB | Critical |
| **Runtime Engine** | HTTP/JSON | 200 MB | Critical |
| **MCP Router** | HTTP/JSON | 100 MB | Critical |
| **Integration Engine** | HTTP/JSON | 75 MB | High |
| **Browser Cluster** | File → Stream | 500 MB | High |
| **Security Events** | Syslog | 10 MB | Critical |
| **Knowledge Store** | HTTP/JSON | 50 MB | Medium |
| **Deployments** | HTTP/JSON | 5 MB | Medium |

---

## Log Processing Pipeline

```
1. Ingestion:
   ├─ Systems push structured logs to ingest endpoint
   ├─ 10 MB max per payload
   └─ Rate limit: 1000 req/s

2. Parse & Normalize:
   ├─ Validate JSON structure
   ├─ Normalize timestamps to ISO 8601
   ├─ Infer missing fields (service, env)
   └─ Tag with source metadata

3. Enrich:
   ├─ Add trace_id from context (if present)
   ├─ Add deployment version
   ├─ Annotate with known entity IDs
   └─ Classify log pattern (known/unknown)

4. Index & Store:
   ├─ Hot: Last 4 hours (full-text search)
   ├─ Warm: Last 7 days (indexed search)
   ├─ Cold: Last 30-90 days (compressed)
   └─ Archive: > 90 days (object store)
```

---

## Log Search

```
Query syntax:
├─ Field search: service:runtime level:ERROR
├─ Full-text: "task failed"
├─ Range: timestamp > "2025-06-09T00:00:00Z"
├─ Boolean: service:runtime AND (level:ERROR OR level:WARN)
└─ Aggregation: count by service level:ERROR

Common queries:
├─ Errors in last hour: level:ERROR timestamp > -1h
├─ Slow tasks: service:runtime "execution time" > 5000ms
├─ Specific trace: trace_id:trc_a1b2c3d4
└─ Security events: service:security level:WARN
```

---

## Governance

1. **Structured Logging** — All logs are JSON-structured. No raw text logs.
2. **No Sensitive Data** — Logs never contain passwords, tokens, PII, or secrets. Scrubbed at source.
3. **Log Level Discipline** — Production logging uses INFO/WARN/ERROR only. DEBUG and TRACE are off in production.
4. **Log Volume Management** — Per-service log volume quotas. Excessive logging triggers review.
5. **Log Retention** — Logs retained per level schedule. No premature deletion.
6. **Log Search Performance** — Critical queries return within 5 seconds. Slow queries are optimized.
7. **Log Audit** — Log pipeline health is monitored. Ingestion failures trigger alerts.
8. **Log Governance** — New log sources must register schema before production. No unregistered log streams.
