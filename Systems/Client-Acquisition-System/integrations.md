# 🤝 Client-Acquisition-System — Integrations

---

## 1. Core Integration Inventory

| Platform | Purpose | Data Flow | Sync Type | Auth Method | Rate Limits |
|---|---|---|---|---|---|
| **Sales Engagement** (Outreach, SalesLoft, Lemlist) | Sequence execution, tracking, analytics | Push (prospects, sequences, tracking) / Pull (analytics) | Real-time + daily batch | OAuth 2.0 / API key | Varies — typically 10–100 req/s |
| **Email Sending** (SendGrid, SES, Resend) | Cold email delivery, bounce handling | Push (send) / Pull (events via webhook) | Real-time | API key / SMTP | SendGrid: 100/s; SES: 14/s (can increase) |
| **Email Verification** (ZeroBounce, NeverBounce) | List cleaning, bounce prediction | Pull (verify batch) / Webhook (real-time) | Batch + on-demand | API key | ZeroBounce: 5/s; NeverBounce: varies |
| **Enrichment** (Clearbit, ZoomInfo, Apollo) | Prospect data enrichment | Pull (enrich by email/domain) | On-demand + batch | API key | Clearbit: 50–200/mo; ZoomInfo: varies |
| **CRM** (HubSpot, Salesforce, Pipedrive) | Lead storage, deal tracking, pipeline | Bi-directional (contacts, deals, activities) | Real-time + batch | OAuth 2.0 | HubSpot: 250/s; Salesforce: varies |
| **Calendar** (Calendly, Cal.com, Chili Piper) | Appointment booking, availability | Bi-directional (events, availability, bookings) | Real-time | OAuth 2.0 / API key | Calendly: 20 req/s |
| **LinkedIn** (LiSDK, Phantombuster, Dux-Soup) | LinkedIn outreach, profile enrichment | Push (requests, messages) / Pull (profile data) | Real-time + scheduled | OAuth / Session | Very restrictive — 50–100 actions/day per account |
| **Data Providers** (Apollo, Lusha) | Prospect sourcing, contact data | Pull (search, enrichment) | On-demand + batch | API key | Varies by plan |
| **Referral Platform** (ReferralCandy, Ambassador) | Referral tracking, reward fulfillment | Bi-directional (referrals, rewards, participants) | Real-time | API key | Varies |
| **Landing Page** (ClickFunnels, Unbounce, Leadpages) | Landing page hosting, form capture | Pull (form submissions) | Webhook + batch | API key / Webhook | Varies |
| **Form Builders** (Typeform, Tally, Jotform) | Form creation, lead capture | Pull (submissions) via webhook | Real-time | API key / Webhook | Varies |

---

## 2. Integration Architecture

```
                    ┌─────────────────────────┐
                    │   Automation-System     │
                    │   (Orchestration Layer) │
                    └──────┬──────────┬───────┘
                           │          │
         ┌─────────────────┘          └─────────────────┐
         │                                               │
    ┌────▼────┐                                  ┌──────▼──────┐
    │ Send    │                                  │  Enrichment │
    │ Layer   │                                  │  Layer      │
    ├─────────┤                                  ├─────────────┤
    │ SendGrid│                                  │ Clearbit    │
    │ SES     │                                  │ ZoomInfo    │
    │ Resend  │                                  │ Apollo      │
    └────┬────┘                                  └──────┬──────┘
         │                                               │
         └──────────────┬───────────────────────────────┘
                        │
                  ┌─────▼──────┐
                  │    CRM     │
                  │  Layer     │
                  ├────────────┤
                  │ HubSpot    │
                  │ Salesforce │
                  │ Pipedrive  │
                  └─────┬──────┘
                        │
          ┌─────────────┼─────────────┐
          │             │             │
    ┌─────▼──┐   ┌──────▼──┐   ┌─────▼──────┐
    │Calendar│   │Sequence │   │  Landing   │
    │ Layer  │   │  Layer  │   │  Page/LP   │
    ├────────┤   ├─────────┤   ├────────────┤
    │Calendly│   │Outreach │   │ClickFunnels│
    │Cal.com │   │Lemlist  │   │Unbounce    │
    └────────┘   │SalesLoft│   │Leadpages   │
                 └─────────┘   └────────────┘
```

---

## 3. Data Flow Diagrams

### Cold Email Send Flow

```
Prospect List → Email Verification (ZeroBounce)
                    │
              Valid? ── No ──→ Removed from list
                    │
                   Yes
                    │
           Enrichment (Clearbit/Apollo)
                    │
           Enter Sequence (CRM/Sales Engagement)
                    │
           Throttle to Sending Limits
                    │
           Send via Platform (SendGrid/SES)
                    │
           ┌────────┴────────┐
           │                 │
       Delivered         Bounced
           │                 │
    Track Engagement    Remove + Log
    (Open, Click, Reply)
           │
     Reply Detected?
      ┌────┴────┐
     Yes        No
      │         │
  Classify   Continue Sequence
  (NLP)      → Next Touch
```

### Prospect to Client Flow

```
Prospect Identified
      │
  Enrichment (Clearbit)
      │
  Score (ICP Match)
      │
  Score ≥ 60? ── No ──→ Nurture Pool
      │
     Yes
      │
  Enter Outreach Sequence
      │
  14–21 Day Multi-Channel Sequence
      │
  Reply? ── No ──→ Complete → Nurture
      │
     Yes
      │
  Interested? ── No ──→ Suppress/Archive
      │
     Yes
      │
  Appointment Booked (Calendly)
      │
  Reminder Sequence (24h, 2h)
      │
  Meeting Held
      │
  Outcome: Positive → Sales Pipeline
           Negative → Nurture + 90-day re-engagement
```

---

## 4. Authentication & Security

| Integration | Auth Type | Credential Storage | Rotation | Notes |
|---|---|---|---|---|
| SendGrid | API Key | Encrypted vault | Quarterly | Keys stored with send permissions only |
| SES | SMTP Credentials / IAM | Encrypted vault | Quarterly | Dedicated IAM user for programmatic sending |
| Resend | API Key | Encrypted vault | Quarterly | Scoped to domain-specific API keys |
| ZeroBounce | API Key | Encrypted vault | Quarterly | Scoped to verify-only permissions |
| HubSpot | OAuth 2.0 | Token store with refresh | Auto-refresh | Private app integration |
| Calendly | OAuth 2.0 / API Key | Token store with refresh | Auto-refresh | Webhook subscriptions for events |
| LinkedIn | OAuth 2.0 | Token store | Auto-refresh | Limited scope (profile read, messaging) |

---

## 5. Monitoring & Health Checks

| Integration | Health Check | Cadence | Failure Response |
|---|---|---|---|
| SendGrid | Delivery API status + webhook heartbeat | Every 5 min | Failover to SES within 2 min |
| SES | Send quota check + API status | Every 5 min | Failover to SendGrid |
| ZeroBounce | API status + credit balance | Hourly | Queue verification until restored |
| HubSpot | API status + CRM sync check | Every 5 min | Queue data, retry with backoff |
| Calendly | API status + webhook test | Every 15 min | Queue bookings, attempt sync on restore |
| All APIs | Standard health endpoint + error rate monitoring | Every 5 min | 3 retries → circuit break → alert operator |

---

## 6. Rate Limit Management

| Integration | Limit | Strategy | Burst Handling |
|---|---|---|---|
| SendGrid | 100 req/s | Queue + throttle | Up to 200 req burst, then wait |
| SES | 14/s (can increase) | Spread sends across minute | Queue excess, spread next minute |
| ZeroBounce | 5/s | Batch verify overnight (≤1,000/min) | Split large lists into batches |
| HubSpot | 250/s | Batch API calls | Cache responses to minimize calls |
| Clearbit | 200/mo (free) | Cache enrichment data | Upgrade plan if hitting limits |
| LinkedIn | 50–100 actions/day | Spread across accounts | Rotate accounts for volume |
| Calendly | 20 req/s | Cache availability data | Queue booking attempts |

---

## 7. Compliance Integrations

| Purpose | Tool/Method | Configured In |
|---|---|---|
| Unsubscribe management | List unsubscribe + suppression file | CRM + sending platform |
| Consent tracking | GDPR consent fields + timestamp | CRM |
| Data retention enforcement | Automatic archival after 7 years | CRM + storage |
| Suppression list sync | Bi-directional sync between platforms | CRM ↔ sending platforms |
| CAN-SPAM compliance | Physical address in all emails | Email templates |
| Opt-out propagation | 24-hour max propagation across all platforms | Automation workflow |
