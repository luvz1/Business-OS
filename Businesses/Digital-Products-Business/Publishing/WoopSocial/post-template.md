# WoopSocial Post Template

> **Purpose:** Standard template for creating WoopSocial posts.
> **Owner:** Automation Agent

---

## Fields

| Field | Required | Description |
|-------|----------|-------------|
| `text` | Yes | Post body text |
| `media` | No | Media library IDs |
| `schedule.type` | Yes | DRAFT, PUBLISH_NOW, or SCHEDULE_FOR_LATER |
| `schedule.scheduledFor` | If schedule type | UTC ISO 8601 datetime |
| `socialAccounts` | Yes | Array of target platform accounts |
| `platform` | Yes | TIKTOK, INSTAGRAM, PINTEREST, etc. |
| `postType` | Platform-dependent | TEXT_ONLY, IMAGE, VIDEO, REEL, POST |

## Example

```json
{
  "content": [{
    "text": "Struggling with anxiety? Here's a 60-second technique that works. #mentalhealth #anxietyrelief"
  }],
  "schedule": { "type": "PUBLISH_NOW" },
  "socialAccounts": [{
    "platform": "TIKTOK",
    "socialAccountId": "<account-id>",
    "postType": "TEXT_ONLY"
  }]
}
```
