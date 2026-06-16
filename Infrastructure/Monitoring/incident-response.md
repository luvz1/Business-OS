# 📊 Monitoring — Incident Response

## Purpose

**Incident Response** manages the full incident lifecycle — from detection through resolution, post-mortem, and continuous improvement — ensuring structured, repeatable, and documented response to every incident.

---

## Incident Response Architecture

```
                    ┌─────────────────────────────────────┐
│         INCIDENT RESPONSE             │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Incident Detection        │   │
│  │  (alert, manual report,     │   │
│  │   automated detection)      │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Triage │    │  Response  │     │
│  │  & Sev  │    │  Execution │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Post-Mortem             │    │
│  │  (analysis, actions,      │    │
│  │   tracking)               │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Incident Severities

| Severity | Impact | Response | Communication | Timeline |
|---|---|---|---|---|
| **SEV1** | Critical system down, data loss | Immediate (24/7) | Stakeholder update every 15 min | Resolve < 1 hour |
| **SEV2** | Major feature degraded, partial outage | Immediate (business hours) | Stakeholder update hourly | Resolve < 4 hours |
| **SEV3** | Minor feature issue, cosmetic | Next business day | Team channel update | Resolve < 1 week |
| **SEV4** | Question, minor bug | Within sprint | Jira ticket | Per sprint |

---

## Incident Roles

| Role | Responsibility | Assigned By |
|---|---|---|
| **Incident Commander** | Overall coordination, communication | Operations Lead |
| **Technical Lead** | Technical investigation, remediation | Incident Commander |
| **Communications Lead** | Stakeholder updates, status page | Incident Commander |
| **Scribe** | Timeline documentation | Operations Lead |
| **Subject Matter Expert** | Domain-specific expertise | Technical Lead |

---

## Incident Response SOP

```
1. Detection & Declare:
   ├─ Alert fires or manual report received
   ├─ Operator confirms incident
   ├─ Assign severity (SEV1-SEV4)
   ├─ Declare incident in incident management system
   └─ Notify incident roles

2. Triage:
   ├─ Incident Commander takes control
   ├─ Assemble response team
   ├─ Initial assessment (what, when, impact)
   ├─ Set up communication channel (Slack)
   └─ Begin timeline documentation

3. Mitigate:
   ├─ Apply mitigation (rollback, feature flag, scale up)
   ├─ Verify mitigation effective
   ├─ Monitor for recurrence (15 min)
   └─ Document mitigation actions

4. Resolve:
   ├─ Confirm system healthy
   ├─ Verify all metrics at baseline
   ├─ Close incident in management system
   └─ Notify stakeholders of resolution

5. Post-Mortem (within 48 hours):
   ├─ Timeline review
   ├─ Root cause analysis
   ├─ Action items (prevent recurrence)
   ├─ Assign owners and due dates
   ├─ Share with broader team
   └─ Update runbooks
```

---

## Communication Templates

**Incident Declared:**
```
INCIDENT {id} DECLARED
Severity: {SEV1|SEV2|SEV3|SEV4}
System: {affected systems}
Impact: {what's broken, who's affected}
Detected: {timestamp}
Commander: {name}
Channel: {slack_channel}
```

**Status Update:**
```
INCIDENT {id} UPDATE #{number}
Status: {investigating|mitigating|resolved|monitoring}
Current: {what we know, what we're doing}
Next update: {time}
```

**Incident Resolved:**
```
INCIDENT {id} RESOLVED
Duration: {total time}
Mitigation: {what fixed it}
Root cause: {if known}
Post-mortem: {scheduled time}
```

---

## Incident Metrics

| Metric | Target | Measurement |
|---|---|---|
| **Time to Acknowledge** | < 5 min (P0) | Alert → First ACK |
| **Time to Respond** | < 15 min (P0) | Alert → First action |
| **Time to Mitigate** | < 1 hour (P0) | Alert → Mitigation applied |
| **Time to Resolve** | < 4 hours (P0-P1) | Alert → Confirmed resolved |
| **MTBF** | > 30 days | Time between incidents |
| **Post-Mortem SLA** | 48 hours | Incident → Post-mortem |

---

## Governance

1. **Incident Declaration** — Any operator can declare an incident. No permission bottleneck for SEV1-SEV2.
2. **Incident Documentation** — Every incident has a documented timeline. No undocumented incidents.
3. **Post-Mortem Requirement** — Every SEV1-SEV2 incident has a post-mortem within 48 hours. No exceptions.
4. **Action Item Tracking** — Every action item has an owner and due date. Overdue items are escalated.
5. **Incident Review** — Monthly incident review for trend analysis. Systemic issues get improvement plans.
6. **Runbook Updates** — Post-incident runbook updates are completed within the action item deadline.
7. **Communication Discipline** — Stakeholders receive updates per severity schedule. No communication blackout.
8. **Continuous Improvement** — Incident response procedures are reviewed quarterly. Gaps are addressed.
