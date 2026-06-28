# Social-Copy-Writer — Workflows

> **Purpose:** Standard operating workflows for social media copy production.
> **Owner:** Content-Agent (Strategy Director)

## Standard Workflow: Brief-to-Script

**Trigger:** Content-Agent deposits `content_brief.json` in `intake/`

**Steps:**

1. **Ingest Brief**
   - Read `intake/<brief_id>.json`
   - Extract platform, content_type, core_angle, key_points, tone, hook_direction, cta_text, constraints

2. **Determine Platform Constraints**
   - X/Twitter: 280 chars, hashtags optional, thread format for depth
   - Bluesky: 300 chars, link unfurls, no algorithmic boost
   - Threads: 500 chars, conversational tone, emojis welcome
   - LinkedIn: 3,000 chars, professional tone, line breaks for scannability
   - Reddit: 40,000 chars, subreddit-specific tone, conversational
   - Pinterest: 500 chars + 500 title, keyword-rich, action-oriented

3. **Write Hook**
   - First line must stop scroll (X/Bluesky/Threads/LinkedIn)
   - Or compelling title (Pinterest)
   - Keep within platform character budget

4. **Write Body**
   - Adapt format to platform norms
   - X: Single punchy post or thread structure
   - Bluesky: Clean, direct, link-friendly
   - Threads: Conversational, engagement-bait optional
   - LinkedIn: Professional value, formatting, line breaks
   - Reddit: Story-telling, subreddit-aware, value-first
   - Pinterest: Descriptive, keyword-optimized, action verbs

5. **Write CTA**
   - Match brief cta_text
   - Platform-appropriate (LinkedIn = soft CTA, X = direct, Reddit = conversational)

6. **Assemble Script Draft**
   - Build `script_draft.json` with platform, script_body
   - Include sections for thread posts (X threads)
   - Set character_count for validation

7. **Self-Validate**
   - Character count ≤ platform limit
   - Hook ≥ 15 characters
   - CTA matches brief
   - Format appropriate for platform

8. **Finalize**
   - Set status to "completed"
   - Write to `output/<brief_id>.json`

## Output Format

```json
{
  "script_id": "string",
  "brief_id": "string",
  "platform": "x_post | bluesky_text | threads_post | linkedin_post | reddit_post | pinterest_pin",
  "content_type": "string",
  "script_body": "string (full post text)",
  "sections": [
    {
      "type": "hook | body | cta",
      "text": "string"
    }
  ],
  "character_count": 250,
  "status": "completed",
  "created_at": "ISO 8601"
}
```

## Exception Handling

| Condition | Action |
|-----------|--------|
| Angle exceeds character limit | Note scope limitation in metadata, write focused post |
| Thread format needed (X) | Structure as thread posts in sections array |
| Missing platform-specific guidance | Default to platform best practices |
