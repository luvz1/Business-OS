# Executive Decision Department — Workflows

> **Purpose:** Standard operating workflows for all executive decisions.
> **Owner:** Decision-Executive Department

---

## Workflow 1: Daily Morning Priorities (08:00 Daily)

```
Trigger: 08:00 daily
Inputs:
  ├── Business Intelligence report (overnight)
  ├── Department status reports (from all departments)
  ├── Revenue data (from Revenue Attribution)
  ├── Pipeline status (from Content Factory)
  └── System health (from Maintenance)

Process:
  1. Review all incoming department reports
  2. Identify blocking issues that need decisions
  3. Review revenue vs target ($71/day)
  4. Review content pipeline status
  5. Review system health
  6. Set today's top 3 priorities
  7. Assign priorities to departments
  8. Broadcast priorities via priority-broadcast schema

Output: priority-broadcast.json → All departments
```

## Workflow 2: Product Decision (On Demand)

```
Trigger: Product opportunity signal from Business Intelligence
Inputs:
  ├── Market research (Gumroad, Etsy, trends)
  ├── Opportunity score (Product Opportunity Agent)
  ├── Current product catalog
  └── Revenue impact estimate

Process:
  1. Receive product signal with evidence
  2. Run Decision Framework (6 options)
  3. Gather minimum 3 evidence sources
  4. Answer all 13 decision questions
  5. Assign decision: CREATE | IMPROVE | BUNDLE | DISCONTINUE | UPDATE | WAIT
  6. Document rationale with evidence citations
  7. Log decision to decisions-log.md
  8. Route decision to Product Factory

Output: decision-record.json → Product Factory
```

## Workflow 3: Content Priority Decision (Daily)

```
Trigger: Before content production begins
Inputs:
  ├── Platform performance data (Business Intelligence)
  ├── Current content queue
  ├── Revenue targets
  └── Strategic priorities

Process:
  1. Review platform performance (which platforms drive engagement)
  2. Review content performance (which topics perform)
  3. Check queue status (pending content)
  4. Set content priority: topic × platform × format
  5. Route to Content Factory

Output: content-directive.json → Content Factory
```

## Workflow 4: Weekly Strategic Review (Sunday 18:00)

```
Trigger: Sunday 18:00 weekly
Inputs:
  ├── Weekly revenue report
  ├── Weekly content performance
  ├── Competitor intelligence (weekly digest)
  ├── Experiment results
  ├── Department KPIs vs targets
  └── Customer journey metrics

Process:
  1. Review all department KPIs vs targets
  2. Identify top 3 wins from the week
  3. Identify top 3 issues from the week
  4. Review experiment outcomes
  5. Review competitor movements
  6. Set strategic direction for next week
  7. Update product decisions (if needed)
  8. Publish weekly strategy brief

Output: weekly-strategy.json → All departments
```

## Workflow 5: Go/No-Go Decision (On Demand)

```
Trigger: Major action requires approval
Inputs:
  ├── Proposal with evidence
  ├── Risk assessment
  ├── Resource requirements
  └── Expected impact

Process:
  1. Define minimum 3 pass/fail criteria
  2. Gather evidence for each criterion
  3. Score each criterion
  4. If all PASS → GO
  5. If any FAIL → NO-GO with remediation path
  6. Document decision with evidence
  7. Route decision to proposing department

Output: go-no-go-decision.json → Proposing department
```

## Workflow 6: Exception Escalation (As Needed)

```
Trigger: Critical issue reported by any department
Inputs:
  ├── Incident report
  ├── Impact assessment
  └── Proposed resolution

Process:
  1. Assess severity (Critical / High / Medium / Low)
  2. If Critical → immediate decision (within 1 hour)
  3. If High → decision within 4 hours
  4. If Medium → decision within 24 hours
  5. If Low → next business cycle
  6. Communicate decision to affected departments

Output: escalation-response.json → Affected departments
```
