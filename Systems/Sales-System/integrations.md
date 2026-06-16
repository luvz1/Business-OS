# 💰 Sales-System — Integrations

---

## 1. Core Integration Inventory

| Platform | Purpose | Data Flow | Sync Type | Auth Method |
|---|---|---|---|---|
| **Stripe / PayPal / Square** | Payment processing | Bi-directional (charges, refunds, customers) | Real-time | API key / OAuth |
| **Shopify / WooCommerce / SamCart** | E-commerce cart | Bi-directional (orders, products, customers) | Real-time | API key / OAuth |
| **HubSpot / Salesforce** | CRM, deal tracking | Bi-directional (deals, contacts, activities) | Real-time | OAuth 2.0 |
| **ConvertKit / ActiveCampaign** | Post-purchase email | Push (contacts, tags, sequences) | Real-time + daily | API key |
| **Calendly / Cal.com** | Onboarding kickoff | Bi-directional (events, availability) | Real-time | OAuth 2.0 |
| **Recurly / Chargebee** | Subscription management | Bi-directional (subscriptions, invoices) | Real-time | API key |
| **DocuSign / HelloSign** | Contract/e-signature | Push (documents, signing requests) | On-demand | OAuth 2.0 / API key |
| **Stripe Tax / TaxJar** | Tax calculation | Pull (tax rates, calculations) | Real-time | API key |
| **GA4 / Mixpanel** | Revenue analytics | Pull (purchase events, revenue) | Daily | OAuth 2.0 |

---

## 2. Payment Flow Architecture

```
Customer → Checkout Page → Stripe Checkout / Payment Element
                                │
                    ┌───────────┴───────────┐
                    │                       │
            Payment Success         Payment Failure
                    │                       │
            ┌───────┴───────┐        ┌──────┴──────┐
            │               │        │              │
    Stripe Webhook    Receipt      Decline       Try Again
    (charge.succeeded)  Email      Handling     (with retry)
            │
    ┌───────┴─────────────────────┐
    │        │            │              │
Provision   CRM Update   Upsell     Accounting
Access                  Trigger       Sync
```

---

## 3. Rate Limit Management

| Integration | Limit | Strategy |
|---|---|---|
| Stripe API | 100/s read, 100/s write | Idempotent requests, batch where possible |
| Shopify API | 40/s (leak bucket) | Queue writes, rate-limit reads |
| HubSpot API | 250/s | Batch CRM operations |
| Recurly API | varies | Queue subscription changes |
| ConvertKit API | 10/s | Batch tag/sequence updates |

---

## 4. Auth & Security

| Integration | Auth Type | Credential Storage | Rotation |
|---|---|---|---|
| Stripe | Secret key (API) | Encrypted vault | Quarterly |
| PayPal | OAuth 2.0 + Client ID | Token store | Auto-refresh |
| Shopify | OAuth 2.0 | Token store | Auto-refresh |
| CRM (HubSpot) | OAuth 2.0 | Token store | Auto-refresh |
| Subscription (Recurly) | API key | Encrypted vault | Quarterly |
| E-signature | OAuth 2.0 | Token store | Auto-refresh |

---

## 5. Compliance Infrastructure

| Requirement | Implementation |
|---|---|
| PCI DSS Level 1 | All payments via Stripe/PayPal (no raw card data in system) |
| 3D Secure | Enabled for all card transactions |
| Fraud Detection | Stripe Radar + custom rules |
| Data Encryption | All PII encrypted at rest (AES-256) |
| Audit Trail | All order changes logged (timestamp, user, action) |
| Tax Compliance | Auto-calculated via Stripe Tax/TaxJar |
| GDPR | Customer data export + deletion available via CRM |
| Refund SLA | Under 5 business days per published policy |
