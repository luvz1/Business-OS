# Sales Pipeline Workflow

> **Purpose:** Manage the sales pipeline from lead to close.

## Operational Pipeline

The sales pipeline runs through three stages:

### 1. Lead Capture
Landing page → Netlify capture function → Netlify Blob storage
→ Queue worker reads lead → `LeadManager.add_lead()`

### 2. Nurture
`SequenceEngine.register_lead_nurture()` → 7-step email sequence
→ One email per day → Upsell chain across steps

### 3. Purchase
Gumroad checkout → Post-purchase sequence (Day 0/3/7)
→ Upsell path: anxiety-reset-guide → nsr-toolkit → the-calm-mind-blueprint → nsr-course

## Operations

```bash
# Check pipeline health
python Agents/Sales-Agent/agent.py --status

# Run one queue cycle
python Agents/Sales-Agent/agent.py --process

# Look up a lead
python Agents/Sales-Agent/agent.py --lead user@example.com

# Generate analytics report
python Agents/Sales-Agent/agent.py --report

# List all leads
python Agents/Sales-Agent/agent.py --leads
```
