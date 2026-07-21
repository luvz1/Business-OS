# 🏢 Business-OS — Active Agents

> **Agent Visibility & Status Dashboard** — Metric Schema Specification
> **Status:** Data source not yet connected — values below are metric definitions, not live data

---

## 1. Agent Roster — Full Status Overview

| Agent | Emoji | Status | Domain | Workload | Health |
|---|---|---|---|---|---|
| Research-Agent | :microscope: | `{{agent_status.research}}` | Market intelligence, competitor analysis, trend spotting | `{{agent_workload_summary.research}}` | `{{agent_health.research}}` |
| Product-Agent | :tools: | `{{agent_status.product}}` | Product strategy, roadmap, feature prioritization | `{{agent_workload_summary.product}}` | `{{agent_health.product}}` |
| Content-Agent | :writing_hand: | `{{agent_status.content}}` | Content creation, editorial calendar, brand voice | `{{agent_workload_summary.content}}` | `{{agent_health.content}}` |
| Content-Auditor | :white_check_mark: | `{{agent_status.auditor}}` | Content quality review, brand voice compliance | `{{agent_workload_summary.auditor}}` | `{{agent_health.auditor}}` |
| Marketing-Agent | :loudspeaker: | `{{agent_status.marketing}}` | Campaign execution, channel management, analytics | `{{agent_workload_summary.marketing}}` | `{{agent_health.marketing}}` |
| Onboarding-Agent | :wave: | `{{agent_status.onboarding}}` | Customer onboarding, welcome sequences, tutorial creation | `{{agent_workload_summary.onboarding}}` | `{{agent_health.onboarding}}` |
| Operations-Agent | :gear: | `{{agent_status.operations}}` | Process management, task routing, compliance | `{{agent_workload_summary.operations}}` | `{{agent_health.operations}}` |
| Product-Builder-Agent | :building_construction: | 🟢 Active | Product creation, content development, asset production | — | — |
| Product-Opportunity-Agent | :bulb: | 🟢 Active | Product opportunity research, trend analysis, demand signals | — | — |
| Orchestrator-Agent | :rocket: | 🟢 Active | Cross-agent orchestration, system coordination, master scheduling | — | — |
| Automation-Agent | :robot: | `{{agent_status.automation}}` | Workflow automation, integrations, system health | `{{agent_workload_summary.automation}}` | `{{agent_health.automation}}` |
| Launch-Agent | :rocket: | `{{agent_status.launch}}` | Product and campaign launch coordination | `{{agent_workload_summary.launch}}` | `{{agent_health.launch}}` |
| Loyalty-Agent | :star: | `{{agent_status.loyalty}}` | Retention programs, referral systems, win-back campaigns, NPS | `{{agent_workload_summary.loyalty}}` | `{{agent_health.loyalty}}` |
| Sales-Agent | :moneybag: | `{{agent_status.sales}}` | Sales pipeline, affiliate management, acquisition | `{{agent_workload_summary.sales}}` | `{{agent_health.sales}}` |
| Support-Agent | :headphones: | `{{agent_status.support}}` | Customer support, ticket resolution, refund retention, KB management | `{{agent_workload_summary.support}}` | `{{agent_health.support}}` |
| Video-Agent | :clapper: | `{{agent_status.video}}` | Video production, scripting, frame analysis | `{{agent_workload_summary.video}}` | `{{agent_health.video}}` |
| ViMax-Agent | :film_strip: | `{{agent_status.vimax}}` | Multi-agent video generation (Script2Video pipeline) | `{{agent_workload_summary.vimax}}` | `{{agent_health.vimax}}` |
| Finance-Agent | :bar_chart: | `{{agent_status.finance}}` | Cost analysis, revenue tracking, budget planning | `{{agent_workload_summary.finance}}` | `{{agent_health.finance}}` |
| Analytics-Agent | :chart_with_upwards_trend: | `{{agent_status.analytics}}` | Performance tracking, dashboards, data intelligence | `{{agent_workload_summary.analytics}}` | `{{agent_health.analytics}}` |
| Education-Agent | :graduate: | `{{agent_status.education}}` | Course creation, curriculum design, lessons | `{{agent_workload_summary.education}}` | `{{agent_health.education}}` |
| Ecommerce-Agent | :shopping_cart: | `{{agent_status.ecommerce}}` | Product listings, promotions, store optimization | `{{agent_workload_summary.ecommerce}}` | `{{agent_health.ecommerce}}` |
| Continuous-Learning-Agent | :brain: | 🟢 Active | Cross-departmental learning, pattern detection, improvement generation | — | — |
| Brand-Guardian | :shield: | 🟢 Active | Brand consistency enforcement & auditing | — | — |
| Image-Prompt-Engineer | :artist: | 🟢 Active | Structured AI image prompt creation | — | — |
| UI-Designer | :pencil: | 🟢 Active | UI design & component architecture | — | — |
| UX-Architect | :bricks: | 🟢 Active | Info architecture & user journeys | — | — |
| UX-Researcher | :mag: | 🟢 Active | User research & insight synthesis | — | — |
| Visual-Storyteller | :frame_photo: | 🟢 Active | Visual narrative & asset planning | — | — |
| Whimsy-Injector | :sparkles: | 🟢 Active | Personality in brand touchpoints | — | — |
| Accessibility-Auditor | :wheelchair: | 🟢 Active | WCAG compliance & accessibility review | — | — |
| Performance-Benchmarker | :stopwatch: | 🟢 Active | Design performance benchmarking | — | — |
| Persona-Walkthrough | :busts_in_silhouette: | 🟢 Active | Persona simulation & journey validation | — | — |
| Reality-Checker | :hammer: | 🟢 Active | Design feasibility validation | — | — |
| Test-Automation-Engineer | :test_tube: | 🟢 Active | Visual regression & test automation | — | — |
| Inclusive-Visuals | :rainbow: | 🟢 Active | Inclusive design & representation | — | — |
| Designer-Agent | :art: | 🟢 Active | Cover/Canva/Email social template design | — | — |
| Creative-Agent | :paintbrush: | 🟢 Active | Visual creative & motion design | — | — |

**Schema Definitions:**

| Field | Type | Definition | Source |
|---|---|---|---|
| **Status** | `enum` | 🟢 Active (heartbeat < 5 min) · 🟡 Idle (no tasks > 30 min) · 🔴 Error (task failure rate > 10%) · ⚫ Offline (no heartbeat > 15 min) | Agent heartbeat endpoint |
| **Workload Summary** | `derived string` | Format: `{active} active, {queued} queued` → active count = `count(task where assignee == agent AND status == "in_progress")`, queued = `count(task where ... status == "pending")` | Task queue |
| **Health** | `enum` | 🟢 = error rate < 5% & on-time > 90% & memory < 80% · 🟡 = error rate 5-10% or on-time 70-90% or memory 80-90% · 🔴 = error > 10% or on-time < 70% or memory > 90% | Composite of error rate, on-time rate, memory |

---

## 2. Per-Agent Detail Schema

Each agent section follows this template. Populated by the Agent Runtime data pipeline.

### `{{agent_name}}`

| Field | Value | Schema |
|---|---|---|
| **Current Task** | `{{agent_current_task}}` | `text` — Name of highest-priority in-progress task |
| **Status** | `{{agent_status}}` | See status schema above |
| **Task Load** | `{{active_tasks}} active, {{queued_tasks}} queued, {{overdue_tasks}} overdue` | **Formula:** `count(task where status matches)` — **Source:** Task queue |
| **On-Time Rate** | `{{on_time_rate}}%` | **Formula:** `count(tasks completed before deadline) / count(tasks completed in period) × 100` — **Period:** Last 30 days or 100 tasks |
| **Avg Cycle Time** | `{{avg_cycle_time}} hrs` | **Formula:** `avg(completed_at - assigned_at) across completed tasks` — **Period:** Last 30 days |
| **Last Active** | `{{last_active_timestamp}}` | **Formula:** `max(task.updated_at, heartbeat.last_seen)` — **Source:** Agent runtime |
| **Memory Entries** | `{{memory_entry_count}}` (`{{memory_stale_count}} stale`) | **Formula:** `count(memory where agent == this)` — stale = last_updated > 90 days |
| **Automations Active** | `{{automation_count}}` | **Formula:** `count(automation where owned_by == this OR trigger_domain == this)` |
| **Collaborations** | `{{collaboration_summary}}` | **Formula:** `list(agent where shared_task_count > 0)` → derived from cross-agent tasks |
| **Health** | `{{agent_health_status}}` | **Composite:** error_rate × weight + on_time_rate × weight + memory_util × weight |

### Active Workflows

| Workflow | Status | Progress | ETA |
|---|---|---|---|
| `{{workflow_name}}` | `{{workflow_status}}` | `{{workflow_progress}}` | `{{workflow_eta}}` |

**Status Schema:** 🟢 In Progress · 🟡 Scheduled/Queued · ✅ Complete · 🔴 Failed · ⏸️ Paused
**Progress Formula:** `completed_steps / total_steps × 100` — displayed as progress bar
**ETA Formula:** `now + ((total_steps - completed_steps) × avg_step_duration)`

---

## 3. Agent Metrics Definitions

| Metric | Definition | Formula | Source | Frequency |
|---|---|---|---|---|
| **Task Completion Rate** | Tasks completed per day | `count(completed) / count(assigned) × 100` | Task queue | Daily |
| **On-Time Performance** | % of tasks completed before deadline | `count(completed_at <= deadline) / count(completed) × 100` | Task queue | Per completion |
| **Cycle Time** | Average time from assign to complete | `avg(completed_at - assigned_at)` | Task queue | Per completion |
| **Error Rate** | Task failures / total attempts | `count(failed) / count(attempted) × 100` | Agent runtime | Per task |
| **Memory Freshness** | % entries updated within 90 days | `count(updated >= 90_days_ago) / count(all) × 100` | Memory store | Daily |
| **Utilization** | Active time / total available time | `sum(task_active_duration) / online_duration × 100` | Agent runtime | Hourly |
| **Collaboration Index** | Shared tasks / total tasks | `count(tasks with co_assignee) / count(all tasks) × 100` | Task queue | Weekly |

---

## 4. Data Collection Pipeline (Required)

1. **Agent Heartbeat API** — `GET /agents/{id}/heartbeat` → returns status, last_active, current_task
2. **Task Queue API** — `GET /tasks?assignee={id}` → returns active, queued, completed, overdue counts
3. **Agent Runtime Log** — Event stream: task_assigned, task_started, task_completed, task_failed
4. **Memory Store API** — `GET /memory/stats?agent={id}` → returns count, freshness, size
5. **Health Composite Calculator** — Combines metrics into composite health score per weighting rules

**Implementation Status:** 🔴 Not implemented — all values currently show `{{placeholder}}`
