# Operations Metrics

> **Purpose:** Defines key operational metrics tracked by Operations Analytics.
> **Owner:** Operations Manager

## Core KPIs

| Metric | Definition | Target | Source |
|--------|------------|--------|--------|
| Health Score | % of health checks passing | ≥ 90% | health_checker.py |
| Reliability | Days without failure / total days | ≥ 95% | orchestrator state |
| Daily Phase Completion | % of scheduled phases completed | ≥ 80% | orchestrator state |
| Mean Time to Heal | Time from failure detection to healing action | ≤ 30 min | heal log |
| Queue Backlog | Items in Queue/ | ≤ 5 | health checker |
| Log Volume | Daily log entries | Monitor trend | operations.log |
| Backup Freshness | Hours since last backup | ≤ 28 h | backup engine |

## Data Flow

1. Each Operations subsystem writes structured logs (JSONL)
2. Health checker captures periodic snapshots → health-report.json
3. Operations Analytics aggregates → daily KPI snapshot
4. Weekly trends computed from KPI history
5. Final outputs feed CEO Dashboard

## Storage

| Data | Location | Retention |
|------|----------|-----------|
| Structured logs | Logs/operations.jsonl | 30 days (log rotation) |
| Health reports | Operations/Health/health-report.json | 90 days |
| Failure log | Operations/Recovery/failure-log.jsonl | 90 days |
| Healing log | Operations/Recovery/heal-log.jsonl | 90 days |
| KPI trends | Operations/Operations-Analytics/kpi-trend.json | 90 days |
| Backup store | Operations/Backup/backups/ | Per-backup retention |
