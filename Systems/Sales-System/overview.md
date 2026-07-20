# Sales-System — Overview

> **Purpose:** Real sales pipeline for the Digital-Products-Business — email sequences, lead management, and Gumroad product operations.
> **Owner:** Sales-Agent

---

## Operational Architecture

```
Landing Page / Gumroad
        │
        ▼
┌──────────────────┐
│  capture-email.js │  Netlify serverless — captures email + stores to Blob
│  (Netlify Blob)   │
└────────┬─────────┘
         │ (offline worker reads)
         ▼
┌──────────────────┐
│  email_queue_    │  Python worker (15-min cron) — reads leads, starts nurture
│  worker.py       │  sequences, processes due steps, exports analytics
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  email_sequences │  Sequence engine — time-delayed email steps, JSONL state
│  .py             │  persistence, 7-day lead nurture + post-purchase (Day 0/3/7)
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  email_client    │  Resend API wrapper — branded HTML templates, rate-limited
│  .py             │  (100ms min interval), 6 template types
└────────┬─────────┘
         │
         ▼
┌──────────────────┐
│  email_log.py    │  JSONL logging, daily aggregation, analytics export
└──────────────────┘
```

## Live Components

| Component | Location | Status |
|-----------|----------|--------|
| **Email Client** | `Production/Email-Sales-Pipeline/email_client.py` (560 lines) | 🟢 Operational |
| **Sequence Engine** | `Production/Email-Sales-Pipeline/email_sequences.py` (800+ lines) | 🟢 Operational |
| **Email Log** | `Production/Email-Sales-Pipeline/email_log.py` | 🟢 Operational |
| **Lead Manager** | `Scripts/email_lib.py` | 🟢 Operational |
| **Queue Worker** | `Scripts/email_queue_worker.py` | 🟢 Operational |
| **Netlify Capture** | `Operations/Deploy/netlify/functions/capture-email.js` | 🟢 Operational |
| **Gumroad Manager** | `Products/Gumroad/gumroad_manager.py` | 🟢 Operational |
| **Email Engine** | `Design/Email-Engine/email_engine.py` | 🟢 Operational |

## Email Sequences

| Type | Steps | Schedule | Purpose |
|------|-------|----------|---------|
| **Lead Nurture** | 7 steps | Day 0-6 (24h intervals) | Free leads → paid product |
| **Post-Purchase** | 3 steps | Day 0/3/7 | Customer onboarding + upsell |

## Lead Nurture Upsell Chain

```
Step 2: Anxiety Reset Guide (free PDF)
Step 3: NSR Toolkit ($19)
Step 5: The Calm Mind Blueprint ($39)
Step 7: NSR Course ($149)
```

---

## Key Files

| Path | Purpose |
|------|---------|
| `Production/Email-Sales-Pipeline/email_client.py` | Resend API wrapper |
| `Production/Email-Sales-Pipeline/email_sequences.py` | Sequence engine |
| `Production/Email-Sales-Pipeline/email_log.py` | Analytics logging |
| `Scripts/email_lib.py` | Lead management library |
| `Scripts/email_queue_worker.py` | Cron queue worker |
| `Operations/Deploy/netlify/functions/capture-email.js` | Landing page capture |
| `Sales/Leads/leads.jsonl` | Lead store (JSONL) |
| `Sales/Leads/leads.csv` | Lead store (CSV) |
| `Design/Email-Engine/email_engine.py` | Branded email HTML generator |
