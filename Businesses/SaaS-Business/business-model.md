# 💼 SaaS Business — Business Model

## Overview
Subscription-based software business with recurring revenue, product-led growth, and scalable cloud infrastructure.

## Revenue Mechanics

### Pricing Model

| Plan | Monthly Price | Annual Price | Features | Target Segment |
|---|---|---|---|---|---|
| **Free** | $0 | $0 | Basic features, usage limits | Evaluation, top-of-funnel |
| **Starter** | $29 | $290 (2mo free) | Core features, 1 seat | Freelancers, small teams |
| **Professional** | $79 | $790 (2mo free) | Full features, 5 seats, API | Growing businesses |
| **Business** | $199 | $1,990 (2mo free) | Advanced, 20 seats, SSO | Mid-market |
| **Enterprise** | Custom | Custom | Dedicated, SLA, support | Large organizations |

### Conversion Funnel Metrics

```
Free Sign-ups (100%)
├─ Activation (40% reached key action)
├─ Engagement (20% weekly active)
├─ Paid Request (10% attempted to subscribe)
├─ Started Trial (8% entered payment)
├─ Converted (5% became paying)
└─ Month 1 Retained (4% still paying after 30d)

LTV Calculation:
├─ Average Monthly Revenue: $79
├─ Average Lifetime: 20 months
├─ Gross LTV: $1,580
├─ COGS (Infrastructure): $158 (10%)
├─ Support Cost: $79 (5%)
└─ Net LTV: $1,343

CAC Targets:
├─ Paid channels: < $100
├─ Content/SEO: < $50
├─ Referral: < $25
└─ LTV:CAC ratio target: > 10:1
```

### Revenue Streams

| Stream | % of MRR | Description |
|---|---|---|
| **Monthly Subscriptions** | 70% | Recurring monthly payments |
| **Annual Subscriptions** | 20% | Upfront annual commitments |
| **Usage Overages** | 7% | Pay-as-you-go over plan limits |
| **Add-ons/Integrations** | 3% | Premium feature add-ons |

### Growth Model Mechanics

```
North Star Metric: Weekly Active Users (WAU)

Growth Loops:
1. Product-Led Viral: User invites team (free) → Team becomes dependent → Org converts
2. Content Flywheel: Feature → Case study → SEO → Trial → Usage → Case study
3. Integration Loop: API → Partner integrates → Their users discover → Trial sign-up
4. Community Loop: Power users → Community → Help each other → Higher retention

Activation Milestones (First 7 Days):
├─ Day 0: Account created
├─ Day 1: First key action completed
├─ Day 3: Core feature used 3×
├─ Day 7: Value moment reached
└─ If milestone missed → Intervene with email/campaign
```

### Churn Intervention

| Risk Level | Signal | Action | Timing |
|---|---|---|---|
| **Low** | Usage drops 30% | Re-engagement email | Day 3 of decline |
| **Medium** | No login 7 days | Personal outreach, tips | Day 7 |
| **High** | Subscription page visited | Discount offer, call | Day 10 |
| **Critical** | Cancel initiated | Exit survey, save offer | Immediate |

### Unit Economics

| Metric | Value | Benchmark |
|---|---|---|
| MRR per Customer | $79 | Industry: $50-150 |
| Gross Margin | 85% | Good SaaS: > 75% |
| Monthly Churn | 5% | Good SaaS: < 5% |
| Annual Churn | 46% | Good SaaS: < 40% |
| LTV | $1,343 | Growth stage: $1K-5K |
| CAC | $75 | Efficient: < $100 |
| LTV:CAC | 18:1 | Great: > 10:1 |
| Payback Period | 3 months | Good: < 12 months |

### SOP: Monthly Subscription Management

```
1. Billing Cycle (1st of month):
   ├─ Automation-Agent processes all subscriptions
   ├─ Successful: send receipt + usage summary
   ├─ Failed payment: retry day 1, 3, 7
   └─ Final failure: downgrade to free tier

2. Mid-Month Review (15th):
   ├─ Marketing-Agent reviews trial conversion
   ├─ Operations-Agent updates churn predictions
   ├─ Product-Agent reviews feature adoption
   └─ Adjust onboarding for low-conversion segments

3. Month-End Reporting (Last day):
   ├─ Compile MRR, churn, LTV metrics
   ├─ Compare against targets
   ├─ Generate executive dashboard update
   └─ Identify growth opportunities
```

### Governance Rules

1. **Billing Integrity** — Subscription billing is accurate and transparent. Billing errors trigger immediate credit.
2. **Data Sovereignty** — Customer data is hosted per their region selection. GDPR/CCPA compliance maintained.
3. **Feature Parity** — All plans receive core updates. Plan is a usage/capacity difference, not functionality gating.
4. **Grandfathering** — Existing customers keep their plan price. Price increases apply to new customers only.
5. **Trial Integrity** — Free trials are genuine product experiences. No hidden upsells during trial.
6. **Churn Benchmarking** — Monthly churn rate benchmarked against industry. Above-benchmark triggers investigation.
7. **Feature Adoption** — New features tracked for adoption. Low-adoption features reviewed quarterly.
8. **Infrastructure Scalability** — Infrastructure auto-scales before hitting limits. No capacity-related downtime.
