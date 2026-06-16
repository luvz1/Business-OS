# 🏢 Business-OS — Workflow Tracking

> **Live Workflow Status & Pipeline Visibility** — Metric Schema Specification
> **Status:** Data source not yet connected — values below are metric definitions, not live data

---

## 1. Workflow Status Summary Metrics

| Metric | Value | Schema |
|---|---|---|
| **Total Workflows (active)** | `{{active_workflow_count}}` | **Formula:** `count(workflow where status == "in_progress" OR "running")` |
| **Completed Today** | `{{completed_today_count}}` | **Formula:** `count(workflow where status == "completed" AND completed_at == today)` |
| **Failed Today** | `{{failed_today_count}}` | **Formula:** `count(workflow where status == "failed" AND updated_at == today)` |
| **Avg Completion Rate** | `{{avg_completion_rate}}%` | **Formula:** `avg(completed_steps / total_steps × 100) across active workflows` |
| **Avg Cycle Time** | `{{avg_cycle_time}} hrs` | **Formula:** `avg(completed_at - started_at) across completed workflows` |
| **SLA Compliance** | `{{sla_compliance_rate}}%` | **Formula:** `count(completed within SLA) / count(completed) × 100` — **Target:** ≥ 95% |

---

## 2. Workflow List Schema (Per Agent Sections)

Each agent section lists workflows using this schema:

| Workflow | Frequency | Status | Started | ETA | Progress | Owner |
|---|---|---|---|---|---|---|
| `{{workflow_name}}` | `{{frequency}}` | `{{status}}` | `{{started_at}}` | `{{eta}}` | `{{progress_bar}}` | `{{owner}}` |

**Status Schema:** ✅ Complete · 🟢 In Progress · 🟡 Scheduled/Queued · 🔴 Failed · ⏸️ Paused

**Progress Formula:** `completed_steps / total_steps × 100` → rendered as `█` characters for filled + `░` for remaining

**ETA Formula:** If in_progress: `now + ((total_steps - completed_steps) × avg_step_duration)`. If queued/scheduled: `scheduled_start_time`. If complete: `completed_at`.

**Frequency Values:** Daily · Weekly · Bi-weekly · Monthly · Quarterly · Per campaign · Per asset · As triggered · Continuous

---

## 3. Workflow Metrics Definitions

| Metric | Definition | Formula | Source | Frequency |
|---|---|---|---|---|
| **Workflow Completion Rate** | % of triggered workflows that complete successfully | `count(status == "completed") / count(triggered) × 100` | Workflow engine | Per workflow |
| **Average Duration** | Wall-clock time from start to completion | `avg(completed_at - started_at)` | Workflow engine | Per completion |
| **SLA Adherence** | % completed within target duration | `count(duration <= target) / count(completed) × 100` | Workflow engine | Daily |
| **Stuck Workflows** | In progress without update > threshold | `count(status == "in_progress" AND updated_at < now - threshold)` | Workflow engine | Hourly |
| **Failure Rate** | Workflow failures / total runs | `count(status == "failed") / count(triggered) × 100` | Workflow engine | Daily |
| **Manual Intervention Rate** | % requiring human action | `count(human_intervention == true) / count(attempted) × 100` | Workflow engine | Weekly |
| **Dependency Wait Time** | Time workflows spend waiting on dependencies | `avg(time_in_dependency_status)` | Workflow engine | Per workflow |
| **Automation Rate** | % steps executed automatically | `count(auto_steps) / count(total_steps) × 100` | Workflow engine | Per workflow |

**Workflow Status State Machine:**

```
TRIGGERED → QUEUED → IN_PROGRESS → COMPLETED
                    ↓                ↓
              WAITING_ON_DEP   FAILED → RETRY → COMPLETED/FAILED
              ↓
          RESUMED → IN_PROGRESS
```

---

## 4. Dependency Tracking Schema

| Dependency Type | Status Schema | Resolution |
|---|---|---|
| **Task Completion** | 🟢 Resolved · 🟡 In Progress · 🔴 Blocked · ⚫ Not Started | Task completes / deadline passes |
| **External Input** | ✅ Received · ⏳ Awaiting · ❌ Missing | Data arrives / timeout |
| **Human Approval** | ✅ Approved · 🟡 Pending · ❌ Rejected | Human action in review system |
| **System Condition** | 🟢 Met · 🟡 In Progress · ❌ Failed | Condition satisfied / manual override |
| **Schedule Window** | 🟢 Window Open · ⏳ Waiting · ❌ Window Missed | Time-based trigger |

---

## 5. Workflow Health Scoring

**Health** is a composite score (0-100) based on:

| Factor | Weight | Measurement |
|---|---|---|
| Completion Rate | 30% | Successful runs / total runs (trailing 30 days) |
| SLA Compliance | 25% | Runs completed within target duration |
| Error Rate | 25% | Runs with errors / total runs (inverted) |
| Progress Velocity | 20% | Current run progress vs expected progress |

**Health Thresholds:**
- 🟢 Excellent: ≥ 85
- 🟡 Good: 70-84
- 🟠 Warning: 50-69
- 🔴 Critical: < 50

---

## 6. Data Collection Pipeline (Required)

1. **Workflow Engine Events** — Emit `workflow_triggered`, `workflow_step_completed`, `workflow_completed`, `workflow_failed`
2. **Status Aggregator** — Consumes events, maintains current state per workflow
3. **Dependency Resolver** — Tracks inter-workflow dependencies, emits resolved/blocked events
4. **SLA Monitor** — Calculates expected completion time per workflow, flags approaching SLA breaches
5. **Health Calculator** — Runs composite formula per workflow, updates health score on state change

**Implementation Status:** 🔴 Not implemented — all values currently show `{{placeholder}}`
