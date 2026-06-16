# 🔌 APIs — Webhook Handlers

## Purpose

**Webhook Handlers** receive and process inbound webhooks from external services — validating payloads, deduplicating events, routing to the correct handler, and ensuring reliable processing with replay capability.

---

## Webhook Architecture

```
                    ┌─────────────────────────────────────┐
│          WEBHOOK RECEIVER             │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Webhook Endpoints         │   │
│  │  /webhooks/sendgrid          │   │
│  │  /webhooks/hubspot           │   │
│  │  /webhooks/stripe            │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │ Payload │    │   Event    │     │
│  │ Validate│    │  Dedup     │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Event Router            │    │
│  │  (route to handler)        │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Webhook Integrations

| Service | Endpoint | Events | Auth | Retry |
|---|---|---|---|---|
| **SendGrid** | /webhooks/sendgrid | delivered, opened, clicked, bounced, dropped | Signature verification | Automatic (3x) |
| **HubSpot** | /webhooks/hubspot | contact.created, deal.updated, etc. | API key header | Automatic (5x) |
| **Stripe** | /webhooks/stripe | charge.succeeded, invoice.paid, etc. | Signature verification | Automatic (3x) |
| **GitHub** | /webhooks/github | push, pull_request, issues, etc. | Secret token | Automatic (3x) |
| **Slack** | /webhooks/slack | message, app_mention, etc. | Verification token | Automatic (3x) |
| **Calendly** | /webhooks/calendly | invitee.created, etc. | API key header | Automatic (3x) |

---

## Webhook Processing SOP

```
Step 1: Receive
  ├─ Accept POST request on endpoint
  ├─ Capture raw payload (for replay)
  └─ Log receipt with timestamp

Step 2: Validate
  ├─ Verify source IP against allowlist
  ├─ Validate signature (HMAC, JWT, or secret)
  ├─ Check payload structure
  └─ Reject invalid webhooks with 401/400

Step 3: Deduplicate
  ├─ Extract event_id or idempotency key
  ├─ Check against processed events store (TTL: 24h)
  └─ Return 200 OK if already processed

Step 4: Route
  ├─ Determine handler based on event type
  ├─ Pass validated payload to handler
  └─ Return 202 Accepted

Step 5: Process
  ├─ Handler processes event asynchronously
  ├─ Error handling: queue for retry or DLQ
  └─ Log processing result

Step 6: Respond
  ├─ Return 200 OK to webhook sender
  └─ Within 5 seconds (typical timeout)
```

---

## Payload Validation

| Validation | Method | Failure Action |
|---|---|---|
| **Source IP** | Allowlist check | 403 Forbidden |
| **Signature** | HMAC-SHA256 verification | 401 Unauthorized |
| **Timestamp** | Timestamp within 5 min | 400 Bad Request |
| **Schema** | JSON schema validation | 422 Unprocessable |
| **Idempotency** | Duplicate check | 200 OK (already processed) |

---

## Webhook Event Types

| Service | Event Types | Priority | Action |
|---|---|---|---|
| **SendGrid** | delivery, open, click, bounce, drop, spam | Varies per type | Route to analytics or suppression |
| **HubSpot** | Contact, deal, company, engagement change | High | Update CRM state |
| **Stripe** | Payment, invoice, subscription event | High | Update financial records |
| **GitHub** | Push, PR, issue, release | Medium | Trigger CI or notification |
| **Slack** | Message, app_mention, reaction | Low | Route to relevant agent |

---

## Governance

1. **Never Trust** — Every webhook payload is validated. No implicit trust based on source.
2. **Fast Ack** — Webhooks are acknowledged immediately (202), then processed asynchronously.
3. **Deduplication Window** — Duplicate detection window is 24 hours. Same event_id within window = duplicate.
4. **Payload Retention** — Raw webhook payloads retained for 7 days for replay and debugging.
5. **Replay Capability** — Any webhook event can be replayed from the payload store for recovery.
6. **Rate Limit Sender** — If a single sender exceeds 100 webhooks per minute, throttle to protect processing.
7. **Dead Letter Webhooks** — Unprocessable webhooks go to dead letter queue for Operations review.
8. **Webhook Health** — Each webhook source has a health dashboard showing received, processed, failed, and replayed.
