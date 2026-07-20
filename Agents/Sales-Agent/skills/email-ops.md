---
name: email-ops
source: native
purpose: Sales email outreach, follow-up sequences, and prospect communication.
---
# Email Ops (Sales)

> **Purpose:** Manage sales-focused email outreach and follow-up sequences.

## Operational Pipeline

The email ops system is fully operational via:

| Component | File | Status |
|-----------|------|--------|
| Email Client | `Production/Email-Sales-Pipeline/email_client.py` | 🟢 Live |
| Sequence Engine | `Production/Email-Sales-Pipeline/email_sequences.py` | 🟢 Live |
| Lead Manager | `Scripts/email_lib.py` | 🟢 Live |
| Queue Worker | `Scripts/email_queue_worker.py` | 🟢 Live |
| Analytics | `Production/Email-Sales-Pipeline/email_log.py` | 🟢 Live |

## Sequences Running

| Type | Steps | Schedule |
|------|-------|----------|
| Lead Nurture | 7 (Day 0-6) | 24h intervals |
| Post-Purchase | 3 (Day 0, 3, 7) | Per product |

## CLI

```bash
python Agents/Sales-Agent/agent.py --process   # Process queue
python Agents/Sales-Agent/agent.py --status    # Pipeline health
python Scripts/email_queue_worker.py --run     # Manual cycle
```
