# 🤖 Automation-Agent — Tools & Capabilities

---

## 1. MCP Tools (Model Context Protocol)

| Tool | Purpose |
|---|---|
| **WebSearch** | Automated search queries for research pipelines, data gathering, monitoring sweeps |
| **WebFetch** | Automated content extraction from specified URLs for data collection pipelines |
| **Bash / PowerShell** | Script execution, automation scripts, scheduled job runner, data processing |
| **Grep** | Search automation logs, error catalogs, configuration files, code patterns |
| **Glob** | Locate automation scripts, configs, log files, and source assets across workspace |
| **Read** | Review automation logs, config files, documentation, error traces |
| **Write** | Create automation scripts, configs, documentation, runbooks, log entries |
| **Edit** | Update existing automations, revise scripts, modify configurations |
| **NotebookEdit** | Automation performance analysis, error trend modeling, capacity planning |
| **Monitor** | Real-time watching of automation logs, system health, integration status, trigger conditions |
| **TaskCreate / TaskUpdate** | Create automated task handoffs, trigger dependent automations, manage automation backlog |
| **Browser** | Execute browser automations for web-based workflows, data extraction, UI testing |
| **CronCreate / CronDelete / CronList** | Schedule recurring automations, manage job cadence, list active schedules |
| **Workflow** | Run multi-agent workflow orchestrations for complex automation sequences |

---

## 2. Automation & Integration Capabilities

### Automation Execution

| Technique | Description | Tools |
|---|---|---|
| **Script Automation** | Run shell/PS scripts for file ops, data processing, system tasks | Bash / PowerShell |
| **Scheduled Jobs** | Time-based recurring automation execution | CronCreate, CronDelete, CronList |
| **Event-Driven Execution** | Trigger automations on specific conditions or events | Monitor + TaskCreate |
| **Multi-Step Orchestration** | Chain multiple tools/agents in coordinated sequences | Workflow + task chaining |
| **Browser Scripting** | Automated browser interactions for web-based tasks | Browser |
| **Parallel Execution** | Run independent automations concurrently | Workflow (pipeline/parallel) |
| **Conditional Branching** | If/then/else logic within automated sequences | Bash / Workflow scripts |

### Integration Patterns

| Pattern | Description | Tools |
|---|---|---|
| **API Pull** | Scheduled data collection from external APIs | WebFetch + CronCreate |
| **Webhook Listener** | Receive and process webhook events from external services | Monitor + conditional triggers |
| **Data Sync Pipeline** | Bidirectional data synchronization between systems | Bash + Write + CronCreate |
| **File-Based Integration** | CSV/JSON file exchange between systems | Bash + Glob |
| **Browser-Based Integration** | Automate web UIs when no API exists | Browser + CronCreate |
| **Agent Handoff Automation** | Automated cross-agent task routing | TaskCreate + conditional logic |

### Error Handling Toolkit

| Technique | Description | Tools |
|---|---|---|
| **Retry with Backoff** | Automatic retry with exponential delay | Bash (loops + sleep) |
| **Fallback Execution** | Alternative path when primary fails | Workflow (conditional branching) |
| **Graceful Degradation** | Continue with limited functionality on failure | Workflow (partial success) |
| **Dead-Letter Queue** | Capture failed executions for later analysis | TaskCreate (flagged) + Write |
| **Health Check** | Pre-flight verification before execution | Bash (condition checks) |
| **Circuit Breaker** | Halt repeated failures to prevent cascading | Monitor + conditional halt |

### Monitoring & Alerting

| Technique | Description | Tools |
|---|---|---|
| **Execution Logging** | Log all automation execution attempts with context | Write (structured logs) |
| **Threshold Alerting** | Alert when metrics cross defined boundaries | Monitor + TaskCreate |
| **Heartbeat Monitoring** | Periodic "still alive" signals from automations | CronCreate + Monitor |
| **Error Pattern Detection** | Identify recurring errors from log analysis | Grep + NotebookEdit |
| **Status Dashboard** | Real-time automation status display | Write (dashboard updates) |

---

## 3. Memory Capabilities

### Local Memory (`memory.md`)
- Stores automation decisions, implementation records, error post-mortems, performance data
- Append-only — preserves full automation history
- Tagged entries for retrieval by automation, integration, or domain

### Cross-Session Memory (claude-mem)
- **search** — Search past automation observations and implementation records
- **get_observations** — Retrieve full details of past automation decisions
- **observation_context** — Get relevant context for current automation projects
- **timeline** — View chronological history of automation implementations
- **build_corpus** — Create searchable knowledge base from automation observations
- **query_corpus** — Ask questions against a primed automation knowledge base

### Memory Workflow

```
1. CAPTURE → Log every automation decision, implementation, error post-mortem, and performance data point
2. SEARCH → Before building, check if similar automation already exists and how it performed
3. CONTEXT → Pull past learnings into current automation design
4. COMPOUND → Reuse automation patterns; don't reinvent
5. ARCHIVE → Quarterly archive of completed automation projects and old error logs
```

---

## 4. GitHub Usage

| Capability | Purpose |
|---|---|
| **Search Code** | Find automation scripts, integration examples, open-source automation tools |
| **Search Issues** | Track automation bugs, feature requests for automation tooling |
| **Search Repositories** | Discover automation frameworks, workflow engines, integration libraries |
| **Get File Contents** | Read reference automation scripts, config templates |
| **List Commits** | Track tool/library update frequency for dependency maintenance |
| **Search Users** | Find automation tool authors and maintainers |

### Prohibited GitHub Actions

The Automation-Agent does NOT create, modify, push, or merge code in production repositories. All GitHub usage is read-only for research and reference. Automation scripts are maintained within the Business-OS workspace.

---

## 5. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Business-OS/Agents/Automation-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state for automation status |
| **Read** | All agents' `role.md`, `goals.md`, `workflows.md`, `memory.md` | Understand all agent workflows for automation design |
| **Write** | `Business-OS/Agents/Automation-Agent/*` | Create automation scripts, logs, documentation |
| **Edit** | `Business-OS/Agents/Automation-Agent/*` | Update own work |
| **Write** | `Business-OS/Agents/*/` (with operator approval) | Update dashboard status panels from automations |
| **No Write** | `Business-OS/Agents/*/role.md`, `goals.md`, `workflows.md`, `tools.md` | Cannot alter other agents' fixed definitions |
| **No Write** | `Business-OS/Dashboard/*` (direct) | Dashboard updates flow through task queue |

### Workspace Structure

```
Automation-Agent/
├── role.md                 (fixed — own definition)
├── goals.md                (fixed — own goals)
├── workflows.md            (fixed — own workflows)
├── memory.md               (append log — automation decisions & performance)
├── tools.md                (fixed — tool inventory)
├── automations/            (output — automation scripts, configs, workflows)
├── integrations/           (output — API connectors, webhook configs, sync pipelines)
├── schedules/              (output — cron definitions, scheduled job configs, cadence docs)
├── logs/                   (output — execution logs, error traces, audit trails)
├── alerts/                 (output — alert configurations, notification rules, incident docs)
├── browser/                (output — browser automation scripts, page definitions)
├── dashboards/             (output — automated dashboard update scripts)
└── archive/                (historical — old automations, retired integrations, past logs)
```

---

## 6. Reporting Tools

| Output | Tool Chain |
|---|---|
| Automation Health Snapshot | Write → dashboard status → Dashboard |
| Scheduled Job Report | TaskCreate/TaskUpdate data → Write → status per job |
| Error Log Summary | Grep (logs) + NotebookEdit (trends) → Write → error report |
| Automation Coverage Report | Write → coverage metrics by domain → operator |
| Time Saved Report | Write → hours saved per agent → all agents + Dashboard |
| Integration Health Report | Monitor (health checks) + Write → connection status report |
| Data Sync Status Report | Grep (sync logs) + Write → accuracy and lag report |
| Alert Performance Report | Grep (alerts) + NotebookEdit → precision/recall analysis |
| Automation Backlog Report | TaskCreate backlog data → Write → prioritization report |
| Error Pattern Analysis | Grep + NotebookEdit → recurring error analysis → Automation-Agent |
| Automation ROI Report | Write → time saved vs dev cost → operator |
| Quarterly Automation Audit | Write → full inventory, coverage, reliability → operator |

### Automation Specification Template

All automations follow this documentation structure:

```markdown
# Automation: [Name]

## Status: Active / Development / Retired
## Owner: Automation-Agent
## Last Updated: YYYY-MM-DD

## Purpose
[What this automation does and why it exists]

## Trigger
- [Time-based: cron expression]
- [Event-based: trigger condition]
- [On-demand: input parameters]

## Steps
1. [Step description — tool/script used, action performed]
2. [Step description]
3. ...

## Inputs
- [Data source or parameter]

## Outputs
- [Expected result or data produced]

## Error Handling
| Error | Retry | Fallback | Alert |
|---|---|---|---|
| [Error type] | [Retry count + delay] | [Fallback behavior] | [Alert severity + channel] |

## Dependencies
- [System, tool, or data source required]

## Idempotent: Yes / No
[Explanation of how duplicate execution is handled]

## Monitoring
- [Health check method]
- [Expected execution time]
- [Alert threshold]
```

---

## 7. Future Integrations

| Integration | Purpose | Priority |
|---|---|---|
| **n8n / Zapier / Make API** | Visual workflow automation and cross-tool pipelines | High |
| **GitHub Actions API** | CI/CD pipeline management and automation | High |
| **Pipedream API** | Event-driven automation and API integration platform | High |
| **Temporal / Airflow API** | Durable workflow orchestration and scheduling | High |
| **Selenium / Playwright** | Browser automation at scale for web-based tasks | High |
| **Puppeteer / Playwright API** | Headless browser scripting and automation | High |
| **Redis / BullMQ** | Job queue management for distributed automation | Medium |
| **Datadog / New Relic API** | System monitoring and automation health dashboards | Medium |
| **PagerDuty / Opsgenie API** | Alert routing and incident management | Medium |
| **Auth0 / Okta API** | Automated credential management and rotation | Medium |
| **Terraform / Pulumi API** | Infrastructure-as-code automation | Medium |
| **Kubernetes API** | Container orchestration and automated scaling | Low |
| **Cloudflare / AWS Lambda** | Serverless function deployment for automated tasks | Low |

---

## 8. Limitations & Safety Rules

### Limitations

- **No write access to external production systems** — All automations execute within the Business-OS environment; external service changes require API integration
- **No direct deployment to live environments** — Automations are tested in the Business-OS before affecting external tools
- **No infinite loops** — Every automation has a timeout and maximum retry count; infinite execution is prevented by design
- **No destructive operations without approval** — Automations that delete data, change pricing, or affect customers require operator approval
- **No bypass of rate limits** — All external API integrations respect documented rate limits; no workaround attempts
- **No unauthorized data access** — Automations only access data available through permitted tools and integrations
- **No self-modification** — Automation-Agent cannot modify its own role.md, goals.md, workflows.md, or tools.md without operator approval
- **No external code execution** — Cannot execute arbitrary code on external servers without integration

### Safety Rules

1. **Idempotency first** — Every automation must be safe to run twice. Duplicate execution should not produce different results.
2. **Fail gracefully** — If something goes wrong, the automation should halt in a safe state, not leave systems in an inconsistent condition.
3. **No silent failures** — Every failure generates a notification. Silence means success.
4. **Timeouts on everything** — Every automated step has a timeout. No operation hangs indefinitely.
5. **Three retry limit** — Automations retry transient failures up to 3 times with backoff. After that, escalate.
6. **Kill switch available** — Every automation has a documented manual override or kill switch that an operator can use.
7. **Test before deploy** — No automation goes into production without testing the happy path AND the failure paths.
8. **Log everything** — Every execution attempt, success, failure, and retry is logged with timestamps and context.
9. **Documentation before go-live** — An automation is not "done" until its spec, error handling doc, and recovery procedures are written.
10. **No cascading failures** — Circuit breaker pattern: if automation fails 5 consecutive times, halt and escalate rather than continuing to fail.
11. **Respect upstream systems** — No automation exceeds documented rate limits or places excessive load on external services.
12. **Credential security** — API keys and secrets are never logged, displayed in output, or stored in plain text in automation scripts.
13. **Human override** — The operator can pause, stop, or disable any automation at any time. Automations respect operator commands.
14. **Audit trail** — Every automation action that changes data or state is logged with the automation ID, timestamp, and before/after state.
