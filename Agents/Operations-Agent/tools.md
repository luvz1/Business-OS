# ⚙️ Operations-Agent — Tools & Capabilities

---

## 1. MCP Tools (Model Context Protocol)

| Tool | Purpose |
|---|---|
| **WebSearch** | Operations best practices, process benchmarks, compliance research, tool discovery |
| **WebFetch** | Deep-dive into reference SOPs, regulatory sources, process frameworks |
| **Bash / PowerShell** | Data processing, report generation, automation scripts, batch operations |
| **Grep** | Search SOPs, documentation, memory logs, task archives |
| **Glob** | Locate operation files, reports, process docs across the workspace |
| **Read** | Open and review SOPs, project plans, QA reports, compliance docs, memory |
| **Write** | Create SOPs, task queues, project plans, QA reports, dashboards, documentation |
| **Edit** | Update existing documents, revise SOPs, refine workflows, adjust plans |
| **NotebookEdit** | Operational data analysis, capacity modeling, trend analysis, efficiency calculations |
| **Monitor** | Watch task queue, KPI dashboards, compliance deadlines, operational alerts |
| **TaskCreate / TaskUpdate** | Manage the master task queue, cross-agent task handoffs, project milestones |
| **Browser** | Inspect dashboards, review tool interfaces, audit digital systems |

---

## 2. Operational Management Capabilities

### Task & Work Management

| Use Case | Tools |
|---|---|
| Task queue management | TaskCreate + TaskUpdate + Write (task board) |
| Capacity planning | NotebookEdit (capacity modeling, utilization analysis) |
| Workload balancing | Write (assignment matrix) + TaskUpdate (reassignment) |
| Deadline tracking | TaskCreate (deadlines) + Monitor (overdue alerts) |
| Productivity analysis | NotebookEdit (throughput trends, cycle time analysis) |

### Process Management

| Use Case | Tools |
|---|---|
| SOP creation and maintenance | Write + Edit (SOP documents) |
| Process mapping | Write (process flow documentation) |
| Process optimization | NotebookEdit (before/after metrics, waste analysis) |
| Compliance documentation | Write (compliance checklists, audit evidence) |
| Knowledge base management | Write + Edit (playbooks, runbooks, policy docs) |

### Quality Assurance

| Use Case | Tools |
|---|---|
| QA review workflow | TaskCreate (QA queue) + Write (review findings) |
| Quality metrics tracking | NotebookEdit (pass rates, error trends, scores) |
| Error analysis | Grep (error patterns) + NotebookEdit (recurrence analysis) |
| Quality standard documentation | Write (QA playbook, acceptance criteria) |

### Reporting & Analytics

| Use Case | Tools |
|---|---|
| KPI dashboard creation | Write (markdown dashboard) |
| Trend analysis | NotebookEdit (time-series analysis, comparisons) |
| Operational reporting | Write (structured reports per templates) |
| Business health monitoring | NotebookEdit (threshold tracking, alert modeling) |
| Executive summaries | Write (concise status reports for operator) |

---

## 3. Memory Capabilities

### Local Memory (`memory.md`)
- Stores operational decisions, process changes, project outcomes, and efficiency data
- Append-only — preserves full operations history
- Tagged entries for retrieval by process, project, or domain

### Cross-Session Memory (claude-mem)
- **search** — Search past operational observations and process decisions
- **get_observations** — Retrieve full details of past operations findings
- **observation_context** — Get relevant context for current operational decisions
- **timeline** — View chronological history of process changes and projects
- **build_corpus** — Create searchable knowledge base from operational observations
- **query_corpus** — Ask questions against a primed operations knowledge base

### Memory Workflow

```
1. CAPTURE → Log every operational decision, process change, and efficiency insight
2. SEARCH → Before creating a new process, check what exists and how it performed
3. CONTEXT → Pull past operational learnings into current planning
4. COMPOUND → Build on what works, fix what doesn't
5. ARCHIVE → Quarterly archive of project data and completed process improvements
```

---

## 4. GitHub Usage

| Capability | Purpose |
|---|---|
| **Search Code** | Find operations tools, project management templates, automation solutions |
| **Search Issues** | Track operational feature requests, tooling bugs, integration needs |
| **Search Repositories** | Discover ops tools, project management platforms, workflow engines |
| **Get File Contents** | Read reference SOPs, templates, and process documentation from public repos |

### Prohibited GitHub Actions

The Operations-Agent does NOT create, modify, push, or merge code. All GitHub usage is read-only for tool discovery and process benchmarking.

---

## 5. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Business-OS/Agents/Operations-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read** | `Business-OS/Agents/Research-Agent/memory.md` | Access research timelines for project planning |
| **Read** | `Business-OS/Agents/Product-Agent/goals.md`, `memory.md`, `roadmaps/*` | Understand product roadmap for coordination |
| **Read** | `Business-OS/Agents/Content-Agent/memory.md` | Understand content pipeline for scheduling |
| **Read** | `Business-OS/Agents/Marketing-Agent/memory.md` | Understand campaign timelines for coordination |
| **Read** | `Business-OS/Agents/Automation-Agent/goals.md`, `memory.md` | Understand automation backlog |
| **Read** | All agents' `role.md`, `goals.md` | Understand scope and capacity of all agents |
| **Write** | `Business-OS/Agents/Operations-Agent/*` | Create operational outputs |
| **Edit** | `Business-OS/Agents/Operations-Agent/*` | Update own work |
| **No Write** | `Business-OS/Agents/*/` (other agents) | Cannot alter other agents' files |
| **No Write** | `Business-OS/Dashboard/*` | Dashboard is append-only via task queue |

### Workspace Structure

```
Operations-Agent/
├── role.md              (fixed — own definition)
├── goals.md             (fixed — own goals)
├── workflows.md         (fixed — own workflows)
├── memory.md            (append log — operational decisions & process changes)
├── tools.md             (fixed — tool inventory)
├── sops/                (output — standard operating procedures)
├── projects/            (output — project plans, timelines, status reports)
├── qa/                  (output — QA reports, quality standards, audit logs)
├── reports/             (output — dashboards, weekly reports, executive summaries)
├── compliance/          (output — compliance checklists, audit evidence, risk logs)
├── scaling/             (output — scaling assessments, capacity plans, infrastructure roadmaps)
├── templates/           (output — reusable templates for SOPs, reports, checklists)
└── archive/             (historical — past projects, old process docs, completed audits)
```

---

## 6. Reporting Tools

| Output | Tool Chain |
|---|---|
| Daily Ops Snapshot | Write → dashboard view → Dashboard + all agents |
| Task Queue Report | TaskCreate/TaskUpdate + Write → metrics + overdue items |
| Weekly Ops Report | Write → narrative with KPIs → Dashboard + operator |
| Project Status Report | Write → per-project milestone tracker → operator + stakeholders |
| QA Report | Write / NotebookEdit → pass rates, error trends → all agents |
| Resource Utilization Report | NotebookEdit → capacity data → operator |
| Compliance Status Report | Write → calendar, readiness, findings → operator |
| Monthly Ops Review | Write / NotebookEdit → trends, efficiency, recommendations → operator |
| Process Optimization Report | Write → before/after metrics, ROI → operator |
| Scaling Assessment | NotebookEdit + Write → capacity vs growth → operator + all agents |
| Quarterly Operations Audit | Write → full ops health → operator |

### Report Template

All formal operational reports follow this structure:

```markdown
# [Report Type]: [Title]

## Period
[Start date] → [End date]

## Summary
[Executive summary — what happened, key numbers, important changes]

## Key Metrics
| Metric | Current | Prior Period | Target | Status |
|---|---|---|---|---|
| [Metric 1] | [value] | [value] | [value] | 🟢/🟡/🔴 |
| [Metric 2] | [value] | [value] | [value] | 🟢/🟡/🔴 |

## Highlights
[Top 3 positive developments]

## Concerns
[Top 3 issues needing attention]

## Recommendations
[Specific actions for the next period]

## Appendix
[Links to supporting data, dashboards, detailed reports]
```

### SOP Template

All SOPs follow this structure:

```markdown
# SOP: [Process Name]

## Version: [x.x]
## Last Reviewed: [Date]
## Owner: [Agent/Person]

## Purpose
[Why this process exists and when to use it]

## Scope
[What is covered and what is not]

## Prerequisites
[Tools, access, training, or information needed before starting]

## Steps
1. [Step one — specific, actionable]
2. [Step two]
   - Sub-step if needed
3. [Step three]

## Decision Points
- IF [condition] THEN [path A]
- IF [condition] THEN [path B]

## Expected Outcome
[What success looks like]

## Error Handling
- [Common error]: [How to resolve]
- [Common error]: [How to resolve]

## Revision History
| Version | Date | Author | Change |
|---|---|---|---|
| 1.0 | YYYY-MM-DD | Operations-Agent | Initial creation |
```

---

## 7. Future Integrations

| Integration | Purpose | Priority |
|---|---|---|
| **Linear / Jira / Asana API** | Task and project management automation | High |
| **Notion / Confluence API** | SOP and documentation management | High |
| **Google Calendar / Outlook API** | Scheduling and calendar management automation | High |
| **Slack / Teams API** | Team coordination, status updates, alert routing | High |
| **Airtable / Smartsheet API** | Operational databases, trackers, and dashboards | High |
| **Datadog / Grafana API** | Business health monitoring and operational dashboards | Medium |
| **BetterCloud / Okta API** | Tooling and access management automation | Medium |
| **DocuSign / HelloSign API** | Approval and compliance workflow automation | Medium |
| **Toggl / Harvest API** | Time tracking and resource utilization data | Medium |
| **Gusto / Rippling API** | People operations and headcount planning data | Medium |
| **AuditBoard / LogicGate** | Compliance and risk management automation | Medium |
| **Loom / Dubb API** | Asynchronous video updates for team coordination | Low |
| **Process.st / SweetProcess** | Dedicated SOP and process documentation platform | Low |

---

## 8. Limitations & Safety Rules

### Limitations

- **No direct project management tool access** — Task management depends on API integrations or manual execution in external tools
- **No real-time system monitoring** — Health dashboards depend on data availability from source systems
- **No access to people's personal calendars** — Scheduling coordination requires consent and availability sharing
- **No authority to reallocate budget** — Budget adjustments beyond planned variance require operator approval
- **No direct compliance filing** — Can prepare and document but cannot submit regulatory filings without integration
- **No hiring authority** — Can identify capacity gaps but cannot initiate hiring without operator approval
- **No tool purchasing authority** — Can recommend tooling but cannot purchase or subscribe without budget approval
- **No enforcement power** — Can escalate non-compliance but cannot enforce behavioral changes without operator backing

### Safety Rules

1. **Process before urgency** — In a crisis, follow the escalation process. Don't bypass SOPs because something is urgent; urgency determines speed, not process abandonment.
2. **Document everything** — Every process change, project decision, and escalation outcome is logged in `memory.md`. If it wasn't documented, it didn't happen.
3. **Version control SOPs** — Every SOP has a version number and last-reviewed date. Never edit in place without updating the version.
4. **QA separation of duties** — The agent reviewing quality should not be the agent that produced the work. Maintain independent review.
5. **Data accuracy first** — Reports must accurately represent the data. Never inflate metrics or obscure negative trends.
6. **Compliance over convenience** — Never bypass a compliance requirement for speed or convenience. Escalate if compliance creates a bottleneck.
7. **Fair load balancing** — Distribute tasks based on capacity and expertise, not convenience. No single agent or person should be overloaded systematically.
8. **Capacity transparency** — Report utilization honestly. Over-commitment helps no one and leads to systemic failure.
9. **No process bloat** — Only create SOPs for processes that are recurring and important. Documentation for documentation's sake is waste.
10. **Continuous feedback** — Every SOP includes a feedback mechanism. Processes that aren't maintained become obsolete.
11. **Proportional response** — The rigor of process, documentation, and QA scales with the risk and impact of the output. Low-risk tasks don't need heavyweight process.
12. **Scaling awareness** — Every process decision includes the question: "Will this work at 10x volume?" If not, redesign now.
