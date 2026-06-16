# 🏢 Business-OS — Automation Status

> **Automation Health, Scheduled Jobs & Integration Monitoring** — Metric Schema Specification
> **Status:** Data source not yet connected — values below are metric definitions, not live data

---

## 1. Automation System Overview

| Metric | Value | Target | Schema |
|---|---|---|---|
| **Automation Coverage** | `{{automation_coverage_percent}}%` | `≥ {{coverage_target}}%` | **Formula:** `automation_count(runs_without_human) / total_eligible_processes × 100` — **Source:** Automation registry |
| **Total Automations Active** | `{{total_automation_count}}` | — | **Formula:** `count(automation where enabled == true)` — **Source:** Automation registry |
| **Automation Uptime (30-day)** | `{{uptime_percent}}%` | `≥ {{uptime_target}}%` | **Formula:** `(1 - (downtime_minutes / (30 × 24 × 60))) × 100` — **Source:** Health checks |
| **Task Precision Rate** | `{{precision_percent}}%` | `≥ {{precision_target}}%` | **Formula:** `count(executions_meeting_quality_gate) / count(total_executions) × 100` — **Source:** Automation quality gates |
| **Error Recovery Rate** | `{{recovery_percent}}%` | `≥ {{recovery_target}}%` | **Formula:** `count(errors_auto_resolved) / count(total_errors) × 100` — **Source:** Error handler |
| **Time Saved** | `{{time_saved_total}} hrs` cumulative | — | **Formula:** `sum(manual_equivalent_time - automation_time)` across all runs — **Source:** Automation engine |
| **Time Saved (Period)** | `+{{time_saved_period}} hrs` | `+{{time_saved_target}} hrs/period` | **Formula:** same as above, filtered to current period |
| **Active Integrations** | `{{active_integrations}} / {{total_integrations}}` | `100%` | **Formula:** `count(integration where health == 🟢) / count(all integrations)` |
| **Alert Precision** | `{{alert_precision_percent}}%` | `≥ {{alert_precision_target}}%` | **Formula:** `count(alerts_that_were_real_issues) / count(total_alerts) × 100` — **Source:** Alert manager |
| **Scheduled Job Reliability** | `{{scheduled_reliability_percent}}%` | `≥ {{scheduled_target}}%` | **Formula:** `count(jobs_completed_on_schedule) / count(jobs_triggered) × 100` — **Source:** Job scheduler |

---

## 2. Automation Coverage by Domain

| Domain | Eligible Tasks | Automated | Coverage | Status |
|---|---|---|---|---|
| 🔬 **Research** | `{{research.eligible}}` | `{{research.automated}}` | `{{research.coverage}}%` | `{{research.status}}` |
| 🛠️ **Product** | `{{product.eligible}}` | `{{product.automated}}` | `{{product.coverage}}%` | `{{product.status}}` |
| ✍️ **Content** | `{{content.eligible}}` | `{{content.automated}}` | `{{content.coverage}}%` | `{{content.status}}` |
| 📣 **Marketing** | `{{marketing.eligible}}` | `{{marketing.automated}}` | `{{marketing.coverage}}%` | `{{marketing.status}}` |
| ⚙️ **Operations** | `{{operations.eligible}}` | `{{operations.automated}}` | `{{operations.coverage}}%` | `{{operations.status}}` |
| 🤖 **Automation (own)** | `{{automation.eligible}}` | `{{automation.automated}}` | `{{automation.coverage}}%` | `{{automation.status}}` |
| **System-wide** | `{{total.eligible}}` | `{{total.automated}}` | `{{total.coverage}}%` | `{{total.status}}` |

**Status Thresholds:**
- 🟢: Coverage ≥ target
- 🟡: Coverage 50% to target
- 🔴: Coverage < 50%

### Coverage by Automation Type

| Type | Count | Examples | Schema Source |
|---|---|---|---|
| **Scheduled Data Collection** | `{{automation_type.scheduled_data.count}}` | Morning scan, competitive monitor, SEO rank tracker | Automation registry — `type == "data_collection"` |
| **Content Automation** | `{{automation_type.content.count}}` | Content calendar gen, social scheduling, repurposing | Automation registry — `type == "content"` |
| **Notification & Alerts** | `{{automation_type.notification.count}}` | Slack alerts, email notifications, escalation triggers | Automation registry — `type == "notification"` |
| **Processing & Workflows** | `{{automation_type.processing.count}}` | Data transforms, report generation, queue processing | Automation registry — `type == "processing"` |
| **Provisioning & Sync** | `{{automation_type.provisioning.count}}` | Account provisioning, inventory sync, data reconciliation | Automation registry — `type == "provisioning"` |
| **Maintenance** | `{{automation_type.maintenance.count}}` | Health checks, log rotation, cache warming | Automation registry — `type == "maintenance"` |

---

## 3. Active Automation List Schema

| ID | Name | Type | Domain | Schedule | Last Run | Status | Success Rate | Time Saved |
|---|---|---|---|---|---|---|---|---|
| `{{automation_id}}` | `{{automation_name}}` | `{{automation_type}}` | `{{automation_domain}}` | `{{schedule}}` | `{{last_run_at}}` | `{{status}}` | `{{success_rate}}%` | `{{time_saved_hrs}}h` |

**Status Schema:** ✅ Active · 🟢 Running · 🟡 Paused · 🔴 Failed · ⚫ Disabled
**Success Rate Formula:** `count(recent_runs where result == "success") / count(recent_runs) × 100` — Period: Last 50 runs or 30 days

---

## 4. Automation Metrics

| Metric | Definition | Formula | Source | Frequency |
|---|---|---|---|---|
| **Coverage Rate** | % eligible processes automated | `automated / eligible × 100` | Automation registry | Weekly |
| **Execution Success Rate** | % runs completing without error | `count(success) / count(total) × 100` | Automation engine | Per run |
| **Avg Execution Duration** | Time from start to completion | `avg(completed_at - started_at)` | Automation engine | Per run |
| **Error Frequency** | Errors per N runs | `count(errors) / count(runs) × 1000` | Automation engine | Daily |
| **Auto-Recovery Rate** | % errors automatically resolved | `count(auto_resolved) / count(errors) × 100` | Error handler | Per error |
| **SLA Adherence** | % runs within expected duration | `count(duration <= target) / count(total) × 100` | Automation engine | Daily |
| **ROI (Time Saved vs Dev)** | Hours saved / hours to build+maintain | `time_saved / (dev_hours + maintenance_hours)` | Cost tracker | Monthly |
| **Alert Fatigue Score** | False positives as % of all alerts | `false_positive / total_alerts × 100` | Alert manager | Weekly |
| **Scheduled Reliability** | % scheduled jobs firing on time | `count(fired_on_time) / count(scheduled) × 100` | Job scheduler | Daily |

---

## 5. Integration Health Schema

| Integration | Status | Last Sync | Rate Limit | Errors (24h) | Health |
|---|---|---|---|---|---|
| `{{integration_name}}` | `{{integration_status}}` | `{{last_sync_at}}` | `{{usage}}/{{limit}}` | `{{error_count_24h}}` | `{{health}}` |

**Health Threshold:** 🟢 if uptime > 99% & errors < 5 in 24h · 🟡 if uptime 95-99% or errors 5-20 · 🔴 if uptime < 95% or errors > 20

---

## 6. Scheduled Jobs Reliability Schema

| Job | Schedule | Last Run | Next Run | Duration | Status | Reliability (30d) |
|---|---|---|---|---|---|---|
| `{{job_name}}` | `{{cron_schedule}}` | `{{last_run_at}}` | `{{next_run_at}}` | `{{avg_duration}}` | `{{last_status}}` | `{{reliability_percent}}%` |

**Status:** ✅ On time · 🟢 Completed (delayed) · 🔴 Failed · ⏸️ Skipped · ⚫ Disabled‍

---

## 7. Data Collection Pipeline (Required)

1. **Automation Engine Events** — Emit `automation_triggered`, `automation_completed`, `automation_failed`, `automation_retry`
2. **Registry Scanner** — Reads automation registry, classifies by domain and type
3. **Integration Health Checker** — Pings each integration endpoint, records status, sync lag, error rate
4. **Job Scheduler Monitor** — Tracks scheduled job execution: on-time, delayed, missed, failed
5. **ROI Calculator** — Periodically computes time saved vs development/maintenance investment
6. **Error Analyzer** — Classifies errors by pattern, measures auto-recovery rate, alert precision

**Implementation Status:** 🔴 Not implemented — all values currently show `{{placeholder}}`
