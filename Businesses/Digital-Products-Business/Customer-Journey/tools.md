# Customer Journey Department — Tools & Capabilities

> **Purpose:** Data sources, analysis methods, and outputs for customer journey optimization.
> **Owner:** Customer Journey Department

---

## Data Inputs

| Source | Data Provided | Frequency | Department |
|--------|--------------|-----------|------------|
| Gumroad Intelligence | Purchase data, customer emails, refunds | Daily | Gumroad-Intelligence |
| Landing Page Intelligence | Traffic, conversion rates, page behavior | Weekly | Landing-Page-Intelligence |
| Business Intelligence | Revenue trends, anomaly signals | Daily | Business-Intelligence |
| Marketing/Content | Content performance, engagement metrics | Weekly | Marketing-Agent |
| Competitor Intelligence | Competitor funnel benchmarks | Weekly | Competitor-Intelligence |
| Profit Optimizer | LTV projections, pricing data | Monthly | Profit-Optimizer |

## Analysis Capabilities

| Capability | Description | Inputs Needed |
|------------|-------------|---------------|
| **Funnel Stage Mapping** | Define and identify each journey stage with entry/exit criteria | Traffic data, purchase data, engagement data |
| **Drop-off Analysis** | Calculate conversion rates between each stage and identify where customers leave | Funnel data at each stage |
| **Touchpoint Inventory** | Catalog every customer interaction point across all channels | Channel and platform data |
| **Acquisition Attribution** | Determine which channels drive which journey outcomes | Channel-source data, conversion data |
| **Retention Analysis** | Calculate repeat purchase rates, time between purchases, LTV | Customer purchase history |
| **Friction Identification** | Pinpoint barriers in the journey (UX, messaging, pricing) | Page analytics, conversion data, feedback |
| **Journey Optimization Scoring** | Score each optimization by impact, effort, and confidence | Funnel data, cost estimates |

## Funnel Stages

| Stage | Description | Entry Signal | Exit Signal |
|-------|-------------|-------------|-------------|
| **1. Awareness** | Customer discovers the business | Social impression, search result, referral | Click to landing page |
| **2. Consideration** | Customer evaluates the offering | Page visit, content consumption | Click to product page |
| **3. Purchase** | Customer completes a transaction | Product page visit | Completed purchase |
| **4. Onboarding** | Customer receives and uses the product | Download email sent | Product download/access |
| **5. Retention** | Customer engages with future content | Repeat visit, email open | Repeat purchase or churn |
| **6. Advocacy** | Customer refers others | Share, review, referral | Referral click |

## Outputs

| Output | Format | Recipient | Trigger |
|--------|--------|-----------|---------|
| Customer Journey Report | JSON | Business Intelligence + Executive Decision | Monthly |
| Funnel Optimization Opportunities | JSON | Executive Decision + Experiment Department | Monthly |
| Touchpoint Map | JSON | Business Intelligence | Quarterly |
| Channel Attribution Report | JSON | Marketing-Agent + Executive Decision | Monthly |

## Schema References

| Schema | Location |
|--------|----------|
| Customer Journey Report | `schemas/customer-journey-report.json` |
| Touchpoint Map | `schemas/touchpoint-map.json` |
