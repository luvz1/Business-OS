# Analytics-System — Overview

> **Purpose:** Real-world analytics pipeline that ingests publishing logs, normalizes events, aggregates KPIs, and powers dashboards.
> **Owner:** Analytics-Agent / Master-Orchestrator

---

## 1. System Purpose

The Analytics-System collects, normalizes, and aggregates publishing performance data from all social media platforms. It provides the data backbone for the CEO Dashboard, department health checks, and automated KPI reporting.

---

## 2. System Architecture

```
DATA SOURCES
─────────────────────────────────────
Posting Engines ──► JSONL log files (post-log-*.jsonl)
Publishing Bridge ──► JSONL log files (publish-*.jsonl)
WoopSocial / Buffer ──► Delivery status logs
     │
INGESTION LAYER
─────────────────────────────────────
AnalyticsCollector (analytics_collector.py)
  - Scans: posting-logs/, publishing-logs/
  - Deduplicates by (post_id, action, timestamp)
  - Normalizes status/level → standard actions
  - Writes: analytics-store.json
     │
ANALYTICS ENGINE
─────────────────────────────────────
analytics_pipeline.py
  - Runs ingestion → KPI aggregation
  - Generates: kpi-{date}.json, live-metrics.json, kpi-history.json
  - Callable via orchestrator dispatch or standalone CLI

Analytics-Agent agent.py
  - Performance dashboard generation
  - Trend analysis (week-over-week)
  - KPI reporting
  - CLI: --dashboard, --trends, --kpi, --full-cycle
     │
OUTPUT LAYER
─────────────────────────────────────
CEO Dashboard (ceo_dashboard.py)
  - Reads kpi-*.json from Analytics/
  - Generates CEO briefing markdown
  - Department health, KPIs, alerts

Dashboard files
  - Dashboard/analytics-dashboard-{date}.md
  - Analytics/kpi-*.json (programmatic access)
  - Analytics/live-metrics.json (real-time snapshot)
     │
CONSUMERS
─────────────────────────────────────
Master-Orchestrator (department dispatch)
CEO Dashboard (daily briefing)
All Agents (data-informed decisions)
```

---

## 3. Key Components

| Component | Location | Description |
|---|---|---|
| **Analytics Collector** | `Publishing/Analytics-Collector/analytics_collector.py` | Ingests JSONL logs, deduplicates, normalizes to standard schema |
| **Analytics Store** | `Publishing/Analytics-Collector/analytics-store.json` | Single source of truth — normalized event records |
| **Analytics Pipeline** | `Scripts/analytics_pipeline.py` | Orchestrated pipeline — ingest → aggregate → write KPIs |
| **Monitor** | `Systems/Execution-Engine/monitor.py` | 15-minute health checks, legacy KPI aggregation (now reads analytics store) |
| **Analytics-Agent** | `Agents/Analytics-Agent/agent.py` | Automated dashboards, trend analysis, KPI reporting |
| **CEO Dashboard** | `Businesses/DPB/CEO-Dashboard/ceo_dashboard.py` | Executive daily briefing |

---

## 4. Data Flow

1. **Log files written**: Publishing engines write JSONL to `Analytics/posting-logs/` and `Analytics/publishing-logs/`
2. **Ingestion**: `analytics_collector.py` scans log dirs, deduplicates, normalizes → writes `analytics-store.json`
3. **KPI aggregation**: `analytics_pipeline.py` reads analytics store → computes daily KPIs → writes `kpi-{date}.json`
4. **Dashboard generation**: `ceo_dashboard.py` reads KPI files → generates Markdown briefing
5. **Analytics agent**: `agent.py --full-cycle` runs ingest → dashboard → trends → KPI reports

---

## 5. Agent Interactions

| Agent | Role |
|---|---|
| **Analytics-Agent** | Owns the analytics pipeline, generates dashboards and trend analysis |
| **Master-Orchestrator** | Dispatches analytics department daily via `dispatch_map` |
| **CEO Dashboard** | Consumes KPI files for executive briefing |
| **All Agents** | Consume dashboard files for data-informed decisions |

---

## 6. File Locations

| Path | Content |
|---|---|
| `Analytics/posting-logs/` | Raw JSONL posting logs (per-day and consolidated) |
| `Analytics/publishing-logs/` | Raw JSONL publishing logs (per-day) |
| `Publishing/Analytics-Collector/analytics-store.json` | Normalized, deduplicated event store |
| `Analytics/kpi-{date}.json` | Daily KPI snapshots |
| `Analytics/kpi-history.json` | Historical KPI tracker (90-day rolling) |
| `Analytics/live-metrics.json` | Real-time metrics snapshot |
| `Dashboard/analytics-dashboard-{date}.md` | Human-readable analytics dashboards |
| `Analytics/performance-dashboard-{date}.json` | Machine-readable performance data |

---

## 7. Future Roadmap

| Phase | Description |
|---|---|
| **Current** | JSONL logs → AnalyticsCollector → JSON store → KPIs |
| **Near-term** | Add database backend (SQLite) for query performance |
| **Medium-term** | ClickHouse for time-series analytics on high-volume data |
| **Long-term** | Real-time streaming ingestion, alert engine, per-system dashboards |

---

*Last updated: 2026-07-20*
