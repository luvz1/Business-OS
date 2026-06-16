# 📊 Agency Business — Metrics

## Key Performance Indicators

### Revenue & Financial Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Monthly Recurring Revenue | $10,000 → $100,000+ | Sum of all retainers | Monthly | < $5,000 |
| Average Client Value | $2,000-10,000/mo | Total revenue / active clients | Monthly | < $500/client |
| Gross Margin | 50-70% | (Revenue - delivery costs) / Revenue | Monthly | < 40% |
| Net Profit Margin | 20-40% | (Revenue - all costs) / Revenue | Monthly | < 15% |
| Revenue Per Employee | $5,000-15,000/mo | Revenue / team FTE | Monthly | < $3,000 |
| Client Acquisition Cost | $500-3,000 | Sales + marketing costs / new client | Quarterly | > $5,000 |
| Lifetime Value (LTV) | $15,000-100,000 | Avg monthly value × avg months retained | Quarterly | < $5,000 |
| LTV:CAC Ratio | 5:1+ | LTV / CAC | Quarterly | < 3:1 |

### Client Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Active Clients | 5-20+ | Current paying clients | Weekly | < 3 |
| Client Churn Rate | < 5%/month | Clients lost / total clients | Monthly | > 10% |
| Client Satisfaction (CSAT) | 4.5/5.0+ | Avg survey score | Monthly | < 4.0 |
| Net Promoter Score | 50+ | Promoters - Detractors | Quarterly | < 30 |
| Referral Rate | 20-40% | New clients from referrals / total | Quarterly | < 10% |
| Average Engagement Length | 6-12 months | Total months per client | Quarterly | < 3 months |
| Upsell Rate | 20-30% | Existing clients who upgraded | Quarterly | < 10% |

### Delivery & Operations Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Deliverables On Time | > 95% | On-time / total deliverables | Weekly | < 85% |
| Billable Utilization | 70-85% | Billable hours / total hours | Weekly | < 60% |
| Delivery Time Per Project | < 5 days | Avg days from brief to delivery | Monthly | > 10 days |
| Revision Rate | < 2 revisions/project | Avg revisions per deliverable | Monthly | > 4 |
| Client Approval Time | < 48 hours | Avg time client takes to approve | Monthly | > 72 hours |
| Internal QA Pass Rate | > 90% | Passed / total internal reviews | Weekly | < 80% |

### Sales & Pipeline Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Pipeline Value | 3× monthly revenue | Total value of active deals | Weekly | < 2× revenue |
| Lead-to-Client Rate | 20-40% | Closed won / total leads | Monthly | < 10% |
| Average Sales Cycle | 14-30 days | First contact → signed | Monthly | > 60 days |
| Proposal Close Rate | 40-60% | Won proposals / sent | Monthly | < 25% |
| Inbound/Outbound Ratio | 60:40+ | Inbound leads / outbound | Monthly | < 40:60 |
| Lead Response Time | < 1 hour | First response to new lead | Weekly | > 4 hours |

## Dashboard Structure

```
┌─────────────────────────────────────────────────────────┐
│              Agency Business Dashboard                   │
├─────────────────────────────────────────────────────────┤
│ ┌─────────── Revenue & Clients ──────────────────────┐  │
│ │  MRR: $XX,XXX    ARR: $XXX,XXX    Avg Client:     │  │
│ │  Active Clients: XX    Churn: X%   LTV: $XX,XXX   │  │
│ │  Pipeline: $XXX,XXX    Next 30 Days: $XX,XXX     │  │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Delivery & Ops ────────────────────────┐   │
│ │  On-Time: XX%    Utilization: XX%                 │   │
│ │  Deliverables/Wk: XX    Revisions/Project: X.X    │   │
│ │  QA Pass Rate: XX%    Client Approval: X.X hrs    │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Client Health ─────────────────────────┐   │
│ │  CSAT: X.X★    NPS: XX    Referrals: XX%          │   │
│ │  At-Risk Clients: X    Happy Clients: XX          │   │
│ │  Upsell Opportunities: X  ($XX,XXX potential)     │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Team Performance ──────────────────────┐   │
│ │  Utilization by Role:                             │   │
│ │  Content: XX%    Design: XX%    Strategy: XX%    │   │
│ │  Capacity Available: XX hours next week            │   │
│ └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Reporting Schedule

| Report | Frequency | Stakeholders | Format | Automation |
|--------|-----------|-------------|--------|------------|
| Daily Ops | Daily | Operations | Slack | Automated |
| Pipeline Review | Weekly (Mon) | Founder + Sales | CRM | Automated |
| Delivery Status | Weekly (Wed) | Full team | Asana/Notion | Semi-auto |
| Client Reports | Weekly/Monthly per client | Clients | Looker Studio | Automated |
| Internal P&L | Monthly | Founder | Sheet | Semi-auto |
| Quarterly Review | Quarterly | Founder + Stakeholders | Presentation | Manual |

## OKR Framework

### Phase 1: Foundation (Months 1-6)
- **O1**: Land first 5 clients
  - KR1: 5 clients on retainer ($2,000+ avg)
  - KR2: $10,000+ MRR
  - KR3: 4.5★ CSAT
- **O2**: Build delivery system
  - KR1: SOPs documented for all services
  - KR2: AI-automated 50% of content production
  - KR3: On-time delivery > 95%

### Phase 2: Growth (Months 7-18)
- **O1**: Scale to 15+ clients
  - KR1: $50,000+ MRR
  - KR2: Client churn < 5%
  - KR3: 50% of new clients from referrals
- **O2**: Increase efficiency and margins
  - KR1: Gross margin > 65%
  - KR2: AI handles 80% of content creation
  - KR3: Average client value > $5,000/month

### Phase 3: Scale (Months 19-36)
- **O1**: Build agency brand
  - KR1: $100,000+ MRR
  - KR2: Team of 5-10 (AI-augmented)
  - KR3: NPS 60+
- **O2**: Diversify revenue
  - KR1: Productized offerings (3 packages)
  - KR2: Passive revenue stream (courses/templates)
  - KR3: Multiple industry verticals

## Governance Rules

1. **Daily Pulse** — Revenue, pipeline, and delivery status reviewed daily. Blockers escalated within 1 hour.
2. **Client Health Monitoring** — CSAT surveyed monthly. At-risk clients flagged and actioned within 48 hours.
3. **Utilization Target** — Team utilization balanced (not over 85% — burnout risk; not under 60% — revenue risk).
4. **Profitability Focus** — Every client evaluated for profitability monthly. Loss-making clients restructured or sunset.
5. **Quality First** — No client deliverable sent without internal QA. QA score tracked per project.
6. **Data-Backed Decisions** — All strategic decisions based on metrics. No gut-feel pivots.
7. **Transparent Reporting** — Client reports show results, not activity. Performance against KPIs clearly displayed.
8. **Growth Discipline** — New clients accepted only when delivery capacity exists. No over-committing.
