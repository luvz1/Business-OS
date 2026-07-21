# Analytics-System — Infrastructure

> **Purpose:** Technical infrastructure for the real analytics pipeline — JSONL ingestion, JSON store, Python aggregation, markdown dashboards.
> **Owner:** Analytics-Agent

---

## 1. Current Stack

```
DATA SOURCES
─────────────────────────────────────
JSONL log files (post-log-*.jsonl, publish-*.jsonl)
   ├── Businesses/DPB/Analytics/posting-logs/
   ├── Businesses/DPB/Analytics/publishing-logs/
   └── Analytics/publishing-logs/

INGESTION LAYER
─────────────────────────────────────
AnalyticsCollector (analytics_collector.py)
   - Scans all 3 log directories
   - Deduplicates by (post_id, action, timestamp)
   - Normalizes status/level/action → standard actions
   - Writes analytics-store.json

ANALYTICS STORE
─────────────────────────────────────
File: Businesses/Digital-Products-Business/Publishing/Analytics-Collector/analytics-store.json
   Format: {"records": [...], "last_updated": "ISO timestamp"}
   Single JSON file — no database required
   ~1 KB per 100 records at current scale

PIPELINE
─────────────────────────────────────
analytics_pipeline.py
   - stage_ingest(): runs AnalyticsCollector.ingest_all()
   - stage_kpi(): aggregates records → KPI JSON files
   Callable: python Scripts/analytics_pipeline.py

OUTPUT FILES
─────────────────────────────────────
Analytics/kpi-{date}.json              — Daily KPI snapshot
Analytics/live-metrics.json            — Real-time metrics snapshot
Analytics/kpi-history.json             — 90-day rolling KPI history
Analytics/performance-dashboard-{date}.json — Machine-readable dashboard
Analytics/trend-analysis-{date}.json   — Week-over-week trends
Dashboard/analytics-dashboard-{date}.md      — Human-readable dashboard
Dashboard/health-summary.md                   — Health check summary

CONSUMERS
─────────────────────────────────────
Analytics-Agent (agent.py)
CEO Dashboard (ceo_dashboard.py)
Master-Orchestrator (department dispatch)
Monitor (monitor.py — health checks)
```

---

## 2. Data Storage

| Store | Type | Location | Retention |
|-------|------|----------|-----------|
| Raw JSONL logs | Append-only files | posting-logs/, publishing-logs/ | Indefinite (source of truth) |
| Analytics store | Single JSON file | Businesses/DPB/Publishing/Analytics-Collector/analytics-store.json | Rebuilt on ingestion |
| KPI files | JSON per day | Analytics/kpi-{date}.json | 90 days (via kpi-history) |
| Live metrics | Overwritten JSON | Analytics/live-metrics.json | Latest only |
| KPI history | Rolling JSON array | Analytics/kpi-history.json | 90-day rolling window |
| Dashboards | Markdown/JSON | Dashboard/, Analytics/ | Latest date + named files |

**Estimated size (current):** All files under 1 MB combined.

---

## 3. Log File Formats

### Post Log (post-log-*.jsonl)
```json
{"timestamp":"2026-07-20T10:00:00Z","platform":"twitter","status":"success","postId":"abc123"}
```

### Publish Log (publish-*.jsonl)
```json
{"timestamp":"2026-07-20T10:00:00Z","platform":"twitter","status":"completed","detail":"Published to 3 accounts"}
```

### Publish Log (publish-log.jsonl — DPB format)
```json
{"day":"2026-07-20","file":"day-001","platform":"twitter","status":"success","timestamp":"2026-07-20T10:00:00Z"}
```

---

## 4. Configuration

| Setting | Location | Details |
|---------|----------|---------|
| Path constants | `analytics_collector.py` | 3 log source directories |
| KPI file prefix | `analytics_pipeline.py` | `kpi-{date}.json` |
| Dashboard file prefix | `agent.py` | `analytics-dashboard-{date}.md` |
| Dispatch config | `Master-Orchestrator/orchestrator.py` | `dispatch_map["analytics"]` |
| Monitor cache | `Systems/Execution-Engine/.monitor-cache.json` | 15-min health cache |

### Key Paths (Python constants)

```
BUSINESS_DIR = Publishing/../../                 # DPB root
ROOT_DIR = BUSINESS_DIR/../..                    # Business-OS root

DPB_POSTING_LOGS    = BUSINESS_DIR / "Analytics" / "posting-logs"
DPB_PUBLISHING_LOGS = BUSINESS_DIR / "Analytics" / "publishing-logs"
ROOT_PUBLISHING_LOGS = ROOT_DIR / "Analytics" / "publishing-logs"

STORE_PATH = COLLECTOR_DIR / "analytics-store.json"
KPI_DIR    = ROOT_DIR / "Analytics"
DASHBOARD_DIR = ROOT_DIR / "Dashboard"
```

---

## 5. Dependencies

| Package | Purpose | Installed |
|---------|---------|-----------|
| Python 3.11+ | Runtime | ✓ |
| python-dotenv | Environment loading | ✓ |
| json (stdlib) | Store, KPI, live metrics | Built-in |
| datetime (stdlib) | Time-based segmentation | Built-in |
| collections (stdlib) | Grouping, aggregation | Built-in |
| pathlib (stdlib) | File system paths | Built-in |

No external databases, message queues, stream processors, or dashboard servers required.

---

## 6. Scaling Guide

| Scale | When | Action |
|-------|------|--------|
| Current | < 10K records total | File-based store works indefinitely |
| Small | 10K–100K records | analytics-store.json stays performant (< 10 MB) |
| Medium | 100K–1M records | Add SQLite backend for indexed queries |
| Large | 1M–10M records | Migrate to PostgreSQL or TimescaleDB |
| High-volume | 10M+ / streaming | ClickHouse for time-series; Kafka for ingestion |

**Current phase:** File-based (no scaling needed at current volume — all-time records are well under 10K).

---

## 7. Running the Pipeline

```bash
# Full analytics cycle
python Scripts/analytics_pipeline.py

# Ingestion only
python Scripts/analytics_pipeline.py --ingest-only

# KPI aggregation only
python Scripts/analytics_pipeline.py --kpi-only

# Analytics agent — full cycle
python Agents/Analytics-Agent/agent.py --full-cycle

# Generate dashboard only
python Agents/Analytics-Agent/agent.py --dashboard

# Trend analysis
python Agents/Analytics-Agent/agent.py --trends

# Monitor health check (runs every 15 min via Task Scheduler)
python Systems/Execution-Engine/monitor.py
```

---

## 8. Scenario Recovery

| Scenario | Impact | Recovery |
|----------|--------|----------|
| analytics-store.json corrupted | Loss of processed state | Re-run `--ingest` to rebuild from raw logs |
| Log files deleted | Loss of raw data | None — source of truth is logs |
| KPI file missing | Dashboard shows gaps | Re-run `--kpi-only` to regenerate |
| JSONL format changes | Ingestion produces no records | Update `_normalize_event()` in collector |
| pip package missing | Pipeline fails to start | Run `pip install -r requirements.txt` |

---

*Last updated: 2026-07-20 — path corrections*
