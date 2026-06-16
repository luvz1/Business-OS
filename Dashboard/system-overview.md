# 🏢 Business-OS — System Overview

> **Central Command Center** — Metric Schema Specification
> **Status:** Data source not yet connected — values below are metric definitions, not live data

---

## 1. Overall System Health

| Status | Value | Metric Definition |
|---|---|---|
| **System Status** | `{{system_status}}` | **Schema:** Enum [🟢 Operational, 🟡 Degraded, 🔴 Critical, ⚫ Offline] — **Source:** Uptime monitor health check. **Logic:** All core services responding → 🟢; 1+ degraded → 🟡; critical service down → 🔴 |
| **Agents Active** | `{{active_agents}} / {{total_agents}}` | **Formula:** `count(agent where status == "active") / count(all agents)` — **Source:** Agent heartbeat (last check-in < 5 min) — **Collection:** Real-time |
| **Uptime** | `{{uptime_days}}` days | **Formula:** `now - first_health_check` — **Source:** Earliest uptime record from monitoring — **Data Source:** Datadog / CloudWatch |
| **Active Workflows** | `{{active_workflow_count}}` | **Formula:** `count(workflow where status == "in_progress" OR status == "running")` — **Source:** Workflow engine state |
| **Pending Tasks** | `{{pending_task_count}}` | **Formula:** `count(task where status == "pending")` — **Source:** Task queue |
| **Active Alerts** | `{{alert_count}}` `{{alert_severity}}` | **Formula:** `count(alert where acknowledged == false)` — **Severity:** 🟡 Warning, 🔴 Critical — **Source:** Alert manager |
| **Automation Coverage** | `{{automation_coverage}}%` | **Formula:** `automated_tasks / eligible_tasks * 100` — **Source:** Automation registry + task classification |
| **Memory Utilization** | `{{memory_used}}` of `{{memory_limit}}` | **Formula:** `sum(memory_bytes across all agents) / limit * 100` — **Source:** Agent memory stores |

---

## 2. Agent Grid — Quick Status

| Agent | Status | Current Focus | Workload | Performance | Last Active | Alerts |
|---|---|---|---|---|---|---|
| 🔬 **Research-Agent** | `{{agent_status.research}}` | `{{agent_current_focus.research}}` | `{{agent_workload.research}}` | `{{agent_performance.research}}` | `{{agent_last_active.research}}` | `{{agent_alerts.research}}` |
| 🛠️ **Product-Agent** | `{{agent_status.product}}` | `{{agent_current_focus.product}}` | `{{agent_workload.product}}` | `{{agent_performance.product}}` | `{{agent_last_active.product}}` | `{{agent_alerts.product}}` |
| ✍️ **Content-Agent** | `{{agent_status.content}}` | `{{agent_current_focus.content}}` | `{{agent_workload.content}}` | `{{agent_performance.content}}` | `{{agent_last_active.content}}` | `{{agent_alerts.content}}` |
| 📣 **Marketing-Agent** | `{{agent_status.marketing}}` | `{{agent_current_focus.marketing}}` | `{{agent_workload.marketing}}` | `{{agent_performance.marketing}}` | `{{agent_last_active.marketing}}` | `{{agent_alerts.marketing}}` |
| ⚙️ **Operations-Agent** | `{{agent_status.operations}}` | `{{agent_current_focus.operations}}` | `{{agent_workload.operations}}` | `{{agent_performance.operations}}` | `{{agent_last_active.operations}}` | `{{agent_alerts.operations}}` |
| 🤖 **Automation-Agent** | `{{agent_status.automation}}` | `{{agent_current_focus.automation}}` | `{{agent_workload.automation}}` | `{{agent_performance.automation}}` | `{{agent_last_active.automation}}` | `{{agent_alerts.automation}}` |

**Schema Definitions:**
- **Status:** `enum [🟢 Active, 🟡 Idle, 🔴 Error, ⚫ Offline]` — derived from agent heartbeat (last check-in)
- **Workload:** `string` — constructed as `{active_count} active, {queued_count} queued, {overdue_count} overdue`
- **Performance:** `🟢 on-time rate ≥ 90%` / `🟡 on-time rate 70-89%` / `🔴 on-time rate < 70%` — **Formula:** `count(tasks completed on time) / count(tasks completed) * 100`

---

## 3. System Metrics Definitions

| Metric | Definition | Formula | Data Source | Collection Interval |
|---|---|---|---|---|
| **System Status** | Overall operational health | Composite of all subsystem health checks | Uptime monitor | 60 sec |
| **Agent Health** | Per-agent operational status | Agent heartbeat within 5 min + task processing | Agent runtime | 60 sec |
| **Workflow Health** | Workflow completion rate | `completed_successfully / total_triggered * 100` | Workflow engine | Per workflow |
| **Task Velocity** | Tasks completed per hour | `count(completed_tasks) / time_window_hours` | Task queue | Hourly |
| **Alert Volume** | Active unreviewed alerts | `count(alerts where acknowledged == false)` | Alert manager | Real-time |
| **Automation Coverage** | % of eligible tasks automated | `automated / eligible * 100` | Automation registry | Daily |
| **Memory Pressure** | Agent memory utilization | `sum(memory_used) / sum(memory_limit) * 100` | Agent memory stores | Hourly |

---

## 4. Data Collection Pipeline (Required)

To populate this dashboard, implement:

1. **Agent Heartbeat Collector** — Each agent pings a health endpoint every 60 seconds. Miss 5 consecutive → status = ⚫ Offline.
2. **Workflow State Aggregator** — Workflow engine emits state change events. Aggregator counts active/completed/failed per agent.
3. **Task Queue Listener** — Task queue emits enqueue/start/complete events. Track velocity, cycle time, overdue count.
4. **Alert Manager** — Captures alerts from all monitoring sources. Deduplicates, routes, tracks acknowledgment.
5. **Uptime Tracker** — Monitors core service health checks. Records first-good timestamp for uptime calculation.
6. **Metrics Pipeline** — Collects all data → computes derived metrics → populates template variables → regenerates dashboard.

**Implementation Status:** 🔴 Not implemented — all values currently show `{{placeholder}}`
