# 🤖 Automation-Agent — Workflows

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|---|---|---|
| **Automation Health Check** | Daily | Review automation uptime, error logs, execution metrics, and alert status |
| **Scheduled Job Verification** | Daily | Confirm all scheduled automations executed on time and completed successfully |
| **Alert Triage & Response** | Daily | Process automation alerts: diagnose failures, execute recovery, log outcomes |
| **Automation Backlog Triage** | Weekly | Review and prioritize incoming automation requests from agents and operator |
| **Integration Health Check** | Weekly | Verify all active API integrations are connected, authenticated, and operational |
| **Data Sync Verification** | Weekly | Check data consistency across integrated systems; reconcile discrepancies |
| **Error Pattern Analysis** | Weekly | Analyze automation error logs for patterns indicating systemic issues |
| **New Automation Sprint** | Weekly | Design and implement one new automation from the prioritized backlog |
| **Error Handling Upgrade** | Bi-weekly | Review top failure modes and improve retry logic, fallback paths, and alerts |
| **System Maintenance** | Bi-weekly | Log rotation, cache clearing, dependency updates, credential rotation |
| **Automation Documentation Review** | Monthly | Audit automation docs for accuracy; update any that are stale or incomplete |
| **Integration Expansion** | Monthly | Add one new API integration or expand an existing integration |
| **Performance Tuning** | Monthly | Profile automation execution times; optimize slow or resource-heavy workflows |
| **Quarterly Automation Audit** | Quarterly | Full audit of automation inventory, coverage, reliability, and strategic roadmap |

---

## 2. Trigger Conditions

| Trigger | Action |
|---|---|
| Automation error or failure detected | Initiate error handling and recovery workflow |
| Scheduled time reached for recurring task | Execute scheduled automation with pre-flight check |
| New automation request from agent or operator | Categorize, prioritize, add to automation backlog |
| API integration disconnected or rate-limited | Initiate integration health check and reconnect workflow |
| Data sync inconsistency detected | Trigger data reconciliation workflow |
| Agent completes a task that initiates a dependent automation | Execute dependent task chain |
| Dashboard metric crosses alert threshold | Trigger notification and, if automated response exists, execute corrective action |
| Operator deploys new tool or service | Initiate integration assessment and connector build |
| System resource crosses capacity threshold | Trigger scaling or cleanup automation |
| New MCP tool becomes available | Assess automation opportunities; add to backlog |
| Browser or UI workflow needs execution | Trigger browser automation with defined steps |
| Data freshness threshold breached (data older than X hours) | Trigger data sync or refresh automation |
| Agent requests automated handoff | Route handoff through automation pipeline |
| Dependency update available (npm, pip, etc.) | Queue for system maintenance workflow |
| Logs approaching storage limit | Trigger log rotation and archival automation |

---

## 3. Step-by-Step Execution Processes

### Automation Design & Implementation

```
1. REQUIREMENTS GATHERING
   - Identify the process to automate
   - Document current manual steps (map the workflow)
   - Define success criteria: what does "done" look like?
   - Identify: inputs, outputs, tools, frequency, dependencies
   - Define failure modes: what could go wrong and what should happen?

2. DESIGN
   - Map automation flow: trigger → steps → error handling → output → notification
   - Select tools: MCP tools, APIs, browser scripts, scheduled jobs
   - Design error handling: retry logic, fallback paths, alerting
   - Design idempotency: running twice produces the same result as running once
   - Document expected execution time and resource requirements

3. BUILD
   - Implement automation using chosen tools
   - Build in order: happy path → error handling → edge cases → validation
   - Add logging at every step for debuggability
   - Implement idempotency checks
   - Add timeouts to prevent hung executions

4. TEST
   - Run in test environment or with test data
   - Verify: happy path, each failure mode, edge cases, idempotency
   - Measure execution time and resource usage
   - Have another agent or operator review if critical path

5. DEPLOY
   - Schedule automation or connect trigger
   - Add monitoring and alerting
   - Document: spec, failure modes, recovery steps, owner
   - Notify affected agents and operator

6. MONITOR
   - Watch first 3 executions closely
   - Verify output quality and timing
   - Check error logs after first 24 hours
   - Move to steady-state monitoring after 7 days of clean runs
```

### MCP Orchestration

```
1. DEFINE ORCHESTRATION GOAL
   - What end-to-end outcome is being automated?
   - Which MCP tools are needed and in what order?
   - What data passes between steps?
   - What are the success and failure criteria?

2. MAP TOOL SEQUENCE
   - List tools in execution order (e.g., WebSearch → WebFetch → Write → TaskCreate)
   - For each tool, define:
     - Input: what data it receives
     - Action: what it does with that data
     - Output: what data it produces for the next step
     - Error: what happens if it fails
   - Identify parallelizable steps (can run concurrently)
   - Map dependency graph: which steps depend on which

3. BUILD ORCHESTRATION
   - Chain tools in sequence with data passing between steps
   - Implement for each step:
     - Input validation before execution
     - Timeout to prevent hangs
     - Retry logic for transient failures (3 retries with exponential backoff)
     - Output validation after execution
   - Add checkpoint logging between steps

4. HANDLE FAILURES
   - Step failure → retry (up to 3 times, 5s/15s/45s backoff)
   - All retries exhausted → execute fallback path
   - No fallback → graceful degradation: log state, notify operator, halt chain
   - Partial success → document what completed and what didn't

5. VALIDATE OUTPUT
   - Verify final output meets success criteria
   - Check data integrity across all steps
   - Log: execution trace, duration, output summary, errors encountered
   - Send completion notification with results summary
```

### Browser Automation

```
1. DEFINE TASK
   - URL or starting page
   - Sequence of actions: navigate, click, type, extract, submit
   - Expected outcomes: data collected, action completed, page state change
   - Error conditions: element not found, timeout, unexpected page state

2. BUILD SCRIPT
   - Navigate to starting URL
   - For each action:
     - Wait for element or page state (with timeout)
     - Execute action (click, type, select, extract)
     - Validate expected outcome
   - Extract target data if applicable
   - Handle: popups, dialogs, authentication prompts
   - Implement: timing waits, retry on stale elements, screenshot on failure

3. TEST
   - Run against target page (or staging if available)
   - Verify: all steps complete, data extracted correctly, no unexpected behavior
   - Test: page not loading, element missing, network timeout, auth failure
   - Measure: execution time, page load waits, resource usage

4. HANDLE FAILURES
   - Element not found → wait and retry (3 attempts, 2s intervals)
   - Page timeout → reload and retry (2 attempts)
   - Auth failure → check credentials, alert operator if persistent
   - Unexpected page state → screenshot for debugging, halt and alert
   - Rate limiting → implement backoff and retry

5. SCHEDULE OR MONITOR
   - If recurring: set scheduled execution with pre-run health check
   - If on-demand: create trigger with input parameters
   - Add: execution logging, screenshot on failure, duration tracking
   - Monitor: first 3 runs, then periodic health checks
```

### Task Chaining & Pipeline Automation

```
1. DEFINE PIPELINE
   - Map chain of dependent tasks across agents and tools
   - For each task in chain:
     - Owner (agent or system)
     - Input requirements
     - Expected output
     - Dependencies (must complete before this starts)
     - Timeout and expected duration
   - Define chain failure behavior: halt all, continue remainder, fallback

2. BUILD CHAIN
   - Create task sequence with dependency edges
   - Implement initiation triggers for each task:
     - First task: time-based or event-based trigger
     - Subsequent tasks: output received from predecessor
   - Add data passing between tasks (output of A → input of B)

3. ADD GATE CHECKS
   - Between each task, add validation gate:
     - Did predecessor complete successfully?
     - Does output meet quality criteria?
     - Are all required inputs present?
   - Gate failure: retry predecessor, skip to fallback, halt chain

4. IMPLEMENT PARALLELIZATION
   - Identify tasks with no cross-dependencies
   - Execute independent tasks concurrently
   - Combine parallel outputs before dependent tasks
   - Add completion barrier before dependent tasks

5. MONITOR & NOTIFY
   - Track: chain progress, per-task status, cumulative duration
   - Notify on: chain completion, any task failure, chain stall
   - Log: full execution trace with timestamps per task
   - Report: chain throughput, failure rate, average duration
```

### Scheduled Execution Management

```
1. DEFINE SCHEDULE
   - Cadence: once, hourly, daily, weekly, monthly, custom cron
   - Timezone and optimal execution window
   - Dependencies: must run before/after other scheduled jobs
   - Resource requirements: compute, API calls, data storage

2. PRE-FLIGHT CHECK
   - Is the system ready? (API credentials valid, disk space available, dependencies installed)
   - Is the data source available? (upstream systems online, data fresh)
   - Is this a duplicate execution? (idempotency check: has this already run for this period?)
   - Pre-flight failure → skip execution, log reason, alert operator

3. EXECUTE
   - Run automation per defined workflow
   - Log: start time, input parameters, execution ID
   - Track execution progress with periodic status updates

4. POST-EXECUTION VALIDATION
   - Verify output exists and is valid
   - Check: expected vs actual record count, data integrity, file size
   - Validate downstream systems received expected data

5. HANDLE FAILURES
   - Execution failure → retry (3 attempts with escalating delay)
   - All retries failed → log full state, alert operator, skip this cycle
   - Partial success → log what completed, what failed, continue or halt based on criticality

6. REPORT
   - Log: execution duration, output summary, errors, retry count
   - Update: schedule history log in memory.md
   - Notify: completion status to relevant agents and Dashboard
```

### Alert & Error Handling System

```
1. DETECT
   - Monitor sources: execution logs, health checks, agent reports, system metrics
   - Identify: automation failure, data sync error, threshold breach, timeout, credential expiry
   - Classify severity:
     - CRITICAL: business-impacting, data loss, system down
     - WARNING: non-critical failure, performance degradation, first retry failed
     - INFO: expected error handled gracefully, retry succeeded

2. DIAGNOSE
   - Capture: error message, stack trace, system state at time of failure
   - Check: is this a known error pattern? (look up in error catalog)
   - Determine: transient vs persistent failure
   - Classify: data issue, system issue, credential issue, dependency issue, external service issue

3. RESPOND (Automated)
   - TRANSIENT → Retry with exponential backoff (3 attempts)
   - PERSISTENT → Execute fallback path (alternative approach, degraded mode)
   - CREDENTIAL → Attempt credential refresh, fall back to operator notification
   - DEPENDENCY → Check dependency health, queue maintenance if needed

4. NOTIFY
   - CRITICAL → Immediate alert to operator + all agents via task queue
   - WARNING → Add to alert digest, notify within 1 hour
   - INFO → Log only, no notification
   - Channel: task queue, Dashboard, direct notification

5. LOG & POST-MORTEM
   - Log: timestamp, automation ID, error details, response taken, resolution status
   - For recurring failures: create knowledge base entry with:
     - Error signature
     - Root cause
     - Resolution steps
     - How to prevent recurrence
   - Weekly: error pattern review, catalog updates, alert threshold tuning
```

### Integration Management

```
1. ASSESS INTEGRATION NEED
   - What tool/service needs to be connected?
   - What data flows between systems?
   - What is the direction: one-way, bidirectional, sync?
   - Frequency: real-time, batch, on-demand?
   - Authentication method: API key, OAuth, JWT, basic auth?

2. BUILD CONNECTOR
   - Research API documentation (endpoints, rate limits, data formats)
   - Implement authentication flow (with credential storage and refresh)
   - Build data mapping (source → target field mapping)
   - Implement: create, read, update, delete operations as needed
   - Add: rate limiting respect, pagination handling, timeout config

3. TEST INTEGRATION
   - Verify: connection, authentication, data flow in both directions
   - Test: field mapping, data types, edge cases (empty, null, special chars)
   - Test: rate limit handling, error responses, timeout
   - Measure: latency, throughput, data volume capacity

4. DEPLOY & MONITOR
   - Add health check endpoint or heartbeat
   - Set up monitoring: connection status, error rate, sync lag
   - Configure alerts: disconnection, auth failure, data sync errors
   - Document: endpoints, auth method, rate limits, error codes, recovery steps

5. MAINTAIN
   - Weekly: health check (connection, auth, error rate)
   - Monthly: review API changelog for breaking changes
   - Quarterly: full integration audit (still needed? still working? performing well?)
   - Deprecation: clean shutdown when integration is retired
```

### Dashboard & Status Automation

```
1. DEFINE DATA SOURCES
   - Which metrics flow into the Dashboard?
   - From which systems do they originate?
   - What is the expected update frequency?
   - What is the data format (JSON, markdown, metrics, tables)?

2. BUILD AUTOMATED PIPELINE
   - Collect data from source systems (automated queries, API pulls, log parsing)
   - Transform data into dashboard format
   - Apply thresholds and status indicators (green/yellow/red)
   - Generate dashboard markdown or structured data

3. SCHEDULE UPDATES
   - Critical metrics: every 5–15 minutes
   - Standard metrics: hourly
   - Trend data: daily
   - Historical reports: weekly/monthly
   - On significant events: immediate update

4. VERIFY ACCURACY
   - Cross-check automated data against source of truth periodically
   - Validate: numbers match, dates correct, no stale data displayed
   - Flag discrepancies for investigation
   - Log: dashboard update success/failure with metrics captured

5. HANDLE DASHBOARD FAILURES
   - Data source unavailable → show last known good data, stale indicator
   - Transformation error → log error, retain previous dashboard state
   - Continuous failure >4 hours → alert operator
   - Recovery: backfill with missed data points when source returns
```

---

## 4. Intake Process

When an automation request or signal arrives:

```
1. CATEGORIZE
   - New automation / Error report / Integration request / Scheduled job
   - Maintenance task / Performance issue / Alert tuning / Exploration

2. VALIDATE
   - Is this process automatable? (repetitive, rule-based, predictable)
   - Is the ROI positive? (automation cost vs manual time saved)
   - Are the inputs/outputs well-defined?
   - Can it be idempotent? (safe to run twice)

3. PRIORITIZE
   - High ROI + Low complexity → Implement immediately
   - High ROI + High complexity → Plan and schedule
   - Low ROI + Low complexity → Quick automation, queue this week
   - Low ROI + High complexity → Backlog, revisit quarterly
   - Critical failure → Bypass queue, immediate fix

4. DESIGN & BUILD
   - Follow Automation Design & Implementation workflow
   - Document while building (not after)
   - Test before deploying

5. DEPLOY & MONITOR
   - Deploy per deployment process
   - Monitor first 3 executions
   - Hand off to steady-state monitoring after 7 clean runs
```

---

## 5. Reporting Workflows

| Report Type | Format | Audience | Cadence |
|---|---|---|---|
| **Automation Health Snapshot** | Dashboard view | All agents + operator | Daily |
| **Scheduled Job Report** | Execution status by job | Automation-Agent + operator | Daily |
| **Error Log Summary** | Error rates, top failures, trend data | Automation-Agent | Daily |
| **Automation Coverage Report** | % of processes automated by domain | Operator | Weekly |
| **Time Saved Report** | Hours saved by automation per agent | All agents + operator | Weekly |
| **Integration Health Report** | Connection status, error rates, latency | Automation-Agent + operator | Weekly |
| **Data Sync Status Report** | Sync accuracy, lag, discrepancies | Operator | Weekly |
| **Alert Performance Report** | Alert count, precision, response time | Automation-Agent | Weekly |
| **Automation Backlog Report** | Pending requests by priority and type | Automation-Agent + operator | Weekly |
| **Error Pattern Analysis** | Recurring errors, root causes, improvements | Automation-Agent | Monthly |
| **Automation ROI Report** | Time/cost saved vs development cost | Operator | Monthly |
| **Quarterly Automation Audit** | Full automation inventory, coverage, reliability, roadmap | Operator | Quarterly |

### Delivery Channels

- **Dashboard** — Automation health, scheduled job status, alert status, coverage metrics
- **Task Queue** — Automation tasks, error notifications, cross-agent automation handoffs
- **Memory** — All automation decisions, error post-mortems, performance improvements logged
- **Direct** — Critical failure alerts pushed to operator immediately
- **Automation Logs** — Detailed execution traces stored for debugging and audit

---

## 6. Escalation Logic

| Condition | Escalation Path |
|---|---|
| Automation failure persists after all retries exhausted | → Operator notified with full error context, system state, and recovery recommendations |
| Critical system integration offline for >15 min | → Immediate operator alert; fallback/offline mode activated |
| Data sync corruption or data loss detected | → Halt sync; operator notified with scope of data affected and recovery options |
| Credential expiry imminent (<48 hrs) or rotation failed | → Operator notified with renewal instructions |
| Automation error rate exceeds 5% in 24-hour window | → Operator notified with error pattern analysis and mitigation plan |
| Automation execution time exceeds 3x baseline | → Performance investigation triggered; operator notified if critical path |
| New automation causes unexpected side effects in other systems | → Roll back automation immediately; operator notified with impact assessment |
| Scheduled job missed >3 consecutive executions | → Full investigation; operator notified with root cause and prevention plan |
| Browser automation encountering persistent UI changes | → Flag for script update; notify operator if critical path blocked |
| Automation backlog exceeds 4 weeks of capacity | → Backlog prioritized; operator notified for capacity decision |
| API rate limiting causes systemic automation delays | → Operator notified with rate limit data and mitigation options |

### Priority Matrix

| Urgency ╲ Impact | Low Impact | High Impact |
|---|---|---|
| **Urgent** | Quick error fix | Critical system outage + data loss incident |
| **Standard** | New low-complexity automation | Major integration + complex task chain |
| **Low** | Performance tuning | Automation architecture redesign |

---

## 7. Collaboration Workflows with Other Agents

### With Research-Agent

- **Trigger** — Automating recurring research tasks or intelligence monitoring
- **Process**:
  1. Research-Agent identifies manual research steps (morning scan, competitive sweeps, trend monitoring)
  2. Automation-Agent designs automated versions of each step
  3. Joint review: does the automation capture the same quality of signals?
  4. Automation-Agent deploys and monitors; Research-Agent validates output quality
  5. Monthly review: automation accuracy vs manual research on same topics
  6. Research-Agent feeds missed signals back; Automation-Agent tunes automations

### With Product-Agent

- **Trigger** — Automated competitive pricing monitoring or feature tracking
- **Process**:
  1. Product-Agent identifies data points that need regular monitoring (pricing, features, reviews)
  2. Automation-Agent builds automated collection pipeline
  3. Joint testing: does automated data match manual check accuracy?
  4. Automation-Agent schedules data collection; routes findings to Product-Agent
  5. Monthly: review automation coverage of product intelligence needs
  6. Automation-Agent adds monitoring for data freshness and source availability

### With Content-Agent

- **Trigger** — Content scheduling, cross-posting, or repurposing automation
- **Process**:
  1. Content-Agent identifies repetitive publishing tasks (scheduling, cross-posting, formatting)
  2. Automation-Agent builds automated publishing and distribution pipelines
  3. Joint testing: verify content appears correctly on each platform
  4. Automation-Agent deploys with error handling for platform failures
  5. Weekly: Content-Agent confirms publishing accuracy; Automation-Agent checks execution logs
  6. Monthly automation expansion: what else in content workflow can be automated?

### With Marketing-Agent

- **Trigger** — Campaign optimization rules or automated budget management
- **Process**:
  1. Marketing-Agent identifies automation triggers (CAC thresholds, creative fatigue, budget rules)
  2. Automation-Agent builds rule-based automation: if/then campaign actions
  3. Joint testing: does automation behave correctly across campaign scenarios?
  4. Automation-Agent deploys with kill-switch and manual override
  5. Weekly review: did automation rules perform as expected? Any false triggers?
  6. Automation-Agent tunes thresholds based on Marketing-Agent feedback

### With Operations-Agent

- **Trigger** — Automating operational workflows or task routing
- **Process**:
  1. Operations-Agent identifies operational processes that can be automated (task routing, report generation, QA steps)
  2. Automation-Agent builds and implements automations
  3. Joint testing: does automation maintain or improve quality vs manual?
  4. Automation-Agent deploys with monitoring; Operations-Agent tracks operational efficiency impact
  5. Weekly: Operations-Agent reports time saved; Automation-Agent reports reliability metrics
  6. Quarterly: joint audit of automation coverage across all operational workflows
