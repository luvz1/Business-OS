# 🔌 APIs — API Registry

## Purpose

The **API Registry** is the central catalog of all external API integrations — documenting endpoints, capabilities, authentication methods, rate limits, and monitoring configurations for every connected service.

---

## Registry Architecture

```
                    ┌─────────────────────────────────────┐
│              API REGISTRY              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Registered APIs           │   │
│  │  (endpoints, versions,      │   │
│  │   capabilities)             │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Config │    │  Capability│     │
│  │  Store  │    │  Map       │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Health & Status         │    │
│  │  (uptime, version, status) │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Registered APIs

| API | Category | Auth | Base URL | Rate Limit | Status |
|---|---|---|---|---|---|
| **SendGrid** | Email | API Key | api.sendgrid.com | 100/s | Active |
| **SES** | Email | IAM | email.us-east-1.amazonaws.com | 14/s | Active |
| **HubSpot** | CRM | OAuth 2.0 | api.hubapi.com | 100/10s | Active |
| **Salesforce** | CRM | OAuth 2.0 | instance.salesforce.com | 100/min | Active |
| **Clearbit** | Data | API Key | api.clearbit.com | 200/hour | Active |
| **ZoomInfo** | Data | API Key | api.zoominfo.com | 50/min | Active |
| **OpenAI** | AI | API Key | api.openai.com | 3,000/min | Active |
| **GitHub** | Dev | OAuth 2.0 | api.github.com | 5,000/hour | Active |
| **Slack** | Comms | OAuth 2.0 | slack.com/api | 1/s | Active |
| **Stripe** | Payments | API Key | api.stripe.com | 100/s | Active |
| **Google** | Various | OAuth 2.0 | googleapis.com | Per-service | Active |
| **LinkedIn** | Social | OAuth 2.0 | api.linkedin.com | 100/day | Active |
| **Facebook** | Social | OAuth 2.0 | graph.facebook.com | 200/hour | Active |
| **Twitter/X** | Social | OAuth 2.0 | api.twitter.com | 300/15min | Active |
| **Calendly** | Scheduling | OAuth 2.0 | api.calendly.com | 50/min | Active |

---

## API Registration Schema

```json
{
  "name": "sendgrid",
  "version": "v3",
  "base_url": "https://api.sendgrid.com/v3",
  "auth": {
    "type": "api_key",
    "header": "Authorization",
    "format": "Bearer <key>"
  },
  "rate_limits": {
    "limit": 100,
    "window": "1s",
    "burst": 200
  },
  "capabilities": [
    "send_email",
    "template_management",
    "list_management",
    "suppression_management"
  ],
  "endpoints": {
    "send": "POST /mail/send",
    "templates": "GET /templates",
    "suppressions": "GET /suppressions/bounces"
  },
  "health_check": "GET /v3/api-keys",
  "monitoring": {
    "uptime_threshold": 99.9,
    "latency_p95": "< 500ms"
  }
}
```

---

## Capability Mapping

| Business Need | API | Endpoint | Data Flow |
|---|---|---|---|
| Send email | SendGrid / SES | /mail/send | Content → SendGrid → Recipient |
| Create contact | HubSpot | /crm/v3/objects/contacts | Lead → HubSpot → CRM |
| Enrich prospect | Clearbit | /v2/companies/find | Email/Domain → Company data |
| Generate content | OpenAI | /v1/chat/completions | Prompt → Content |
| Schedule meeting | Calendly | /scheduled_events | Offer → Calendar event |
| Process payment | Stripe | /v1/charges | Invoice → Payment |
| Post notification | Slack | /chat.postMessage | Alert → Channel |

---

## Governance

1. **Registration Required** — Every external API must be registered before use. No unregistered API access.
2. **Capability Declaration** — All capabilities an API provides must be declared at registration.
3. **Version Tracking** — API versions tracked. Deprecated versions flagged for upgrade.
4. **Health Monitoring** — Every registered API has a health check. Health check failures trigger alerts.
5. **API Retirement** — APIs decommissioned through formal retirement process with 30-day migration window.
6. **Dependency Mapping** — All consumers of each API are tracked. No undocumented dependencies.
7. **API Blacklist** — APIs with persistent issues (downtime, breaking changes) are flagged and reviewed.
8. **Monthly Review** — API registry reviewed monthly. Stale or unused APIs cleaned up.
