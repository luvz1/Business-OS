# Content-Agent — Workflows

> **Role:** Content Strategy Director — PDE-to-Brief-to-Writer-to-Validation pipeline

---

## 1. Core Workflows

### A. Brief Building Workflow

**Purpose:** Transform PDE `production_requirements.json` into a complete, validated `content_brief.json`

```
1. READ PDE
   - Load production_requirements.json from PDE output directory
   - Extract: platform, format, content_type, CTA, video_personality, target_audience, brand_constraints
   - Validate PDE schema completeness (must have all required fields)
   - Log PDE receipt timestamp for cycle-time tracking

2. ENRICH WITH RESEARCH
   - Pull trending topics and audience signals from Research-Agent intelligence
   - Check content-memory for relevant performance data (what worked on this platform)
   - Add brand voice context from memory
   - Merge research into brief enrichment fields

3. ASSEMBLE CONTENT BRIEF
   - Use content_brief_builder.py to construct ContentBrief dataclass:
     * brief_id (UUID)
     * source_pde (reference to production_requirements.json)
     * platform, format, content_type, CTA
     * target_audience, tone, brand_voice
     * core_angle (the strategic hook or approach)
     * key_points (3-5 main points to cover)
     * hook_direction (suggested hook type: curiosity, contradiction, data, story)
     * visual_notes (requirements for visual/audio production)
     * references (sources, research, or reference content)
     * constraints (character limits, media specs, platform rules)
     * video_personality (tone, energy, authority level from PDE)
     * cta_text (the call to action)
     * status: draft

4. VALIDATE BRIEF
   - Call output_validator.validate_content_brief(brief):
     * All required schema fields present
     * Core angle is clear and actionable
     * Key points are specific, not generic
     * Visual notes are producible
     * Platform constraints are respected (character limits, media specs)
     * Brand voice alignment verified
     * Hook direction is appropriate for platform+format
   - Fail: return brief with validation_errors → fix and re-validate
   - Pass: set status=validated, add validated_at timestamp

5. WRITE BRIEF
   - Save to Content-Agent/briefs/brief-{brief_id}.json
   - Log brief_id, platform, format, content_type to memory
   - Record PDE→Brief cycle time
```

### B. Writer Routing Workflow

**Purpose:** Route validated content brief to the correct specialist writer and collect the completed script

```
1. IDENTIFY WRITER
   - Call writer_registry.find_writers_by_format(brief.format):
     * Match PDE format to writer capability declarations
     * Return best-match writer (capability score, format match, availability)
   - If no writer found → flag as platform gap, route to operator
   - If multiple writers match → prefer most specific format match

2. ROUTE BRIEF
   - Call writer_registry.route_brief_to_writer(brief, writer_name):
     * Copy content_brief.json to writer's intake directory
     * Set brief status = routed
     * Log routing decision with timestamp
     * Record routing in memory: [Handoff] YYYY-MM-DD — Brief routed to {writer}

3. AWAIT SCRIPT
   - Monitor writer output directory for script_draft.json
   - Timeout: 4 hours max wait
   - On timeout → check writer status; retry or escalate
   - On script received:
     * Log receipt timestamp
     * Read script into ScriptDraft dataclass
     * Set brief status = script_received

4. VALIDATE SCRIPT
   - Call output_validator.validate_script_draft(script, brief):
     * Schema compliance (all required fields for format)
     * Platform constraints respected (character count, media spec)
     * Visual notes are actionable (can Media/Video produce this?)
     * Claims have grounding (sources referenced, no unsupported claims)
     * Hook is present and platform-appropriate
     * CTA matches the brief's CTA
     * Format-specific rules from Platform Rules module
   - Pass: set status = validated → route to production
   - Fail: return with validation errors to writer for retry (max 2 retries)
     * Writer retries by updating script_draft.json in output directory
     * After 2 failed retries → escalate to operator

5. AWAIT RETRY (if needed)
   - Log retry with error details
   - Monitor for updated script
   - Repeat validation
   - Max 2 retries → escalate to operator if still failing

6. HANDLE ESCALATION
   - Log full validation failure details
   - Notify operator via task queue
   - Flag for manual intervention
```

### C. Script-to-Production Routing Workflow

**Purpose:** Pass validated scripts to the correct production agent

```
1. CLASSIFY OUTPUT
   - Determine target agent based on format:
     * Short-form video, long-form video → Video-Agent
     * Carousel, social copy, article, hook/cta → Media-Agent
     * Mixed-format (e.g., post with video) → both agents with cross-ref

2. PREPARE HANDOFF
   - Create handoff package: script_draft.json + content_brief.json + PDE reference
   - Copy to target agent's intake directory
   - Set brief status = routed_to_production

3. LOG HANDOFF
   - Memory entry: [Handoff] YYYY-MM-DD — Validated script to {target} for {format}/{platform}
   - Record Brief→Script cycle time
   - Update analytics log with routing data

4. CONFIRM RECEIPT
   - Verify target agent acknowledges the handoff (check intake directory)
   - If not picked up within 1 hour → flag to operator
```

---

## 2. Supporting Workflows

### Platform Rules Sync

```
1. When new platform rules are added or updated:
   - Reload platform rules from Scripts/platform_rules.py
   - Verify brief validation covers any new constraints
   - Update writer registry if new format requirements exist
```

### Writer Registry Maintenance

```
1. When a new writer is added:
   - Register at writer_registry.register_writer(name, capabilities)
   - Map formats to capabilities
   - Test brief routing with a sample brief

2. When a writer capability changes:
   - Update capability declaration in registry
   - Re-route any queued briefs that match the updated format

3. Periodic audit:
   - Monthly: audit routing accuracy vs actual format match
   - Update registry if routing misalignment detected
```

### Quality Gate Calibration

```
1. After every 100 scripts validated:
   - Analyze pass/fail patterns
   - Adjust validation rules based on false positives/negatives
   - Update output_validator thresholds if needed
```

---

## 3. Trigger Conditions

| Trigger | Action |
|---|---|
| New PDE `production_requirements.json` | Initiate Brief Building Workflow |
| Brief validated | Initiate Writer Routing Workflow |
| Script received from writer | Initiate Script Validation |
| Script passes validation | Initiate Script-to-Production Routing |
| Script fails validation | Initiate Writer Retry |
| Writer max retries exhausted | Escalate to operator |
| No writer found for format | Flag platform gap; route to operator |
| New platform registered | Update Platform Rules + Writer Registry |
| Writer capability changes | Update Writer Registry |

---

## 4. Cross-Agent Handoffs

### With PDE (Marketing Division)

**Handoff:** `production_requirements.json` → Content-Agent

| Field | Type | Description |
|---|---|---|
| platform | string | Target platform |
| format | string | Content format |
| content_type | string | Content category (discovery, education, product, trust) |
| cta | string | Strategic call to action |
| target_audience | string | Audience segment |
| video_personality | object | Tone, energy, authority, brand colors |
| brand_constraints | object | Brand voice, messaging rules |

### With Writers (6 Specialist Agents)

**Handoff:** `content_brief.json` → Writer → `script_draft.json`

| Brief Field | Description |
|---|---|
| brief_id | Unique identifier |
| source_pde | PDE reference |
| platform + format | Targeting info |
| core_angle | Strategic hook approach |
| key_points | 3-5 main points |
| hook_direction | Suggested hook type |
| visual_notes | Production requirements |
| constraints | Platform rules |
| cta_text | Call to action |

### With Media-Agent

**Handoff:** Validated script → PlatformPackage assembly

Receives: `script_draft.json` for carousel, social copy, article, hook/CTA formats
Produces: Media assets per script specifications

### With Video-Agent

**Handoff:** Validated video script → video production

Receives: `script_draft.json` for short-form and long-form video formats
Produces: Video content per script specifications

### With Analytics-Agent

**Handoff:** Routing and validation metrics → scoring and insight generation

Data sent: Validation pass rates, routing accuracy, cycle times, error types

---

## 5. Reporting & Metrics

| Report | Format | Audience | Cadence |
|---|---|---|---|
| Brief Pipeline Status | JSON summary | Operator + Dashboard | Per cycle |
| Routing Accuracy | Pass/fail by writer | Content-Agent | Weekly |
| Validation Gate Report | Pass/fail by format | Content-Agent | Weekly |
| Cycle Time Report | PDE→Brief, Brief→Script | Operator | Weekly |
| Writer Performance | Accept/reject/retry per writer | Content-Agent | Monthly |

---

## 6. Escalation Logic

| Condition | Escalation Path |
|---|---|
| PDE missing required fields | → Return to Marketing Division with schema error details |
| No writer for format | → Log gap, route to operator for new writer or PDE revision |
| Script fails Quality Gate after 2 retries | → Escalate with full validation report; manual review |
| Media/Video rejects script | → Log rejection, route back through validation with new constraints |
| Pipeline timeout (brief→script >6h) | → Check writer status; escalate if unresponsive |
| Brief validation fails >3 attempts | → Flag PDE quality issue to Marketing Division |
