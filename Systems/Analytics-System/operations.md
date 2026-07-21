# Analytics-System — Operations & Protocols

> **Purpose:** Operational procedures for running and maintaining the real analytics pipeline.
> **Owner:** Analytics-Agent

---

## 1. Daily Operations

### Full Analytics Pipeline

```bash
# Run the full cycle manually
python Scripts/analytics_pipeline.py

# Or use the Analytics-Agent for dashboards + trends too
python Agents/Analytics-Agent/agent.py --full-cycle
```

**Expected output:**
```
[ANALYTICS] ================================================
[ANALYTICS] ANALYTICS PIPELINE
[ANALYTICS] Stage 1: Ingesting log files...
[ANALYTICS]   Sources processed: 4
[ANALYTICS]   DPB posting-logs: 12 records
[ANALYTICS]   DPB publishing-logs: 8 records
[ANALYTICS]   Root publishing-logs: 25 records
[ANALYTICS]   Total records in store: 45
[ANALYTICS] Stage 2: Aggregating daily KPIs...
[ANALYTICS]   Live metrics saved: C:\...\Analytics\live-metrics.json
[ANALYTICS]   KPI file saved: C:\...\Analytics\kpi-2026-07-20.json
[ANALYTICS]   KPI history updated (N entries)
[ANALYTICS] Ingested 45 total records
[ANALYTICS] Posts today: 12, Total: 45, Days automated: 4
[ANALYTICS] Analytics pipeline complete.
```

### Check Analytics Summary

```bash
python Scripts/analytics_pipeline.py --summary
```

### Generate Dashboard Only

```bash
python Agents/Analytics-Agent/agent.py --dashboard
```

---

## 2. Monitor Operations

The monitor runs automatically every 15 minutes via Windows Task Scheduler.

### Manual health check

```bash
python Systems/Execution-Engine/monitor.py
```

### Quick check (skip MCP health, disk usage)

```bash
python Systems/Execution-Engine/monitor.py --quick
```

### Update dashboard files only

```bash
python Systems/Execution-Engine/monitor.py --dashboard
```

### Daily KPI aggregation (scheduled at 4 AM)

```bash
python Systems/Execution-Engine/monitor.py --daily-kpi
```

---

## 3. Troubleshooting

### Analytics store is empty

```bash
# Manual ingestion
python Scripts/analytics_pipeline.py --ingest-only

# Check if log files exist
ls Businesses/DPB/Analytics/posting-logs/
ls Businesses/DPB/Analytics/publishing-logs/
ls Analytics/publishing-logs/
```

### KPI files not being generated

```bash
# Regenerate from existing store
python Scripts/analytics_pipeline.py --kpi-only
```

### Dashboard markdown not updating

```bash
python Agents/Analytics-Agent/agent.py --dashboard
```

### Monitor errors about missing modules

Check the monitor's import fallback:
```bash
# The monitor tries to import AnalyticsCollector
# If unavailable, it falls back to CSV (legacy)
# Make sure Businesses/DPB/Publishing/Analytics-Collector is accessible
```

---

## 4. Quality Gates

| Gate | Check | Action on Failure |
|------|-------|-------------------|
| Data freshness | Today's records exist in store | Run ingestion |
| Cross-source consistency | Records from all 3 log dirs present | Check each log dir |
| KPI file existence | kpi-{date}.json exists | Run kpi aggregation |
| Dashboard generation | analytics-dashboard-{date}.md exists | Run agent.py --dashboard |
| Monitor health | monitor.py exits 0 | Check error logs |
| Trend analysis | trend-analysis-{date}.json exists | Run agent.py --trends |

---

## 5. Escalation Paths

| Scenario | Detection | Auto-Response | Escalate To |
|----------|-----------|---------------|-------------|
| All log files missing | Ingestion returns 0 records | Warning in logs | Operations: check publishing engine |
| Store corruption | JSON parse error on load | Rebuild from logs | Operations: verify logs |
| Pipeline script error | ImportError or runtime exception | Log error | Development: check dependencies |
| Monitor failing repeatedly | Monitor exit code != 0 | None (task scheduler fails) | Operations: restart service |
| KPI values unchanged for days | kpi-history shows flat data | Warning in logs | Operations: check publishing |
| Disk space low on Analytics | check_disk_usage() reports >90% | Warning in health check | Infrastructure: clean up old logs |

---

## 6. Data Integration Map

| Source | Key Data | Access Method | Updated |
|--------|----------|---------------|---------|
| DPB Posting Logs | Per-post publishing status | File read (JSONL) | Per publish event |
| DPB Publishing Logs | Publishing session results | File read (JSONL) | Per publish session |
| Root Publishing Logs | Consolidated publishing events | File read (JSONL) | Per publish event |
| Queue Manifests | Content queue status | File read (JSON) | Per content day |
| Orchestrator State | Automation run history | File read (JSON) | Per daily cycle |

---

## 7. Archive & Retention

| Data | Retention | Action |
|------|-----------|--------|
| Raw JSONL logs | Indefinite | Source of truth, never deleted |
| analytics-store.json | Latest only | Rebuilt on each ingestion |
| kpi-{date}.json | Latest day | Previous day's file overwritten |
| kpi-history.json | 90-day rolling | Auto-pruned by pipeline |
| Dashboard files | Latest + current | Replaced each generation |
| Trend reports | Latest | Replaced each analysis |
| Health cache | Transient | Replaced each cycle |

---

*Last updated: 2026-07-20*
