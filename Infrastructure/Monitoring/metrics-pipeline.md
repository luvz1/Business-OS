# 📊 Monitoring — Metrics Pipeline

## Purpose

The **Metrics Pipeline** collects, processes, and stores time-series metrics from all systems — enabling real-time monitoring, trend analysis, alerting, and historical analysis.

---

## Metrics Pipeline Architecture

```
                    ┌─────────────────────────────────────┐
│           METRICS PIPELINE            │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Collection Layer          │   │
│  │  (agents, push, pull)       │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Aggre- │    │  Dimen-   │     │
│  │  gation │    │  sion     │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Storage & Query         │    │
│  │  (time-series DB,         │    │
│  │   retention, rollups)     │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Metric Types

| Type | Description | Example | Resolution |
|---|---|---|---|
| **Counter** | Cumulative count | API requests, errors | Cumulative |
| **Gauge** | Point-in-time value | CPU usage, queue depth | Per-sample |
| **Histogram** | Distribution of values | Latency distribution | Aggregated |
| **Timer** | Duration measurement | Request latency | Histogram |
| **Meter** | Rate of events | Requests per second | Rolling |

---

## Core Metrics

| Metric | Type | Source | Collection Interval | Retention |
|---|---|---|---|---|
| **api.requests.total** | Counter | API Gateway | 10s | 90 days |
| **api.latency.p95** | Timer | API Gateway | 10s | 90 days |
| **api.error.rate** | Gauge | API Gateway | 10s | 90 days |
| **runtime.queue.depth** | Gauge | Runtime | 15s | 30 days |
| **runtime.tasks.completed** | Counter | Runtime | 15s | 30 days |
| **integration.sync.lag** | Gauge | Integration | 30s | 30 days |
| **browser.pool.utilization** | Gauge | Browser Auto | 30s | 30 days |
| **knowledge.queries.per_sec** | Meter | Knowledge | 30s | 30 days |
| **system.health.status** | Gauge | All systems | 10s | 7 days |
| **monitoring.alert.count** | Counter | Monitoring | 60s | 90 days |

---

## Collection Pipeline

```
1. Instrumentation:
   ├─ Systems emit metrics via SDK/built-in
   ├─ Standard metric format (name, value, timestamp, tags)
   └─ Push model (system → pipeline)

2. Aggregation:
   ├─ Window: 10-second buckets
   ├─ Functions: sum, avg, min, max, count, p50, p95, p99
   └─ Downsampling: raw → 10s → 1min → 10min → 1hour

3. Storage:
   ├─ Hot: Last 24 hours (full resolution)
   ├─ Warm: Last 7 days (1-min resolution)
   ├─ Cool: Last 30 days (10-min resolution)
   └─ Cold: Last 90 days (1-hour resolution)
```

---

## Metric Naming Convention

```
Format: <domain>.<component>.<metric>[.<subtype>]

Examples:
├─ api.gateway.requests.total
├─ api.gateway.latency.p95
├─ runtime.scheduler.queue.depth
├─ runtime.executor.tasks.running
├─ integration.datasync.lag.seconds
└─ monitoring.alertengine.firings.active
```

---

## Governance

1. **Standard Instrumentation** — Every system emits metrics via the standard metric format. No custom protocols.
2. **Metric Naming Convention** — All metrics follow the `<domain>.<component>.<metric>` naming convention.
3. **Collection Coverage** — Every system, component, and integration has metrics. No blind spots.
4. **No Metric Cardinality Explosion** — Tag cardinality is limited to 100 per metric. High-cardinality tags use separate metrics.
5. **Metric Retention** — Metrics are retained per retention schedule. No premature deletion.
6. **Downsampling Discipline** — Downsampling preserves min, max, avg, and count. No information loss beyond resolution.
7. **Metric Governance** — New metrics are registered before deployment. No ad-hoc metric emission.
8. **Cost Management** — Metric volume is monitored. > 1M metrics/min triggers review.
