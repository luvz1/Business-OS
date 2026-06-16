# 🔄 Agency Business — Workflows

## Workflow Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Workflow Engine                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │ Scheduler │→│ Pipeline │→│ Executor Pool    │   │
│  └──────────┘  └──────────┘  └──────────────────┘   │
│                                                      │
│  MCP Runtime → Agent Coordination → System Actions   │
└──────────────────────────────────────────────────────┘
         │                │                │
         ▼                ▼                ▼
  ┌──────────┐    ┌──────────────┐  ┌──────────────┐
  │ Client   │    │  Delivery    │  │  Reporting   │
  │ Workflows│    │  Workflows   │  │  Workflows   │
  └──────────┘    └──────────────┘  └──────────────┘
```

## Core Business Workflows

### W1: Client Onboarding Pipeline

**Trigger:** When contract signed (webhook from e-signature tool)

| Step | Action | Agent | Duration | Output |
|------|--------|-------|----------|--------|
| 1 | Create client profile in CRM | Automation-Agent | 5 min | Client record |
| 2 | Send welcome package (onboarding doc, portal access, intro form) | Automation-Agent | 10 min | Welcome sent |
| 3 | Schedule kickoff call | Operations-Agent | 15 min | Call booked |
| 4 | Conduct kickoff (discovery call + goals definition) | Account Manager | 60 min | Brief completed |
| 5 | Create client workspace (Slack/Discord + project management) | Operations-Agent | 20 min | Workspaces ready |
| 6 | Assign team members (Content-Agent, Marketing-Agent, etc.) | Operations-Agent | 10 min | Team assigned |
| 7 | Define deliverables calendar (first 30 days) | Product-Agent | 30 min | Calendar set |
| 8 | Collect brand assets, guidelines, passwords | Operations-Agent | 30 min | Assets collected |
| 9 | Create content templates and brand playbook | Content-Agent | 60 min | Playbook complete |
| 10 | Launch first deliverable sprint | Operations-Agent | 15 min | Sprint active |

**SLA:** 48 hours from contract to first deliverable sprint
**Escalation:** Kickoff stalled > 24 hours → Agency operations lead

### W2: Weekly Deliverable Production

**Trigger:** Monday 9:00 AM (recurring weekly) OR client deliverable due

| Step | Action | Agent | Duration | Output |
|------|--------|-------|----------|--------|
| 1 | Review client content calendar for week | Content-Agent | 10 min | Plan confirmed |
| 2 | Research topic + compile source materials | Research-Agent | 30 min | Research file |
| 3 | Create content draft (blog, social, video script) | Content-Agent | 60 min | Draft complete |
| 4 | Apply brand voice + formatting guidelines | Content-Agent | 20 min | Branded draft |
| 5 | Peer review (internal quality check) | Content-Agent | 15 min | Reviewed |
| 6 | If score < 7/10: revise and re-review | Content-Agent | 20 min | Revised |
| 7 | Prepare client-ready presentation | Content-Agent | 20 min | Client ready |
| 8 | Submit for client approval | Automation-Agent | 5 min | In approval |
| 9 | Client feedback loop (revisions) | Operations-Agent | 2-24 hrs | Revised |
| 10 | Finalize and publish/schedule | Automation-Agent | 10 min | Delivered |

**SLA:** 48 hours from start to client submission
**Escalation:** Client approval > 48 hours → account manager check-in

### W3: Client Reporting Pipeline

**Trigger:** Weekly (every Friday) OR monthly (last day of month)

| Step | Action | Agent | Duration | Output |
|------|--------|-------|----------|--------|
| 1 | Pull performance data from all platforms (analytics, ads, social) | Automation-Agent | 15 min | Data collected |
| 2 | Compare against KPIs and goals | Analytics-Agent | 10 min | KPI gap analysis |
| 3 | Create visual report (charts, trends, highlights) | Analytics-Agent | 20 min | Draft report |
| 4 | Add narrative analysis (what worked, what didn't, why) | Content-Agent | 20 min | Analysis added |
| 5 | Generate recommendations for next period | Marketing-Agent | 15 min | Recommendations |
| 6 | Format report in client template | Automation-Agent | 10 min | Formatted |
| 7 | Send to client + schedule review call if needed | Automation-Agent | 5 min | Report sent |
| 8 | Log performance data to client history | Automation-Agent | 5 min | Data archived |

**Total:** ~100 min (weekly) / ~3 hours (monthly deep dive)

### W4: Client Offboarding Pipeline

**Trigger:** When contract ends OR client requests cancellation

| Step | Action | Agent | Duration |
|------|--------|-------|----------|
| 1 | Confirm offboarding with written notice | Operations-Agent | 15 min |
| 2 | Extract all client deliverables and data | Automation-Agent | 20 min |
| 3 | Package deliverable archive (all content, reports, assets) | Automation-Agent | 15 min |
| 4 | Transfer account ownership/access (if applicable) | Operations-Agent | 10 min |
| 5 | Revoke internal access (Slack, PM tools, analytics) | Automation-Agent | 10 min |
| 6 | Send offboarding email + deliverable archive link | Automation-Agent | 10 min |
| 7 | Collect exit feedback/survey | Automation-Agent | 5 min |
| 8 | Archive client record with all documentation | Automation-Agent | 10 min |
| 9 | Final invoice and close financials | Operations-Agent | 15 min |
| 10 | Share learnings with team | Operations-Agent | 15 min |

**Total:** ~125 min

### W5: New Business Development Workflow

**Trigger:** When inbound lead captured (form submission, email, referral)

| Step | Action | Agent | Duration |
|------|--------|-------|----------|
| 1 | Qualify lead (budget, authority, need, timeline) | Marketing-Agent | 15 min |
| 2 | If qualified: create lead record in CRM | Automation-Agent | 5 min |
| 3 | Research prospect (company, industry, pain points) | Research-Agent | 20 min |
| 4 | Draft personalized proposal approach | Marketing-Agent | 20 min |
| 5 | Send introduction email + case studies | Automation-Agent | 10 min |
| 6 | Schedule discovery call | Operations-Agent | 10 min |
| 7 | Prepare custom proposal | Product-Agent | 60 min |
| 8 | Send proposal + follow-up sequence | Automation-Agent | 10 min |
| 9 | Negotiation and close | Account Manager | varies |
| 10 | If won: trigger Client Onboarding (W1) | Automation-Agent | 2 min |

**SLA:** Lead response < 1 hour; Proposal within 5 business days

## Cross-System Coordination

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ CRM         │───▶│ Project Mgmt│───▶│ Client      │
│             │    │             │    │ Portal      │
└─────────────┘    └─────────────┘    └─────────────┘
       │                  │                   │
       ▼                  ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ Billing     │◀──▶│ MCP Runtime │───▶│ Analytics   │
└─────────────┘    └─────────────┘    └─────────────┘
```

## SLA & Escalation Matrix

| Priority | Response Time | Resolution Time | Escalation Path |
|----------|--------------|----------------|-----------------|
| P0 — Client data breach | 5 min | 1 hour | Security + founder |
| P1 — Missed client deadline | 15 min | 2 hours | Operations lead |
| P2 — Client complaint | 30 min | 24 hours | Account manager |
| P3 — Internal tool failure | 1 hour | 4 hours | Engineering |
| P4 — Reporting delay | 1 day | 2 days | Analytics lead |

## Governance Rules

1. **Client Confidentiality** — All client data encrypted and access-controlled. Never used across clients.
2. **Quality Gate** — No deliverable goes to client without peer review. Minimum score 7/10 enforced.
3. **Response Standards** — Client messages responded within 4 business hours. Urgent tagged messages within 1 hour.
4. **Scope Discipline** — All work within agreed scope. Change requests documented and priced before work.
5. **Transparent Reporting** — All metrics reported honestly. No data manipulation or cherry-picking.
6. **Resource Allocation** — Each client has allocated capacity. No overbooking client resources.
7. **Continuous Improvement** — Post-mortem after each client campaign. Learnings documented in knowledge base.
8. **Contract Compliance** — All deliverables match contract scope. Out-of-scope work invoiced separately.
