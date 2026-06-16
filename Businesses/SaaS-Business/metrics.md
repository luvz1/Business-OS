# 📊 SaaS Business — Metrics

## Key Performance Indicators

### Revenue Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Monthly Recurring Revenue | $5,000 → $100,000+ | Sum of all subscriptions | Daily | < $2,000 |
| Annual Recurring Revenue | $60,000 → $1.2M+ | MRR × 12 | Monthly | < $24,000 |
| Average Revenue Per User | $20-100/mo | MRR / total paying users | Monthly | < $10 |
| Net Revenue Retention | 100-130% | (Starting ARR + expansion - churn) / Starting ARR | Monthly | < 85% |
| Gross Revenue Retention | 85-95% | (Starting ARR - churn) / Starting ARR | Monthly | < 80% |
| Monthly Churn Rate | < 5% | Customers lost / total customers | Monthly | > 8% |
| Customer Lifetime Value | $500-5,000 | ARPU / churn rate | Quarterly | < $200 |
| Paying User Conversion | 3-10% | Paying users / total signups | Weekly | < 2% |

### Growth & Acquisition Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Customer Acquisition Cost | $50-500 | Sales + marketing / new customers | Monthly | > $1,000 |
| LTV:CAC Ratio | 3:1+ | LTV / CAC | Monthly | < 2:1 |
| Free Trial Signups | 500-5,000+/mo | New signups | Weekly | < 100/month |
| Trial-to-Paid Rate | 15-30% | Paid / total trial starts | Monthly | < 10% |
| Activation Rate | 40-60% | Activated users / signups | Weekly | < 30% |
| Organic Signups | 30-50% | Organic / total signups | Monthly | < 15% |
| Payback Period | < 12 months | CAC / (ARPU × margin) | Monthly | > 18 months |

### Engagement & Product Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Daily Active Users | 1,000-10,000+ | Unique daily users | Daily | < 500 |
| Monthly Active Users | 5,000-50,000+ | Unique monthly users | Weekly | < 2,000 |
| DAU/MAU Ratio | 20-40% | DAU / MAU | Weekly | < 15% |
| Session Duration | 5-15 min | Avg time per session | Weekly | < 3 min |
| Feature Adoption Rate | 30-60% | Users who used feature / total | Monthly | < 20% |
| Net Promoter Score | 30-60+ | Promoters - Detractors | Quarterly | < 20 |
| Page Load Time | < 2 seconds | Core Web Vitals | Daily | > 3 seconds |
| Uptime | 99.9%+ | (Total time - downtime) / total time | Daily | < 99.5% |

### Customer Success Metrics

| Metric | Target | Calculation | Frequency | Alert Threshold |
|--------|--------|------------|-----------|----------------|
| Time to First Value | < 7 days | Signup → key action completed | Weekly | > 14 days |
| Support Tickets/User | < 0.1/mo | Total tickets / paying users | Monthly | > 0.3 |
| First Response Time | < 2 hours | Avg time to first reply | Daily | > 4 hours |
| Resolution Time | < 24 hours | Avg time to resolve | Weekly | > 48 hours |
| CSAT Score | 4.5/5.0+ | Avg support satisfaction | Monthly | < 4.0 |
| Feature Request Velocity | < 30 days | Request → ship | Monthly | > 90 days |

## Dashboard Structure

```
┌─────────────────────────────────────────────────────────┐
│               SaaS Business Dashboard (CEO View)         │
├─────────────────────────────────────────────────────────┤
│ ┌─────────── Revenue ───────────────────────────────┐   │
│ │  MRR: $XX,XXX    ARR: $XXX,XXX    MoM Growth: X%  │   │
│ │  ARPU: $XX.XX    NRR: XXX%    GRR: XXX%           │   │
│ │  New MRR: $X,XXX  Expansion: $XXX  Churned: -$XXX │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Growth ───────────────────────────────┐    │
│ │  New Signups: XXX    Trial→Paid: X%              │    │
│ │  Activation: XX%    Paying Users: X,XXX          │    │
│ │  Organic: XX%    Paid: XX%    Referral: XX%      │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Engagement ───────────────────────────┐    │
│ │  DAU: X,XXX    MAU: X,XXX    DAU/MAU: XX%        │    │
│ │  Avg Session: X.X min   Top Features:            │   │
│ │  Feature A: XX% adoption, Feature B: XX%         │   │
│ └─────────────────────────────────────────────────────┘  │
│                                                         │
│ ┌─────────── Health ───────────────────────────────┐    │
│ │  Churn: X%    LTV: $X,XXX    CAC: $XXX           │    │
│ │  LTV:CAC: X.X    Payback: XX months              │    │
│ │  NPS: XX    Uptime: 99.XX%    CSAT: X.X★        │   │
│ └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

## Reporting Schedule

| Report | Frequency | Stakeholders | Format | Automation |
|--------|-----------|-------------|--------|------------|
| Daily Ops | Daily | Product + Eng | Slack | Automated |
| Growth Metrics | Daily | Founder + Growth | Dashboard | Automated |
| Weekly Review | Weekly (Mon) | All team | Notion/Dashboard | Semi-auto |
| Revenue Report | Monthly | Founder + Finance | Sheet | Semi-auto |
| Product Analytics | Monthly | Product team | Mixpanel/PostHog | Automated |
| Customer Health | Monthly | Customer Success | Dashboard | Automated |
| Board/Investor | Quarterly | Stakeholders | Presentation | Manual |

## OKR Framework

### Phase 1: Build & Validate (Months 1-6)
- **O1**: Launch MVP and get first 100 users
  - KR1: Product launched with core features
  - KR2: 100 signups (50% organic)
  - KR3: 15% trial-to-paid conversion
- **O2**: Achieve product-market fit signals
  - KR1: 40% activation rate
  - KR2: DAU/MAU > 25%
  - KR3: NPS > 30

### Phase 2: Growth (Months 7-18)
- **O1**: Scale to $50K MRR
  - KR1: $50,000 MRR
  - KR2: 500+ paying users
  - KR3: 500 free trial signups/month
- **O2**: Build growth engine
  - KR1: Organic traffic 50%+ of signups
  - KR2: LTV:CAC > 5:1
  - KR3: Net revenue retention > 110%

### Phase 3: Scale (Months 19-36)
- **O1**: Build category-defining product
  - KR1: $500,000+ ARR
  - KR2: 5,000+ paying users
  - KR3: NPS > 50
- **O2**: Build sustainable business
  - KR1: Gross margin > 80%
  - KR2: < 3% monthly churn
  - KR3: 3+ revenue streams

## Governance Rules

1. **Real-Time Monitoring** — Uptime, errors, and revenue tracked 24/7. P0 incidents trigger immediate response.
2. **Weekly Metrics Review** — Full team reviews core metrics weekly. Trends discussed and action items assigned.
3. **North Star Metric** — All teams aligned to one north star (e.g., weekly active users). Decisions evaluated against impact.
4. **Cohort Analysis** — Retention tracked by cohort (weekly/monthly). Declining cohorts investigated immediately.
5. **Experiment-Driven** — All growth initiatives measured as experiments. No changes without tracking.
6. **Customer-Centric** — Churn reasons tracked and categorized. Improvements prioritized by churn impact.
7. **Data Quality** — All metrics verified for accuracy. Dashboard discrepancies investigated and resolved.
8. **Actionable Dashboards** — Every metric has an owner. No orphan metrics without response plan.
