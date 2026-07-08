# Business Reporting System

> **Purpose:** Unified business reporting engine that aggregates data from across the Business-OS analytics ecosystem and produces structured reports.
> **Owner:** Operations / Analytics
> **Status:** Part 12 — Complete

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                       CLI (cli.py)                                    │
│  daily | weekly | monthly | executive | all | render | validate      │
└─────────────────────┬───────────────────────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────────────────────┐
│                    Report Generator (report_generator.py)             │
│  ┌─────────────────┐  ┌──────────────┐  ┌────────────────────────┐  │
│  │ Data Collection  │  │  Aggregation │  │  Report Generation     │  │
│  │  - KPI files     │  │  - Compute   │  │  - Daily Summary      │  │
│  │  - Revenue files │  │    KPIs      │  │  - Weekly Performance │  │
│  │  - Live metrics  │  │  - Score     │  │  - Monthly Review     │  │
│  │  - Content memory│  │    completeness│ - Executive Snapshot   │  │
│  │  - Part 10/11    │  │  - Generate  │  │  - Markdown Rendering │  │
│  │    exports       │  │    recs      │  └────────────────────────┘  │
│  └─────────────────┘  └──────────────┘                               │
└─────────────────────────────────────────────────────────────────────┘
                      │
                      ▼
           Analytics/reports/
           ├── daily/       daily-summary-YYYY-MM-DD.json
           ├── weekly/      weekly-report-YYYY-MM-DD.json
           ├── monthly/     monthly-review-YYYY-MM-DD.json
           └── latest-*.json
```

## Data Sources

| Source | Path | Status |
|--------|------|--------|
| Daily KPIs | `Analytics/kpi-YYYY-MM-DD.json` | Core |
| KPI History | `Analytics/kpi-history.json` | Core |
| Live Metrics | `Analytics/live-metrics.json` | Core |
| Revenue Dashboards | `Analytics/revenue/revenue-dashboard-*.json` | Core |
| Latest Revenue | `Analytics/revenue/latest-revenue.json` | Core |
| Content Memory | `Analytics/content-memory.json` | Core |
| Publishing Stats (Part 10) | `Analytics/revenue/publishing-stats.json` | Optional |
| Email/Sales Stats (Part 11) | `Analytics/revenue/email-sales-stats.json` | Optional |

## Usage

### CLI

```bash
# Generate daily summary
python cli.py daily

# Generate weekly report
python cli.py weekly

# Generate monthly review
python cli.py monthly

# Generate executive snapshot
python cli.py executive

# Generate all reports
python cli.py all

# Render a JSON report as markdown
python cli.py render Analytics/reports/daily/daily-summary-2026-07-07.json

# Validate system config
python cli.py validate

# List available data sources
python cli.py sources

# JSON output (all commands support --json)
python cli.py daily --json
```

### Programmatic Usage

```python
from report_generator import ReportGenerator

gen = ReportGenerator()

# Generate reports
daily = gen.daily_summary()
weekly = gen.weekly_report()
monthly = gen.monthly_review()
exec_snap = gen.executive_snapshot()

# Render as markdown
markdown = ReportGenerator.to_markdown(daily)
print(markdown)
```

## Report Types

| Report | Frequency | Audience | Content |
|--------|-----------|----------|---------|
| Daily Summary | Every cycle | Operations | Queue, posts, revenue, platform breakdown, rolling metrics |
| Weekly Performance | Weekly | Management | Revenue trends, queue trends, content output, platform distribution |
| Monthly Review | Monthly | Executive | Full analysis: revenue, operations, content, growth, recommendations |
| Executive Snapshot | On demand | CEO/Strategy | Health indicators, key metrics, alerts, system status |

## Data Storage

| Path | Content |
|------|---------|
| `Analytics/reports/daily/daily-summary-YYYY-MM-DD.json` | Daily structured report |
| `Analytics/reports/weekly/weekly-report-YYYY-MM-DD.json` | Weekly structured report |
| `Analytics/reports/monthly/monthly-review-YYYY-MM-DD.json` | Monthly structured report |
| `Analytics/reports/latest-daily.json` | Latest daily report (overwritten) |
| `Analytics/reports/latest-weekly.json` | Latest weekly report (overwritten) |
| `Analytics/reports/latest-monthly.json` | Latest monthly review (overwritten) |
| `Analytics/reports/latest-executive_snapshot.json` | Latest executive snapshot (overwritten) |
| `Analytics/reports/report-YYYY-MM-DD.md` | Markdown version of daily report |

## Graceful Degradation

The system is designed to work even when data sources are missing:
- Missing files return `None` — no crashes
- Sources missing from pre-production pipelines (Publishing, Email-Sales) return empty data
- Data completeness is scored (X/7) in every report
- Recommendations include integration actions for missing sources
