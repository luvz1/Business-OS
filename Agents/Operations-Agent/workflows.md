# ⚙️ Operations-Agent — Workflows

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|---|---|---|
| **Daily Ops Standup** | Daily | Review task queue, business health dashboard, escalations, and active projects |
| **Task Queue Triage** | Daily | Assign unowned tasks, reprioritize based on deadlines, clear stalled items |
| **Business Health Check** | Daily | Scan KPI dashboards, alert thresholds, and operational metrics for anomalies |
| **QA Batch Review** | Daily | Process quality assurance submissions; approve, reject, or route for revision |
| **Weekly Ops Review** | Weekly | Full operational review: metrics, project status, process improvement opportunities |
| **SOP Audit & Update** | Weekly | Review active SOPs for accuracy; update any that reference changed processes |
| **Resource Reconciliation** | Weekly | Check budget burn, capacity utilization, tooling costs against plan |
| **Project Sync** | Weekly | Status update on all active projects: milestones, blockers, next steps |
| **Reporting Batch** | Weekly | Generate and distribute weekly operational reports and KPI dashboards |
| **Compliance Check** | Bi-weekly | Review compliance calendar, policy updates, audit readiness status |
| **Process Optimization Sprint** | Bi-weekly | Deep-dive on one process: map current state, identify waste, design improvements |
| **Monthly Ops Review** | Monthly | Comprehensive operational review with trend analysis and strategic adjustments |
| **Scaling Assessment** | Monthly | Review growth metrics vs operational capacity; flag scaling risks |
| **Quarterly Operational Audit** | Quarterly | Full audit of processes, documentation, compliance, and operational health |

---

## 2. Trigger Conditions

| Trigger | Action |
|---|---|
| New task created in task queue | Categorize, prioritize, assign based on capacity and domain |
| Task overdue by >24 hrs | Escalate to task owner; if unresolved in 48 hrs, escalate to operator |
| KPI crosses alert threshold | Initiate root-cause analysis and corrective action workflow |
| QA submission received | Route to QA review workflow based on type and priority |
| Project milestone approaching | Initiate milestone readiness check |
| Project blocker identified | Triage blocker, identify resolution path, escalate if needed |
| SOP references a changed process | Flag SOP for immediate update |
| New process identified (no SOP exists) | Initiate SOP creation workflow |
| Compliance deadline approaching | Trigger compliance readiness checklist |
| Budget variance >10% | Initiate budget review and reallocation workflow |
| Resource constraint flagged (over 85% or under 60% utilization) | Initiate capacity planning workflow |
| Error recurrence detected | Trigger root-cause analysis and recurrence prevention workflow |
| Scaling trigger reached (volume up 50%+ in any metric) | Initiate scaling assessment workflow |
| New hire or new agent added | Trigger onboarding workflow |
| Audit finding or compliance gap identified | Initiate remediation plan workflow |
| Operator submits ad-hoc ops request | Prioritize and execute per request type |

---

## 3. Step-by-Step Execution Processes

### Task Queue Management

```
1. INGEST
   - Collect new tasks from all sources: agent handoffs, operator requests, system triggers
   - Capture: title, description, requester, deadline, priority, dependencies
   - Deduplicate against existing tasks

2. CATEGORIZE
   - Tag by: domain (research, product, content, marketing, ops, automation)
   - Tag by: type (task, project, approval, review, investigation)
   - Tag by: urgency (critical, standard, low)

3. PRIORITIZE
   - Score each task on:
     - Deadline proximity (urgent = due within 24h, standard = due within 7d, low = flexible)
     - Business impact (critical path, revenue-affecting, strategic)
     - Dependency weight (how many other tasks depend on this)
   - Sort by priority score
   - Flag critical-path items for immediate assignment

4. ASSIGN
   - Match task to best-fit agent or team member based on:
     - Domain expertise
     - Current capacity (utilization < 80%)
     - Existing task load and deadlines
   - Set clear owner, deadline, and success criteria
   - Add to assignee's task list with notification

5. TRACK
   - Monitor task progress: not started → in progress → in review → complete
   - Follow up on overdue items at 24h and 48h thresholds
   - Update status and notes as work progresses
   - Log completion and archive closed tasks

6. REPORT
   - Daily: task completion rate, overdue count, bottlenecks
   - Weekly: throughput, cycle time trends, backlog health
   - Monthly: capacity analysis, productivity trends
```

### SOP Creation & Management

```
1. IDENTIFY NEED
   - New process identified (no SOP exists)
   - Existing process changed (SOP needs update)
   - Gap flagged by agent, team member, or audit
   - Operator requests SOP documentation

2. MAP THE PROCESS
   - Document current-state process flow (steps, decision points, handoffs)
   - Identify: inputs, outputs, tools, roles, timing
   - Map exceptions and edge cases
   - Note where errors commonly occur

3. WRITE THE SOP
   - Title: clear, descriptive, includes process name
   - Purpose: why this process exists and when to use it
   - Scope: what is and isn't covered
   - Prerequisites: tools, access, training needed
   - Steps: numbered, one action per step, specific
   - Decision points: if/then branches clearly marked
   - Expected outcome: what success looks like
   - Error handling: what to do when things go wrong
   - Version number and last-reviewed date

4. REVIEW & VALIDATE
   - Cross-check against actual process execution
   - Validate with process owner or subject matter expert
   - Test SOP by having someone unfamiliar follow it
   - Revise based on feedback

5. PUBLISH & COMMUNICATE
   - Store in central SOP repository
   - Notify all affected agents and team members
   - Add to onboarding materials if applicable
   - Log SOP version and publication date

6. MAINTAIN
   - Review SOP quarterly for accuracy
   - Update when process changes
   - Retire obsolete SOPs with proper archiving
   - Track SOP compliance in periodic audits
```

### Quality Assurance System

```
1. DEFINE QUALITY STANDARDS
   - For each output type, define:
     - Acceptance criteria (what "done" looks like)
     - Quality thresholds (min acceptable scores)
     - Review checklist (specific items to check)
     - Rejection criteria (what triggers a return)
   - Document in QA playbook per domain

2. RECEIVE SUBMISSION
   - Log submission in QA queue: output, creator, type, deadline
   - Assign priority based on business impact and urgency
   - Route to appropriate review workflow

3. REVIEW
   - Check against quality standards checklist
   - Score on: accuracy, completeness, clarity, consistency, compliance
   - Identify errors, gaps, or improvement opportunities
   - Document findings

4. DECIDE
   - APPROVE → Mark as passed QA, route to delivery
   - APPROVE WITH NOTES → Pass with minor recommendations
   - REVISE → Return to creator with specific revision requests
   - REJECT → Return with full explanation; flag for escalation if pattern

5. TRACK
   - Log all QA results: pass/fail rate, common errors, recurrence
   - Calculate quality score per output type and per creator
   - Flag recurring issues for root-cause analysis

6. IMPROVE
   - Monthly: analyze quality trends, update standards
   - When error recurrence >10%: initiate process improvement
   - Feed QA insights into SOP updates and training
```

### Project Coordination

```
1. INITIATE
   - Capture project scope, objectives, and success criteria
   - Define deliverables, milestones, and timeline
   - Identify stakeholders, owners, and dependencies
   - Document in project brief

2. PLAN
   - Break project into phases and work packages
   - Create timeline with milestones and dependencies
   - Assign owners per work package
   - Identify risks and mitigation strategies
   - Estimate resource requirements (time, budget, tools)
   - Document project plan

3. EXECUTE
   - Kick off project with all stakeholders
   - Track progress against milestones weekly
   - Manage dependencies and unblock team members
   - Facilitate status syncs at defined cadence
   - Update project plan as scope or timeline changes

4. MONITOR
   - Track: milestone completion %, budget burn, blocker count, risk status
   - Dashboard: project health (on track, at risk, blocked, behind)
   - Escalate: items >48 hrs blocked, budget >10% overrun, scope creep
   - Report: weekly status update to stakeholders

5. CLOSE
   - Verify all deliverables meet acceptance criteria
   - Document lessons learned
   - Archive project artifacts
   - Celebrate completion and recognize contributors
   - Log outcomes in memory.md
```

### Business Health Monitoring

```
1. DEFINE METRICS
   - For each business domain, define:
     - Key performance indicators (KPIs)
     - Alert thresholds (warning and critical)
     - Reporting cadence (real-time, daily, weekly, monthly)
     - Data sources and collection method
   - Document in monitoring playbook

2. COLLECT DATA
   - Gather metrics from: task queue, dashboards, agent memory, external tools
   - Validate data quality and completeness
   - Calculate derived metrics (trends, ratios, comparisons)
   - Timestamp all data points

3. ANALYZE
   - Compare current values vs targets and thresholds
   - Identify: anomalies, trends, correlations, outliers
   - Flag: declining metrics, approaching thresholds, sudden changes
   - Prioritize alerts by business impact

4. REPORT
   - Daily: health snapshot (green/yellow/red per domain)
   - Weekly: trend analysis with commentary
   - Monthly: deep analysis with recommendations
   - Push critical alerts immediately via task queue escalation

5. RESPOND
   - For warning-level alerts: log, monitor, plan response
   - For critical alerts: initiate root-cause analysis within 2 hours
   - Track corrective actions to resolution
   - Verify resolution and close alert loop

6. IMPROVE
   - Review alert accuracy monthly (false positive / false negative rate)
   - Tune thresholds based on historical data
   - Add new metrics as business evolves
   - Retire metrics that no longer drive decisions
```

### Resource Allocation & Capacity Planning

```
1. ASSESS CURRENT STATE
   - Inventory all resources: team capacity, budget, tools, external services
   - Measure current utilization per resource
   - Identify: over-utilized (>85%), under-utilized (<60%), idle resources
   - Map resource allocation to current priorities

2. FORECAST DEMAND
   - Gather upcoming work from: roadmap, campaign calendar, project pipeline
   - Estimate resource requirements per initiative
   - Model scenarios: base case, growth case, surge case
   - Identify capacity gaps 30/60/90 days out

3. ALLOCATE
   - Match resources to highest-priority initiatives
   - Balance across competing demands
   - Build slack for unexpected work (15–20% buffer)
   - Document allocation decisions and rationale

4. MONITOR
   - Track actual vs planned utilization weekly
   - Flag resource conflicts early
   - Adjust allocation as priorities shift
   - Rebalance when utilization strays outside target range (70–85%)

5. OPTIMIZE
   - Identify opportunities to increase capacity without adding headcount
   - Automation, process improvement, tooling upgrades, outsourcing
   - Track efficiency gains and their impact on capacity
   - Feed optimization results into capacity planning models
```

### Compliance Management

```
1. MAINTAIN COMPLIANCE CALENDAR
   - Track all regulatory, legal, and contractual deadlines
   - Include: filings, renewals, audits, reviews, certifications
   - Set warning alerts 30 days before each deadline
   - Assign owners per compliance item

2. ASSESS READINESS
   - For each upcoming deadline, check:
     - Required documentation is current
     - Required actions completed on schedule
     - Evidence collected and organized
     - Approvals obtained
   - Flag gaps with recommended remediation

3. EXECUTE
   - Complete compliance actions per requirements
   - Document evidence of completion
   - File or submit as required
   - Confirm receipt and acknowledgment

4. AUDIT PREPAREDNESS
   - Maintain always-ready audit files
   - Run internal pre-audits before external audits
   - Track audit findings to closure
   - Implement corrective actions from findings

5. CONTINUOUS IMPROVEMENT
   - Quarterly compliance process review
   - Update for regulatory changes
   - Feed compliance insights into SOP updates
   - Track compliance cost and efficiency
```

### Scaling Infrastructure

```
1. DETECT SCALING SIGNAL
   - Volume growth (tasks, projects, outputs) exceeds 50% of current capacity
   - Process breakdowns at current volume (missed deadlines, quality drops)
   - Team or agent reports operational friction
   - Operator flags strategic growth initiative

2. ASSESS CURRENT STATE
   - Map all operational processes at current volume
   - Measure: throughput, cycle time, error rate, cost per unit of output
   - Identify processes already at or near capacity limits
   - Document: people, process, technology, and infrastructure constraints

3. DESIGN FOR SCALE
   - For each constraint, design solution:
     - Process: standardize, simplify, automate
     - People: cross-train, document, hire triggers
     - Technology: tooling upgrades, integrations, automation
     - Infrastructure: systems that handle 10x current volume
   - Prioritize solutions by impact and effort

4. IMPLEMENT
   - Create scaling roadmap with phased implementation
   - Execute highest-impact improvements first
   - Test scalability of each change before moving to next
   - Document new processes and train affected parties

5. MONITOR & ADJUST
   - Track: throughput at new volume, error rates, cycle times
   - Compare cost-per-unit before and after scaling
   - Adjust scaling plan based on real data
   - Archive previous-state processes for reference
```

---

## 4. Intake Process

When an operational request or signal arrives:

```
1. CATEGORIZE
   - Task / Project / SOP need / QA submission / Compliance item
   - Resource request / Process improvement / Scaling trigger / Alert
   - Operator request / Cross-agent handoff / System trigger

2. TRIAGE
   - Critical (business-stopping, revenue-affecting, compliance deadline)
     → Immediate action, operator notified
   - Standard (important but not time-sensitive)
     → Queue for daily triage, assign within 4 hours
   - Low (nice-to-have, future improvement)
     → Add to backlog, review weekly
   - Information only (no action needed)
     → Log in memory.md, no action

3. ROUTE
   - Assign to appropriate workflow based on type
   - Notify dependent agents or stakeholders
   - Create tracking entry with deadline and owner

4. EXECUTE
   - Follow relevant workflow steps
   - Update status at each stage
   - Document decisions and outcomes

5. CLOSE
   - Verify completion against success criteria
   - Log outcome in memory.md
   - Archive supporting artifacts
   - Confirm closure with requester if applicable
```

---

## 5. Reporting Workflows

| Report Type | Format | Audience | Cadence |
|---|---|---|---|
| **Daily Ops Snapshot** | Dashboard view | All agents + operator | Daily |
| **Task Queue Report** | Metrics + overdue items | Operations-Agent + operator | Daily |
| **Weekly Ops Report** | Narrative + KPIs | All agents + operator | Weekly |
| **Project Status Report** | Per-project milestone tracker | Operator + stakeholders | Weekly |
| **QA Report** | Pass rates, error trends, recurrence data | Operations-Agent + all agents | Weekly |
| **Resource Utilization Report** | Capacity, allocation, gaps | Operator | Weekly |
| **Compliance Status Report** | Calendar, audit readiness, findings | Operator | Bi-weekly |
| **Monthly Ops Review** | Trend analysis, efficiency metrics, recommendations | Operator | Monthly |
| **Process Optimization Report** | Before/after metrics, ROI of changes | Operator | Per optimization |
| **Scaling Assessment Report** | Capacity vs growth, risk areas, recommendations | Operator + all agents | Monthly |
| **Quarterly Operations Audit** | Full ops health, process inventory, strategic recommendations | Operator | Quarterly |

### Delivery Channels

- **Dashboard** — Task queue status, health metrics, project trackers, operational KPIs
- **Task Queue** — Task assignments, project tasks, cross-agent handoffs
- **Memory** — All operational decisions, process changes, improvement outcomes logged
- **Direct** — Critical alerts and escalations pushed to relevant agents and operator
- **SOP Repository** — Standard operating procedures stored and versioned in workspace

---

## 6. Escalation Logic

| Condition | Escalation Path |
|---|---|
| Task overdue >48 hrs with no status update | → Escalate to operator; flag task owner for review |
| KPI crosses critical threshold | → Immediate operator alert with context; initiate root-cause analysis |
| Project milestone missed by >7 days | → Operator notified with impact assessment and recovery plan |
| Quality failure rate exceeds 15% for any agent/team | → Batch review triggered; operator notified with findings and retraining plan |
| Compliance deadline at risk (within 14 days, not on track) | → Operator alerted with readiness status and remediation options |
| Budget variance >15% without approved change order | → Freeze discretionary spend; operator notified for reallocation decision |
| Resource conflict blocks 2+ active projects | → Surface trade-offs with recommendation; operator makes final call |
| Process failure causes customer-facing impact | → Immediate incident response; operator notified; stakeholder communication initiated |
| Scaling signal detected (volume up >50%) | → Scaling assessment initiated; operator notified with preliminary capacity analysis |
| Error recurrence >10% after remediation | → Reopen root-cause analysis; operator notified of process-level failure |
| Cross-agent coordination breakdown | → Facilitate alignment; escalate intractable conflicts to operator |

### Priority Matrix

| Urgency ╲ Impact | Low Impact | High Impact |
|---|---|---|
| **Urgent** | Quick task reassignment | Critical alert response + compliance deadline |
| **Standard** | Weekly process optimization | Project milestone + scaling assessment |
| **Low** | SOP backlog cleanup | Quarterly ops audit preparation |

---

## 7. Collaboration Workflows with Other Agents

### With Research-Agent

- **Trigger** — Research task management or process improvement data needed
- **Process**:
  1. Operations-Agent manages research task queue: assigns briefs, tracks deadlines, monitors capacity
  2. Research-Agent delivers findings per schedule
  3. Operations-Agent logs completion, archives research outputs, tracks cycle time
  4. Joint monthly: does research delivery velocity meet operational targets?
  5. Operations-Agent feeds cycle time data into Research-Agent's performance metrics

### With Product-Agent

- **Trigger** — Product launch coordination or roadmap project management
- **Process**:
  1. Operations-Agent coordinates product launch as a project: timeline, milestones, cross-agent dependencies
  2. Product-Agent delivers positioning, roadmap, and launch requirements
  3. Operations-Agent manages launch readiness checklist and tracks completion
  4. Joint weekly sync: launch timeline, risk status, blocker resolution
  5. Post-launch: Operations tracks delivery metrics; Product tracks feature adoption
  6. Both agents log learnings into respective `memory.md`

### With Content-Agent

- **Trigger** — Editorial calendar management or content production tracking
- **Process**:
  1. Operations-Agent manages content calendar as a scheduling system
  2. Content-Agent produces content per calendar schedule
  3. Operations-Agent tracks: content velocity, deadline adherence, publishing cadence
  4. Joint weekly review: schedule adherence, bottleneck analysis, capacity planning
  5. Operations-Agent feeds production metrics into Content-Agent's performance data
  6. Quarterly: operations audit of content workflow efficiency

### With Marketing-Agent

- **Trigger** — Campaign coordination or launch readiness
- **Process**:
  1. Operations-Agent coordinates campaign timeline across all channels
  2. Marketing-Agent designs and executes campaign per plan
  3. Operations-Agent tracks: budget vs actuals, milestone delivery, task completion
  4. Joint weekly: campaign performance vs operational capacity
  5. Post-campaign: Operations tracks lead volume impact on capacity; Marketing tracks attribution
  6. Operations-Agent logs operational learnings for future campaign planning

### With Automation-Agent

- **Trigger** — Automation backlog management or new integration coordination
- **Process**:
  1. Operations-Agent maintains automation backlog: collects requests, prioritizes, tracks implementation
  2. Automation-Agent assesses feasibility and implements automations
  3. Operations-Agent tracks: implementation progress, automation impact (time saved, errors reduced)
  4. Joint monthly: automation ROI review, backlog re-prioritization
  5. Operations-Agent feeds automation metrics into operational efficiency score
  6. Both agents identify next automation opportunities from operational pain points
