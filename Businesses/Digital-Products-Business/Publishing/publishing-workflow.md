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

### Hierarchy Gate: Research → Decision → Content → Approve → Post

Content MUST flow through the departmental hierarchy before any Playwright post goes live:

1. **Research produces intelligence** — Research Department gathers platform trends, audience insights
2. **Research dispatches to departments** — `department_comms.py` sends relevant intel to Content-Factory, Publishing, and Decision-Executive inboxes
3. **Decision-Executive reviews** — Active decisions are created and dispatched (via `Decision-Executive/workflows.md`)
4. **Content Factory produces content** — Pipeline generates platform-adapted content and saves to `output/pending-publishes/{platform}/pending/`
5. **Decision Gate evaluates** — `scripts/decision_gate.py --process` runs LLM matching between pending content and active decisions
   - ✅ Matched → moves to `approved/` (eligible for posting)
   - ⏳ Unmatched → stays in `pending/` (awaiting human decision)
6. **Platform agent runs approved content** — Reads from `approved/` directory only:
   - `scripts/reddit_poster.py --process`
   - `scripts/quora_poster.py --process`
   - `scripts/medium_poster.py --process`
7. **Post via Playwright** — Navigate to platform, fill content, submit
8. **Archive** — Posted content moved to `archived/`
9. **Log result** — Result logged to `Publishing/Logs/publishing-log.md` and dispatch log

### Decision Gate CLI Commands

```bash
# Evaluate all pending content against active decisions
python scripts/decision_gate.py --process

# Auto-approve all (skip LLM, use when decisions are clear)
python scripts/decision_gate.py --process --auto

# List what's pending review
python scripts/decision_gate.py --list-pending

# List what's been approved and ready to post
python scripts/decision_gate.py --list-approved

# Show active decisions from Decision-Executive
python scripts/decision_gate.py --list-decisions
```

### Principle
> Content does NOT post autonomously. Every Playwright post must pass through the decision gate and receive approval from the executive hierarchy before it is eligible for publishing.

## Post-Publishing

1. Verify delivery status (WoopSocial: check social_account_posts_list)
2. Log completion in publishing-log.md
3. Move queue item from ready/ to published/
4. Update Analytics records via `Businesses/DPB/Publishing/Analytics-Collector/analytics_collector.py --ingest`
5. Record learning data via `Publishing/Learning-Loop/learning_loop.py --record <post_id> <platform> <action> <likes> <shares> <comments>`

## New Component Reference

### Media Manager (`Publishing/Media-Manager/media_manager.py`)
Handles media upload, validation, and organization for all platforms.
- Uploads to WoopSocial media library (direct for <5MB, chunked for >5MB)
- Validates size, format, aspect ratio per platform constraints
- Caches locally for reuse and organizes by platform/date
- CLI: `python Publishing/Media-Manager/media_manager.py --upload <file> --platform <platform>`
- CLI: `python Publishing/Media-Manager/media_manager.py --stats`
- CLI: `python Publishing/Media-Manager/media_manager.py --list`

### Hashtag Generator (`Publishing/Hashtag-Generator/hashtag_generator.py`)
Generates optimized hashtag sets per platform, topic, and audience.
- Curated tag pools organized by topic and competition tier (high/medium/low)
- Mixes 30% high-competition, 40% medium, 30% low for balanced reach
- Tracks historical hashtag performance for self-optimization
- CLI: `python Publishing/Hashtag-Generator/hashtag_generator.py "anxiety relief" --platform instagram --count 30 --text`

### Analytics Collector (`Businesses/DPB/Publishing/Analytics-Collector/analytics_collector.py`)
Automated ingestion and query engine for publishing performance data.
- Ingests from publishing-bridge JSONL logs, decision-gate logs, executor logs
- Provides daily, weekly, and 30-day rollups per platform
- Per-platform stats with success rates and last-activity tracking
- CSV/JSON export for reporting
- CLI: `python Businesses/DPB/Publishing/Analytics-Collector/analytics_collector.py --summary`
- CLI: `python Businesses/DPB/Publishing/Analytics-Collector/analytics_collector.py --by-platform`

### Learning Loop (`Publishing/Learning-Loop/learning_loop.py`)
Continuous improvement engine that turns post-performance data into recommendations.
- Best publish time detection per platform
- Top-performing CTA, hashtag, and content-type analysis
- Optimal caption length suggestions
- Weekly improvement report with trend direction (improving/declining/stable)
- CLI: `python Publishing/Learning-Loop/learning_loop.py --recommend`
- CLI: `python Publishing/Learning-Loop/learning_loop.py --weekly`

### UTM/Link Manager (`Publishing/UTM-Link-Manager/utm_link_manager.py`)
Campaign tracking link builder and registry.
- Builds UTM-tagged URLs with validated parameters
- Predefined campaign templates (product_launch, social_post, email, blog, ad, affiliate)
- Auto-resolves utm_source from platform name
- Link registry for deduplication and auditing
- CLI: `python Publishing/UTM-Link-Manager/utm_link_manager.py https://bluestudios.com/guide --platform tiktok --campaign "anxiety-tips"`
