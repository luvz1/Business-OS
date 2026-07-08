# Product Factory Decision Engine — Tools & Capabilities

> **Purpose:** Inputs, decision tools, and outputs for product decision-making.
> **Owner:** Product Factory Decision Engine

---

## Inputs

| Source | Type | Content |
|--------|------|---------|
| Product Opportunity Agent | Opportunity signals | Scored, evidence-backed product opportunities |
| Business Intelligence | Market data | Trend reports, competitor data, demand signals |
| Existing Product Catalog | Reference data | Current products, prices, performance |
| Executive Decision Department | Strategic directives | Business priorities, goals, constraints |
| Product Factory | Status data | Pipeline capacity, current production state |

## Decision Tools

| Tool | Purpose |
|------|---------|
| **6-Option Framework** | Decision classification (CREATE/IMPROVE/BUNDLE/DISCONTINUE/UPDATE/WAIT) |
| **13 Decision Questions** | Structured evaluation across Market, Audience, Business, Risk |
| **Scoring Matrix** | Weighted scoring (Market 30%, Audience 25%, Business 25%, Risk 20%) |
| **Evidence Quality Check** | Minimum 3 sources, at least 1 high-confidence |
| **Alternative Evaluation** | Document rejected options with rationale |

## Outputs

| Output | Format | Recipient |
|--------|--------|-----------|
| Product Decision | decision-record.json | Product Factory + Executive Decision |
| Execution Directive | executive-directive.json | Product Factory |
| Decision Log Entry | decisions-log.md | Executive Decision (archive) |
| Decision Summary | JSON | Executive Decision |

## Schema References

| Schema | Source | Purpose |
|--------|--------|---------|
| decision-record.json | Decision-Executive | Standard decision record |
| executive-directive.json | Decision-Executive | Execution directive |
| product-opportunity.json | Product-Opportunity-Agent | Input opportunity |
