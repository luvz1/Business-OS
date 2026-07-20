# Sales-System — Infrastructure

> **Purpose:** Technical infrastructure powering the email sales pipeline.
> **Owner:** Sales-Agent

---

## 1. Email Delivery

| Component | Choice | Reason |
|-----------|--------|--------|
| **Provider** | Resend | No SDK needed, direct HTTPS, good deliverability |
| **SDK** | None (stdlib `urllib.request`) | Zero external dependencies |
| **API** | `https://api.resend.com/emails` | REST POST with JSON payload |
| **Rate Limit** | 100ms min internal interval | Avoids 429s without external rate limiter |

## 2. Lead Storage

| Store | Format | Purpose |
|-------|--------|---------|
| Netlify Blob | JSON objects | Server-side capture (no DB needed) |
| Local JSONL | JSON lines | Queue worker reads/writes |
| Local CSV | CSV | Human-readable leads view |

## 3. Persistence

| File | Format | Purpose |
|------|--------|---------|
| `leads.jsonl` | JSONL | Lead records with status, sequence_id, emails_sent |
| `sequences.json` | JSON | Sequence definitions with step state |
| `email-sales-log.jsonl` | JSONL | Timestamped send events |
| `email-sales-stats.json` | JSON | Daily aggregated analytics |

## 4. Environment Variables

| Variable | Required | Default |
|----------|----------|---------|
| `RESEND_API_KEY` | Yes | — |
| `RESEND_FROM_EMAIL` | No | `hello@blueprintstudios.site` |
| `RESEND_FROM_NAME` | No | `The Calm Mind` |
| `GUMROAD_API_KEY` | No | — |
| `SITE_URL` | No | `https://blueprintstudios.site` |

## 5. File Locations

All paths relative to `Businesses/Digital-Products-Business/`:

| File | Path |
|------|------|
| Email client | `Production/Email-Sales-Pipeline/email_client.py` |
| Sequence engine | `Production/Email-Sales-Pipeline/email_sequences.py` |
| Email log | `Production/Email-Sales-Pipeline/email_log.py` |
| Lead library | `Scripts/email_lib.py` |
| Queue worker | `Scripts/email_queue_worker.py` |
| Netlify function | `Operations/Deploy/netlify/functions/capture-email.js` |
| Lead data | `Sales/Leads/leads.jsonl` |
| Sequence state | `Production/Email-Sales-Pipeline/sequences.json` |
