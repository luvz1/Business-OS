# 📦 Fulfillment-System — Integrations

---

## 1. Core Integration Inventory

| Platform | Purpose | Data Flow | Sync Type | Auth Method |
|---|---|---|---|---|
| **Stripe / Shopify Payments** | Payment processing, refunds | Pull (payments, refunds) | Real-time webhook | Webhook secret + API key |
| **Auth0 / Firebase Auth** | Account creation, provisioning | Push (create user, assign roles) | Real-time | OAuth 2.0 / Service Account |
| **SendGrid / Postmark** | Transactional email delivery | Push (receipts, confirmations, onboarding) | Real-time | API key |
| **EasyPost / Shippo / ShipStation** | Shipping label generation, tracking | Push (label request) / Pull (tracking) | Real-time + polling | API key |
| **UPS / FedEx / USPS** | Carrier tracking updates | Pull (tracking status) | Polling every 4h | API key / Account number |
| **Teachable / Thinkific / Kajabi** | Course/LMS provisioning | Push (enroll, unenroll) | Real-time | API key |
| **Circle / Discord** | Community access | Push (invite, remove, role) | Real-time | OAuth 2.0 / Bot token |
| **Inventory System** | Stock management | Bi-directional (stock levels, reservations) | Real-time | API key |
| **CRM (HubSpot / Salesforce)** | Customer record updates | Push (fulfillment status, LTV events) | Real-time | OAuth 2.0 |

---

## 2. Data Flow Architecture

```
Payment Gateway (Stripe Webhook)
        │
    Order Service (validation + routing)
        │
    ┌────┴────┐
    │         │
Digital    Physical    Service
  │          │          │
  ├─ Auth0   ├─ Label   ├─ Calendar
  ├─ LMS     │  Gen     │  API
  ├─ License ├─ Carrier ├─ Resource
  │  Server  │  API     │  Scheduler
  └─ CDN     └─ Inv.    └─ Portal
              │  System
    ┌─────────┘
    │
Notification Service (Email + Portal)
    │
CRM Update (HubSpot/Salesforce)
```

---

## 3. Rate Limit Management

| Integration | Limit | Strategy |
|---|---|---|
| Stripe API | 100 req/s | Queue webhook processing |
| Auth0 Management API | 50 req/min | Batch provisioning |
| SendGrid API | 100 req/s | Queue transactional emails |
| EasyPost API | 60 req/min | Batch label generation |
| UPS Tracking API | 5,000 req/day | Cache tracking, poll selectively |
| LMS API (Teachable) | 100 req/min | Queue enrollments |
| Discord Bot API | 50 req/s | Rate-limit invites |

---

## 4. Auth & Security

| Integration | Auth Type | Credential Storage | Rotation |
|---|---|---|---|
| Stripe | API key + webhook secret | Encrypted vault | Quarterly |
| Auth0 | OAuth 2.0 client credentials | Encrypted vault | Quarterly |
| SendGrid | API key | Encrypted vault | Quarterly |
| Shipping APIs | API key | Encrypted vault | Quarterly |
| LMS APIs | API key | Encrypted vault | Quarterly |
| CRM | OAuth 2.0 | Token store with auto-refresh | Auto-refresh |
