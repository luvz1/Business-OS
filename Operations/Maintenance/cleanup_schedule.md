# Maintenance Cleanup Schedule

> **Purpose:** Defines cleanup schedules for automated maintenance operations.
> **Owner:** Operations Manager

## Automated Cleanup Tasks

| Task | Frequency | Retention | Action |
|------|-----------|-----------|--------|
| Log rotation | When >10MB | Archives + keeps 30 days | compress + truncate |
| Log purge | Weekly | 30 days | delete old archives |
| Temp file cleanup | Weekly | 24h since last use | delete *.pyc |
| State compaction | Weekly | 30 entries max | truncate history |
| KPI history prune | Weekly | 90 days | truncate arrays |
| Product output archive | Monthly | 90 days | delete old JSON |
| Backup verification | Daily | — | check integrity |

## Weekly Windows

Maintenance runs every Sunday at 03:00 (off-peak):

- Quick: Log purge only (every Sunday)
- Standard: Quick + temp + state compaction + KPI pruning (1st Sunday)
- Full: All tasks + product archiving (1st of month)

## Manual Triggers

```bash
# Quick maintenance
python Operations/Maintenance/maintenance_runner.py --quick

# Full deep maintenance
python Operations/Maintenance/maintenance_runner.py --full

# Check if maintenance is due
python Operations/Maintenance/maintenance_runner.py --schedule
```
