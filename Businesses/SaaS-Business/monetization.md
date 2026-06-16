# 💰 SaaS Business — Monetization

## Overview
Subscription revenue engine with pricing tiers optimized for conversion, retention, and expansion — maximizing customer lifetime value through usage-based growth.

## Revenue Streams

| Stream | % of MRR | Margin | Description |
|---|---|---|---|
| **Monthly Subscriptions** | 70% | 85% | Recurring per-seat/plan billing |
| **Annual Subscriptions** | 20% | 88% | Upfront annual (2 months free) |
| **Usage Overage** | 7% | 90% | Pay-as-you-go beyond plan limits |
| **Add-on Features** | 3% | 92% | Premium integrations, API access |

### Pricing Architecture

```
Tiered Pricing Model:

Free ($0/mo):
├─ Core features (limited)
├─ 1 seat
├─ Basic support (community)
├─ Usage limits: 100 actions/mo
└─ Goal: Product evaluation, virality

Starter ($29/mo or $290/yr):
├─ Full core features
├─ 1 seat
├─ Email support
├─ 1,000 actions/mo
└─ Goal: Freelancer/Solo entry point

Professional ($79/mo or $790/yr):
├─ All features
├─ 5 seats
├─ Priority support
├─ API access
├─ 10,000 actions/mo
└─ Goal: Main growth tier

Business ($199/mo or $1,990/yr):
├─ Advanced features
├─ 20 seats
├─ SSO/SAML
├─ Advanced API
├─ Custom integrations
├─ 100,000 actions/mo
└─ Goal: Mid-market standard

Enterprise (Custom pricing):
├─ Unlimited everything
├─ Dedicated infrastructure
├─ SLA guarantee
├─ Custom development
├─ Dedicated support team
└─ Goal: Large accounts, high LTV

Price anchoring effect:
├─ Free → Starter: Feature unlock
├─ Starter → Professional: Best value (most popular)
├─ Professional → Business: Feature depth
└─ Business → Enterprise: Premium positioning
```

### Conversion Optimization

```
Free → Paid Funnel:

Free Sign-ups (100%)
├─ Day 0: Welcome + quick start guide
├─ Day 1: "Unlock premium" email (feature teaser)
├─ Day 3: Usage milestone celebration
├─ Day 5: "You've hit the free limit" notification
├─ Day 7: Trial expiration pressure
├─ Day 10: Limited-time discount (15% off annual)
└─ Conversion: 3-8% overall

Trial → Paid Optimization:
├─ Offer live onboarding call at sign-up
├─ "Achieve [key milestone] in first session" in-app guide
├─ Email sequence: Tips to reach value quickly
├─ Feature gating: Show locked premium features in context
├─ Usage-based trigger: Send upgrade prompt at 80% of limit
└─ Annual discount: 2 months free = 17% effective discount

Conversion Rate by Tier:
├─ Free → Starter: 3-5%
├─ Free → Professional (direct): 1-3%
├─ Starter → Professional: 15-25% (within 6 months)
├─ Professional → Business: 10-15% (within 12 months)
└─ Business → Enterprise: 5-10% custom deal
```

### Expansion Revenue

```
Net Revenue Retention (NRR) Drivers:

Expansion Levers:
├─ Seat expansion (team grows → more seats)
│   ├─ 5-seat plan → 8 seats = +60% revenue
│   └─ Trigger: New team members added
├─ Tier upgrade (need more features)
│   ├─ Professional → Business = +152% revenue
│   └─ Trigger: Feature request for premium features
├─ Usage overage (exceed plan limits)
│   ├─ 10K→15K actions = +$XX overage
│   └─ Trigger: Usage hitting 80%+ consistently
├─ Add-on activation (premium features)
│   ├─ API access = +$20/mo
│   └─ Trigger: Integration request

Expansion Timing:
├─ Month 1-3: Focus on activation + time-to-value
├─ Month 3-6: First expansion opportunity (upgrade)
├─ Month 6-12: Seat expansion (team growth)
├─ Month 12+: Enterprise conversation
└─ Average expansion: +25-40% ARR within 12 months

NRR Calculation:
├─ Starting MRR: $100,000
├─ Contraction: -5% ($5,000)
├─ Churn: -5% ($5,000)
├─ Expansion: +25% ($25,000)
└─ Net MRR: $115,000 (NRR = 115%)
```

### Annual vs Monthly Economics

```
Monthly Plan:
├─ Revenue recognition: Monthly
├─ Customer commitment: Low (cancel anytime)
├─ Churn risk: Higher
├─ LTV: Good
└─ Best for: Evaluation, short-term needs

Annual Plan:
├─ Revenue recognition: Upfront (deferred)
├─ Customer commitment: High (1 year)
├─ Churn risk: Minimal during contract
├─ LTV: Excellent (guaranteed 12 months)
├─ Cash flow: Better (upfront payment)
└─ Best for: Committed users, budgeting

Annual Incentive:
├─ Monthly: $79 × 12 = $948/year
├─ Annual: $790/year
├─ Savings: $158 (17% savings)
├─ Effective discount: 2 months free
└─ Adoption target: 30-40% of customers on annual

Cash Flow Impact:
├─ 1,000 customers: 30% annual = 300 × $790 = $237,000 upfront
├─ 70% monthly = 700 × $79 = $55,300/month
├─ Cash in bank from annual: Higher (good for growth)
└─ Trade-off: Deferred revenue on books
```

### SOP: Monthly Revenue Management

```
1st — Billing Run:
├─ Automation-Agent processes all subscription charges
├─ Successful payments: Send receipts + usage summaries
├─ Failed payments: Initiate retry sequence (d1, d3, d7)
├─ Downgrade persistent failures to free tier
└─ Generate revenue report for review

5th — Dunning Review:
├─ Review failed payment recovery rates
├─ Follow up on high-value accounts manually
├─ Check for billing disputes or chargebacks
├─ Update dunning sequence based on results
└─ Flag accounts at risk for churn intervention

15th — Mid-Month Revenue Check:
├─ Verify MRR tracking and projections
├─ Compare actuals vs targets
├─ Review expansion revenue (upgrades, add-ons)
├─ Analyze churn reasons (exit surveys)
└─ Adjust forecasts based on trends

25th — Month-End Close:
├─ Finalize all billing for the month
├─ Reconcile payment processor with accounting system
├─ Calculate final MRR, ARR, NRR, churn metrics
├─ Generate executive revenue report
└─ Set targets for next month
```

### Governance Rules

1. **Billing Transparency** — Subscribers can view/change plan anytime. No hidden auto-renewal surprises.
2. **Price Integrity** — Price changes announced 30+ days in advance. Grandfathering for existing customers.
3. **Refund Policy** — 14-day money-back guarantee (annual: prorated). No-questions-asked refunds for first-time.
4. **Dunning Grace** — 3 failed payment retries over 10 days before downgrade. No immediate service cutoff.
5. **Usage Metering** — Usage tracking is accurate and transparent. Customers can monitor usage in dashboard.
6. **Annual Commitment** — Annual subscribers receive stated discount. No early termination penalties waived for goodwill.
7. **Revenue Recognition** — Revenue recognized per ASC 606. Deferred revenue tracked separately.
8. **Churn Benchmarking** — Monthly churn benchmarked against industry. Investigate anything above benchmark.
