# Sales-System — Automations

> **Purpose:** Real automations running in the email sales pipeline.
> **Owner:** Sales-Agent

---

## 1. Running Automations

| Automation | Trigger | Action | Frequency |
|------------|---------|--------|-----------|
| **Lead Nurture Start** | New lead in JSONL with `status: "active"`, no `sequence_id` | Create 7-step nurture sequence | 15-min cron (queue worker) |
| **Due Step Processing** | `scheduled_at <= now` on any pending step | Send email via Resend, update status | 15-min cron (queue worker) |
| **Post-Purchase Follow-Up** | Manual registration via `register_post_purchase()` | Day 0/3/7 customer emails | Per purchase |

## 2. Deployment

The queue worker runs on a 15-minute schedule:

| Platform | Method | Details |
|----------|--------|---------|
| **Windows** | Task Scheduler | Runs `python Scripts/email_queue_worker.py --run` |
| **Linux/macOS** | cron | `*/15 * * * * cd /path && python Scripts/email_queue_worker.py --run` |
| **GitHub Actions** | Scheduled workflow | Not yet configured |

## 3. Error Handling

| Failure | Auto-Recovery | Escalation |
|---------|---------------|------------|
| Resend API unavailable | Log as failed, retry next cycle | Alert after 3 consecutive failures |
| Invalid email | Skipped with warning | None (capture-layer validation) |
| Missing RESEND_API_KEY | All sends skipped gracefully | Logged at startup |
