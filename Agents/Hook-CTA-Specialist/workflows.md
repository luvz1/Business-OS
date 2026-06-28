# Hook-CTA-Specialist — Workflows

> **Purpose:** Standard operating workflows for hook and CTA optimization.
> **Owner:** Content-Agent (Strategy Director)

## Standard Workflow: Brief-to-Hook-CTA

**Trigger:** Content-Agent deposits `content_brief.json` in `intake/`

**Steps:**

1. **Ingest Brief**
   - Read `intake/<brief_id>.json`
   - Extract platform, content_type, core_angle, hook_direction, cta_text, target_audience, tone

2. **Generate Hook Variants** (3-5 options)
   - **Curiosity Gap:** "Most people think X, but here's what actually happens..."
   - **Problem-Agitation:** "You're doing X wrong and it's costing you Y..."
   - **Bold Statement:** "X is dead. Here's what replaced it..."
   - **Question:** "Why do 90% of people fail at X?"
   - **Story:** "I tried X for 30 days. Here's what happened..."
   - Adapt to hook_direction from brief if specified

3. **Select Primary Hook**
   - Best match for platform, content_type, and tone
   - Verify length is appropriate for format (15-200 chars for short-form)
   - Ensure it creates immediate curiosity or emotional response

4. **Write CTA**
   - Match brief cta_text exactly
   - If brief has no clear CTA, flag in metadata for Content-Agent
   - Frame with urgency, specificity, or value proposition
   - Platform-appropriate tone

5. **Assemble Script Draft**
   - Build `script_draft.json` with hook and CTA only
   - Include all variants in the output
   - Set status to "completed"

6. **Self-Validate**
   - Primary hook ≥ 15 characters
   - CTA matches brief cta_text (case-insensitive)
   - At least 3 variants provided
   - Platform-compatible length

7. **Finalize**
   - Set status to "completed"
   - Write to `output/<brief_id>.json`

## Optimization Workflow: Script Review

**Trigger:** Format writer or Content-Agent requests hook/CTA optimization on existing script

1. Read existing script from script_body
2. Extract current hook and CTA
3. Generate 3+ alternative hooks
4. Generate optimized CTA phrasing
5. Return `script_draft.json` with new hook + CTA + original script reference

## Output Format

```json
{
  "script_id": "string",
  "brief_id": "string",
  "platform": "hook_cta_any",
  "content_type": "string",
  "hook": {
    "primary": "string",
    "variants": ["string", "string", "string"],
    "length": 45
  },
  "cta": {
    "text": "string",
    "matches_brief": true
  },
  "source_script_id": "string (optional, if optimizing existing)",
  "status": "completed",
  "created_at": "ISO 8601"
}
```

## Exception Handling

| Condition | Action |
|-----------|--------|
| Brief has no clear CTA | Flag in metadata for Content-Agent, do not fabricate |
| Hook direction missing | Infer from content_type and tone, document decision |
| Platform-specific length conflict | Note conflict, prioritize platform constraint |
