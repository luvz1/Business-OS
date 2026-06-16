# 🎯 Lead-Gen-System — Integrations

---

## 1. Core Integration Inventory

| Platform | Purpose | Data Flow | Sync Type | Auth Method |
|---|---|---|---|---|
| **HubSpot / Salesforce / Pipedrive** | CRM lead management | Bi-directional (leads, deals, activities) | Real-time + batch | OAuth 2.0 |
| **ZeroBounce / NeverBounce** | Email verification | Pull (verify batch) | Batch | API key |
| **Clearbit / ZoomInfo / Apollo** | Lead enrichment | Pull (company, contact data) | On-demand + batch | API key |
| **Calendly / Cal.com / Chili Piper** | Appointment booking | Bi-directional (availability, events) | Real-time | OAuth 2.0 / API key |
| **LinkedIn Sales Navigator** | Prospect discovery | Pull (search) / Export (CSV) | On-demand | OAuth 2.0 |
| **Typeform / Jotform / Tally** | Form capture | Pull (submissions via webhook) | Real-time | API key / Webhook |
| **ConvertKit / ActiveCampaign** | Email capture and nurture | Push (contacts, tags) / Pull (engagement) | Real-time + daily | API key |
| **WordPress / Webflow / Unbounce** | Landing pages | Pull (form submissions, traffic) | Webhook + daily | API key / Webhook |
| **ClickFunnels / Leadpages** | Funnel hosting | Pull (leads, events) | Webhook | API key / Webhook |

---

## 2. Data Flow Architecture

```
CAPTURE LAYER
─────────────────────────────────────────────────
Landing Pages ────► Forms ──────► Lead Magnets
Social Ads   ────► Popups  ────► Email Capture
Scraping     ────► API     ────► Direct Import
    │               │               │
    └───────────────┴───────────────┘
                │
         VERIFICATION LAYER
       ───────────────────────
       ZeroBounce / NeverBounce
                │
         ENRICHMENT LAYER
       ───────────────────────
       Clearbit / ZoomInfo / Apollo
                │
         CRM LAYER
       ───────────────────────
       HubSpot / Salesforce / Pipedrive
                │
    ┌───────────┴───────────┐
    │                       │
SCORING ENGINE          SUPPRESSION LIST
    │                       │
ROUTING TO             SYNC TO ALL PLATFORMS
SALES / NURTURE            │
                       COMPLIANCE LOG
```

---

## 3. Rate Limit Management

| Integration | Limit | Strategy |
|---|---|---|
| HubSpot API | 250/s | Batch operations, queue during peaks |
| ZeroBounce | 5/s | Batch verify overnight |
| Clearbit | 200-500/month (plan) | Cache enrichment data, upgrade at scale |
| Calendly | 20/s | Cache availability data |
| Typeform | varies | Webhook is real-time, poll as backup |
| ConvertKit | 10/s | Queue form submissions |
| LinkedIn | 50-100 actions/day/account | Rotate accounts for volume |

---

## 4. Auth & Security

| Integration | Auth Type | Credential Storage | Rotation |
|---|---|---|---|
| CRM (HubSpot/Salesforce) | OAuth 2.0 | Token store with auto-refresh | Auto-refresh |
| Email verification | API key | Encrypted vault | Quarterly |
| Enrichment | API key | Encrypted vault | Quarterly |
| Calendar | OAuth 2.0 / API key | Token store | Auto-refresh |
| Form builders | API key / Webhook | Encrypted vault | Annual webhook rotation |
| Email platform | API key | Encrypted vault | Quarterly |
| Landing pages | API key / Webhook | Encrypted vault | Annual |

---

## 5. Compliance Infrastructure

| Requirement | Implementation | Verified By |
|---|---|---|
| GDPR consent capture | Checkbox + record (time, text, source) | CRM consent fields |
| CAN-SPAM unsubscribe | One-click link in every email | Sending platform |
| Data retention | Auto-archive leads > 7 years | CRM automation |
| Suppression propagation | 24-hour max across systems | Automation workflow |
| Data minimization | Collect only necessary fields | Form configuration |
| Right to erasure | Automated deletion workflow | CRM + storage |
