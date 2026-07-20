---
name: funnel-scoring
source: native
purpose: Score leads and opportunities based on engagement, fit, and buying signals.
---
# Funnel Scoring

> **Purpose:** Planned — lead scoring is not yet automated.

## Current State

Lead tracking is manual via `LeadManager`. Each lead has:
- `status`: "active" (in pipeline) or other
- `sequence_type`: "lead_nurture" or "post_purchase"
- `emails_sent[]`: which steps have been delivered
- `source`: acquisition channel (e.g., "landing-page", "gumroad")

## Future

Automated scoring would use:
- Email engagement (opens, clicks — requires Resend webhook integration)
- Purchase history from Gumroad API
- Sequence completion rate

## View Leads

```bash
python Agents/Sales-Agent/agent.py --leads
python Agents/Sales-Agent/agent.py --lead user@example.com
```
