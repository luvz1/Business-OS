# Sales-System — Metrics

> **Purpose:** Trackable KPIs for the email sales pipeline.
> **Owner:** Sales-Agent

---

## 1. Email Pipeline Metrics

| Metric | Source | How |
|--------|--------|-----|
| Total leads | `Leads/leads.jsonl` | `LeadManager.count()` |
| Active leads | `Leads/leads.jsonl` | Leads with `status: "active"` |
| Total sequences | `sequences.json` | `SequenceEngine.get_stats()` |
| Lead nurture sequences | `sequences.json` | Count by `type: "lead_nurture"` |
| Post-purchase sequences | `sequences.json` | Count by `type: "post_purchase"` |
| Emails sent | `leads.jsonl` + log | Sum of `emails_sent[]` per lead |
| Sends by day | `email-sales-log.jsonl` | `EmailSalesLog.get_daily_stats()` |

## 2. Analytics Export

```bash
# Run from Sales-Agent
python Agents/Sales-Agent/agent.py --report

# Or directly
python Scripts/email_queue_worker.py --run
```

Exports to: `Analytics/revenue/email-sales-stats.json`
Queue worker log: `Analytics/revenue/queue-worker-log.jsonl`

## 3. Dashboard Command

```bash
python Agents/Sales-Agent/agent.py --status
```

Shows: total leads, active leads, sequences, emails sent, pending sends, Gumroad connection status.
