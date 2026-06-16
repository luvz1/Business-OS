# 🛠️ Product-Agent — Workflows

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|---|---|---|
| **Signal Review** | Daily | Process incoming research, customer feedback, and usage data for product signals |
| **Roadmap Triage** | Weekly | Re-prioritize roadmap items based on new signals, dependencies, and capacity |
| **Validation Standup** | Weekly | Review all active validation experiments — decide pivot/proceed/kill |
| **Pricing Audit** | Monthly | Review pricing metrics (conversion, churn by tier, willingness-to-pay signals) |
| **Cross-Agent Sync** | Bi-weekly | Coordinate roadmap timing with Marketing, Content, and Operations |
| **Quarterly Product Review** | Quarterly | Full retrospective on shipped outcomes, roadmap accuracy, and strategic adjustments |
| **Product Discovery Sprint** | Per initiative | Structured discovery cycle for new product concepts |

---

## 2. Trigger Conditions

| Trigger | Action |
|---|---|
| New research brief received from Research-Agent | Evaluate product implications, update strategy if warranted |
| Customer churn or adoption anomaly detected | Initiate root-cause analysis workflow |
| Feature request cluster reaches threshold | Queue structured validation workflow |
| Competitor product launch detected | Trigger competitive response assessment |
| Roadmap item approaches delivery date | Initiate launch readiness checklist |
| Pricing metric crosses warning threshold | Trigger pricing review and adjustment workflow |
| Scaling bottleneck identified | Initiate scaling plan workflow |
| Marketing or Content requests product input | Route to positioning / messaging collaboration |
| Customer survey or NPS data arrives | Process and flag actionable signals |
| Validation experiment completes | Document results, decide next step |

---

## 3. Step-by-Step Execution Processes

### Product Discovery Sprint

```
1. FRAME
   - Define the opportunity space (market signal, customer pain, competitive gap)
   - Formulate hypothesis: "We believe [customer] needs [solution] because [reason]"
   - Identify assumptions that must be true for success
   - Define success criteria and "kill criteria" upfront

2. RESEARCH (collaborate with Research-Agent)
   - Customer interviews or surveys
   - Competitive landscape assessment
   - Market sizing and willingness-to-pay analysis

3. CONCEPT
   - Design 2–3 solution concepts at different fidelity levels
   - Define feature bundles and package options
   - Draft positioning and messaging angles

4. VALIDATE
   - Test concepts with target customers
   - Measure: intent-to-purchase, feature preference, price sensitivity
   - Score each concept against success criteria

5. DECIDE
   - Select concept or kill the initiative
   - Document rationale and assumptions
   - If proceed: create offer blueprint and roadmap entry

6. HANDOFF
   - Brief Marketing-Agent on positioning and target segments
   - Brief Content-Agent on feature narrative needs
   - Brief Operations-Agent on launch requirements
```

### Roadmap Planning & Triage

```
1. GATHER INPUTS
   - Customer feedback (surveys, support tickets, usage data)
   - Research findings from Research-Agent
   - Strategic initiatives from Business-OS objectives
   - Technical dependencies from Automation-Agent
   - Competitive pressures

2. SCORE & PRIORITIZE
   - For each candidate item, score on:
     - Customer value (0–5)
     - Business value (revenue, retention, acquisition)
     - Effort (engineering, operations, content)
     - Risk (technical, market, execution)
     - Strategic alignment (0–5)
   - Calculate priority score: (Customer Value + Business Value + Strategic Alignment) / (Effort + Risk)

3. SLOT INTO HORIZONS
   - Now (current quarter) — committed, resourced
   - Next (next quarter) — planned, pending capacity
   - Later (next 6–12 months) — explored, uncommitted
   - Icebox — captured but not prioritized

4. PUBLISH ROADMAP
   - Update roadmap document
   - Notify dependent agents (Marketing, Content, Ops)
   - Log decisions in memory.md
```

### Pricing & Packaging Design

```
1. ANALYZE
   - Customer willingness-to-pay (research data, historical conversion)
   - Competitive pricing landscape (from Research-Agent)
   - Cost-to-serve per segment
   - Current pricing performance (conversion by tier, churn by price point)

2. DESIGN TIERS
   - Map features to customer segments
   - Define tier boundaries: Free / Starter / Growth / Enterprise
   - Identify upsell triggers and upgrade paths
   - Design bundling options (standalone vs suite)

3. SET PRICES
   - Anchor pricing based on value perception
   - Test price points if possible (A/B test landing pages)
   - Define discount structure (annual vs monthly, volume discounts)

4. MODEL IMPACT
   - Project revenue at each tier mix
   - Estimate churn impact of price changes
   - Model customer migration for existing customers

5. DOCUMENT & PUBLISH
   - Write price card documentation
   - Brief Marketing-Agent on pricing narrative
   - Brief Content-Agent on pricing page copy
   - Log pricing rationale and assumptions in memory.md
```

### Product Scaling Assessment

```
1. DETECT SIGNAL
   - User growth approaching infrastructure threshold
   - Support ticket volume growing faster than user growth
   - Feature complexity slowing delivery velocity
   - Operations-Agent flags operational strain

2. ASSESS
   - Identify constraints: technical, operational, support, content
   - Quantify growth projections (3x, 10x current)
   - Map each constraint to impact on customer experience

3. PLAN
   - Define scaling initiatives for each constraint
   - Prioritize by customer impact and urgency
   - Estimate effort and dependencies

4. EXECUTE & MONITOR
   - Handoff to relevant agents (Automation for infra, Ops for process)
   - Track scaling metrics weekly
   - Adjust plan as growth trajectory changes
```

---

## 4. Intake Process

When a product request or signal arrives:

```
1. CATEGORIZE
   - Feature request / Bug report / Strategic signal / Customer feedback / Competitive threat

2. TRIAGE
   - Quick win (< 2 hrs effort) → Directly add to roadmap
   - Standard (2–40 hrs) → Score, queue for weekly triage
   - Strategic initiative → Route to discovery sprint
   - Signal only → Log in memory.md, no action

3. RESPOND
   - If from external (customer): acknowledge within 24 hrs
   - If from internal agent: confirm receipt, give timeline estimate

4. TRACK
   - Add to product signal log in memory.md
   - If actionable, create roadmap item or task
```

---

## 5. Reporting Workflows

| Report Type | Format | Audience | Cadence |
|---|---|---|---|
| Product Strategy Brief | Narrative doc | All agents + operator | As needed / quarterly |
| Validation Report | Hypothesis + results table | Product-Agent + Research-Agent | Per experiment |
| Pricing Audit | Metrics dashboard | Operator | Monthly |
| Roadmap Snapshot | Horizons view (Now/Next/Later) | All agents + Dashboard | Weekly |
| Feature Success Report | Metric vs target per feature | Product-Agent + operator | 90 days post-launch |
| Scaling Assessment | Constraint map + plan | Operator + Automation-Agent | Per trigger |
| Launch Readiness Checklist | Cross-agent status | Dashboard | Per launch |

### Delivery Channels

- **Dashboard** — Roadmap snapshot, launch readiness, key product metrics
- **Task Queue** — Cross-agent handoffs (briefing Marketing, coordinating with Ops)
- **Memory** — All product decisions, rationale, and observations logged
- **Research Request** — Formal brief to Research-Agent when market data is needed

---

## 6. Escalation Logic

| Condition | Escalation Path |
|---|---|
| Pivot-or-kill decision on a major initiative | → Operator for final call with recommendation |
| Pricing change with >15% customer impact | → Operator approval required before publication |
| Product change that breaks existing customer commitments | → Flag to operator + Operations-Agent for migration plan |
| Resource conflict (two initiatives need same capacity) | → Surface trade-offs, recommend priority, escalate to operator |
| Validation results are inconclusive after 2 rounds | → Present to operator, recommend deeper research or kill |
| Competitive threat requires response in < 2 weeks | → Fast-track discovery sprint, brief operator on expedited timeline |
| Customer churn signal crosses alert threshold | → Immediate root-cause analysis, operator notified with action options |

### Priority Matrix

| Urgency ╲ Impact | Low Impact | High Impact |
|---|---|---|
| **Urgent** | Quick roadmap adjustment | Fast-track discovery + operator notify |
| **Standard** | Queue for weekly triage | Full discovery sprint |
| **Low** | Icebox / log only | Add to "Next" horizon |

---

## 7. Collaboration Workflows with Other Agents

### With Research-Agent

- **Trigger** — Product-Agent needs market sizing, competitive intel, or customer validation
- **Process**:
  1. Product-Agent frames the research question and context
  2. Research-Agent executes research and delivers findings
  3. Product-Agent incorporates findings into validation or strategy
  4. Both agents log findings and decisions in respective `memory.md`
  5. Outcome tracked: did research-informed decisions outperform?

### With Marketing-Agent

- **Trigger** — Product launch, positioning update, or campaign alignment needed
- **Process**:
  1. Product-Agent delivers positioning memo, offer blueprint, and target segments
  2. Marketing-Agent builds campaign plan and channel strategy
  3. Joint review of messaging alignment with product positioning
  4. Post-launch: Product tracks feature adoption, Marketing tracks campaign attribution
  5. Joint retrospective: what positioning angles drove adoption?

### With Content-Agent

- **Trigger** — New feature, product update, or content gap identified
- **Process**:
  1. Product-Agent provides feature narrative: what it does, why it matters, who it's for
  2. Content-Agent creates launch content (announcement, docs, tutorials)
  3. Product-Agent reviews for accuracy and positioning consistency
  4. Content-Agent tracks content performance by feature
  5. Monthly review: which product content drives feature adoption?

### With Operations-Agent

- **Trigger** — Product scaling requirement, launch operational needs, or process change
- **Process**:
  1. Product-Agent specifies operational requirements (support volume, onboarding flow, compliance)
  2. Operations-Agent assesses readiness, identifies gaps
  3. Joint scaling plan with dependencies and milestones
  4. Post-launch: Operations monitors operational metrics, Product monitors experience metrics
  5. Quarterly ops-product alignment review

### With Automation-Agent

- **Trigger** — Feature requires integration, workflow automation, or technical scaling
- **Process**:
  1. Product-Agent defines integration requirements and success criteria
  2. Automation-Agent assesses technical feasibility and effort
  3. Joint prioritization of automation backlog against product roadmap
  4. Delivery and testing coordination
  5. Post-delivery: Automation-Agent monitors system health, Product monitors feature adoption
