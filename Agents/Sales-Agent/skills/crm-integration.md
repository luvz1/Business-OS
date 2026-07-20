---
name: crm-integration
source: native
purpose: Integrate with external CRM platforms for lead and deal management.
---
# CRM Integration

> **Purpose:** Planned — external CRM integration is not yet implemented.

## Current State

Lead management is handled locally via JSONL storage:
- `Scripts/email_lib.py` — `LeadManager` reads/writes `Sales/Leads/leads.jsonl`
- No external CRM (Salesforce, HubSpot, etc.) connected

## Future

CRM integration would add:
- Auto-sync leads to HubSpot or similar
- Deal stage tracking → pipeline value forecasting
- Two-way lead status sync

## Current Lead View

```bash
python Agents/Sales-Agent/agent.py --leads
python Agents/Sales-Agent/agent.py --lead user@example.com
```
