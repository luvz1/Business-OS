# 💵 Monetization-System — Operations & Protocols

> **System ID:** MS-01 · **Business-OS Layer:** Revenue Strategy  
> **Derived From:** `Systems/monetization-system.md`

---

## 1. Pricing Change Protocol

```
1. PROPOSE
   ├── Data-backed rationale (competitor pricing, willingness-to-pay, margin goals)
   ├── Proposed new price(s) with effective date
   ├── Impact analysis (revenue projection, churn risk)
   └── Grandfathering plan for existing customers

2. APPROVE
   ├── Review by Product + Operations
   ├── Legal review (contract obligations, price lock terms)
   └── Sign-off with executive visibility

3. COMMUNICATE (Internal)
   ├── Update pricing config in billing system
   ├── Update pricing page content
   ├── Update sales collateral
   └── Train support team on new pricing

4. NOTIFY (External)
   ├── Existing customers: 30+ days notice (email + in-app)
   ├── Explain value increase, not just price increase
   ├── Reiterate grandfathering terms
   └── Support FAQ for price change questions

5. DEPLOY
   ├── Flip pricing at effective date/time
   ├── Monitor: conversion rate, churn, support tickets
   └── 30-day post-change review

6. REVIEW
   ├── Compare actual revenue impact vs projection
   ├── Customer sentiment analysis
   └── Document learnings
```

## 2. Refund Processing

```
1. REQUEST RECEIVED
   ├── Verify: order exists, in refund window, customer owns it
   ├── Classify: voluntary (customer request) vs involuntary (fraud/error)
   └── Route: auto-approve (within policy) vs manual review

2. PROCESS
   ├── Initiate refund in payment processor (full or partial)
   ├── If subscription: cancel and deprovision (coordinated with Fulfillment)
   ├── Generate refund receipt
   └── Record refund reason code

3. NOTIFY
   ├── Send refund confirmation to customer
   ├── Include: amount, timeline for funds to appear
   └－－ Offer alternative if involuntary (credit, replacement)

4. UPDATE
   ├── Deduct from revenue figures (MRR, total revenue)
   ├── Update churn metrics if subscription
   └── Tag customer record for analysis
```

## 3. Billing Schema

```json
{
  "subscription": {
    "id": "sub_uuid",
    "customerId": "string",
    "plan": "basic | pro | enterprise",
    "billing": "monthly | annual | quarterly",
    "status": "active | past_due | cancelled | expired",
    "currentPeriodStart": "timestamp",
    "currentPeriodEnd": "timestamp",
    "trialEnd": "timestamp (optional)",
    "price": {
      "amount": 9700,
      "currency": "usd",
      "interval": "month"
    },
    "discount": {
      "type": "percent | fixed | trial",
      "value": 0,
      "expiresAt": "timestamp"
    },
    "payment": {
      "method": "card | paypal",
      "last4": "4242",
      "expiry": "MM/YY"
    },
    "revenue": {
      "mrr": 97.00,
      "arr": 1164.00,
      "ltv": 0,
      "ltvUpdated": "timestamp"
    }
  }
}
```

## 4. Automation Integration

| Automation | Trigger | Schedule | Status |
|---|---|---|---|
| Invoice generation | Billing cycle start | Per cycle | ✅ Active |
| Payment collection | Invoice sent | Real-time | ✅ Active |
| Dunning sequence | Payment failure | Day 1, 3, 7, 14 | ✅ Active |
| Affiliate commission | Referral converts | Real-time | ✅ Active |
| Revenue report | Period end | Daily + Monthly | ✅ Active |
| Churn recording | Subscription cancelled | Real-time | ✅ Active |
| Trial conversion notice | 3 days before trial end | One-time | ✅ Active |

## 5. Escalation Paths

| Scenario | Detection | Auto-Response | Escalate To |
|---|---|---|---|
| Large refund request (>$1K) | Refund initiated | Flag for manual review | Operations-Agent |
| Chargeback notification | Payment processor webhook | Dispute with evidence, freeze account | Operations-Agent |
| Suspicious purchase pattern | Fraud scoring | Hold order, verify | Operations-Agent |
| Tax calculation failure | Missing rate | Apply default, flag | Operations-Agent |
| Affiliate fraud detected | Unusual conversion pattern | Freeze commissions, review | Operations-Agent |
| Revenue reconciliation mismatch | Daily audit | Flag discrepancy | Operations-Agent |

## 6. Quality Gates

| Gate | Check | Action on Failure |
|---|---|---|
| Price consistency | All channels show same price | Audit pricing config, fix mismatch |
| Invoice accuracy | Amounts match subscription × rate | Regenerate invoice |
| Payment processing | Gateway returns success | Retry with backoff, then manual |
| Tax calculation | Rate applied matches jurisdiction | Correct rate, reissue if needed |
| Refund policy compliance | Within policy window + amount | Flag for exception approval |
| Revenue reconciliation | All transactions accounted | Investigate gap |
