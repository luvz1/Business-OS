# Sales-System — Integrations

> **Purpose:** Real platform connections and data flows for the email sales pipeline.
> **Owner:** Sales-Agent

---

## 1. Core Integration Inventory

| Platform | Purpose | Data Flow | Method | Auth |
|----------|---------|-----------|--------|------|
| **Resend** | Transactional email delivery | Push (send email) | HTTPS API (urllib.request) | `RESEND_API_KEY` |
| **Netlify Blob** | Lead capture storage | Write (capture) / Read (worker) | `@netlify/blobs` SDK | Netlify site context |
| **Gumroad** | Product sales + listings | Read/Write (products) | HTTPS API (urllib.request) | `GUMROAD_API_KEY` |

## 2. Data Flow

```
capture-email.js (Netlify)
  │  POST email → Netlify Blob store('leads')
  ▼
email_queue_worker.py (15-min cron)
  │  Read lead → SequenceEngine.register_lead_nurture()
  ▼
email_sequences.py
  │  Build 7 steps → save to sequences.json
  ▼
email_client.py (Resend API)
  │  urllib.request POST → api.resend.com/emails
  ▼
email_log.py
  │  Append to email-sales-log.jsonl
  ▼
Analytics/revenue/email-sales-stats.json
```

## 3. Configuration

| Variable | Source | Used By |
|----------|--------|---------|
| `RESEND_API_KEY` | `.env` | `email_client.py` |
| `RESEND_FROM_EMAIL` | `.env` | `email_client.py` |
| `RESEND_FROM_NAME` | `.env` | `email_client.py` |
| `GUMROAD_API_KEY` | `.env` | `gumroad_manager.py` |
| `SITE_URL` | `.env` | `capture-email.js` |

## 4. Rate Limits

| Integration | Limit | Mitigation |
|-------------|-------|------------|
| Resend API | 100 req/s | Internal 100ms min interval in EmailClient |
| Gumroad API | ~10 req/s | Sequential calls per product |

## 5. Error Handling

| Failure | Detection | Recovery |
|---------|-----------|----------|
| Resend down | HTTP 5xx / timeout | Logged as failed, retry next cycle |
| Missing API key | Key is None/empty | Graceful skip with logger.warning |
| Netlify Blob unavailable | SDK exception | Lead lost (capture function logs error) |
| Invalid email | Regex rejection in capture | 400 response to client |
