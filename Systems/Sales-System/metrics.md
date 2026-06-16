# 💰 Sales-System — Metrics & KPIs

---

## 1. Executive Dashboard

| Category | Metric | Current | Target | Status |
|---|---|---|---|---|
| **Revenue** | Total Revenue | — | — | 🟡 |
| | ARPU | — | — | 🟡 |
| | ARR / MRR | — | — | 🟡 |
| | LTV | — | — | 🟡 |
| | Average Order Value | — | — | 🟡 |
| **Conversion** | Overall Funnel CVR | — | — | 🟡 |
| | Checkout CVR | — | ≥70% | 🟡 |
| | Upsell Acceptance Rate | — | ≥20% | 🟡 |
| **Velocity** | Sales Cycle Length | — | — | 🟡 |
| | Time-to-First-Payment | — | — | 🟡 |
| | Time-to-Onboard | — | <7 days | 🟡 |
| **Efficiency** | CAC | — | — | 🟡 |
| | LTV:CAC Ratio | — | ≥3:1 | 🟡 |
| | CAC Payback | — | <12 mo | 🟡 |
| **Health** | Churn Rate | — | <5% monthly | 🟡 |
| | Net Revenue Retention | — | ≥100% | 🟡 |
| **Pipeline** | Pipeline Value | — | 3x target | 🟡 |
| | Win Rate | — | ≥25% | 🟡 |

---

## 2. Revenue Metrics

| Metric | Definition | Formula |
|---|---|---|
| **Total Revenue** | All incoming revenue (period) | Sum of all payments |
| **MRR** | Monthly Recurring Revenue | Sum of all monthly subscriptions |
| **ARR** | Annual Recurring Revenue | MRR × 12 (for SaaS) |
| **ARPU** | Avg Revenue Per User/Customer | Total Revenue / Active Customers |
| **Average Order Value** | Avg revenue per transaction | Total Revenue / Order Count |
| **LTV** | Lifetime Value | ARPU × Avg Customer Lifetime (months) |
| **Net Revenue Retention** | Revenue retained from existing customers | (Starting MRR + Expansion - Contraction - Churn) / Starting MRR |
| **Gross Revenue Retention** | Revenue retained excluding expansion | (Starting MRR - Churn) / Starting MRR |

---

## 3. Conversion Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **Overall Funnel CVR** | % leads → customers | — |
| **Stage-by-Stage CVR** | Conversion rate per funnel stage | Varies by stage |
| **Checkout CVR** | % initiated checkouts → completed | 60–80% |
| **Offer Acceptance Rate** | % presented offers → accepted | 15–30% |
| **Upsell Acceptance Rate** | % upsells presented → accepted | 20–40% |
| **Downsell Acceptance Rate** | % downsells presented → accepted | 30–50% |
| **Order Bump CVR** | % bump offers → added to order | 10–30% |
| **Cart Abandonment Rate** | % carts not completing | <70% |
| **Payment Success Rate** | % payment attempts → success | ≥95% |

---

## 4. Pipeline Metrics

| Metric | Definition | Formula |
|---|---|---|
| **Pipeline Value** | Total value of all open deals | Σ Deal Values |
| **Weighted Pipeline** | Value × win probability by stage | Σ (Deal Value × Stage Probability) |
| **Pipeline Coverage** | Weighted pipeline / revenue target | Weighted Pipeline / Target |
| **Win Rate** | % deals won vs lost | Won / (Won + Lost) × 100 |
| **Loss Rate** | % deals lost to competition / no decision | Lost / (Won + Lost) × 100 |
| **Deal Velocity** | Speed of deal through pipeline | Days from creation to close |
| **Stage Duration** | Avg days per pipeline stage | — |
| **Forecast Accuracy** | Predicted vs actual closed revenue | Actual / Forecast × 100 |

---

## 5. Efficiency Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **CAC** | Customer Acquisition Cost | Total sales + marketing cost / New customers |
| **Blended CAC** | Avg CAC across all channels | — |
| **Paid CAC** | CAC from paid channels | — |
| **LTV:CAC** | Return on acquisition investment | ≥3:1 |
| **CAC Payback** | Months to recover CAC | <12 months |
| **Sales Cost %** | Sales cost as % of revenue | ≤20% |
| **Time to First Payment** | Days from lead to first payment | — |

---

## 6. Customer Health Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **Churn Rate** | % customers lost per month | <5% (SaaS benchmark) |
| **Logo Churn** | % customers cancelled | <5% |
| **Revenue Churn** | % MRR lost to churn | <2% |
| **Net Revenue Retention** | NRR (expansion offsets churn) | ≥100% |
| **Gross Revenue Retention** | GRR (excl. expansion) | ≥90% |
| **Customer Satisfaction** | CSAT or NPS score | — |
| **Time to Value** | Days to first meaningful outcome | <30 days |
| **Onboarding Success** | % completing onboarding milestones | ≥80% |

---

## 7. Dashboard Template

```
# 💰 Sales Dashboard — [Date]

## Executive Summary
- Revenue: [$X] (+/- % vs target)
- New Customers: [X]
- ARR/MRR: [$X]
- LTV:CAC: [X]:1
- Churn Rate: [X]%

## Revenue Breakdown
| Source | Revenue | % Total | vs Target | Status |
|--------|---------|---------|-----------|--------|
| New Sales | — | —% | — | 🟡 |
| Upsells | — | —% | — | 🟡 |
| Renewals | — | —% | — | 🟡 |
| Total | — | 100% | — | 🟡 |

## Pipeline Overview
| Stage | Count | Value | Weighted |
|-------|-------|-------|----------|
| Lead | — | — | — |
| Qualified | — | — | — |
| Proposal | — | — | — |
| Negotiation | — | — | — |
| Closing | — | — | — |
| Total | — | — | — |

## Conversion Funnel
| Stage | Entered | Converted | CVR |
|-------|---------|-----------|-----|
| Leads | — | — | —% |
| MQLs | — | — | —% |
| SQLs | — | — | —% |
| Opportunities | — | — | —% |
| Closed Won | — | — | —% |

## Customer Health
| Metric | Value | Trend | Status |
|--------|-------|-------|--------|
| Active Customers | — | — | 🟡 |
| Churn Rate | — | — | 🟡 |
| NPS | — | — | 🟡 |
| Expansion Revenue | — | — | 🟡 |

## Action Items
| Priority | Item | Owner | Status |
|----------|------|-------|--------|
| 🔴 | — | — | — |
| 🟡 | — | — | — |
| 🔵 | — | — | — |
```
