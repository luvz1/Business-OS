# Department Communication Hub — Workflows

> **Purpose:** Standard operating workflows for cross-department communication routing and tracking.
> **Owner:** Department Communication Hub

---

## Workflow 1: Message Dispatch (On Demand)

```
Trigger: Any department needs to send a structured message to another department
Inputs:
  ├── Sender department
  ├── Recipient department(s)
  ├── Message type (from defined message types)
  ├── Message payload (matching the appropriate schema)
  └── Priority (routine, urgent, critical)

Process:
  1. Validate sender is authorized to send this message type
  2. Validate message payload against the defined schema
  3. If schema validation fails → return error to sender with details
  4. If schema passes → route message to recipient:
     a. Log message in communication log
     b. Mark status as "sent"
     c. Start acknowledgment timer (24h routine, 4h urgent, 1h critical)
  5. Deliver to recipient's designated inbox flow
  6. If acknowledgment not received within SLA → escalate via Workflow 3

Output: communication-log.json entry + delivery to recipient
```

## Workflow 2: Daily Communication Reconciliation (06:30)

```
Trigger: Time-based (06:30 daily)
Inputs:
  ├── Previous day's communication log
  ├── Today's expected communications (from schedule)
  └── Any outstanding acknowledgment timers

Process:
  1. Review yesterday's sent messages and acknowledgment status
  2. Identify any messages sent but not acknowledged:
     a. Within SLA → note pending
     b. Exceeded SLA → escalate via Workflow 3
  3. Review today's expected communication schedule:
     a. Identify what should be sent today
     b. Check if any expected communications are missing
     c. Flag missing items as "missed" if past scheduled time
  4. Generate missed message report (schema) if any issues
  5. Route summary to Executive Decision for visibility

Output: missed-message-report.json (if issues) → Executive Decision
```

## Workflow 3: Escalation Handler (As Needed)

```
Trigger: Message acknowledgment SLA exceeded, or critical failed delivery
Inputs:
  ├── Original message details
  ├── SLA exceeded (routine/urgent/critical)
  └── Current status

Process:
  1. Identify the message and recipient
  2. Determine escalation level:
     a. First miss → send reminder to recipient department
     b. Second miss → notify department lead + Executive Decision
     c. Third miss → Executive Decision intervenes directly
  3. Log escalation in communication log
  4. If message is critical and unacknowledged:
     a. Alert Executive Decision immediately
     b. Suggest manual intervention path
  5. Continue tracking until acknowledged or resolved

Output: escalation notification → recipient + Executive Decision
```

## Workflow 4: Weekly Communication Audit (Sunday 12:00)

```
Trigger: Time-based (12:00 Sunday)
Inputs:
  ├── Full weekly communication log
  ├── Department status reports
  └── Acknowledgment and escalation records

Process:
  1. Compile weekly communication statistics:
     a. Total messages sent
     b. Acknowledgments received / missed
     c. Escalations triggered
     d. Average acknowledgment time
  2. Identify communication patterns:
     a. Which departments communicate most/least
     b. Which message types are most common
     c. Any recurring acknowledgment issues
  3. Check for communication gaps:
     a. Scheduled communications not sent
     b. Recipients not responding
     c. Schema mismatches
  4. Generate weekly communication summary
  5. Route to Executive Decision

Output: weekly communication summary → Executive Decision
```
