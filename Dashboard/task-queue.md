# 🏢 Business-OS — Task Queue

> **Central Task Routing & Execution Tracking** — Metric Schema Specification
> **Status:** Data source not yet connected — values below are metric definitions, not live data

---

## 1. Queue Summary Metrics

| Metric | Value | Target | Schema |
|---|---|---|---|
| **Total Tasks** | `{{total_task_count}}` this period | — | **Formula:** `count(all tasks)` — **Period:** current week or sliding 7 days |
| **Pending** | `{{pending_task_count}}` | — | **Formula:** `count(task where status == "pending")` |
| **In Progress** | `{{in_progress_task_count}}` | — | **Formula:** `count(task where status == "in_progress")` |
| **Completed** | `{{completed_task_count}}` this period | — | **Formula:** `count(task where status == "completed" AND completed_at in period)` |
| **Overdue** | `{{overdue_task_count}}` | `≤ {{overdue_threshold}}` | **Formula:** `count(task where deadline < now AND status != "completed")` |
| **On-Time Rate** | `{{on_time_rate}}%` | `≥ {{on_time_target}}%` | **Formula:** `count(completed_at <= deadline) / count(completed) × 100` |
| **Avg Cycle Time** | `{{avg_cycle_time}} hrs` | `≤ {{cycle_time_target}} hrs` | **Formula:** `avg(completed_at - created_at) across completed tasks` |
| **Backlog Est. Effort** | `~{{backlog_effort}} hrs` | `≤ {{backlog_target}} hrs` | **Formula:** `sum(pending_task.estimated_hours) + sum(in_progress_task.remaining_hours)` |

### Queue Health Dimensions

| Dimension | Status | Schema |
|---|---|---|
| **Balance** | `{{queue_balance_status}}` | **Formula:** `stddev(tasks_per_agent) / avg(tasks_per_agent)` — 🟢 if < 0.3, 🟡 if 0.3-0.5, 🔴 if > 0.5 |
| **Overdue Load** | `{{overdue_load_status}}` | **Formula:** `overdue_count / active_agent_count` — 🟢 if < 1 per agent, 🟡 if 1-2, 🔴 if > 2 |
| **Starvation** | `{{starvation_status}}` | **Formula:** `count(agent where active_tasks == 0 AND queued_tasks == 0)` — 🟢 if 0, 🟡 if 1, 🔴 if > 1 |
| **Capacity** | `{{capacity_status}}` | **Formula:** `(sum(active_duration) / (agents × period_duration)) × 100` — 🟢 if < 80%, 🟡 if 80-90%, 🔴 if > 90% |
| **Aging** | `{{aging_status}}` | **Formula:** `max(created_at) for pending tasks` — 🟢 if oldest < 48h, 🟡 if 48h-7d, 🔴 if > 7d |

---

## 2. Priority Queue Schema

### 🔴 Critical Priority

| ID | Task | Agent | Created | Deadline | Status | Dependencies |
|---|---|---|---|---|---|---|
| `{{task_id}}` | `{{task_title}}` | `{{assignee}}` | `{{created_at}}` | `{{deadline}}` | `{{status}}` | `{{dependencies_summary}}` |

### 🟡 High Priority

| ID | Task | Agent | Created | Deadline | Status | Dependencies |
|---|---|---|---|---|---|---|
| `{{task_id}}` | `{{task_title}}` | `{{assignee}}` | `{{created_at}}` | `{{deadline}}` | `{{status}}` | `{{dependencies_summary}}` |

### 🔵 Normal Priority

| ID | Task | Agent | Created | Deadline | Status | Dependencies |
|---|---|---|---|---|---|---|
| `{{task_id}}` | `{{task_title}}` | `{{assignee}}` | `{{created_at}}` | `{{deadline}}` | `{{status}}` | `{{dependencies_summary}}` |

**Status Schema:** 🟢 On Track · 🟡 At Risk (deadline in < 25% of cycle time) · 🔴 Overdue (past deadline) · ⏸️ Blocked (dependency not met) · ✅ Complete

**Priority Assignment Logic:**
- **🔴 Critical:** Deadline < 24h away OR blocks 3+ other tasks OR involves revenue/critical system
- **🟡 High:** Deadline < 72h away OR blocks 1-2 other tasks OR involves customer-facing delivery
- **🔵 Normal:** All other tasks
- **⚪ Low:** Optional improvements, research, documentation

---

## 3. Task Queue Metrics

| Metric | Definition | Formula | Source | Frequency |
|---|---|---|---|---|
| **Throughput** | Tasks completed per unit time | `count(completed) / period_hours` | Task queue | Hourly |
| **Arrival Rate** | New tasks created per unit time | `count(created) / period_hours` | Task queue | Hourly |
| **Cycle Time** | Avg time from create to complete | `avg(completed_at - created_at)` | Task queue | Per completion |
| **Queue Depth** | Total pending + in-progress tasks | `count(status in ["pending", "in_progress"])` | Task queue | Real-time |
| **Wait Time** | Avg time task spends in pending | `avg(started_at - created_at) for started tasks` | Task queue | Per start |
| **SLA Breach Rate** | % completed past deadline | `count(completed_at > deadline) / count(completed) × 100` | Task queue | Daily |
| **Rework Rate** | % returned for revision | `count(status == "rework") / count(all) × 100` | Task queue | Weekly |
| **Blocked Rate** | % waiting on dependencies | `count(status == "blocked") / count(all) × 100` | Task queue | Real-time |
| **Priority Decay** | Time a task spends without being picked up | `avg(now - created_at) for pending tasks by priority` | Task queue | Hourly |

---

## 4. Aging & Escalation Rules

| Task Age | Action |
|---|---|
| Pending > 24h | Flag as "aging" — add to daily review |
| Pending > 48h (high priority) | Auto-escalate to Operations-Agent |
| Pending > 72h (any priority) | Escalate with context report |
| Overdue > 24h | Notify assignee + agent supervisor |
| Overdue > 72h | Escalate to Operations for reassignment |
| Blocked > 48h | Review dependency chain — escalate blocker owner |

---

## 5. Data Collection Pipeline (Required)

1. **Task Queue Events** — Emit `task_created`, `task_assigned`, `task_started`, `task_completed`, `task_failed`, `task_blocked`, `task_unblocked`
2. **Queue State Store** — Maintains current state per task (in-memory queue + persistence to disk)
3. **Metrics Calculator** — Computes derived metrics: throughput, cycle time, on-time rate, SLA compliance
4. **Aging Monitor Scheduled Job** — Hourly scan for aging/overdue/blocked tasks — triggers escalations
5. **Priority Decay Analyzer** — Tracks how long tasks wait per priority level, identifies routing bottlenecks

**Implementation Status:** 🔴 Not implemented — all values currently show `{{placeholder}}`
