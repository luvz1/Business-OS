# Sales-System — Operations

> **Purpose:** Day-to-day operations and maintenance procedures for the sales pipeline.
> **Owner:** Sales-Agent

---

## 1. Daily Operations

### Check Pipeline Health

```bash
python Agents/Sales-Agent/agent.py --status
```

Review:
- Total leads and active leads
- Sequence counts by type
- Emails sent and pending sends
- Gumroad connection status

### Run Queue Cycle

```bash
python Scripts/email_queue_worker.py --run
```

Or via Sales-Agent:
```bash
python Agents/Sales-Agent/agent.py --process
```

## 2. Lead Management

### List All Leads
```bash
python Agents/Sales-Agent/agent.py --leads
```

### Filter by Status
```bash
python Agents/Sales-Agent/agent.py --leads --status-filter active
```

### Look Up Single Lead
```bash
python Agents/Sales-Agent/agent.py --lead user@example.com
```

### Manually Start Nurture
```bash
python Agents/Sales-Agent/agent.py --start-nurture user@example.com
```

## 3. Analytics

### Export Report
```bash
python Agents/Sales-Agent/agent.py --report
```

Output: `Analytics/revenue/sales-agent-report.json`

### View Queue Worker History
```bash
python Scripts/email_queue_worker.py --check-only
```

## 4. Add Lead from Script
```bash
python Scripts/email_lib.py --add-lead user@example.com --name "User" --source landing-page
```

## 5. Troubleshooting

| Problem | Check | Fix |
|---------|-------|-----|
| No emails sending | `RESEND_API_KEY` set? | Add to `.env` |
| Queue worker not picking leads | Check `leads.jsonl` exists | Run `email_lib.py --add-lead` to seed |
| Sequence not advancing | Check `RESEND_FROM_EMAIL` is verified | Verify in Resend dashboard |
| Lead not found | Check spelling | `email_lib.py --list-leads` |
| Gumroad not connecting | `GUMROAD_API_KEY` set? | Add to `.env` |
