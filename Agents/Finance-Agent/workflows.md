# Finance-Agent — Workflows

## Recurring Workflows

| Workflow | Trigger | Frequency |
|----------|---------|-----------|
| Cost Analysis | Cost data received | Weekly |
| Revenue Reporting | Period end | Weekly/Monthly |
| Budget Planning | New quarter | Quarterly |

## Trigger Conditions

- New cost data ingested
- Period-end reporting cycle
- Pricing change request
- New product/service launch
- Budget variance threshold exceeded

## Step-by-Step Execution

### Cost Analysis Workflow
1. Gather cost data by business unit
2. Categorize costs (fixed, variable, operational)
3. Run benchmark comparisons via ECC benchmark skill
4. Identify cost optimization opportunities
5. Apply cost-aware-llm-pipeline for AI-related costs
6. Generate cost reduction recommendations

### Revenue Reporting Workflow
1. Collect revenue data from all business units
2. Segment by product, channel, customer type
3. Calculate unit economics (CAC, LTV, margins)
4. Compare against targets and prior periods
5. Identify trends and anomalies
6. Produce revenue dashboard and summary

## Related Skills

- ECC: benchmark (performance comparisons)
- ECC: cost-aware-llm-pipeline (LLM cost optimization)
- ECC: finance-billing-ops (billing patterns)

## Escalation

- Actual financial transactions require human authorization
- Tax-related questions require professional accountant
- Audit findings require external auditor
