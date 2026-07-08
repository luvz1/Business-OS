# Product Factory Decision Engine — Workflows

> **Purpose:** Standard operating workflows for product decision-making.
> **Owner:** Product Factory Decision Engine

---

## Workflow 1: Evaluate Opportunity (On Demand)

```
Trigger: Product opportunity signal received from Product Opportunity Agent
Inputs:
  ├── product-opportunity.json (scored opportunity with evidence)
  ├── Current product catalog
  ├── Strategic priorities from Executive Decision
  └── Pipeline capacity from Product Factory

Process:
  1. Review opportunity evidence and scores
  2. Run all 13 decision questions:
     - Market (4): demand, comparable products, trend, revenue potential
     - Audience (3): fit, problem urgency, willingness to pay
     - Business (4): capability, effort, strategy fit, margin
     - Risk (2): downside, testability
  3. Calculate weighted score (Market 30%, Audience 25%, Business 25%, Risk 20%)
  4. Assign decision:
     - Score ≥ 4.0 → CREATE / IMPROVE / BUNDLE
     - Score 3.0-3.9 → UPDATE or further validation
     - Score 2.0-2.9 → WAIT
     - Score < 2.0 → DISCONTINUE / reject
  5. Document alternatives considered with rejection reasons
  6. Record decision in decision-record.json
  7. Route to Product Factory for execution

Output: decision-record.json → Product Factory + Executive Decision
```

## Workflow 2: Strategic Review — Re-evaluate Catalog (Monthly)

```
Trigger: First day of each month
Inputs:
  ├── Product performance data (last 30 days)
  ├── Market changes
  ├── Competitor movements
  └── Executive priorities

Process:
  1. Review performance of each active product
  2. Check if any product meets discontinue criteria (0 sales in 90 days)
  3. Evaluate improvement opportunities for underperformers
  4. Assess bundle potential for complementary products
  5. Document all re-evaluation decisions
  6. Route actions to Product Factory

Output: decision-record.json per product → Product Factory
```

## Workflow 3: Decision Quality Review (Weekly)

```
Trigger: Weekly (Saturday 14:00)
Inputs:
  ├── Decisions made this week
  ├── Product outcomes (where available)
  └── Any feedback from Product Factory

Process:
  1. Review all decisions made this week
  2. Check evidence quality for each decision
  3. Compare predicted outcomes vs actual results (for older decisions)
  4. Flag any decisions that may need revision
  5. Update decision-tracking stats
  6. Report to Executive Decision Department

Output: Decision quality summary → Executive Decision Department
```

## Workflow 4: Reversal Decision (On Demand)

```
Trigger: Evidence emerges that contradicts a prior decision
Inputs:
  ├── Original decision record
  ├── New evidence
  └── Impact analysis of reversal

Process:
  1. Evaluate new evidence against original decision
  2. Determine if reversal is warranted
  3. If yes → record reversal with full rationale
  4. Update original decision status to "reversed"
  5. Issue new decision
  6. Route updated directive to affected departments

Output: Updated decision-record.json (reversed) + new decision → Affected departments
```
