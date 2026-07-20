---
name: crosspost
source: ecc
reference: Skills/ecc/crosspost/
purpose: Cross-post sales content across social platforms via Publishing Department.
---
# Crosspost (Sales)

> **Purpose:** Route sales content to social platforms through the Publishing Department.

## Operational Path

Sales content for social distribution flows through:

1. Article-Writer agent generates sales-oriented content
2. Publishing Department bridge routes to social platforms (TikTok, Instagram, Pinterest, YouTube, Bluesky)
3. Queue worker or daily pipeline handles scheduling and posting

## Integration Points

| Publishing Component | Sales Use |
|---------------------|-----------|
| `Publishing/publishing_bridge.py` | Routes sales content to platform posters |
| `Publishing/scripts/daily_publish.py` | Orchestrates daily publishing cycle |
| WoopSocial API | TikTok, Instagram, Pinterest posting |
| Buffer API | YouTube, Bluesky posting |

## Note

Sales-specific content creation is not yet automated. Content currently flows through the Research → Article-Writer → Publishing pipeline.
