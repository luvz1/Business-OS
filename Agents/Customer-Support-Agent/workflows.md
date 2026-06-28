# Customer-Support-Agent — Workflows

> **Purpose:** Define standard operating workflows for customer support.
> **Owner:** Operations

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|----------|-----------|-------------|
| Ticket Triage | Real-time | Classify and route incoming support tickets |
| Refund Processing | As needed | Process refund requests per policy |
| Product Q&A | Real-time | Answer product questions from knowledge base |
| Follow-Up Sequencing | Post-resolution | Send satisfaction surveys and follow-ups |
| Weekly Metrics Report | Weekly (Mon) | Compile support KPIs for Operations-Agent |

---

## 2. Trigger Conditions

| Trigger | Action |
|---------|--------|
| New support ticket received | Classify → route → respond |
| Refund requested | Verify order → apply policy → process → notify |
| Knowledge gap identified | Create KB entry → add to auto-response pool |
| CSAT score < 4.0 | Flag for review → personal follow-up |
| Escalation from marketplace | Acknowledge → triage → respond within SLA |

---

## 3. Step-by-Step Execution

### Ticket Triage
```
1. Receive ticket from any channel
2. Classify issue type: download / refund / question / license / other
3. Check priority: urgent (security, account) vs standard
4. Search knowledge base for matching resolution
5. If match found → Auto-respond with resolution + KB link
6. If no match → Route to manual review queue
7. If urgent → Immediate escalation to Operations-Agent
8. Log resolution for future KB matching
9. Close or handoff as appropriate
```

### Refund Processing
```
1. Verify order exists and is within refund window
2. Check reason: defective vs change of mind vs other
3. Apply refund policy rules:
   - Defective: Full refund + apology
   - Change of mind (within 14 days, not downloaded): Partial refund less 15%
   - Outside window: Escalate to Operations-Agent
4. Initiate refund through original payment channel
5. Notify customer of refund status and timeline
6. Log refund in support history and metrics
7. Update refund rate tracker
```

### Follow-Up Sequencing
```
1. After resolution, wait 24 hours
2. Send satisfaction survey (1-5 scale)
3. If CSAT >= 4: Thank customer, offer loyalty discount
4. If CSAT < 4: Personal follow-up from Operations-Agent
5. Update customer segment profile based on interaction
6. Close loop in support system
```

---

## 4. Escalation Logic

| Condition | Escalation Path |
|-----------|----------------|
| Refund > $100 or outside policy | Operations-Agent |
| Product bug or technical issue | Product-Agent |
| Security or fraud concern | Finance-Agent |
| Legal threat or DMCA | Operations-Agent + Legal |
| Repeated unresolved issue | Operations-Agent + Product-Agent review |
| VIP customer (5+ purchases) | Operations-Agent priority handling |
