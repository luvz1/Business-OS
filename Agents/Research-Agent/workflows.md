# 🔬 Research-Agent — Workflows

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|---|---|---|
| **Morning Scan** | Daily | Sweep competitor feeds, news, alerts, and key sources for new signals |
| **Weekly Trend Brief** | Weekly | Synthesize top signals from the week into a concise trend alert |
| **Bi-Weekly Competitive Report** | Every 2 weeks | Structured update on competitor positioning, launches, and messaging |
| **Monthly Market Pulse** | Monthly | Broader market analysis — TAM shifts, category trends, macro indicators |
| **Quarterly Intelligence Review** | Quarterly | Deep-dive retrospective on research accuracy, gaps, and upcoming focus areas |

---

## 2. Trigger Conditions

| Trigger | Action |
|---|---|
| New competitor launch detected | Initiate competitive analysis workflow |
| Research request enters task queue | Kick off intake process |
| Scheduled time reached (daily/weekly/monthly) | Run recurring workflow |
| Anomaly flagged by monitoring tools | Escalate to trend alert |
| Other agent requests intel via collaboration signal | Route to collaboration workflow |
| Accuracy review finds ≥10% deviation | Trigger retrospective recalibration |
| Human operator submits ad-hoc research question | Prioritize and queue custom brief |

---

## 3. Step-by-Step Execution Processes

### Morning Scan

```
1. Open intelligence sources (RSS feeds, API endpoints, saved searches)
2. Scan for new entries since last check
3. Classify each signal:
   - Critical → Surface immediately to Dashboard + relevant agent
   - Important → Add to weekly brief queue
   - Informational → Log to intelligence log
4. Update memory.md with today's observations
5. Route critical findings via task queue
```

### Weekly Trend Brief

```
1. Gather all signals collected during the week
2. Filter for ≥"Important" signals
3. Group by theme/domain
4. Draft brief with:
   - Signal summary
   - Supporting data points
   - Implication for the business
   - Recommended action
5. Post to Dashboard/workflows.md
6. Log completion in memory.md
```

### Bi-Weekly Competitive Report

```
1. Identify top 3–5 competitors to track
2. Pull data: product changes, pricing, messaging, hiring, funding
3. Compare vs previous report — highlight deltas
4. Score each competitor on: threat level, momentum, differentiation
5. Draft report with key takeaways
6. Route to Product-Agent and Marketing-Agent
7. Archive previous report
```

---

## 4. Research Intake Process

When a research request arrives in the task queue:

```
1. CLASSIFY the request type:
   - Quick fact (< 1 hr) → Immediate lookup
   - Standard brief (1–2 days) → Schedule and research
   - Deep dive (3–5 days) → Plan, research, peer review
   - Urgent → Bypass queue, execute immediately, post findings

2. CLARIFY scope with requestor if ambiguous:
   - What is the core question?
   - What format is expected?
   - What is the deadline?

3. EXECUTE research:
   - Gather sources (primary + secondary)
   - Cross-reference for accuracy
   - Draft findings with clear conclusions

4. REVIEW for quality:
   - Is the conclusion supported by evidence?
   - Are counterpoints addressed?
   - Is it actionable?

5. DELIVER output to requestor + log to Dashboard
```

---

## 5. Reporting Workflows

| Report Type | Format | Audience | Cadence |
|---|---|---|---|
| Trend Alert | Single-page brief | All agents + Dashboard | As needed |
| Research Brief | 1–2 page markdown | Requesting agent | Per request |
| Competitive Report | Structured report with scorecard | Product + Marketing | Bi-weekly |
| Market Pulse | Slide-ready summary | All agents + operator | Monthly |
| Quarterly Review | Full retrospective | Operator | Quarterly |
| Ad-hoc Analysis | Flexible | Per requestor | As needed |

### Delivery Channels

- **Dashboard** — All completed reports linked from `active-agents.md`
- **Task Queue** — Delivery tasks created for agent-to-agent handoffs
- **Memory** — Key findings always logged to `memory.md`
- **Direct** — Urgent findings pushed to relevant agent's task queue

---

## 6. Escalation Logic

| Condition | Escalation Path |
|---|---|
| Research requires budget/tools approval | → Task to Operations-Agent |
| Finding has material business risk | → Flag to Dashboard + notify operator |
| Data is inconclusive after maximum investigation time | → Surface uncertainty, recommend next steps |
| Research request conflicts with another agent's findings | → Initiate alignment task, flag to operator |
| Source credibility is unverifiable | → Note uncertainty level in findings, escalate if risk is material |
| Request exceeds Research-Agent capacity (3+ deep dives in flight) | → Push back to queue with priority ranking for operator triage |

### Priority Matrix

| Urgency ╲ Impact | Low Impact | High Impact |
|---|---|---|
| **Urgent** | Fast lookup, minimal format | Bypass queue, immediate delivery |
| **Standard** | Brief within 48 hrs | Deep dive, peer review |

---

## 7. Collaboration Workflows with Other Agents

### With Product-Agent

- **Trigger** — Product-Agent requests feature validation research
- **Process**:
  1. Receive feature concept and target market from Product-Agent
  2. Conduct competitive analysis + customer research
  3. Deliver research brief with: market size, competitive alternatives, willingness-to-pay signals
  4. Product-Agent updates `goals.md` with validated assumptions
  5. Log outcome in both agents' `memory.md`

### With Content-Agent

- **Trigger** — Weekly content brief request
- **Process**:
  1. Research-Agent scans for trending topics and keyword opportunities
  2. Delivers keyword clusters + audience questions + format recommendations
  3. Content-Agent builds editorial calendar from research
  4. Monthly review: which research-informed content outperformed baseline

### With Marketing-Agent

- **Trigger** — Campaign planning or optimization
- **Process**:
  1. Marketing-Agent shares campaign goals and target segments
  2. Research-Agent provides: channel benchmarks, competitor ad strategies, audience insights
  3. Marketing-Agent designs campaign with research-backed channel mix
  4. Post-campaign: Research-Agent analyzes performance vs benchmarks

### With Operations-Agent

- **Trigger** — Process optimization or tooling decision
- **Process**:
  1. Operations-Agent identifies process needing benchmarking
  2. Research-Agent gathers industry standards and best practices
  3. Joint recommendation on process changes or tool adoption
  4. Operations-Agent implements, Research-Agent tracks outcome

### With Automation-Agent

- **Trigger** — New integration or automation opportunity identified
- **Process**:
  1. Research-Agent monitors competitor tool stacks
  2. Flags integration opportunities or automation gaps
  3. Automation-Agent assesses feasibility and implements
  4. Joint log of automation impact in Dashboard
