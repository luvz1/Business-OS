# Sales-System — Workflows

> **Purpose:** Real operational workflows for the email sales pipeline.
> **Owner:** Sales-Agent

---

## 1. Lead Capture → Nurture

```
1. Landing page visitor submits email
2. capture-email.js stores to Netlify Blob + returns PDF download link
3. email_queue_worker.py reads lead (15-min cron)
4. SequenceEngine.register_lead_nurture() creates 7-step sequence
5. Day 1 email sent immediately (download + welcome)
6. Day 2-6 emails sent every 24 hours via process_due_steps()
7. Day 7 email sent (final CTA + offer)
```

## 2. Queue Worker Cycle

```bash
python Scripts/email_queue_worker.py --run
```

Executes:
1. Load all active leads
2. Start nurture for any without sequence_id
3. Process all due email steps
4. Export analytics

## 3. Lead Lookup

```bash
python Agents/Sales-Agent/agent.py --lead user@example.com
```

Shows: name, source, status, product, capture date, sequence info, emails sent.

## 4. Analytics Export

```bash
python Agents/Sales-Agent/agent.py --report
```

Generates: `Analytics/revenue/sales-agent-report.json`

## 5. Monitor Pipeline

```bash
python Agents/Sales-Agent/agent.py --status
```

Shows: lead counts, sequence stats, pending sends, Gumroad connection.
