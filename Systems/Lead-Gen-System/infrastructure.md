# 🎯 Lead-Gen-System — Infrastructure

---

## 1. Tech Stack Architecture

```
CAPTURE LAYER                  
─────────────────────────────────────
Landing Pages (Unbounce/Leadpages)
Forms (Typeform/Jotform/Tally)
Popups (Sumo/Privy/WisePops)
Chat (Intercom/Crisp)
Social Lead Ads (Meta/LinkedIn)
    │
INTAKE LAYER
─────────────────────────────────────
Webhook Receiver (Automation)
API Gateway (REST + GraphQL)
Email Capture (ConvertKit/Klaviyo)
    │
PROCESSING LAYER
─────────────────────────────────────
Verification (ZeroBounce)
Enrichment (Clearbit/ZoomInfo)
Scoring Engine
Deduplication
    │
STORAGE LAYER
─────────────────────────────────────
CRM (HubSpot/Salesforce/Pipedrive)
Suppression Database
Lead Warehouse (Data Lake)
```

---

## 2. Lead Data Model

```json
{
  "lead": {
    "id": "string (UUID)",
    "email": "string (unique, verified)",
    "contact": {
      "first_name": "string",
      "last_name": "string",
      "company": "string",
      "role": "string",
      "phone": "string",
      "location": "string"
    },
    "enrichment": {
      "company_size": "int",
      "industry": "string",
      "revenue": "string (range)",
      "tech_stack": ["string"],
      "funding": "string",
      "sources": ["string"]
    },
    "source": {
      "channel": "string (inbound, outbound, partner, referral)",
      "campaign": "string",
      "content": "string (magnet, landing page, post)",
      "utm": {
        "source": "string",
        "medium": "string",
        "campaign": "string",
        "content": "string"
      },
      "captured_at": "datetime"
    },
    "scoring": {
      "fit_score": "int (0-100)",
      "intent_score": "int (0-100)",
      "composite_score": "int (0-100)",
      "tier": "string (hot, warm, cold, low)",
      "last_scored": "datetime"
    },
    "status": "string (new, contacted, qualified, unqualified, converted, suppressed)",
    "compliance": {
      "gdpr_consent": "boolean",
      "consent_timestamp": "datetime",
      "consent_source": "string",
      "unsubscribed": "boolean",
      "unsubscribe_date": "datetime",
      "data_retention_date": "datetime"
    },
    "metadata": {
      "created_at": "datetime",
      "updated_at": "datetime",
      "source_trace": ["string"],
      "tags": ["string"]
    }
  }
}
```

---

## 3. Scraping Infrastructure

| Component | Implementation | Notes |
|---|---|---|
| Proxy Pool | Residential + datacenter proxies | Rotating IPs to avoid blocks |
| Rate Limiter | Per-source configurable | Respects robots.txt, domain limits |
| User-Agent Rotation | Browser fingerprint rotation | Mimics organic traffic patterns |
| CAPTCHA Handling | 2Captcha / Anti-Captcha fallback | Human verification bypass |
| Data Cleaner | Regex + NLP normalization | Standardizes names, roles, companies |
| Output Format | Structured JSON → CRM fields | Mappable to target schema |

---

## 4. Email Verification Process

```
Lead Email → Format Validation → MX Lookup → SMTP Check → Catch-All Check → Verified
    │             │                  │            │              │
    │        Invalid format    No MX record   Rejected      Catch-all
    │             │                  │            │              │
    └─────────────┴──────────────────┴────────────┴──────────────┘
                              │
                        Remove from list
                        Flag for review
```

---

## 5. Scalability Thresholds

| Metric | Current | Warning | Critical | Action |
|---|---|---|---|---|
| Leads captured/day | — | 500 | 1,000 | Add intake processing capacity |
| Active outbound prospects | — | 1,000 | 2,500 | Rotate domains, add accounts |
| Scoring calculations/day | — | 10,000 | 50,000 | Upgrade scoring infrastructure |
| CRM records | — | 80% of tier | 95% of tier | Archive, upgrade tier |
| API calls/month | — | 80% of plan | 95% of plan | Upgrade plan, optimize calls |
| Form submissions/day | — | 1,000 | 5,000 | Add webhook processing capacity |

---

## 6. Backup & Recovery

| Data | Backup Frequency | Retention | Recovery Method |
|---|---|---|---|
| Lead records | Real-time (CRM) | 7 years | CRM restore |
| Form submissions | Real-time (form provider) | 90 days | Webhook replay |
| Scraping exports | Weekly | 90 days | Cloud storage restore |
| Enrichment cache | Weekly | 30 days | Re-enrich from source |
| Compliance logs | Real-time | 7 years (legal) | Immutable log replay |
| Suppression list | Real-time | Permanent | CRM + platform restore |

---

## 7. Compliance & Data Retention

| Data Type | Retention Period | Action at Expiry |
|---|---|---|
| Active leads | Duration of relationship + 2 years | Archive or delete |
| Converted leads (customers) | Customer lifetime + 7 years | Archive |
| Unsubscribed leads | Permanent (suppression) | Retain minimal record |
| Scraped data (unconverted) | 90 days | Delete |
| Enrichment data | 90 days or until relationship ends | Refresh or delete |
| Compliance records | 7 years | Immutable audit log |
| Marketing opt-in records | Duration of consent | Archive after withdrawal |

---

## 8. Infrastructure Requirements

| Resource | Recommended | Notes |
|---|---|---|
| CRM | Professional tier | API access, automation rules, pipeline mgmt |
| Email verification | Pay-as-you-go | Based on verification volume |
| Enrichment | Pro tier (monthly credits) | Scale with lead volume |
| Calendar booking | Team tier | Multiple calendar connections |
| Form builder | Pro tier | File uploads, conditional logic, webhooks |
| Landing page builder | Standard tier | A/B testing, analytics |
| Sending platform | Pro tier | API access, webhooks |
