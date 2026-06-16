# 📊 Analytics-System — Metrics & KPIs

---

## 1. Executive Dashboard

| Category | Metric | Current | Target | Status |
|---|---|---|---|---|
| **Revenue** | Monthly Recurring Revenue (MRR) | — | — | 🟡 |
| | Annual Recurring Revenue (ARR) | — | — | 🟡 |
| | Average Revenue Per User (ARPU) | — | — | 🟡 |
| | Customer Lifetime Value (LTV) | — | — | 🟡 |
| **Growth** | Month-over-Month Revenue Growth | — | — | 🟡 |
| | Customer Count | — | — | 🟡 |
| | Channel Growth Rate | — | — | 🟡 |
| **Acquisition** | Customer Acquisition Cost (CAC) | — | — | 🟡 |
| | LTV:CAC Ratio | — | ≥3:1 | 🟡 |
| | Cost Per Lead (CPL) | — | — | 🟡 |
| **Conversion** | Overall Conversion Rate | — | — | 🟡 |
| | Funnel Drop-off Rate | — | — | 🟡 |
| | Trial to Paid Conversion | — | — | 🟡 |
| **Retention** | Churn Rate (Monthly) | — | <5% | 🟡 |
| | Net Revenue Retention (NRR) | — | ≥100% | 🟡 |
| | Customer Retention Rate | — | — | 🟡 |
| **Efficiency** | Data Freshness SLA | — | ≥99% | 🟡 |
| | Dashboard Load Time | — | <3s | 🟡 |
| | Report Delivery Success | — | ≥99% | 🟡 |
| **Forecast** | Forecast Accuracy (MAE) | — | — | 🟡 |
| | Forecast Confidence | — | — | 🟡 |

---

## 2. Revenue Metrics

| Metric | Definition | Formula |
|---|---|---|
| **MRR** | Monthly recurring revenue | Sum of all subscription revenue / month |
| **ARR** | Annualized MRR | MRR × 12 |
| **ARPU** | Average revenue per user | Total revenue / Active customers |
| **LTV** | Customer lifetime value | ARPU × Average customer lifespan (months) |
| **CAC** | Customer acquisition cost | Total sales & marketing cost / New customers |
| **LTV:CAC** | Ratio of value to cost | LTV / CAC |
| **Net Revenue Retention** | Revenue retained from existing customers | (Starting MRR - Churn - Contraction + Expansion) / Starting MRR |
| **Gross Revenue Retention** | Revenue retained excluding expansion | (Starting MRR - Churn - Contraction) / Starting MRR |

---

## 3. Growth Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **MoM Revenue Growth** | Month-over-month revenue change | 10-20% growth target |
| **YoY Revenue Growth** | Year-over-year revenue change | — |
| **Customer Growth Rate** | New customer growth per period | — |
| **Channel Growth Rate** | Growth by acquisition channel | — |
| **Market Penetration** | % of target market captured | — |
| **Expansion Revenue** | Revenue from upsells/cross-sells | — |

---

## 4. Conversion & Funnel Metrics

| Metric | Definition | Formula |
|---|---|---|
| **Overall Conversion Rate** | % of visitors who convert | Conversions / Visitors × 100 |
| **Stage Conversion Rate** | % progressing from one stage to next | Stage completions / Stage entries × 100 |
| **Funnel Drop-off Rate** | % lost at each stage | 1 - Stage conversion rate |
| **Time to Convert** | Avg time from first touch to conversion | — |
| **Velocity** | Avg time through each funnel stage | — |
| **Trial to Paid** | % of trials converting to paid | Paid users / Trial starts × 100 |

---

## 5. Retention & Churn Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **Monthly Churn Rate** | % customers lost per month | <5% |
| **Annual Churn Rate** | % customers lost per year | <40% |
| **Customer Retention Rate** | % retained over period | — |
| **Net Revenue Retention** | Revenue retained incl. expansion | ≥100% |
| **Logo Retention** | % customer accounts retained | — |
| **Cohort Retention** | Retention by signup cohort | — |
| **Average Customer Lifespan** | Months before churn | LTV / ARPU |

---

## 6. Efficiency & Health Metrics

| Metric | Definition | Target |
|---|---|---|
| **Data Freshness** | % of data sources updated within SLA | ≥99% |
| **Dashboard Load Time** | Time to render full dashboard | <3 seconds |
| **Report Delivery Rate** | % reports delivered on schedule | ≥99% |
| **Query Performance (P95)** | 95th percentile query response time | <5 seconds |
| **Data Accuracy** | % metrics matching verified source | ≥99.5% |
| **Anomaly Detection Precision** | % alerts that were genuine issues | ≥80% |
| **Alert Response Time** | Time to acknowledge and respond to alert | <15 min |

---

## 7. Forecast Metrics

| Metric | Definition | Benchmark |
|---|---|---|
| **Forecast Accuracy (MAE)** | Mean absolute error of forecast | — |
| **Forecast Bias** | Systematic over/under prediction | ±5% |
| **Confidence Interval Width** | Range of 80% confidence interval | — |
| **Forecast Horizon** | Days forward forecast is reliable | — |
| **Model Drift Detection** | Days since last model retrain | <90 days |

---

## 8. Dashboard Template

```
# 📊 Analytics Dashboard — [Date]

## Executive Summary
- MRR: $[X] ([+/-]X% MoM)
- ARR: $[X]
- LTV:CAC: [X]:1
- Churn Rate: [X]%
- Forecast Accuracy: [X]%
- Active Customers: [X]

## Revenue Overview
| Metric | Value | MoM Change | Trend |
|--------|-------|------------|-------|
| MRR | $— | —% | 📈 |
| ARPU | $— | —% | 📈 |
| LTV | $— | —% | 📈 |
| Net Revenue Retention | —% | — | 🟢 |

## Funnel Performance
| Stage | Entries | Conversions | Rate | Drop-off |
|-------|---------|-------------|------|----------|
| Visit | — | — | —% | — |
| Lead | — | — | —% | — |
| Trial | — | — | —% | — |
| Paid | — | — | —% | — |

## Channel Performance
| Channel | Revenue | CAC | LTV:CAC | Growth |
|---------|---------|-----|---------|--------|
| Organic | — | — | — | —% |
| Paid | — | — | — | —% |
| Referral | — | — | — | —% |
| Email | — | — | — | —% |
| Social | — | — | — | —% |

## Forecast (Next 4 Weeks)
| Week | Forecast | Lower CI | Upper CI | Confidence |
|------|----------|----------|----------|------------|
| +1 | — | — | — | —% |
| +2 | — | — | — | —% |
| +3 | — | — | — | —% |
| +4 | — | — | — | —% |

## Active Alerts
| Severity | Metric | Value | Threshold | Status |
|----------|--------|-------|-----------|--------|
| 🔴 | — | — | — | — |
| 🟡 | — | — | — | — |

## Action Items
| Priority | Item | Owner | Status |
|----------|------|-------|--------|
| 🔴 | — | — | — |
| 🟡 | — | — | — |
| 🔵 | — | — | — |
```
