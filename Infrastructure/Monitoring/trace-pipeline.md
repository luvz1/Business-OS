# 📊 Monitoring — Trace Pipeline

## Purpose

The **Trace Pipeline** captures end-to-end request traces across all systems — enabling distributed tracing, dependency visualization, performance bottleneck identification, and root cause analysis.

---

## Trace Pipeline Architecture

```
                    ┌─────────────────────────────────────┐
│           TRACE PIPELINE              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Instrumentation           │   │
│  │  (auto-inject, manual)     │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Span   │    │  Context   │     │
│  │  Export │    │  Propagate │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Trace Storage           │    │
│  │  (index, search, query)   │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Trace Model

```
Trace: A complete request path across services

Trace ID: trc_a1b2c3d4
├─ Span 1: "api-gateway.handle-request" (root, duration: 1.2s)
│   ├─ Span 2: "runtime.execute-task" (parent: span 1, duration: 0.8s)
│   │   ├─ Span 3: "mcp.call-tool" (parent: span 2, duration: 0.5s)
│   │   └─ Span 4: "knowledge.query" (parent: span 2, duration: 0.2s)
│   └─ Span 5: "integration.sync" (parent: span 1, duration: 0.3s)
```

---

## Span Attributes

| Attribute | Description | Example |
|---|---|---|
| **trace_id** | Unique trace identifier | trc_a1b2c3d4 |
| **span_id** | Unique span identifier | spn_e5f6g7h8 |
| **parent_span_id** | Parent span ID | spn_a1b2c3d4 |
| **name** | Operation name | "api-gateway.handle-request" |
| **service** | Service name | "api-gateway" |
| **start_time** | Span start timestamp | 2025-06-09T14:30:00Z |
| **duration_ms** | Span duration in ms | 1200 |
| **status** | Span status (OK/ERROR) | OK |
| **tags** | Key-value metadata | method=POST, path=/api/leads |

---

## Sampling Strategy

| Strategy | Rate | Description |
|---|---|---|
| **Head-based (default)** | 10% | Sample at request entry |
| **Tail-based (critical)** | 100% | Sample all critical path traces |
| **Error sampling** | 100% | Sample all error traces |
| **Slow trace sampling** | 100% | Sample all traces > 5s |
| **Debug sampling** | 100% | Sample specific services/endpoints |

---

## Context Propagation

```
Propagation mechanism: W3C Trace Context (traceparent header)

Header format: traceparent: 00-<trace_id>-<parent_span_id>-<flags>

├─ 00: Version
├─ trace_id: 32 hex chars
├─ parent_span_id: 16 hex chars
├─ flags: 01 = sampled

Every service:
├─ Receives trace context from upstream
├─ Creates child span
├─ Passes context to downstream calls
└─ Exports spans to trace pipeline
```

---

## Trace Storage

| Tier | Retention | Storage Type | Use Case |
|---|---|---|---|
| **Hot** | 4 hours | In-memory | Live debugging |
| **Warm** | 7 days | Indexed storage | Recent investigation |
| **Cold** | 30 days | Compressed storage | Historical analysis |
| **Archive** | 90 days | Object store | Compliance, capacity planning |

---

## Governance

1. **Distributed Tracing Required** — Every service participates in distributed tracing. No untraced services.
2. **Context Propagation** — Every inter-service call propagates trace context. No broken traces.
3. **Span Completeness** — Every meaningful operation creates a span. No missing spans.
4. **Trace Sampling** — Sampling preserves error and slow traces at 100%. No missed anomalies.
5. **Meaningful Span Names** — Span names follow `<service>.<operation>` format. No generic names.
6. **Trace Audit** — Trace query performance is monitored. Slow queries are optimized.
7. **Trace Retention** — Traces retained per schedule. Archival preserves query capability.
8. **Trace Governance** — New services require trace instrumentation before production deployment.
