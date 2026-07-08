# Executive Decision Department — Tools

> **Purpose:** Tools, data sources, and systems available to the Executive Decision Department.
> **Owner:** Decision-Executive Department

---

## Data Inputs

| Tool/Data | Purpose | Source Department | Frequency |
|-----------|---------|-------------------|-----------|
| Business Intelligence reports | Market trends, opportunities, threats | Business Intelligence | Daily |
| Department status reports | Current state of all departments | All departments | Daily |
| Pipeline performance data | Content production metrics | Content Factory | Per run |
| Revenue data | Sales, conversion, revenue | Revenue Attribution | Daily |
| Analytics CSV | Content performance | Analytics Consumer | Per publish |
| CEO briefs | Daily executive summary | Master Intelligence | Daily |
| Competitor reports | Market movements | Competitor Intelligence | Weekly |
| Experiment results | A/B test outcomes | Experiment Department | Per experiment |
| Profit metrics | AOV, CLV, refund rate | Profit Optimizer | Weekly |
| Customer journey analytics | Funnel performance | Customer Journey | Weekly |
| Maintenance reports | System health | Maintenance | Daily |

## Decision Outputs

| Output | Format | Recipient | Trigger |
|--------|--------|-----------|---------|
| Today's priorities | Structured JSON + Markdown | All departments | Daily (08:00) |
| Product decisions | Decision record | Product Factory | On demand |
| Content decisions | Priority queue | Content Factory | Daily |
| Budget allocation | Budget directive | Operations | Weekly |
| Experiment authorization | Experiment ticket | Experiment Department | On demand |
| Go/No-Go decisions | Decision record | Relevant department | On demand |

## Communication Channels

| Channel | Protocol | Schema |
|---------|----------|--------|
| Department → Executive | `schemas/department-status.json` | Standard status report |
| Executive → Department | `schemas/executive-directive.json` | Standard directive |
| Decision record | `schemas/decision-record.json` | Standard decision log |
| Priority broadcast | `schemas/priority-broadcast.json` | Daily priorities |
