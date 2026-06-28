# Carousel-Copy-Writer — Workflows

> **Purpose:** Standard operating workflows for carousel copy production.
> **Owner:** Content-Agent (Strategy Director)

## Standard Workflow: Brief-to-Script

**Trigger:** Content-Agent deposits `content_brief.json` in `intake/`

**Steps:**

1. **Ingest Brief**
   - Read `intake/<brief_id>.json`
   - Extract content_type, core_angle, key_points, tone, hook_direction, visual_notes

2. **Plan Slide Sequence**
   - Slide 1 (Cover): Hook + title slide matching hook_direction
   - Slides 2-N-1 (Body): One key point per slide, progressive narrative
   - Slide N (CTA): Summary + call-to-action

3. **Determine Slide Count**
   - Minimum: 1 + len(key_points) + 1 (cover + body + CTA)
   - Maximum: brief constraints or reasonable narrative length
   - Flag if brief specifies too few slides for key points

4. **Write Each Slide**
   - Slide 1: Strong hook, visual headline, brand-consistent
   - Body Slides: One idea per slide, clear progression, scannable text
   - Per-slide character limits: Instagram 2,200 / LinkedIn 3,000
   - Include visual direction (layout, imagery, colors, text positioning)

5. **Write CTA Slide**
   - Summary of key takeaway
   - Clear CTA matching brief cta_text
   - Visual direction for final engagement push

6. **Assemble Script Draft**
   - Build `script_draft.json` with platform, slides array
   - Per-slide: text, slide_number, visual_notes
   - Set overall visual_notes for slide design system

7. **Self-Validate**
   - No slide exceeds per-platform character limit
   - Narrative flows logically slide-to-slide
   - CTA matches brief
   - Visual notes present per slide

8. **Finalize**
   - Set status to "completed"
   - Write to `output/<brief_id>.json`

## Output Format

```json
{
  "script_id": "string",
  "brief_id": "string",
  "platform": "instagram_carousel | linkedin_carousel",
  "content_type": "string",
  "slides": [
    {
      "slide_number": 1,
      "type": "cover | body | cta",
      "text": "string",
      "visual_notes": ["string"],
      "character_count": 150
    }
  ],
  "total_slides": 5,
  "status": "completed",
  "created_at": "ISO 8601"
}
```

## Exception Handling

| Condition | Action |
|-----------|--------|
| Too few slides for key points | Note minimum required in metadata, write expanded deck |
| Per-slide character overflow | Split content across additional slides |
| Missing visual notes brief | Default to brand-standard carousel format |
