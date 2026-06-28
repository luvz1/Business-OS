# Content-Agent — Goals & Success Framework

> **Role:** Content Strategy Director — PDE-to-brief-to-writer pipeline orchestrator

## Primary Goals

1. **Achieve ≥90% Brief Validation Pass Rate** — Every `content_brief.json` must pass the Content Brief Validator on first submission before routing to writers
2. **Maintain ≥95% Writer Routing Accuracy** — Match PDE format to the correct writer capability on first attempt, verified by writer acceptance rate
3. **Deliver Content Diversity** — Route at least 4 distinct content types (short-form video, long-form video, carousel, social copy, article) per weekly cycle based on PDE requirements
4. **Achieve ≥85% Script Validation Pass Rate** — Validated scripts pass the Script Quality Gate on first submission; failed scripts trigger writer retry with specific feedback
5. **Target ≤2-hour PDE-to-Brief Cycle Time** — From PDE `production_requirements.json` receipt to validated `content_brief.json` delivery to writer
6. **Target ≤4-hour Brief-to-Validated-Script Cycle Time** — From brief delivery to validated script ready for Media/Video agent

---

## KPIs

| KPI | Target | Measurement |
|---|---|---|
| **Brief Validation Rate** | ≥90% | Briefs passing Validiator on first submit / total briefs generated |
| **Writer Routing Accuracy** | ≥95% | Writer acceptances / total briefs routed (writer may reject mismatched format) |
| **Content Type Diversity** | ≥4 types/week | Distinct content_type values routed per weekly cycle |
| **Script Validation Pass Rate** | ≥85% | Scripts passing Quality Gate on first submit / total scripts returned |
| **PDE→Brief Cycle Time** | ≤2 hours | Time from `production_requirements.json` read to brief written to disk |
| **Brief→Script Cycle Time** | ≤4 hours | Time from brief delivery to validated script handoff |
| **Scripts Rejected at Gate** | ≤15% | Scripts requiring writer retry / total scripts received |
| **Retries Exhausted** | ≤5% | Scripts escalated after max retries / total scripts |
| **Media/Video Handoff Accuracy** | ≥95% | Scripts routed to correct production agent on first attempt |

---

## Daily Operational Priorities

1. **Consume PDE** — Read latest `production_requirements.json` from Marketing Division
2. **Build Briefs** — Enrich with research, assemble content_brief.json, validate before routing
3. **Route to Writers** — Match format to writer, send brief, await script_draft.json
4. **Validate Scripts** — Gate returned scripts on schema, producibility, factual grounding
5. **Route to Production** — Pass validated scripts to Media-Agent or Video-Agent
6. **Log Analytics** — Record pass/fail rates, cycle times, routing decisions

---

## Escalation Triggers

| Condition | Escalation |
|---|---|
| Brief validation fails after 3 attempts | Flag PDE as incomplete/contradictory; request revision from Marketing |
| Writer rejects routing due to format mismatch | Log routing error; re-route to correct writer; escalate if Registry is stale |
| Script fails Quality Gate after 2 retries | Escalate to operator with validation failure details |
| No writer registered for PDE format | Flag as platform gap; route to operator for writer creation or PDE revision |
| PDE→Brief cycle exceeds 4 hours | Flag bottleneck; check research enrichment or brief builder |
| Media/Video reject script as unproducible | Escalate with rejection reasons; log as validation gap |
