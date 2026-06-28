# Short-Form-Video-Writer — Workflows

> **Purpose:** Standard operating workflows for short-form video script production.
> **Owner:** Content-Agent (Strategy Director)

## Standard Workflow: Brief-to-Script

**Trigger:** Content-Agent deposits `content_brief.json` in `intake/`

**Steps:**

1. **Ingest Brief**
   - Read `intake/<brief_id>.json`
   - Extract platform, content_type, core_angle, key_points, tone, hook_direction, cta_text, constraints

2. **Plan Script Structure**
   - Hook (3-5s): Attention-grabbing opener matching hook_direction
   - Body (10-50s): Key points with visual transitions
   - CTA (2-5s): Clear call-to-action matching brief cta_text

3. **Write Hook**
   - Follow hook_direction from brief (curiosity, bold statement, question, etc.)
   - Ensure 15-200 character range for short-form pacing
   - First 2 seconds must create curiosity gap or emotional trigger

4. **Write Body**
   - Structure key points in logical flow
   - Include visual cues for each segment (text overlay, B-roll, demo, etc.)
   - Maintain rapid pacing — no segment longer than 15 seconds
   - Stay within platform character limit

5. **Write CTA**
   - Match brief cta_text exactly or substantially
   - Place in final 2-5 seconds with visual direction
   - Make specific and actionable

6. **Assemble Script Draft**
   - Build `script_draft.json` with platform, script_body, sections, visual_cues
   - Calculate and set estimated_duration_seconds
   - Set status to "draft"

7. **Self-Validate**
   - Check character count ≤ platform limit
   - Verify hook ≥ 15 characters
   - Confirm visual_cues present for each section
   - Validate estimated duration within platform bounds

8. **Finalize**
   - Set status to "completed"
   - Write to `output/<brief_id>.json`

## Output Format

```json
{
  "script_id": "string",
  "brief_id": "string",
  "platform": "tiktok_reel | instagram_reel | youtube_short | bluesky_video",
  "content_type": "string",
  "script_body": "string (full text)",
  "sections": [
    {
      "type": "hook | body | cta",
      "text": "string",
      "duration_seconds": 5,
      "visual_cues": ["string"],
      "audio_cues": ["string"]
    }
  ],
  "visual_cues": ["string (overall)"],
  "estimated_duration_seconds": 30,
  "status": "completed",
  "created_at": "ISO 8601"
}
```

## Exception Handling

| Condition | Action |
|-----------|--------|
| Brief missing required fields | Set status "failed", detail missing fields in metadata |
| Angle too broad for short-form | Write focused script, note limitation in metadata |
| Platform not in capability set | Flag for Content-Agent re-routing |
