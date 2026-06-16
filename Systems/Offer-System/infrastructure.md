# 📦 Offer-System — Infrastructure

---

## 1. Tech Stack Architecture

```
PRICING INTELLIGENCE LAYER
─────────────────────────────────────
Competitive Pricing (Price2Spy)
Market Research (Surveys)
Willingness-to-Pay Data
    │
OFFER CONFIGURATION LAYER
─────────────────────────────────────
Product Catalog (Stripe/Recurly)
Plan Configuration
Discount Engine
Coupon Management
    │
TESTING LAYER
─────────────────────────────────────
A/B Testing (VWO/Optimizely)
Price Testing Engine
Feature Flag System
    │
ANALYTICS LAYER
─────────────────────────────────────
Usage Analytics (Mixpanel)
Subscription Analytics (Baremetrics)
Revenue Analytics (Stripe Dashboard)
CRM Analytics (HubSpot/Salesforce)
```

---

## 2. Pricing Data Model

```json
{
  "price": {
    "id": "string",
    "product_id": "string",
    "name": "string",
    "description": "string",
    "type": "string (one_time, recurring, usage_based)",
    "currency": "string (USD, EUR, GBP, etc.)",
    "unit_amount": "int (cents)",
    "recurring": {
      "interval": "string (month, year, week)",
      "interval_count": "int"
    },
    "tiers": [{
      "up_to": "int (usage threshold)",
      "unit_amount": "int (cents)"
    }],
    "metadata": {
      "tier": "string (entry, core, premium, enterprise)",
      "position": "int (display order)",
      "popular": "boolean"
    }
  },
  "product": {
    "id": "string",
    "name": "string",
    "description": "string",
    "features": ["string"],
    "metadata": {
      "ladder_level": "int",
      "category": "string"
    }
  },
  "promotion": {
    "code": "string",
    "discount_type": "string (percent, fixed)",
    "discount_amount": "int",
    "duration": "string (forever, once, repeating)",
    "max_redemptions": "int",
    "expires_at": "datetime",
    "metadata": {
      "campaign": "string",
      "channel": "string"
    }
  }
}
```

---

## 3. Offer Configuration Architecture

| Component | Implementation | Notes |
|---|---|---|
| **Product Catalog** | Stripe Products API | Each SKU as a product with metadata |
| **Pricing Engine** | Stripe Prices API | Supports tiered, volume, flat pricing |
| **Discount System** | Stripe Coupons + Promotion Codes | Auto-expire, usage limits |
| **Subscription Plans** | Recurly / Chargebee plan config | Supports add-ons and custom fields |
| **Feature Flags** | Self-hosted feature flag service | Per-plan feature gating |
| **Plan Comparison** | Dynamic generation from catalog | Auto-updates when plans change |

---

## 4. A/B Testing Infrastructure

| Component | Implementation | Notes |
|---|---|---|
| **Test Framework** | VWO / Optimizely + server-side | Full-stack and front-end testing |
| **Traffic Split** | 50/50 default, adjustable | Consistent user experience per session |
| **Duration Calculator** | Minimum sample size estimator | Based on baseline CVR + MDE |
| **Winner Declaration** | Bayesian + frequentist stats | 95% confidence, minimum 2 weeks |
| **Hold-Out Groups** | Configurable per test | Measure true incrementality |
| **Multi-Variate** | Up to 4 variables per test | Rare — prefer sequential A/B |

---

## 5. Multi-Currency Support

| Component | Implementation | Notes |
|---|---|---|
| **Presentation** | Geolocation → currency auto-detect | User can override |
| **Conversion** | Real-time via Stripe API | Updated daily |
| **Rounding** | Market-specific rounding rules | $0.99, €0.90, £0.99 patterns |
| **Display** | Currency symbol + local format | 135+ currencies |

---

## 6. Scalability Thresholds

| Metric | Current | Warning | Critical | Action |
|---|---|---|---|---|
| Active SKUs | — | 50 | 200 | Product catalog optimization |
| Active price points | — | 100 | 500 | Pricing simplification |
| Active A/B tests | — | 5 concurrent | 10 concurrent | Prioritize, reduce parallel tests |
| Subscription plans | — | 20 | 50 | Rationalize plan structure |
| Discount codes active | — | 100 | 500 | Clean up expired codes |
| Feature flags | — | 100 | 500 | Archive unused flags |

---

## 7. Backup & Recovery

| Data | Backup Frequency | Retention | Recovery Method |
|---|---|---|---|
| Product catalog | Real-time (Stripe) | Indefinite | Stripe restore |
| Pricing config | Real-time | Indefinite | Revert to previous version |
| Promotion codes | Real-time | Until expired | Recreate from log |
| A/B test data | Continuous | 2 years | VWO/Optimizely export |
| Feature flags | Per change | 90 days | Git revert |

---

## 8. Infrastructure Requirements

| Resource | Recommended | Notes |
|---|---|---|
| Payment gateway | Stripe (primary) | Supports all pricing models |
| Subscription platform | Recurly or Chargebee | If recurring revenue >$10K/mo |
| A/B testing | VWO or Optimizely | Full-stack testing for pricing |
| Usage analytics | Mixpanel or Amplitude | Feature adoption tracking |
| Subscription analytics | Baremetrics or ProfitWell | MRR, churn, LTV tracking |
| Competitive pricing | Price2Spy or Prisync | Automated competitor monitoring |
