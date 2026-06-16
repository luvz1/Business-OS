# 📦 Offer-System — Metrics & KPIs

---

## 1. Executive Dashboard

| Category | Metric | Current | Target | Status |
|---|---|---|---|---|
| **Pricing** | Average Order Value | — | — | 🟡 |
| | Price Elasticity Index | — | — | 🟡 |
| | Pricing Page CVR | — | ≥5% | 🟡 |
| **Packaging** | Tier Adoption Distribution | — | Balanced | 🟡 |
| | Upgrade Rate | — | ≥5% monthly | 🟡 |
| | Downgrade Rate | — | <3% monthly | 🟡 |
| **Value Ladder** | Entry → Core | — | ≥25% | 🟡 |
| | Core → Premium | — | ≥10% | 🟡 |
| | Overall Ascension Rate | — | — | 🟡 |
| **Monetization** | ARPU | — | — | 🟡 |
| | LTV | — | — | 🟡 |
| | LTV:CAC | — | ≥3:1 | 🟡 |
| **Recurring** | MRR | — | — | 🟡 |
| | Net Revenue Retention | — | ≥100% | 🟡 |
| | Churn Rate | — | <5% | 🟡 |

---

## 2. Pricing Metrics

| Metric | Definition | Formula |
|---|---|---|
| **Average Order Value** | Avg revenue per transaction | Total Revenue / Order Count |
| **Price Elasticity** | % demand change per % price change | %Δ Quantity / %Δ Price |
| **Pricing Page CVR** | % visitors → purchased | Purchases / Pricing Page Visitors |
| **Discount Depth** | Avg discount % applied | Discount Amount / Full Price × 100 |
| **Price Anchor Effectiveness** | Impact of anchor price on primary price CVR | Test with/without anchor |
| **Willingness to Pay** | Price distribution at various points | Van Westendorp analysis |
| **Revenue per Visitor** | Avg revenue per pricing page visitor | Total Revenue / Unique Visitors |

---

## 3. Packaging Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **Tier Adoption** | % customers on each tier | Ideally 40/40/20 (entry/core/premium) |
| **Tier Migration** | % moving between tiers monthly | — |
| **Upgrade Rate** | % upgrading to higher tier/month | ≥5% |
| **Downgrade Rate** | % downgrading to lower tier/month | <3% |
| **Feature Adoption** | % using included features per tier | ≥60% per tier |
| **Plan Comparison CVR** | % who view comparison → select a plan | — |
| **Add-On Adoption** | % taking add-on with base plan | — |

---

## 4. Value Ladder Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **Entry → Core** | % entry purchasers → core | ≥25% |
| **Core → High-Ticket** | % core → high-ticket | ≥10% |
| **High-Ticket → Premium** | % high-ticket → premium | ≥5% |
| **Overall Ascension Rate** | % entering ladder → highest tier | — |
| **Ladder Completion Time** | Avg time from entry to highest tier | — |
| **Upgrade Trigger Efficacy** | Which triggers generate most upgrades | — |
| **Ladder Revenue Contribution** | % total revenue by ladder level | — |

---

## 5. Customer Value Metrics

| Metric | Definition | Formula |
|---|---|---|
| **LTV** | Customer Lifetime Value | ARPU × Avg Lifetime (months) |
| **LTV:CAC** | Return on acquisition investment | LTV / CAC |
| **CAC Payback** | Months to recover CAC | CAC / (ARPU - COGS) |
| **Expansion Revenue** | Revenue from upsells/cross-sells | MRR from expansion |
| **Contraction Revenue** | Revenue lost to downgrades | MRR lost to downsells |
| **Net Revenue Retention** | Revenue retained incl. expansion | (Starting MRR + Expansion - Contraction - Churn) / Starting MRR |

---

## 6. Recurring Revenue Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **MRR** | Monthly Recurring Revenue | — |
| **ARR** | Annual Recurring Revenue | MRR × 12 |
| **New MRR** | Revenue from new customers | — |
| **Expansion MRR** | Revenue from upsells | — |
| **Churn MRR** | Revenue lost to cancellations | — |
| **Contraction MRR** | Revenue lost to downgrades | — |
| **Net New MRR** | New + Expansion - Churn - Contraction | — |
| **Monthly Churn Rate** | % customers lost per month | <5% |
| **Annual Churn Rate** | % customers lost per year | — |
| **Reactivation Rate** | % churned customers reactivated | — |

---

## 7. Dashboard Template

```
# 📦 Offer Dashboard — [Date]

## Executive Summary
- ARPU: [$X] (+/- %)
- LTV: [$X]
- LTV:CAC: [X]:1
- MRR: [$X]
- Net Revenue Retention: [X]%
- Churn Rate: [X]%

## Tier Adoption
| Tier | Customers | % Total | Migration (30d) |
|------|-----------|---------|-----------------|
| Entry | — | —% | +/– X |
| Core | — | —% | +/– X |
| Premium | — | —% | +/– X |
| Enterprise | — | —% | +/– X |

## Pricing Performance
| Metric | Value | Trend | Target | Status |
|--------|-------|-------|--------|--------|
| AOV | — | — | — | 🟡 |
| Pricing Page CVR | — | — | — | 🟡 |
| Price Test Win Rate | — | — | — | 🟡 |

## Value Ladder Funnel
| Step | Entered | Converted | CVR |
|------|---------|-----------|-----|
| Entry | — | — | —% |
| → Core | — | — | —% |
| → High-Ticket | — | — | —% |
| → Premium | — | — | —% |

## Action Items
| Priority | Item | Owner | Status |
|----------|------|-------|--------|
| 🔴 | — | — | — |
| 🟡 | — | — | — |
| 🔵 | — | — | — |
```
