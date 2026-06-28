# ⚙️ Daily Report Agent — Workflows

---

## Workflow 1: End-of-Day Report (Daily Briefing)

```
TRIGGER: Every day at 8:30 PM
→ Step 1: Read all department memory.md files (Agents/*/memory.md)
→ Step 2: Read content-posts.md for today's posting status
→ Step 3: Check WoopSocial delivery status via social_account_posts_list
→ Step 4: Read daily_automation.py execution logs (if available)
→ Step 5: Calculate revenue progress toward $500/7-day target
→ Step 6: Check for any errors, failures, or bottlenecks
→ Step 7: Compile Daily Briefing using the template from memory.md
→ Step 8: Surface any critical alerts requiring immediate owner action
→ Step 9: Deliver report to owner via message output
→ Step 10: Save report to Agents/Daily-Report-Agent/reports/YYYY-MM-DD.md
```

## Workflow 2: Critical Alert Escalation

```
TRIGGER: On-demand when critical issue detected
→ Step 1: Identify issue severity (Critical / Warning / Info)
→ Step 2: Determine affected department and revenue impact
→ Step 3: Look up escalation path from memory.md
→ Step 4: Compile alert using escalation template
→ Step 5: Push notification to owner via PushNotification
→ Step 6: Log alert in memory.md Key Decisions Log
→ Step 7: Follow up within 1 hour to confirm resolution
```

## Workflow 3: Morning Briefing Prep (Pre-Brief)

```
TRIGGER: Every day at 7:30 AM
→ Step 1: Check CEO-Agent's Daily Executive Review output
→ Step 2: Check COO-Agent's Operations Check output
→ Step 3: Check CSO-Agent's Intelligence Brief output
→ Step 4: Identify any overnight changes or issues
→ Step 5: Prepare morning context notes for end-of-day report
→ Step 6: Flag any urgent items that need owner attention before end of day
```
