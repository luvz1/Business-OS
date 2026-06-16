# 💰 Sales-System — Infrastructure

---

## 1. Tech Stack Architecture

```
PRESENTATION LAYER
─────────────────────────────────────
Order Forms (SamCart/Shopify/Stripe Checkout)
Landing Pages (MemberMouse/ClickFunnels)
Offer Pages (Self-hosted / LP Platform)
    │
PROCESSING LAYER
─────────────────────────────────────
Payment Gateway (Stripe/PayPal/Square)
Fraud Detection (Stripe Radar / MaxMind)
Tax Calculation (Stripe Tax / TaxJar)
    │
MANAGEMENT LAYER
─────────────────────────────────────
CRM (HubSpot/Salesforce)
Subscription (Recurly/Chargebee)
Contracts (DocuSign/HelloSign)
    │
AUTOMATION LAYER
─────────────────────────────────────
Email (ConvertKit/ActiveCampaign)
Onboarding (CRM automations + Calendly)
Follow-Up (Sequence automation)
```

---

## 2. Checkout Infrastructure

### PCI Compliance Architecture

```
Customer Payment Info
    │
    ├── Stripe Elements / Payment Intents API
    │   (Card data goes directly to Stripe)
    │   → System NEVER sees raw card numbers
    │
    ├── Stripe.js → Tokenizes card → Token stored
    │   (You store token, not PAN)
    │
    └── Result: PCI SAE A (simplest compliance level)
```

### Payment Gateway Failover

```
Primary: Stripe
    │
    ├── Health Check: every 5 min
    │
    ├── Healthy → Process payments normally
    │
    └── Unhealthy (3 consecutive failures)
         │
         ├── Route to PayPal (secondary gateway)
         ├── Queue failed Stripe orders for retry
         └── Alert operator
```

---

## 3. Subscription Billing Architecture

| Component | Implementation | Notes |
|---|---|---|
| **Billing Engine** | Recurly / Chargebee | Handles plans, add-ons, coupons |
| **Invoicing** | Auto-generated per billing cycle | PDF delivery + portal access |
| **Dunning** | 3 retries (3, 5, 7 days) | Escalating urgency in messaging |
| **Proration** | Auto-calculated on upgrades/downgrades | Per-day calculation |
| **Coupons** | Auto-apply with expiration tracking | Promotion codes with usage limits |
| **Tax** | Auto-calculated per location | Integrated with Stripe Tax |
| **Multi-Currency** | Auto-conversion at checkout | 135+ currencies supported |

---

## 4. Subscription Management Data Model

```json
{
  "subscription": {
    "id": "string",
    "customer_id": "string",
    "plan_id": "string",
    "status": "string (active, past_due, canceled, paused, trialing)",
    "current_period_start": "datetime",
    "current_period_end": "datetime",
    "billing_cycle": "string (monthly, yearly, quarterly)",
    "unit_price": "float",
    "quantity": "int",
    "add_ons": [{
      "id": "string",
      "code": "string",
      "unit_price": "float",
      "quantity": "int"
    }],
    "coupon": {
      "code": "string",
      "discount_type": "string (percent, fixed)",
      "discount_amount": "float"
    },
    "trial": {
      "start": "datetime",
      "end": "datetime"
    },
    "dunning": {
      "attempts": "int",
      "last_attempt": "datetime",
      "next_attempt": "datetime"
    },
    "metadata": {
      "source": "string",
      "campaign": "string",
      "notes": "string"
    }
  }
}
```

---

## 5. Fraud Prevention Infrastructure

| Check | Implementation | Threshold |
|---|---|---|
| Velocity check | Same card/email >3 attempts in 5 min | Flag for review |
| IP/geo consistency | Billing country ≠ IP country | Flag for review |
| BIN lookup | Card issuer country ≠ billing country | Flag for review |
| Card verification | CVV + zip code match | Decline on failure |
| 3D Secure | Challenge on high-risk transactions | Pass/fail |
| Custom rules | Stripe Radar rules engine | Configurable |
| Manual review | Dashboard for flagged orders | Operator review |

---

## 6. Scaling Thresholds

| Metric | Current | Warning | Critical | Action |
|---|---|---|---|---|
| Transactions/min | — | 50 | 200 | Scale payment processing |
| Monthly transactions | — | 5,000 | 20,000 | Upgrade subscription platform |
| Subscription count | — | 1,000 | 5,000 | Scale billing infrastructure |
| CRM records | — | 80% of tier | 95% of tier | Archive or upgrade |
| Concurrent checkouts | — | 100 | 500 | Add checkout CDN/caching |

---

## 7. Backup & Recovery

| Data | Backup Frequency | Retention | Recovery Method |
|---|---|---|---|
| Orders & transactions | Real-time (Stripe) | 7+ years | Stripe dashboard + API |
| Customer records | Real-time (CRM) | 7 years | CRM restore |
| Subscription data | Real-time (Recurly) | Duration + 2 years | Recurly restore |
| Invoices | Real-time | 7 years (tax requirement) | PDF archive + API |
| Contracts/signatures | Real-time | 7 years | DocuSign + local archive |

---

## 8. Infrastructure Requirements

| Resource | Recommended | Notes |
|---|---|---|
| Payment gateway | Stripe (primary) + PayPal (secondary) | Auto-failover configured |
| Subscription platform | Recurly or Chargebee | If recurring revenue >$10K/mo |
| CRM | Professional tier | Pipeline mgmt, automation, API |
| E-signature | DocuSign or HelloSign | Contract execution |
| Tax compliance | Stripe Tax or TaxJar | Automated calculation + filing |
| Order hosting | CDN-backed checkout | Minimize load time, maximize CVR |
