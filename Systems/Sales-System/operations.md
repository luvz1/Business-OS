# 💰 Sales-System — Operations & Protocols

> **System ID:** SS-01 · **Business-OS Layer:** Revenue & Conversion  
> **Derived From:** `Systems/sales-system.md` (merged into subdirectory)

---

## 1. Checkout & Conversion Flow

```
1. TRIGGER: Prospect initiates purchase (buy button, checkout page, invoice)
2. VALIDATE:
   ├── Customer identity (logged in / guest / new)
   ├── Offer availability (active, not expired, inventory)
   └── Pricing applied correctly (discounts, coupons, tiers)
3. PROCESS PAYMENT:
   ├── Route to payment gateway (Stripe / PayPal / other)
   ├── Authorize + capture (or authorize-only for subscriptions)
   └── Handle: success / decline / fraud flag / 3D secure
4. POST-PURCHASE:
   ├── Generate receipt + confirmation page
   ├── Apply upsell/downsell offer (time-limited, high relevance)
   ├── Trigger fulfillment (access grant, delivery, onboarding)
   └── Log: transaction ID, customer ID, offer ID, revenue, attribution
5. NOTIFY:
   ├── Customer: confirmation email with next steps
   ├── Sales: new customer notification (if high-value)
   ├── Analytics: revenue event with attribution data
   └── Fulfillment: delivery instructions
```

## 2. Subscription Management

```
1. TRIGGER: Subscription event (signup, renewal, upgrade, downgrade, cancel)
2. SIGNUP:
   ├── Create subscription in billing system
   ├── Set: plan, billing interval, trial period, next billing date
   ├── Grant access / provision service
   └── Welcome sequence: orientation, getting started, first value
3. RENEWAL:
   ├── Attempt payment on billing date
   ├── Retry on failure: d+1, d+3, d+7 (dunning management)
   ├── Notify: success → receipt; failure → payment reminder
   └── Cancel on final failure: downgrade, archive, retention offer
4. CHANGE:
   ├── Upgrade: prorate, apply immediately, charge difference
   ├── Downgrade: schedule for next billing period
   ├── Cancel: confirm reason, offer retention incentive, schedule end
   └── Reactivate: restore access, resume billing
5. ANALYZE:
   ├── MRR impact of changes
   ├── Churn reasons aggregated
   └── Retention offer performance
```

## 3. Upsell / Downsell / Cross-Sell

```
1. TRIGGER: Purchase completed or subscription milestone reached
2. DETERMINE OFFER:
   ├── Post-purchase: time-limited upsell (decoy pricing)
   ├── At-renewal: upgrade incentive (discount, feature unlock)
   ├── At-cancel: downsell offer (lower tier, pause, discount)
   └── Milestone: cross-sell related product (90-day customer)
3. PRESENT OFFER:
   ├── Contextual: based on current purchase/history
   ├── Time-limited: creates urgency (15-min window)
   └── Value-stacked: shows savings vs separate purchase
4. PROCESS: Accept → payment → fulfillment → notify
5. DECLINE: Log decline reason, continue standard flow, offer later
```

## 4. Transaction Data Schema

```json
{
  "transaction": {
    "id": "uuid",
    "customerId": "uuid",
    "offerId": "uuid",
    "type": "purchase | subscription | upsell | refund | chargeback",
    "amount": "decimal",
    "currency": "USD",
    "status": "pending | completed | failed | refunded | disputed",
    "paymentMethod": "card | paypal | crypto | bank_transfer",
    "gateway": "stripe | paypal | other",
    "gatewayTransactionId": "string",
    "couponCode": "string",
    "discountAmount": "decimal",
    "subscriptionId": "uuid (if applicable)",
    "attribution": {
      "channel": "string",
      "campaign": "string",
      "contentId": "uuid"
    },
    "timestamps": {
      "initiated": "timestamp",
      "completed": "timestamp",
      "refunded": "timestamp"
    }
  }
}
```

## 5. Quality Gates

| Gate | Check | Action on Failure |
|------|-------|-------------------|
| Payment gateway encryption | TLS 1.2+ | Block transaction |
| PCI compliance | All fields tokenized | Block storage of raw card data |
| Fraud scoring | Score < threshold | Manual review queue |
| Inventory availability | Offer in stock | Block sale, notify operations |
| Pricing consistency | Database vs displayed match | Hold order, notify operations |
| Tax calculation | Applied correctly | Recalculate, reprocess |
| Receipt delivery | Email sent within 60s | Retry, escalate if persistent |
