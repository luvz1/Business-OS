# Analytics-System — Overview

> **Purpose:** Real-world analytics pipeline that ingests publishing logs, normalizes events, aggregates KPIs, detects anomalies, generates alerts, and powers dashboards.
> **Owner:** Analytics-Agent / Master-Orchestrator

---

## 1. System Purpose

The Analytics-System collects, normalizes, and aggregates publishing performance data from all social media platforms. It provides the data backbone for the CEO Dashboard, anomaly detection, department health checks, automated KPI reporting, and cross-module analytics (funnels, forecasting, marketing, content, customer, products, revenue, exports).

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
  - Normalizes platform names → canonical set
  - Writes: analytics-store.json
     │
ANALYTICS ENGINE
─────────────────────────────────────
analytics_pipeline.py (orchestrator)
  Stage 1: Ingestion
  Stage 2: KPI aggregation
  Stage 3: Anomaly detection + alerts
  Stage 4: CEO dashboard

ANALYTICS MODULES (Businesses/DPB/Analytics/)
─────────────────────────────────────
validate/core.py     — Data quality validation (7 checks)
events/core.py       — Event system (emit, list, filter, stats)
anomalies/core.py    — 4 detector types (failure, volume, silence, consecutive)
alerts/core.py       — Alert lifecycle (create, acknowledge, resolve)
dashboards/ceo.py    — CEO Dashboard engine
kpi/core.py          — KPI calculation engine
funnels/core.py      — Conversion funnel analysis
forecasting/core.py  — Trend-based forecasting
marketing/core.py    — Platform performance analysis
content/core.py      — Content publishing analysis
customer/core.py     — Audience/reach analytics
products/core.py     — Product publishing analytics
revenue/core.py      — Revenue tracking & projections
exports/core.py      — CSV, JSON, summary exports
     │
OUTPUT LAYER
─────────────────────────────────────
analytics-store.json         — Normalized event store
kpi-{date}.json              — Daily KPI snapshot
live-metrics.json             — Real-time metrics
kpi-history.json              — 90-day rolling history
alerts-store.json             — Alert records
events/events.jsonl           — Event log (append-only)
Dashboard/ceo-dashboard-{date}.md   — Executive briefing
Dashboard/ceo-dashboard-{date}.json — Machine-readable dashboard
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
| **Analytics Collector** | `Businesses/Digital-Products-Business/Publishing/Analytics-Collector/analytics_collector.py` | Ingests JSONL logs, deduplicates, normalizes to standard schema |
| **Analytics Store** | `Businesses/Digital-Products-Business/Publishing/Analytics-Collector/analytics-store.json` | Single source of truth — normalized event records |
| **Analytics Pipeline** | `Scripts/analytics_pipeline.py` | Orchestrated pipeline — ingest → KPIs → anomalies → dashboard |
| **Validation Engine** | `Businesses/DPB/Analytics/validate/core.py` | 7 data quality checks (fields, platforms, actions, timestamps, duplicates, freshness) |
| **Event System** | `Businesses/DPB/Analytics/events/core.py` | Structured event log with emit, list, filter, stats |
| **Anomaly Detection** | `Businesses/DPB/Analytics/anomalies/core.py` | 4 detector types: failure spikes, volume drops, platform silence, consecutive failures |
| **Alerts System** | `Businesses/DPB/Analytics/alerts/core.py` | Alert lifecycle: open → acknowledged → resolved, persists to alerts-store.json |
| **CEO Dashboard** | `Businesses/DPB/Analytics/dashboards/ceo.py` | Executive briefing markdown + JSON generation |
| **KPI Engine** | `Businesses/DPB/Analytics/kpi/core.py` | Dedicated KPI calculation and history management |
| **Funnel Analyzer** | `Businesses/DPB/Analytics/funnels/core.py` | Conversion funnel tracking (schedule → publish) |
| **Forecast Engine** | `Businesses/DPB/Analytics/forecasting/core.py` | Simple moving average + trend forecasting |
| **Marketing Analytics** | `Businesses/DPB/Analytics/marketing/core.py` | Per-platform performance analysis |
| **Content Analytics** | `Businesses/DPB/Analytics/content/core.py` | Content publishing metrics |
| **Customer Analytics** | `Businesses/DPB/Analytics/customer/core.py` | Audience reach and engagement |
| **Product Analytics** | `Businesses/DPB/Analytics/products/core.py` | Product publishing performance |
| **Revenue Tracker** | `Businesses/DPB/Analytics/revenue/core.py` | Revenue snapshots and projections |
| **Exports** | `Businesses/DPB/Analytics/exports/core.py` | CSV, JSON, and summary report exports |
| **Monitor** | `Systems/Execution-Engine/monitor.py` | 15-minute health checks, legacy KPI aggregation (now reads analytics store) |
| **Analytics-Agent** | `Agents/Analytics-Agent/agent.py` | Automated dashboards, trend analysis, KPI reporting |

---

## 4. Data Flow

1. **Log files written**: Publishing engines write JSONL to `Businesses/DPB/Analytics/posting-logs/` (primary) and `Analytics/publishing-logs/` (legacy)
2. **Ingestion**: `analytics_collector.py` scans log dirs, deduplicates, normalizes platforms → writes `analytics-store.json`
3. **KPI aggregation**: `analytics_pipeline.py` reads analytics store → computes daily KPIs → writes `kpi-{date}.json`
4. **Anomaly detection**: Pipeline reads store → runs 4 detectors → creates alerts in `alerts-store.json`
5. **CEO dashboard**: Pipeline reads store + KPI history + alerts + revenue → writes markdown + JSON briefing
6. **Module analytics**: Individual modules (funnels, marketing, content, etc.) can run independently against the store

---

## 5. Analytics Module Map

| Module | Purpose | Entry Point |
|---|---|---|
| validate | Data quality (7 checks) | `python -m validate.core` |
| events | Event logging | `python -m events.core` |
| anomalies | Anomaly detection | `python -m anomalies.core` |
| alerts | Alert lifecycle | `python -m alerts.core` |
| kpi | KPI calculation | `python -m kpi.core` |
| dashboards | CEO Dashboard | `python -m dashboards.ceo` |
| funnels | Conversion funnels | `python -m funnels.core` |
| forecasting | Trend forecasting | `python -m forecasting.core` |
| marketing | Platform analysis | `python -m marketing.core` |
| content | Content metrics | `python -m content.core` |
| customer | Audience analytics | `python -m customer.core` |
| products | Product analytics | `python -m products.core` |
| revenue | Revenue tracking | `python -m revenue.core` |
| exports | Data exports | `python -m exports.core` |

---

## 6. Agent Interactions

| Agent | Role |
|---|---|
| **Analytics-Agent** | Owns the analytics pipeline, generates dashboards and trend analysis |
| **Master-Orchestrator** | Dispatches analytics department daily via `dispatch_map` |
| **CEO Dashboard** | Consumes KPI + alert data for executive briefing |
| **All Agents** | Consume dashboard files for data-informed decisions |

---

## 7. File Locations

| Path | Content |
|---|---|
| `Businesses/DPB/Analytics/posting-logs/` | Raw JSONL posting logs (primary, actively written — per-day and consolidated) |
| `Analytics/publishing-logs/` | Raw JSONL publishing logs (legacy — last updated Jul 17) |
| `Businesses/DPB/Publishing/Analytics-Collector/analytics-store.json` | Normalized, deduplicated event store |
| `Analytics/kpi-{date}.json` | Daily KPI snapshots |
| `Analytics/kpi-history.json` | Historical KPI tracker (90-day rolling) |
| `Analytics/live-metrics.json` | Real-time metrics snapshot |
| `Businesses/DPB/Analytics/alerts/alerts-store.json` | Alert records |
| `Businesses/DPB/Analytics/events/events.jsonl` | Event log (append-only) |
| `Dashboard/ceo-dashboard-{date}.md` | Executive daily briefing |
| `Dashboard/ceo-dashboard-{date}.json` | Machine-readable dashboard |
| `Businesses/DPB/Analytics/validate/` | Validation reports |
| `Businesses/DPB/Analytics/funnels/` | Funnel reports |
| `Businesses/DPB/Analytics/forecasting/` | Forecast reports |
| `Businesses/DPB/Analytics/marketing/` | Marketing reports |
| `Businesses/DPB/Analytics/content/` | Content reports |
| `Businesses/DPB/Analytics/customer/` | Customer reports |
| `Businesses/DPB/Analytics/products/` | Product reports |
| `Businesses/DPB/Analytics/revenue/` | Revenue reports |
| `Businesses/DPB/Analytics/exports/` | Export files |

---

*Last updated: 2026-07-20 — path corrections*
