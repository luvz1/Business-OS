# Content Queue Overview

> **Purpose:** Content queue tracking — items awaiting generation, review, or publication.
> **Owner:** Orchestrator-Agent
> **Status:** 🟢 Active

## Queue Structure

```
Queue/
├── queue-overview.md      ← This file
├── draft/                 ← Items being researched/written
├── review/                ← Items awaiting human approval
├── ready/                 ← Approved, waiting for publishing slot
└── published/             ← Completed items
```

## Daily Workflow

1. **Research** → New items land in `draft/`
2. **Generate** → Drafts move to `review/` with content and media
3. **Approve** → Reviewed items move to `ready/`
4. **Publish** → Queue runner picks from `ready/` per schedule
5. **Archive** → Published items move to `published/`

## Queue Files

Each queue item is a JSON file: `YYYYMMDD-HHMM-PLATFORM-TITLE.json`

### Item Schema
```json
{
  "id": "YYYYMMDD-HHMM-PLATFORM-TITLE",
  "platform": "tiktok|instagram|pinterest|reddit|quora|bluesky|medium",
  "content_type": "reel|post|carousel|story|pin|article|thread|answer",
  "status": "draft|review|ready|published|failed",
  "scheduled_time": "2026-06-22T07:00:00Z",
  "topic": "Topic description",
  "pillar": "tips|product|trends|testimonials|educational",
  "agent": "TikTok-Agent",
  "content": {},
  "media_urls": [],
  "created_at": "",
  "updated_at": ""
}
```
