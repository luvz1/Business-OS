# Article-Writer — Workflows

> **Purpose:** Standard operating workflows for article and blog post production.
> **Owner:** Content-Agent (Strategy Director)

## Standard Workflow: Brief-to-Script

**Trigger:** Content-Agent deposits `content_brief.json` in `intake/`

**Steps:**

1. **Ingest Brief**
   - Read `intake/<brief_id>.json`
   - Extract content_type, core_angle, key_points, tone, brand_voice, references, constraints

2. **Plan Article Structure**
   - Title: SEO-optimized or curiosity-driven per platform
   - Introduction: Hook + context + thesis statement
   - Body sections: One per key point with header hierarchy
   - Conclusion: Recap + CTA

3. **Write Introduction**
   - Hook with problem, question, or bold claim
   - Establish credibility/context
   - Preview what reader will learn
   - Keep within 10% of total length

4. **Write Body Sections**
   - Each section: H2 header → paragraph(s) → evidence → key takeaway
   - H3 subheaders for complex topics
   - Include bullet points, blockquotes, or data for readability
   - Medium: clean text, embedded links
   - Blog: SEO-friendly headers, internal links
   - Quora: conversational, story-driven, value-first

5. **Write Conclusion**
   - Synthesize main points
   - Deliver CTA matching brief cta_text
   - Optional: discussion question or engagement hook

6. **Assemble Script Draft**
   - Build `script_draft.json` with full article text
   - Include structural sections and headings
   - Set character_count for validation

7. **Self-Validate**
   - Character count ≤ platform limit
   - All key_points addressed
   - CTA matches brief
   - Readability check (headers, paragraph length)

8. **Finalize**
   - Set status to "completed"
   - Write to `output/<brief_id>.json`

## Output Format

```json
{
  "script_id": "string",
  "brief_id": "string",
  "platform": "medium_article | blog_post | quora_answer",
  "content_type": "string",
  "script_body": "string (full article text with markdown formatting)",
  "sections": [
    {
      "heading": "string",
      "level": 2,
      "text": "string"
    }
  ],
  "character_count": 5000,
  "estimated_read_time_minutes": 8,
  "status": "completed",
  "created_at": "ISO 8601"
}
```

## Exception Handling

| Condition | Action |
|-----------|--------|
| Angle too narrow for long-form | Note in metadata, suggest expansion areas |
| Research references missing | Write based on brief, flag knowledge gaps |
| Platform guidance absent | Default to Medium formatting standards |
