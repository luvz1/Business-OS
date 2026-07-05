# Deliverable 5 — Communication Diagram

> **Purpose:** Document department communication paths, JSON handoff schemas, and governance rules.
> **Deliverable:** 5 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Communication Model

Departments communicate EXCLUSIVELY through structured JSON outputs. No direct cross-department function calls, imports, or database access. Every handoff is a file on disk.

```
┌──────────┐         ┌──────────┐         ┌──────────┐         ┌──────────┐
│ RESEARCH │ ──json──►│ STRATEGY │ ──json──►│   CEO    │ ──json──►│ PRODUCT  │
│          │         │          │  (approve)│          │         │          │
└──────────┘         └──────────┘           └──────────┘         └──────────┘
                                                     │
                                                     │ json
                                                     ▼
                                              ┌──────────┐
                                              │  DESIGN  │
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │MARKETING │
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │ CREATIVE │
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │PRODUCTION│
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │PUBLISHING│
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │  SALES   │
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │ CUSTOMER │
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │ANALYTICS │
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │REPORTING │
                                              └────┬─────┘
                                                   │ json
                                                   ▼
                                              ┌──────────┐
                                              │   CEO    │  ← cycle restarts
                                              └──────────┘

OPERATIONS ─── (cross-cutting: queue dispatching, automation scheduling)
MAINTENANCE ── (cross-cutting: periodic cleanup, refresh sweeps)
```

---

## JSON Handoff Schemas

### research_package.json (Research → Strategy)
```json
{
  "package_id": "uuid",
  "generated_at": "ISO8601",
  "insights": [
    {
      "topic": "string",
      "finding": "string",
      "evidence": {"source": "string", "confidence": 0.0-1.0},
      "impact": "high|medium|low"
    }
  ],
  "competitor_moves": [],
  "buyer_language": [],
  "topic_scores": {},
  "department": "research",
  "schema_version": "1.0"
}
```

### strategy_decision.json (Strategy → CEO)
```json
{
  "decision_id": "uuid",
  "based_on": "research_package_id",
  "recommended_topics": [],
  "recommended_products": [],
  "positioning": "string",
  "roadmap": [],
  "kpi_targets": {},
  "justification": "string",
  "risks": [],
  "department": "strategy"
}
```

### approved_strategy.json (CEO → Departments)
```json
{
  "approval_id": "uuid",
  "based_on": "strategy_decision_id",
  "status": "approved|rejected|needs_revision",
  "comments": "string",
  "approved_topics": [],
  "approved_products": [],
  "approved_budget": {},
  "effective_date": "ISO8601",
  "ceo_signoff": "string"
}
```

### campaign_brief.json (Marketing → Creative)
```json
{
  "brief_id": "uuid",
  "campaign_name": "string",
  "platforms": ["tiktok", "instagram", "pinterest"],
  "audience": "string",
  "message_pillars": [],
  "cta": "string",
  "deadline": "ISO8601",
  "budget_per_platform": {},
  "kpi_targets": {}
}
```

### creative_assets.json (Creative → Production)
```json
{
  "assets_id": "uuid",
  "based_on": "campaign_brief_id",
  "hooks": [],
  "scripts": [],
  "storyboards": [],
  "style_guide": {},
  "formats": [],
  "retention_strategy": {},
  "audio_direction": {}
}
```

### production_output.json (Production → Publishing)
```json
{
  "output_id": "uuid",
  "based_on": "creative_assets_id",
  "platform_packages": [],
  "quality_scores": {},
  "rendered_files": [],
  "captions": {},
  "hashtags": [],
  "best_posting_times": {}
}
```

### publish_result.json (Publishing → Sales, Analytics)
```json
{
  "publish_id": "uuid",
  "based_on": "production_output_id",
  "platform_results": [
    {
      "platform": "string",
      "status": "published|failed|scheduled",
      "post_url": "string",
      "published_at": "ISO8601",
      "error": "string|null"
    }
  ],
  "total_published": 0,
  "total_failed": 0
}
```

---

## Governance Rules

1. **No direct imports across department boundaries.** Research code never imports Production code.
2. **JSON files are the contract.** Schema version must be validated on both sides.
3. **CEO gate is mandatory.** Every product launch, campaign, pricing change, and major strategy shift must have an approved_strategy.json.
4. **Department heads own their JSON schemas.** Strategy owns strategy_decision.json, Marketing owns campaign_brief.json, etc.
5. **Failed handoffs are logged.** If a downstream department can't parse an upstream JSON, it writes a failure.json with error details.
6. **All handoffs are timestamped.** Every JSON output must include generated_at and originating department.
7. **Cross-cutting departments** (Operations, Maintenance) don't follow the linear chain — they operate on side channels via queue_status.json and maintenance_report.json.

---

## Current State vs Target State

| Aspect | Current State | Target State |
|--------|--------------|--------------|
| Communication method | Direct imports, sys.path hacks | Structured JSON handoffs |
| Cross-department coupling | High (pipeline imports Creative functions directly) | Low (JSON contract only) |
| CEO approval gate | Non-existent | All major decisions |
| Error handling | Silent failures or crashes | Formal failure.json logs |
| Schema versioning | None | Versioned JSON schemas |
