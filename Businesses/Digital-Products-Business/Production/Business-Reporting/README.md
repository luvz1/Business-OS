# Business Reporting System

> **Purpose:** Unified business reporting engine that aggregates data from across the Business-OS analytics ecosystem and produces structured reports.
> **Owner:** Operations / Analytics
> **Status:** Phase 7 — Complete (16 report types)

## Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                      CLI (cli.py)                                       │
│  daily | weekly | monthly | executive | ceo | hourly | morning          │
│  afternoon | evening | revenue | publishing | department | automation    │
│  learning | health | dashboard | all | render | validate | sources      │
└──────────────────────┬──────────────────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────────────────┐
│                    Report Generator (report_generator.py)                │
│  ┌─────────────────┐  ┌──────────────┐  ┌──────────────────────────┐   │
│  │ Data Collection  │  │  Aggregation │  │  Report Generation       │   │
│  │  - KPI files     │  │  - Compute   │  │  - Daily Summary        │   │
│  │  - Revenue files │  │    KPIs      │  │  - Weekly Performance   │   │
│  │  - Live metrics  │  │  - Score     │  │  - Monthly Review       │   │
│  │  - Content memory│  │    completeness│  - Executive Snapshot    │   │
│  │  - Part 10/11    │  │  - Generate  │  │  - CEO Daily Briefing   │   │
│  │    exports       │  │    recs      │  │  - 11 More Report Types │   │
│  │  - Health.json   │  └──────────────┘  │  - Markdown Rendering   │   │
│  │  - State files   │                     └──────────────────────────┘   │
│  │  - Schedule/     │                                                    │
│  │    History       │                                                    │
│  └─────────────────┘                                                     │
└──────────────────────────────────────────────────────────────────────────┘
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
| Health Data | `Master-Orchestrator/health.json` | Core |
| Department State | `Master-Orchestrator/orchestrator_state.json` | Core |
| Publishing Schedule | `output/publishing/schedule.json` | Core |
| Publishing History | `output/publishing/history.jsonl` | Core |

## CLI Usage

```bash
# Core reports
python cli.py daily              # Daily summary — queue, posts, revenue
python cli.py weekly             # Weekly performance — revenue trends
python cli.py monthly            # Monthly business review
python cli.py executive          # Executive snapshot

# Phase 7 — CEO & operational reports
python cli.py ceo                # CEO Daily Briefing (06:00 mandatory, 40+ metrics)
python cli.py hourly [hour]      # Hourly KPI snapshot
python cli.py morning            # Yesterday results + today's plan
python cli.py afternoon          # Midday progress check
python cli.py evening            # End-of-day + overnight heavy AI plan

# Phase 7 — Specialised reports
python cli.py revenue            # Deep revenue analysis (60-day lookback)
python cli.py publishing         # Platform publishing stats
python cli.py department         # Per-department health
python cli.py automation         # Automation execution stats
python cli.py learning           # Continuous learning patterns
python cli.py health             # Business health composite score
python cli.py dashboard          # Executive dashboard

# Utility
python cli.py all                # Generate all 16 report types
python cli.py render <file>      # Render a JSON report as markdown
python cli.py validate           # Validate reporting system config
python cli.py sources            # List available data sources

# JSON output (all commands)
python cli.py ceo --json
```

### Programmatic Usage

```python
from report_generator import ReportGenerator

gen = ReportGenerator()

# Generate any report
ceo = gen.ceo_daily_briefing()
revenue = gen.revenue_report()
health = gen.business_health_report()
dashboard = gen.executive_dashboard()

# Render as markdown
markdown = ReportGenerator.to_markdown(ceo)
print(markdown)

# Export all reports
result = gen.export_fresh()
```

## Report Types (16 Total)

### Core Reports (4)

| Report | Frequency | Audience | Key Metrics |
|--------|-----------|----------|-------------|
| Daily Summary | Every cycle | Operations | Queue, posts, revenue, platform breakdown, rolling metrics |
| Weekly Performance | Weekly | Management | Revenue trends, queue trends, content output, platform distribution |
| Monthly Review | Monthly | Executive | Full analysis: revenue, operations, content, growth, recommendations |
| Executive Snapshot | On demand | CEO/Strategy | Health indicators, key metrics, alerts, system status |

### CEO & Operational Reports (5)

| Report | Frequency | Audience | Key Metrics |
|--------|-----------|----------|-------------|
| CEO Daily Briefing | **06:00 MANDATORY** | CEO | 40+ metrics: revenue (today/this week/month/all-time), products, content, publishing, engagement, platform performance, experiments, department health, system health composite (5 dimensions), infrastructure (render capacity, API credits), errors, recommendations, today's plan (forecast, upcoming publishes, priorities) |
| Hourly Report | Every hour | Operations | Posts published, revenue today, queue, streak, overall health |
| Morning Report | 05:00 | Management | Yesterday's revenue/posts, today's queue/scheduled publishes |
| Afternoon Report | 13:00 | Management | Midday progress vs target, queue remaining, on-track flag, alerts |
| Evening Report | 22:30 | Operations | Day summary (revenue, sales, posts, queue, streak), overnight heavy AI plan |

### Specialised Reports (7)

| Report | Frequency | Audience | Key Metrics |
|--------|-----------|----------|-------------|
| Revenue Report | On demand | Finance | 60-day lookback, avg daily revenue, best/worst day, anomaly detection (<50% avg) |
| Publishing Report | On demand | Operations | Today's posts by platform, history by platform/status, upcoming publishes |
| Department Report | On demand | Management | Per-department health/status/last_run/successes/failures from orchestrator state |
| Automation Report | On demand | Operations | Days run, streak, success rate, completed/failed tasks |
| Learning Report | On demand | Research | Iterations, quality history entries, unique hooks, themes, improvements |
| Business Health Report | On demand | CEO | Composite score breakdown (5 dimensions), trend history, status classification |
| Executive Dashboard | On demand | CEO | Compact summary: revenue (today/weekly/monthly), sales, AOV, health, queue, streak, status flags |

## Data Storage

| Path | Content |
|------|---------|
| `Analytics/reports/daily/daily-summary-YYYY-MM-DD.json` | Daily structured report |
| `Analytics/reports/weekly/weekly-report-YYYY-MM-DD.json` | Weekly structured report |
| `Analytics/reports/monthly/monthly-review-YYYY-MM-DD.json` | Monthly structured report |
| `Analytics/reports/latest-daily.json` | Latest daily report (overwritten) |
| `Analytics/reports/latest-weekly.json` | Latest weekly report (overwritten) |
| `Analytics/reports/latest-monthly.json` | Latest monthly review (overwritten) |
| `Analytics/reports/latest-ceo_daily_briefing.json` | Latest CEO briefing (overwritten) |
| `Analytics/reports/latest-executive_snapshot.json` | Latest executive snapshot (overwritten) |
| `Analytics/reports/latest-business_health_report.json` | Latest health report (overwritten) |
| `Analytics/reports/latest-executive_dashboard.json` | Latest dashboard (overwritten) |
| `Analytics/reports/latest-revenue_report.json` | Latest revenue report (overwritten) |
| `Analytics/reports/latest-publishing_report.json` | Latest publishing report (overwritten) |
| `Analytics/reports/latest-department_report.json` | Latest department report (overwritten) |
| `Analytics/reports/latest-automation_report.json` | Latest automation report (overwritten) |
| `Analytics/reports/latest-learning_report.json` | Latest learning report (overwritten) |
| `Analytics/reports/report-YYYY-MM-DD.md` | Markdown version of daily report |
| `Production/Business-Reporting/output/` | Phase 7 report output directory |

## CEO Daily Briefing — Metric Map

The CEO Daily Briefing includes 40+ individual metrics across these sections:

| Section | Metrics |
|---------|---------|
| Revenue | today, this_week, this_month, total_all_time, total_sales, aov, daily_avg, weekly_trend_pct |
| Products | created, improved |
| Content Production | videos, images, articles, learning_iterations, hooks, themes_covered |
| Publishing | posts_today, total_publishes, emails_sent |
| Engagement | total_followers, followers_gained, leads_captured |
| Sales Performance | today_sales, total_sales, aov, conversion_rate |
| Platform Performance | best_platform, worst_platform, by_volume |
| Experiments | completed, running |
| Departments | active, partial, inactive, health_score, healthy_count, total_count, detail |
| System Health | overall, department_health, revenue_health, current_revenue, revenue_target, success_rate_health, queue_health, pending_tasks, task_health, completed_tasks, failed_tasks |
| Infrastructure | render_capacity, render_available, api_credits |
| Errors | last_error, recent_failures |
| Today's Plan | revenue_forecast, month_forecast, upcoming_publishes, priority_actions |
| Meta | date, generated_at, report_type, metrics_included (40+ names) |

## Graceful Degradation

The system is designed to work even when data sources are missing:
- Missing files return `None` — no crashes
- All health scores are clamped to [0, 100] at collection time
- Sources missing from pre-production pipelines return empty data
- Every report has its own `_meta/metrics_included` counter
