# Publishing Workflow

> **Purpose:** Standard publishing workflow for all platforms — ensures consistent execution.
> **Owner:** Orchestrator-Agent
> **Status:** 🟢 Active

## Pre-Publishing Checklist

Before any post goes live:

1. **Content generation** — Platform-adapted copy written per template standard
2. **Media check** — All images/videos generated and validated
3. **Link validation** — Destination URLs resolve correctly
4. **Schedule slot** — Timestamp matches daily-post-schedule.md
5. **Queue file** — Content queued in Content/Queue/ready/

## WoopSocial Publishing (TikTok, Instagram, Pinterest)

1. Platform agent connects to WoopSocial MCP
2. `posts_validate` — Run validation first
3. Review validation result (fix any issues)
4. `posts_create` — Create post with schedule type
5. Confirm `schedule.type` is correct (PUBLISH_NOW or SCHEDULE_FOR_LATER)
6. Log result to Publishing/Logs/publishing-log.md

## Buffer Publishing (YouTube, Bluesky)

1. Publishing bridge generates outbox JSON in `Production/Content-Factory/output/buffer-outbox/`
2. `slot_executor.py` reads the latest outbox file for the target platform
3. Calls `buffer_poster.py --platform <platform> --text "<content>" [--title "<title>"] [--link "<url>"]`
4. Buffer posts via GraphQL API (`api.buffer.com/graphql`)
5. On success, outbox file is archived to `buffer-outbox/archived/`
6. Log result to `Publishing/Logs/publishing-log.md`

## Playwright Publishing (Reddit, Quora, Medium)

1. Platform agent opens Playwright browser session
2. Navigate to platform's post creation page
3. Fill content (title, body, media)
4. Manual review of rendered preview
5. Submit post
6. Log result to Publishing/Logs/publishing-log.md

## Post-Publishing

1. Verify delivery status (WoopSocial: check social_account_posts_list)
2. Log completion in publishing-log.md
3. Move queue item from ready/ to published/
4. Update Analytics records if tracking available
