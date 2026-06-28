# DM Manager Agent — Workflows

## Recurring Workflows

| Workflow | Frequency | Description |
|----------|-----------|-------------|
| Campaign Planning | Weekly | Design DM outreach campaigns, segment audience, write sequences |
| Daily DM Response | Daily | Review incoming messages, draft responses, handle escalations |
| Lead Qualification | Per conversion | Evaluate DM conversations for sales handoff readiness |
| Template Refresh | Monthly | Update message templates based on performance data |
| Performance Review | Monthly | Analyze DM metrics, optimize strategies |
| Audience Segmentation | Weekly | Segment engaged audience for targeted campaigns |

## Trigger Conditions

| Trigger | Action |
|---------|--------|
| New follower or engagement spike | Initiate welcome/engagement DM sequence |
| Lead magnet download | Trigger nurture DM sequence |
| Cart abandon detected | Send recovery DM sequence |
| Event registration | Send confirmation and pre-event DM sequence |
| Content post goes viral | Engage new commenters via DM |
| Campaign launch | Execute coordinated DM outreach sequence |
| Sales-Agent requests lead context | Forward DM conversation summary |

## Step-by-Step Execution

### Campaign Planning
1. Review content calendar and upcoming launches from Planner-Analyst-Agent
2. Segment target audience based on engagement behavior and persona
3. Research platform-specific DM best practices (WebSearch)
4. Write message sequence: opener → value → follow-up → CTA
5. Prepare 2-3 A/B variants for key messages
6. Tag with campaign metadata (platform, segment, goal)
7. Schedule campaign execution aligned to content calendar
8. Set up tracking tags for performance measurement

### Lead Qualification
1. Review DM conversation history
2. Score lead readiness (interest level, pain points, timing, budget signals)
3. Check against Sales-Agent qualification criteria
4. If qualified: compile conversation summary and handoff to Sales-Agent
5. If not ready: continue nurture sequence with relevant value-add content
6. Log handoff outcome for performance tracking

## Escalation Logic

| Condition | Path |
|-----------|------|
| Negative sentiment detected in conversation | Escalate to Customer-Support-Agent with full context |
| Lead requests specific product info | Escalate to Product-Agent or Sales-Agent as appropriate |
| DM volume exceeds capacity | Initiate template-based auto-responses for FAQs |
| Compliance or legal concern in message | Escalate to legal review, pause conversation |
| Platform rate limit hit on DMs | Adjust campaign pacing, extend campaign timeline |
