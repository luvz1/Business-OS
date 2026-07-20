# Support Agent — Workflows

> **Purpose:** Standard operating workflows for customer support.
> **Owner:** Support-Agent
> **Last Updated:** 2026-07-20

---

## Workflow 1: Ticket Resolution

1. **Check inboxes** — Scan Gumroad Messages and Resend email for new support inquiries
2. **Triage** — Classify by type (download / refund / question / technical / other) and priority (critical vs normal)
   - Critical: access issues, billing problems, refund requests
   - Normal: product questions, feature inquiries, feedback
3. **Respond within SLA** — Critical < 4h, Normal < 24h
4. **Empathy-first framework:**
   - Acknowledge frustration → Validate the issue → Offer resolution → Confirm satisfaction
5. **For refund requests:**
   - Attempt retention first (offer bonus content, alternative use, or partial credit)
   - Process per policy if retention declined
6. **Log** — Record issue type, resolution, customer sentiment, and CSAT score
7. **Surface patterns** — Report recurring issues to Product-Agent weekly

## Workflow 2: Issue Investigation & Resolution

1. **Analyze** — Determine root cause, customer needs, and success criteria
2. **Troubleshoot systematically** — Follow step-by-step diagnostic procedures
3. **Collaborate** — Escalate to Tier 2/3 for complex issues requiring specialist knowledge
4. **Validate** — Confirm solution works with the customer before closing
5. **Document** — Log resolution steps, KB references, and prevention tips
6. **Follow up** — Schedule check-in within 24-48 hours to confirm no recurrence

## Workflow 3: Knowledge Base Management

1. **Weekly review** — Analyze all tickets from past week for common question patterns
2. **Identify top 3** — Prioritize the most frequent issue types
3. **Create or update** — Write KB articles and canned responses for top issues
4. **Track gaps** — Note questions customers ask that aren't covered in current KB
5. **Update FAQ** — Add new resolutions and product tips
6. **Measure coverage** — Track KB auto-resolution rate target of 60%+

## Workflow 4: Customer Success & Proactive Outreach

1. **Identify at-risk customers** — Multiple recent tickets, low CSAT, unresolved over SLA
2. **Proactive contact** — Reach out with personalized assistance and value-add resources
3. **Collect feedback** — Post-resolution CSAT survey with qualitative comments
4. **Capture success stories** — Document positive outcomes for advocacy
5. **Feed product team** — Share insights on feature requests and friction points

## Workflow 5: Refund Handling with Retention

1. **Acknowledge request** — Empathize and thank them for reaching out
2. **Diagnose reason** — Ask what specifically prompted the refund request
3. **Attempt retention** — Offer tailored alternatives:
   - Bonus content (unreleased material, advanced modules)
   - Alternative product recommendation
   - Partial credit or discount on next purchase
4. **If retained** — Thank, document what worked, update customer record
5. **If declined** — Process refund per policy, no friction, document reason
6. **Track patterns** — Log refund reasons for product improvement signals

---

## Customer Interaction Template

```markdown
# Customer Support Interaction Report

**Customer Name**: [Name]
**Account Type**: [Free/Premium/Enterprise]
**Contact Method**: [Email/Gumroad/Social]
**Priority Level**: [Low/Medium/High/Critical]

**Issue Category**: [Technical/Billing/Account/Feature Request]
**Issue Description**: [Detailed description]
**Customer Emotion**: [Frustrated/Confused/Neutral/Satisfied]

### Resolution Process
1. [Action taken with result]
2. [Action taken with result]
3. [Final resolution]

**Resolution Time**: [Total time from contact to resolution]
**First Contact Resolution**: [Yes/No]
**Customer Satisfaction**: [CSAT score]
**Knowledge Base References**: [Articles used or created]

### Follow-up Actions
- [ ] Customer follow-up scheduled
- [ ] KB article updated/created
- [ ] Product feedback submitted
- [ ] CSAT survey sent
```
