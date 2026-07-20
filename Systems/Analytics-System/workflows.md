# Analytics-System — Workflows

> **Purpose:** Standard operating workflows for the real analytics pipeline.
> **Owner:** Analytics-Agent

---

## 1. Analytics Full Cycle

**Entry point:** `python Scripts/analytics_pipeline.py` (or `python Agents/Analytics-Agent/agent.py --full-cycle`)

```
1. INGESTION (stage_ingest)
   ├── AnalyticsCollector scans all 3 log directories
   ├── Deduplicates by (post_id, action, timestamp)
   ├── Normalizes events to standard actions
   └── Writes analytics-store.json

2. KPI AGGREGATION (stage_kpi)
   ├── Reads analytics-store.json
   ├── Counts: total, today, successes, failures
   ├── Aggregates: per-platform stats
   ├── Writes: kpi-{date}.json, live-metrics.json
   └── Updates: kpi-history.json (90-day rolling)

3. DASHBOARD GENERATION (generate_dashboard)
   ├── Segments records into 7-day and 30-day windows
   ├── Computes success rates per window
   ├── Ranks top 10 platforms by activity
   ├── Builds daily breakdown (last 14 days)
   ├── Saves: performance-dashboard-{date}.json
   └── Saves: analytics-dashboard-{date}.md

4. TREND ANALYSIS (analyze_trends)
   ├── Compares this week vs last week activity
   ├── Computes absolute and percentage change
   ├── Aggregates per-platform 7-day and 30-day stats
   └── Saves: trend-analysis-{date}.json

5. SUMMARY (print_summary)
   ├── Tabular output: platform, total, success, fail, rate
   ├── Last 7 days daily breakdown
   └── Data quality flags (missing fields)
```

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

3. DEDUPLICATE
   ├── Key: (post_id, action, timestamp)
   ├── First occurrence wins
   └── Updates existing record if id/timestamp match

4. WRITE STORE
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

## 4. Dashboard Generation Workflow

**Entry point:** `python Agents/Analytics-Agent/agent.py --dashboard`

```
1. LOAD ANALYTICS STORE
   ├── Auto-ingest if store is empty
   └── Load all records

2. COMPUTE OVERVIEW
   ├── Total records, successes, failures, rate
   ├── Unique platforms
   └── Last activity timestamp

3. TIME SEGMENTATION
   ├── Last 7 days: sliding window from now
   ├── Last 30 days: sliding window from now
   └── Per-window: total, success, failed, rate

4. PLATFORM RANKING
   ├── Sort platforms by total activity
   └── Top 10 platforms

5. DAILY BREAKDOWN
   └── Last 14 days: per-day totals

6. WRITE OUTPUTS
   ├── JSON: Analytics/performance-dashboard-{date}.json
   └── Markdown: Dashboard/analytics-dashboard-{date}.md
```

---

## 5. Trend Analysis Workflow

**Entry point:** `python Agents/Analytics-Agent/agent.py --trends`

```
1. DEFINE WINDOWS
   ├── This week: [now - 7 days, now]
   └── Last week: [now - 14 days, now - 7 days]

2. COUNT PER WINDOW
   ├── Per window: total, success, failed
   └── Classify by action type

3. COMPUTE CHANGE
   ├── Absolute delta (this_week - last_week)
   └── Percentage change (delta / last_week * 100)

4. PLATFORM ANALYSIS
   ├── by_platform() for all-time
   ├── last_7_days() for recent activity
   └── last_30_days() for medium window

5. SAVE + REPORT
   ├── trend-analysis-{date}.json
   └── Console summary: counts, change, platform count
```

---

## 6. Monitor Health Check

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

## 7. CEO Dashboard Generation

**Entry point:** `python Businesses/DPB/CEO-Dashboard/ceo_dashboard.py`

```
1. READ KPI FILES
   ├── Latest kpi-{date}.json for current snapshot
   └── kpi-history.json for historical trends

2. GENERATE BRIEFING
   ├── Daily KPI summary
   ├── Department health status
   ├── Queue status
   └── Publisher performance

3. WRITE
   └── Dashboard/ceo-dashboard-{date}.md
```

---

*Last updated: 2026-07-20*
