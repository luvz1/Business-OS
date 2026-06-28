# Long-Form-Video-Writer — Workflows

> **Purpose:** Standard operating workflows for long-form video script production.
> **Owner:** Content-Agent (Strategy Director)

## Standard Workflow: Brief-to-Script

**Trigger:** Content-Agent deposits `content_brief.json` in `intake/`

**Steps:**

1. **Ingest Brief**
   - Read `intake/<brief_id>.json`
   - Extract platform, content_type, core_angle, key_points, tone, hook_direction, cta_text, constraints

2. **Plan Script Structure**
   - Intro Hook (30-60s): Set up problem, curiosity, or promise
   - Part 1 (variable): Establish context and framework
   - Part 2 (variable): Deliver core value
   - Part 3 (variable): Application and examples
   - Conclusion (30-60s): Recap and CTA
   - For webinars: segment with topic markers
   - For podcasts: structure with speaker cues and segment timing

3. **Write Hook + Introduction**
   - Open with hook matching brief hook_direction
   - Introduce topic, establish stakes, preview value
   - Include "why this matters" framing within first 90 seconds

4. **Write Body Sections**
   - One section per key point from brief
   - Each section: claim → evidence → example → takeaway
   - Include visual and audio cues for B-roll, graphics, sound design
   - Use pattern interrupts every 3-5 minutes for retention
   - Chapter markers for YouTube (natural breakpoints)

5. **Write Conclusion**
   - Summarize key takeaways
   - Deliver CTA matching brief cta_text
   - Optional: next-episode teaser or series hook

6. **Assemble Script Draft**
   - Build `script_draft.json` with platform, full script_body, sections
   - Calculate estimated_duration_seconds
   - Include visual_cues and audio_cues per section

7. **Self-Validate**
   - Duration within ±10% of brief target
   - All key_points addressed
   - CTA matches brief
   - Visual cues present at ≥1 per 30 seconds

8. **Finalize**
   - Set status to "completed"
   - Write to `output/<brief_id>.json`

## Output Format

```json
{
  "script_id": "string",
  "brief_id": "string",
  "platform": "youtube_video | webinar | podcast_script",
  "content_type": "string",
  "script_body": "string (full text with speaker labels)",
  "sections": [
    {
      "type": "hook | body | conclusion",
      "heading": "string (optional heading/marker)",
      "text": "string",
      "duration_seconds": 180,
      "visual_cues": ["string"],
      "audio_cues": ["string"],
      "speaker": "string (for podcasts/webinars)"
    }
  ],
  "estimated_duration_seconds": 600,
  "status": "completed",
  "created_at": "ISO 8601"
}
```

## Exception Handling

| Condition | Action |
|-----------|--------|
| Brief lacks depth for long-form | Note in metadata, write best-effort, flag for Content-Agent |
| Multiple speakers not specified | Default to single-presenter format |
| Research gaps identified | Flag missing claims in metadata for fact-check |
