# ⚙️ COO-Agent — Workflows

> **Purpose:** Standard operating workflows for operational management
> **Owner:** User

---

## Workflow 1: Daily Operations Check

```
TRIGGER: Every morning at 7:30 AM
→ Step 1: Check all automation pipeline statuses
→ Step 2: Verify saved sessions (Reddit, Bluesky, Quora, Medium) still valid
→ Step 3: Check WoopSocial connection health
→ Step 4: Review yesterday's posting completion rate
→ Step 5: Identify any failed jobs or alerts
→ Step 6: Plan today's posting schedule
→ Step 7: Report status to CEO-Agent
```

## Workflow 2: Bottleneck Resolution

```
TRIGGER: Automation failure or SLA breach detected
→ Step 1: Identify the failing component
→ Step 2: Assess impact (single post, entire platform, asset pipeline)
→ Step 3: Attempt automated recovery (retry script, restart service)
→ Step 4: If automated recovery fails:
   - Document the issue with logs
   - Escalate to CEO-Agent if critical path blocked
   - Propose workaround or alternative
→ Step 5: After resolution, verify fix
→ Step 6: Update post-mortem doc for process improvement
```

## Workflow 3: Cross-Department Handoff

```
TRIGGER: Asset generation request from Content-Agent
→ Step 1: Verify request has all required parameters
→ Step 2: Route to KIE-Agent or Creative-Agent
→ Step 3: Monitor generation progress
→ Step 4: Verify delivery to Content-Agent
→ Step 5: Log completion time for SLA tracking
→ Step 6: Flag any delays for process improvement
```
