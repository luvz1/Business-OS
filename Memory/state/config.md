# Runtime Configuration — Memory System

> **Purpose:** Memory Manager configuration and runtime settings.
> **Last Updated:** 2026-07-17
> **Owner:** Memory Manager

---

## Engine Settings

- **Journal:** memory_journal.jsonl
- **Store:** memory_store.json
- **Search Index:** search_index.json
- **Auto Compact:** True
- **Compact Threshold:** 10000 entries

## Versioned Entities

- products
- pricing_history
- bundles
- offers
- landing_pages
- workflows
- prompts
- campaigns
- brand_assets
- sops
- executive_decisions
- business_goals

## Sync Schedules

| Cadence | When | Operations |
|---------|------|-----------|
| realtime | event_driven |  |
| hourly | 5 | collect_operational_metrics; refresh_performance_cache |
| daily | 23:00 | full_scan_all_departments; validate_and_deduplicate; classify_and_store (+3 more) |
| weekly | 06:00 | trend_consolidation; lessons_learned_review; pattern_promotion (+2 more) |
| monthly | 02:00 | executive_archive; prediction_outcome_review; full_retention_enforcement (+3 more) |

## Retention Policies

| Category | Retention | Promote To |
|----------|-----------|------------|
| short-term | 7 days | working |
| working | 90 days | long-term |
| long-term | permanent | — |
| archive | permanent | — |
| knowledge-graph | permanent | — |
| lessons-learned | permanent | — |
| decision-history | permanent | — |
| prediction-history | permanent | — |
| improvement-history | permanent | — |
| performance | 90 days | long-term |
| evolution | permanent | — |
| customer | permanent | — |