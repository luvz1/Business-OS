# 📊 Monitoring — Diagnostic Tools

## Purpose

**Diagnostic Tools** provide real-time and post-mortem investigation capabilities — enabling operators to inspect system state, trace request paths, analyze performance, and identify root causes.

---

## Diagnostic Architecture

```
                    ┌─────────────────────────────────────┐
│          DIAGNOSTIC TOOLS              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Live Diagnostics          │   │
│  │  (real-time system state)   │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Trace  │    │  Health    │     │
│  │  Explorer│    │  Dashboard│     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Analysis Tools          │    │
│  │  (profile, diff, graph)   │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Diagnostic Tools Catalog

| Tool | Category | Description | Access |
|---|---|---|---|
| **Trace Explorer** | Tracing | Search and visualize traces | Operations, Platform |
| **Live Metrics** | Metrics | Real-time metric dashboards | All agents |
| **Log Search** | Logging | Full-text log search | Operations, Platform |
| **Health Dashboard** | Monitoring | System health overview | All agents |
| **Profile Inspector** | Performance | CPU/memory profiling | Operations |
| **Dependency Graph** | Architecture | Service dependency visualization | Operations, Platform |
| **Anomaly Detector** | Analysis | Automated anomaly detection | Operations |
| **Diff Analyzer** | Analysis | Compare metric periods | Operations |
| **Fault Injector** | Testing | Chaos engineering | Platform (staging only) |

---

## Trace Explorer

```
Features:
├─ Search traces by: trace_id, service, duration, status
├─ Visualize span waterfall
├─ View span details (tags, logs, metadata)
├─ Link to related logs and metrics
└─ Export trace for sharing

Common searches:
├─ Traces with errors in last hour
├─ Slow traces (> 3s) for specific service
├─ Traces for a specific user/entity
└─ Correlation across services
```

---

## Health Dashboard

```
System Health Overview:
├─ Status: Healthy / Degraded / Down (per service)
├─ Uptime: 99.9% (30-day rolling)
├─ Active alerts: 2 P1, 5 P2
├─ Error rate: 0.3% (1-hour average)
└─ Latency p95: 340ms

Service panels:
├─ API Gateway: 1,200 req/min | 0.2% errors | 180ms p95
├─ Runtime: 45 tasks/min | 0.1% failure | 1.2s avg
├─ Integration: 28 syncs/min | 99.2% success | 3s avg lag
├─ Knowledge: 340 queries/min | 0% errors | 45ms avg
└─ Security: No active threats | 12 events/min
```

---

## Anomaly Detection

| Anomaly Type | Detection Method | Sensitivity | False Positive Rate |
|---|---|---|---|
| **Sudden Spike** | 3-sigma deviation | Medium | < 3% |
| **Gradual Trend** | Linear regression | Low | < 1% |
| **Seasonal Deviation** | Holt-Winters | Medium | < 2% |
| **Correlation Break** | Cross-correlation | High | < 5% |
| **Pattern Change** | Time-series decomposition | Medium | < 3% |

---

## Diagnostic SOP

```
1. Identify Problem:
   ├─ Check Health Dashboard for overall status
   ├─ Review active alerts for known issues
   └─ Search Logs for error patterns

2. Deep Dive:
   ├─ Open Trace Explorer for affected service
   ├─ Filter by time window and status
   ├─ Identify slow or failing spans
   └─ Correlate with metrics at same time

3. Root Cause Analysis:
   ├─ Check dependency health
   ├─ Review recent deployments
   ├─ Analyze resource usage (Profile Inspector)
   └─ Compare with baseline metrics

4. Document & Resolve:
   ├─ Document findings in incident timeline
   ├─ Apply fix (rollback, config change, scale-up)
   ├─ Verify fix in monitoring
   └─ Update runbooks with new diagnosis patterns
```

---

## Governance

1. **Tool Availability** — Diagnostic tools are available 24/7. No system is undiagnosable.
2. **Access Control** — Diagnostic tools are role-appropriate. Read-only for most, write for Operations.
3. **Data Privacy** — Diagnostic tools never expose sensitive data. PII/credentials are masked.
4. **Performance Impact** — Diagnostic queries have timeouts (30s). Long queries are flagged for optimization.
5. **Tool Documentation** — Every diagnostic tool has a runbook. No tool without usage documentation.
6. **Tool Maintenance** — Diagnostic tools are tested monthly. Broken tools are repaired within 48 hours.
7. **Self-Service** — Agents can use diagnostic tools for troubleshooting. No Operations bottleneck.
8. **Continuous Improvement** — New diagnostic capabilities are added based on incident patterns.
