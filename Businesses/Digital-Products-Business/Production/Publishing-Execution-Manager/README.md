# Publishing Execution System

> **Purpose:** Layered control plane for multi-platform content publishing.
> **Owner:** Content Factory / Publishing
> **Status:** Part 10 — Complete

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                       CLI (cli.py)                               │
│   publish | batch | schedule | schedule-list | schedule-ready   │
│   schedule-cycle | history | stats | export                     │
└─────────────────────────┬───────────────────────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│               Publishing Scheduler (publishing_scheduler.py)     │
│  Time-based queuing  │  4-cycle daily schedule  │  Retry       │
│  Platform cooldowns  │  Priority ordering       │  History     │
└─────────────────────────┬───────────────────────────────────────┘
                          │ get_ready_jobs()
┌─────────────────────────▼───────────────────────────────────────┐
│               Publishing Executor (publishing_executor.py)       │
│  Batch submission  │  Concurrent publishing  │  Webhooks       │
│  Queue persistence │  Platform rate-limiting  │  Archiving     │
└─────────────────────────┬───────────────────────────────────────┘
                          │ publish()
              ┌───────────┴───────────┐
              │                       │
┌─────────────▼──────────┐  ┌────────▼──────────────┐
│    PublishingBridge     │  │   WoopSocial MCP      │
│  (Content Factory)      │  │   (woopsocial API)    │
│  ─ Media upload         │  │  ─ TikTok             │
│  ─ Post creation        │  │  ─ Instagram          │
│  ─ Platform payloads    │  │  ─ Pinterest          │
└─────────────────────────┘  └───────────────────────┘
                          │
┌─────────────────────────▼───────────────────────────────────────┐
│               Publishing Log (publishing_log.py)                 │
│  JSONL event log  │  Error categorisation  │  Daily stats      │
│  Analytics export │  History querying      │                    │
└─────────────────────────────────────────────────────────────────┘
```

## Component Overview

| Component | File | Responsibility |
|-----------|------|----------------|
| Executor | `publishing_executor.py` | Batch publishing, concurrent execution, queue persistence, webhooks |
| Scheduler | `publishing_scheduler.py` | Time-based scheduling, 4-cycle daily schedule, retry, platform cooldowns |
| Log | `publishing_log.py` | JSONL event log, error categorisation, daily stats, analytics export |
| CLI | `cli.py` | Unified command-line interface |

## Usage

### Single Publish

```bash
python cli.py publish \
    --video renders/video.mp4 \
    --platform tiktok \
    --caption "Regulate your nervous system in 60 seconds"
```

### Batch Publish

```bash
python cli.py batch \
    --videos "vid1.mp4,vid2.mp4" \
    --platforms "tiktok,instagram,pinterest"
```

### Schedule for Later

```bash
# Schedule a single publish
python cli.py schedule \
    --video renders/video.mp4 \
    --platform tiktok \
    --at "2026-07-07T14:00:00Z" \
    --label "daily-tiktok"

# List upcoming
python cli.py schedule-list

# Execute ready jobs
python cli.py schedule-ready --execute
```

### 4-Cycle Publishing

```bash
# Schedule all platforms for cycle #1 (12:00 Midday Visuals)
python cli.py schedule-cycle 1 \
    --tiktok-video tiktok-vid.mp4 \
    --pinterest-video pin-vid.mp4 \
    --caption "Regulate your nervous system"
```

The 4 daily cycles are:

| Cycle | Time | Name | Platforms |
|-------|------|------|-----------|
| 1 | 12:00 | Midday Visuals | TikTok, Pinterest |
| 2 | 15:00 | Afternoon Engagement | Instagram |
| 3 | 18:00 | Evening Discussion | Instagram, TikTok |
| 4 | 21:00 | Night Publishing | Pinterest |

### History and Stats

```bash
# View recent publishes
python cli.py history --days 7

# Aggregated statistics
python cli.py stats --days 7

# Export to Analytics/ directory
python cli.py export
```

### Programmatic Usage

```python
from publishing_executor import PublishingExecutor

executor = PublishingExecutor()
result = executor.submit_and_publish(
    jobs=[
        {"video_path": "renders/video.mp4",
         "content": {"caption": "Nervous system regulation", "hashtags": ["anxietyrelief"]},
         "platform": "tiktok"},
        {"video_path": "renders/video.mp4",
         "content": {"caption": "Nervous system regulation", "hashtags": ["anxietyrelief"]},
         "platform": "instagram"},
    ],
    webhook_url="https://hooks.example.com/publish-complete",
)
print(f"Published: {result['published']}/{result['total']}")

# With scheduler
from publishing_scheduler import PublishingScheduler

scheduler = PublishingScheduler()
scheduler.schedule_12slot(
    platform_packages={
        "tiktok": {"video_path": "renders/video.mp4", "content": {"caption": "..."}},
        "instagram": {"video_path": "renders/video.mp4", "content": {"caption": "..."}},
    },
    cycle=1,  # 12:00 Midday Visuals
)

# With logging
from publishing_log import PublishingLog

log = PublishingLog()
log.log_publish(
    batch_id="batch_001",
    platform="tiktok",
    success=True,
    post_id="123456789",
)
stats = log.get_stats(days=7)
```

## Platform Configuration

| Platform | Account | Post Type | File Size Limit | Cooldown |
|----------|---------|-----------|----------------|----------|
| TikTok | thecalmmindz | VIDEO | 500 MB | 60s |
| Instagram | dcalmmind | REEL | 250 MB | 60s |
| Pinterest | thecalmmindz | PIN | 100 MB | 30s |

## Data Storage

| Path | Content |
|------|---------|
| `output/publishing/queue.json` | Live publishing queue |
| `output/publishing/batches/` | Archived batch records |
| `output/publishing/schedule.json` | Scheduled publishes |
| `output/publishing/history.jsonl` | Schedule history |
| `output/publishing/logs/publishes.jsonl` | Publish event log |
| `output/publishing/logs/errors.jsonl` | Error event log |
| `output/publishing/logs/daily/YYYY-MM-DD.json` | Daily aggregations |
| `Analytics/revenue/publishing-stats.json` | Analytics export |

## Integration

- **Input:** Video files from the Content Factory render pipeline (Part 8/9)
- **Output:** Published posts on TikTok, Instagram, Pinterest via WoopSocial
- **Analytics:** Stats exported to `Analytics/revenue/publishing-stats.json`
- **Upstream:** PublishingBridge (`Content-Factory/publishing_bridge.py`) handles all WoopSocial API transport

## Error Categories

| Category | Severity | Recovery |
|----------|----------|----------|
| `api_error` | High | Check WoopSocial API key validity |
| `upload_failed` | High | Verify file exists and check platform size limits |
| `validation_failed` | High | Check post payload for invalid fields |
| `authentication_failed` | Critical | Re-authenticate WoopSocial account via OAuth |
| `rate_limited` | Medium | Respect platform cooldowns before retry |
| `platform_error` | Medium | Platform temporarily unavailable — retry with backoff |
| `account_disconnected` | Critical | Re-connect the social account in WoopSocial |
| `timeout` | Medium | Upload/API timed out — retry with longer timeout |
