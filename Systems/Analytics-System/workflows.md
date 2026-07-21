# Analytics-System — Workflows

> **Purpose:** Standard operating workflows for the real analytics pipeline.
> **Owner:** Analytics-Agent

---

## 1. Analytics Full Cycle

**Entry point:** `python Scripts/analytics_pipeline.py`

```
1. INGESTION (stage_ingest)
   ├── AnalyticsCollector scans all 3 log directories
   ├── Deduplicates by (post_id, action, timestamp)
   ├── Normalizes events + platforms
   └── Writes analytics-store.json

2. KPI AGGREGATION (stage_kpi)
   ├── Reads analytics-store.json
   ├── Counts: total, today, successes, failures
   ├── Aggregates: per-platform stats
   ├── Writes: kpi-{date}.json, live-metrics.json
   └── Updates: kpi-history.json (90-day rolling)

3. ANOMALY DETECTION (stage_anomaly_scan)
   ├── Runs 4 detectors: failure spikes, volume drops, silence, consecutive fails
   ├── Routes anomalies to alerts system
   └── Creates persistable alerts in alerts-store.json

4. CEO DASHBOARD (stage_dashboard)
   ├── Reads analytics-store.json + kpi-history + alerts
   ├── Builds executive briefing with tables + trends
   ├── Saves: Dashboard/ceo-dashboard-{date}.md
   └── Saves: Dashboard/ceo-dashboard-{date}.json
```

### Skip flags

| Flag | Effect |
|------|--------|
| `--ingest-only` | Only stage 1 |
| `--kpi-only` | Only stage 2 |
| `--no-anomaly-scan` | Skip stage 3 |
| `--no-dashboard` | Skip stage 4 |

### Standalone flags

| Flag | Effect |
|------|--------|
| `--summary` | Quick console summary (no ingest) |
| `--renormalize` | Fix platform names on existing records |
| `--reingest` | Clear store + re-ingest all logs |
| `--validate` | Run data quality validation |
| `--anomaly-scan` | Run anomaly detection + alerts only |
| `--dashboard` | Generate CEO dashboard only |
| `--events` | Show event system stats |
| `--export-csv` | Export records as CSV |
| `--export-json` | Export records as JSON |

---

## 2. Ingestion Workflow

**Entry point:** `python Scripts/analytics_pipeline.py --ingest-only`

```
1. DISCOVER LOG FILES
   ├── Scan Businesses/DPB/Analytics/posting-logs/ for post-log-*.jsonl
   ├── Scan Businesses/DPB/Analytics/publishing-logs/ for publish-*.jsonl
   ├── Scan root Analytics/publishing-logs/ for publish-*.jsonl
   └── Also: DPB posting-logs/publish-log.jsonl

2. FOR EACH LOG FILE:
   ├── Parse JSONL lines
   ├── Extract: timestamp, platform, action/status, postId/detail
   ├── Normalize: map status/level/action → standard action
   └── Skip: empty lines, malformed JSON

3. PLATFORM NORMALIZATION
   └── Alias map: "tiktok" → "TikTok", "pinterest" → "Pinterest", etc.

4. DEDUPLICATE
   ├── Key: (post_id, action, timestamp)
   └── First occurrence wins

5. WRITE STORE
   └── analytics-store.json with record count + timestamp
```

---

## 3. KPI Generation Workflow

**Entry point:** `python Scripts/analytics_pipeline.py --kpi-only`

```
1. READ STORE
   ├── Load analytics-store.json
   └── Total records available

2. COMPUTE TODAY'S POSTS
   ├── by_date(days=1) from collector
   └── Sum: success + fail + attempt

3. COMPUTE ALL-TIME STATS
   ├── summary() for total/success/fail
   └── by_platform() for per-platform breakdown

4. COLLECT SYSTEM METRICS
   ├── check_orchestrator_state() from monitor.py
   ├── count_queue_items() from monitor.py
   └── check_disk_usage() from monitor.py

5. WRITE OUTPUTS
   ├── kpi-{date}.json — daily snapshot
   ├── live-metrics.json — real-time snapshot
   └── kpi-history.json — 90-day rolling history
```

---

## 4. Anomaly Detection & Alerts

**Entry point:** `python Scripts/analytics_pipeline.py --anomaly-scan`

```
1. DETECT anomalies
   ├── Failure rate spikes (threshold: 50% failure)
   ├── Volume drops (60% below daily avg)
   ├── Platform silence (48h+ no activity)
   └── Consecutive failures (5+ in a row)

2. CREATE alerts
   ├── Routes to Alerter.process_anomalies()
   ├── Writes to alerts-store.json
   ├── Emits events to events/events.jsonl
   └── Console logging with severity icons

3. ALERT LIFECYCLE
   ├── Status: open → acknowledged → resolved
   └── CLI: --acknowledge <id> / --resolve <id>
```

---

## 5. Quality Validation

**Entry point:** `python Scripts/analytics_pipeline.py --validate`

```
1. CHECKS (7 total)
   ├── Required fields (timestamp, platform, action)
   ├── Platform normalization (canonical names)
   ├── Valid action values
   ├── Timestamp format validation
   ├── Duplicate detection
   ├── Data freshness (records within 48h)
   └── Considers sample of records

2. OUTPUT
   ├── Pass/fail status per check
   ├── Issue count + detail
   ├── Warning count + detail
   └── Summary report with platform/action breakdown
```

---

## 6. Validation Workflow

**Entry point:** `python -m validate.core`

```
1. LOAD STORE
   └── analytics-store.json

2. RUN CHECKS
   ├── required_fields — timestamp, platform, action
   ├── platform_normalized — belongs to canonical set
   ├── valid_action — known action value
   ├── valid_timestamp — ISO format
   ├── no_duplicates — by composite key
   ├── data_freshness — at least 1 record in last 48h
   └── sample_check — examine N random records

3. REPORT
   ├── Console output via print_report()
   └── JSON save via --report flag
```

---

## 7. Event System

**Entry point:** `python -m events.core`

```
EMIT:     python -m events.core --emit <source> <type> <severity>
LIST:     python -m events.core --list
FILTER:   python -m events.core --list --source <name>
STATS:    python -m events.core --stats
CLEAR:    python -m events.core --clear

Events stored in: Analytics/events/events.jsonl (append-only)
Schema: event_id, source, type, timestamp, data, severity
```

---

## 8. Funnel Analytics

**Entry point:** `python -m funnels.core`

```
Stages tracked: schedule → publish_attempt → publish_success / publish_fail
Reports:
  - Stage conversion rates
  - Per-platform funnel breakdown
  - Records analyzed count
```

---

## 9. Forecasting

**Entry point:** `python -m forecasting.core`

```
Method: Simple moving average + linear trend
Output:
  - Daily average estimate
  - Trend factor (growth/decline)
  - N-day forecast with confidence level
Uses: kpi-history.json as data source
```

---

## 10. Marketing Analytics

**Entry point:** `python -m marketing.core`

```
Per-platform analysis:
  - Volume, success rate, share %
  - Ranked platform performance
  - Top platforms identification
```

---

## 11. Revenue Tracking

**Entry point:** `python -m revenue.core`

```
Reads: Analytics/revenue/latest-revenue.json
Outputs:
  - Current revenue snapshot
  - Daily average (30-day projection)
  - Monthly / annual projections
```

---

## 12. Exports

**Entry point:** `python -m exports.core` or `python Scripts/analytics_pipeline.py --export-csv`

```
Formats:
  - CSV: all records as rows
  - JSON: full export with summary
  - TXT: plain-text summary report
```

---

## 13. CEO Dashboard Generation

**Entry point:** `python Scripts/analytics_pipeline.py --dashboard`

```
1. READ ANALYTICS STORE
   ├── Total records, successes, failures
   └── Today's records

2. PLATFORM BREAKDOWN
   └── Per-platform: total, success, fail, rate (sorted)

3. KPI TREND
   └── First/last day, posts today, all-time, days tracked

4. ALERTS STATUS
   ├── Open, critical, warning counts
   └── Reads alerts-store.json

5. REVENUE (if available)
   └── Total revenue from latest-revenue.json

6. WRITE
   ├── Dashboard/ceo-dashboard-{date}.md
   └── Dashboard/ceo-dashboard-{date}.json
```

**Standalone:** `python -m dashboards.ceo`

---

## 14. Monitor Health Check

**Entry point:** `python Systems/Execution-Engine/monitor.py`

```
1. COLLECT METRICS
   ├── Queue item count from manifest.json
   ├── Post counts from analytics store
   ├── Orchestrator state from .orchestrator-state.json
   └── MCP server health (ping each server)

2. UPDATE DASHBOARD FILES
   ├── system-overview.md (if not existing)
   ├── health-summary.md
   └── live-metrics.json

3. CACHE STATE
   └── .monitor-cache.json with timestamp

SCHEDULE: Every 15 minutes via Windows Task Scheduler
```

---

## 15. Data Re-normalization

**Entry point:** `python Scripts/analytics_pipeline.py --renormalize`

```
Fixes existing records' platform names to canonical form:
  - "tiktok" → "TikTok", "instagram_stories" → "Instagram Story", etc.
  - In-place update of analytics-store.json
  - No re-ingestion needed

For full reset: --reingest flag clears store + re-ingests all logs
```

---

*Last updated: 2026-07-20*
