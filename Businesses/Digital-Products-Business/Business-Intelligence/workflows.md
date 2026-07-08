# Business Intelligence — Workflows

> **Purpose:** Standard operating workflows for all business intelligence operations.
> **Owner:** Business Intelligence Department

---

## Workflow 1: Daily Intelligence Report (07:00 Daily)

```
Trigger: 07:00 daily
Inputs:
  ├── Gumroad sales data (previous day)
  ├── Google Search Console data (previous day)
  ├── Social media analytics (previous day)
  ├── Content performance data (previous day)
  └── Data source health status

Process:
  1. Collect all data sources (pull/refresh)
  2. Verify data freshness and completeness
  3. Calculate daily metrics: revenue, visits, engagement
  4. Compare metrics vs targets and prior periods
  5. Detect anomalies (drops, spikes, trends)
  6. Identify any opportunity signals
  7. Compile intelligence report JSON
  8. Route to Executive Decision Department

Output: intelligence-report.json → Executive Decision Department
```

## Workflow 2: Opportunity Signal Detection (Continuous)

```
Trigger: Data collection completes OR external signal received
Inputs:
  ├── Daily metrics (revenue, traffic, engagement)
  ├── Market research findings
  ├── Competitor activity
  ├── Content performance outliers
  └── Search trend changes

Process:
  1. Evaluate signal against opportunity criteria
  2. Score signal on: demand, audience fit, feasibility, revenue potential
  3. If score ≥ threshold → create opportunity signal
  4. Add evidence sources with confidence ratings
  5. Estimate impact and effort
  6. Route to Executive Decision Department and Product Factory

Output: opportunity-signal.json → Executive Decision + Product Factory
```

## Workflow 3: Anomaly Alert (As Needed)

```
Trigger: Metric deviates beyond configured threshold
Inputs:
  ├── Current metric value
  ├── Expected range (baseline ± threshold)
  ├── Prior period comparison
  └── Related metrics for context

Process:
  1. Validate anomaly (check data quality — not a collection error)
  2. Determine severity: Critical / High / Medium / Low
  3. Identify likely causes (correlate with other data)
  4. Create anomaly alert with context and severity
  5. Route to Executive Decision Department

Output: anomaly-alert.json → Executive Decision Department
```

## Workflow 4: Weekly Performance Review (Saturday 12:00)

```
Trigger: Saturday 12:00 weekly
Inputs:
  ├── Daily reports (past 7 days)
  ├── Weekly revenue totals
  ├── Weekly content performance
  ├── Social media weekly summary
  ├── Competitor intelligence digest
  └── Trend analysis (7-day vs prior 7-day)

Process:
  1. Aggregate daily data into weekly summary
  2. Calculate week-over-week changes for all metrics
  3. Identify top 3 wins and top 3 concerns
  4. Review trend directions (up, down, flat)
  5. Generate trend report
  6. Compile and route to Executive Decision Department

Output: trend-report.json → Executive Decision Department
```

## Workflow 5: Data Source Health Check (Daily, Before Reports)

```
Trigger: 06:45 daily (before intelligence report generation)
Inputs:
  ├── API response status codes
  ├── Data freshness timestamps
  ├── Collection success/failure count
  └── Error logs

Process:
  1. Ping each data source for connectivity
  2. Check last successful data collection timestamp
  3. Flag sources with stale or missing data
  4. Report health status in daily report
  5. Escalate failed sources to Maintenance Department

Output: Data source health section in daily intelligence report
```

## Workflow 6: Ad-Hoc Research Request (On Demand)

```
Trigger: Request from Executive Decision Department
Inputs:
  ├── Research question from Executive
  ├── Scope and constraints
  └── Deadline

Process:
  1. Clarify research question and scope
  2. Identify best data sources (web search, scraping, internal data)
  3. Collect and analyze data
  4. Document findings with evidence and confidence levels
  5. Route findings to requesting department

Output: Research findings structured as evidence sources
```
