# Department Communication Hub — Tools & Capabilities

> **Purpose:** Communication routing tables, message types, and coordination methods.
> **Owner:** Department Communication Hub

---

## Communication Topology

The Digital-Products-Business operates on a **hub-and-spoke** model with Executive Decision at the center:

```
                  ┌─────────────────────┐
                  │  Executive Decision  │
                  └──────┬──────┬───────┘
            ┌────────────┘      └────────────┐
            │                                  │
   ┌────────▼────────┐              ┌─────────▼─────────┐
   │ Business         │◄───────────►│ Decision Engine    │
   │ Intelligence     │              │ (Product Factory)  │
   └────────┬────────┘              └─────────┬─────────┘
            │                                  │
   ┌────────▼────────┐              ┌─────────▼─────────┐
   │ Department      │              │ Other Departments │
   │ (any)           │──────────────► (all)             │
   └────────┬────────┘              └───────────────────┘
            │
   ┌────────▼────────┐
   │ Communication   │
   │ Hub (router)    │
   └─────────────────┘
```

## Message Types

| Message Type | Schema | From | To | Typical Trigger |
|-------------|--------|------|----|-----------------|
| **Executive Directive** | `Decision-Executive/schemas/executive-directive.json` | Executive Decision | Any department | Decision made |
| **Priority Broadcast** | `Decision-Executive/schemas/priority-broadcast.json` | Executive Decision | All departments | Daily (08:00) |
| **Decision Record** | `Decision-Executive/schemas/decision-record.json` | Executive Decision | All stakeholders | Decision made |
| **Department Status** | `Decision-Executive/schemas/department-status.json` | Each department | Executive Decision | Weekly (Saturday) |
| **Intelligence Report** | `Business-Intelligence/schemas/intelligence-report.json` | Business Intelligence | Executive Decision | Daily (07:00) |
| **Opportunity Signal** | `Product-Opportunity-Agent/schemas/product-opportunity.json` | Product Opportunity | Decision Engine | On demand |
| **Opportunity Scan** | `Product-Opportunity-Agent/schemas/market-scan.json` | Product Opportunity | Decision Engine | Every 3 days |
| **Experiment Proposal** | `Experiment-Department/schemas/experiment-proposal.json` | Experiment Dept | Executive Decision | On demand |
| **Experiment Results** | `Experiment-Department/schemas/experiment-results.json` | Experiment Dept | Requesting Dept + Executive Decision | Experiment complete |
| **Profit Report** | `Profit-Optimizer/schemas/profit-report.json` | Profit Optimizer | Business Intelligence + Executive Decision | Weekly (Saturday) |
| **Pricing Recommendation** | `Profit-Optimizer/schemas/pricing-recommendation.json` | Profit Optimizer | Executive Decision | On demand |
| **Customer Journey Report** | `Customer-Journey/schemas/customer-journey-report.json` | Customer Journey | Business Intelligence + Executive Decision | Monthly |
| **Test Report** | `Testing-Department/schemas/test-report.json` | Testing Dept | Requesting Dept + Executive Decision | Per publish |
| **Integrity Scan** | `Testing-Department/schemas/integrity-scan.json` | Testing Dept | Business Intelligence + Executive Decision | Weekly |
| **Health Check** | `Maintenance-Department/schemas/health-check-report.json` | Maintenance | Business Intelligence + Executive Decision | Daily |
| **Brand Audit** | `Design/schemas/brand-audit.json` | Brand Guardian | Executive Decision | Weekly |
| **Design Request** | `Design/schemas/design-request.json` | Any dept | Design | On demand |
| **Landing Page Report** | `Landing-Page-Intelligence/schemas/landing-page-report.json` | Landing Page Intel | Business Intelligence | Weekly |
| **Gumroad Report** | `Gumroad-Intelligence/schemas/gumroad-report.json` | Gumroad Intel | Business Intelligence | Daily |
| **Competitor Profile** | `Competitor-Intelligence/schemas/competitor-profile.json` | Competitor Intel | Business Intelligence | On demand |
| **Competitor Digest** | `Competitor-Intelligence/schemas/competitor-digest.json` | Competitor Intel | Business Intelligence + Executive Decision | Weekly |
| **Anomaly Alert** | `Business-Intelligence/schemas/anomaly-alert.json` | Business Intelligence | Executive Decision + relevant dept | As needed |

## Communication Schedule

| Time | From | To | Message |
|------|------|----|---------|
| 06:45 | Maintenance | Business Intelligence | Health Check Report |
| 07:00 | Business Intelligence | Executive Decision | Daily Intelligence Report |
| 07:00 | Gumroad Intelligence | Business Intelligence | Gumroad Report (Daily) |
| 08:00 | Executive Decision | All Departments | Priority Broadcast (Daily) |
| 09:00 (Monday) | Landing Page Intel | Business Intelligence | Weekly SEO Report |
| 09:00 (Wednesday) | Competitor Intel | Business Intelligence | Competitor Digest |
| 12:00 (Saturday) | Profit Optimizer | Business Intelligence | Profit Optimization Report |
| 10:00 (Saturday) | Brand Guardian | Executive Decision | Weekly Brand Audit |
| Weekly (Saturday) | All Departments | Executive Decision | Department Status Reports |
| 5th of month | Customer Journey | Business Intelligence | Customer Journey Report |
| 5th of month | Profit Optimizer | Business Intelligence | Margin Analysis |
| Every 3 days | Product Opportunity | Decision Engine | Market Scan |

## Outputs

| Output | Format | Recipient | Trigger |
|--------|--------|-----------|---------|
| Communication Log | JSON | Executive Decision | Weekly |
| Missed Message Report | JSON | Executive Decision | Daily |
| Acknowledgment Tracker | JSON | Communication Hub | Continuous |

## Schema References

| Schema | Location |
|--------|----------|
| Communication Log | `schemas/communication-log.json` |
| Missed Message Report | `schemas/missed-message-report.json` |
