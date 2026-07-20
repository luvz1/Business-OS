# Analytics-System — Integrations

> **Purpose:** Connected systems and data flows within the real analytics pipeline.
> **Owner:** Analytics-Agent

---

## 1. Integration Map

```
LOGGING SYSTEMS                    ANALYTICS SYSTEM                    CONSUMERS
─────────────────────────       ──────────────────────       ──────────────────────

Publishing Engine                AnalyticsCollector ─────▶   Master-Orchestrator
  │  (JSONL logs)                  (ingests & normalizes)      (department dispatch)
  │                                  │
  ├─ post-log-*.jsonl               ▼                        Analytics-Agent
  │                              analytics-store.json          (dashboards, trends,
  │                                  │                         KPI reports)
  ├─ publish-*.jsonl                │
  │                                 ▼                        CEO Dashboard
  ├─ publish-log.jsonl           analytics_pipeline.py          (daily briefing)
  │                                  │
  │                                 ├── kpi-{date}.json       Monitor
  │                                 ├── live-metrics.json       (health checks,
  └─ publishing-logs/               └── kpi-history.json       15-min cycle)
```

---

## 2. Connected Systems

| System | Integration Type | Data Direction | Details |
|--------|-----------------|----------------|---------|
| **Publishing Engine** | File system (JSONL) | Write → Analytics | Post and publish logs written to shared directories |
| **Master-Orchestrator** | Subprocess dispatch | Invoke → Analytics | Calls analytics_pipeline.py during daily cycle |
| **Analytics-Agent** | Python module | Invoke → All | Wraps pipeline + dashboard + trends in single CLI |
| **CEO Dashboard** | File system (JSON) | Read ← Analytics | Reads kpi-*.json and kpi-history.json for briefing |
| **Monitor** | Python module + subprocess | Read ← Analytics | Reads analytics store for post counts |

---

## 3. File-Based Integration Points

| Output File | Producer | Consumer(s) | Format |
|-------------|----------|-------------|--------|
| `analytics-store.json` | AnalyticsCollector | analytics_pipeline.py, agent.py, monitor.py | JSON |
| `kpi-{date}.json` | analytics_pipeline.py | CEO Dashboard, agent.py | JSON |
| `live-metrics.json` | analytics_pipeline.py, monitor.py | CEO Dashboard, dashboard tools | JSON |
| `kpi-history.json` | analytics_pipeline.py, monitor.py | CEO Dashboard, trend analysis | JSON array |
| `performance-dashboard-{date}.json` | Analytics-Agent | Automated reporting | JSON |
| `analytics-dashboard-{date}.md` | Analytics-Agent | Human readers, dashboard index | Markdown |
| `trend-analysis-{date}.json` | Analytics-Agent | Automated reporting | JSON |
| `health-summary.md` | Monitor | Dashboard, health checks | Markdown |
| `.monitor-cache.json` | Monitor | Monitor (internal) | JSON |

---

## 4. Log Source Details

| Log Source | Path Pattern | Records Per File | Content |
|------------|-------------|-----------------|---------|
| DPB Posting Logs | `Businesses/DPB/Analytics/posting-logs/post-log-*.jsonl` | 1–50 | Per-post status, platform, timestamp |
| DPB Publish Logs | `Businesses/DPB/Analytics/publishing-logs/publish-*.jsonl` | 1–20 | Publish session results |
| DPB Daily Log | `Businesses/DPB/Analytics/posting-logs/publish-log.jsonl` | 1–8 | Daily summary per platform |
| Root Publish Logs | `Analytics/publishing-logs/publish-*.jsonl` | 1–50 | Consolidated publish events |

---

## 5. Data Quality Checks

| Check | Rule | Action on Failure |
|-------|------|-------------------|
| Timestamp format | Valid ISO 8601 | Skip record, log warning |
| Platform present | Non-empty string | Skip record, log count |
| Action present | One of standard actions | Normalize via `_normalize_event()` |
| Deduplication | No duplicate (post_id, action, timestamp) | Keep first occurrence |
| Store integrity | Valid JSON on load | Rebuild from log files |

---

## 6. Integration Lifecycle

| Phase | What Happens | Responsible |
|-------|-------------|-------------|
| **Log Written** | Publishing engine writes JSONL to log directory | Publishing Engine |
| **Ingestion** | AnalyticsCollector scans directories | analytics_collector.py |
| **Storage** | Normalized records written to analytics-store.json | AnalyticsCollector |
| **Aggregation** | KPI calculations from stored records | analytics_pipeline.py |
| **Distribution** | KPI files consumed by dashboards and agents | CEO Dashboard, Analytics-Agent |
| **Health** | Monitor checks data freshness and system status | monitor.py |

---

*Last updated: 2026-07-20*
