# 📦 Publishing Agent

> **Purpose:** Platform-ready content publishing — dispatch, schedule, dedup, and monitor.
> **Owner:** Infrastructure-Agent

---

## Overview

The Publishing Agent is the delivery component of the 5-agent shared architecture. It consumes platform bundles (from Content Agent) and media IDs (from Media Agent), then routes content to the correct publisher — WoopSocial API for visual platforms, Playwright browser automation for text platforms, or direct API stubs for platforms pending implementation.

## Directory Structure

```
Agents/Publishing-Agent/
├── agent.py                     # CLI entry point
├── role.md                      # Domain boundaries
├── goals.md                     # Objectives and KPIs
├── memory.md                    # Persistent context
├── tools.md                     # Declared tools
├── workflows.md                 # Standard workflows
├── config.json                  # Agent configuration
├── requirements.txt             # Python dependencies
├── README.md                    # This file
├── modules/
│   ├── __init__.py
│   ├── dispatcher.py            # Route to correct publisher
│   ├── scheduler.py             # Schedule management
│   ├── dedup_engine.py          # Centralized dedup
│   ├── cycle_manager.py         # 4-cycle orchestration
│   └── publishers/
│       ├── __init__.py
│       ├── woopsocial.py        # API-based (TikTok, Insta, Pinterest)
│       ├── browser_reddit.py    # Browser (Reddit)
│       ├── browser_bluesky.py   # Browser (Bluesky)
│       ├── browser_quora.py     # Browser (Quora)
│       ├── medium_api.py        # Stub
│       ├── youtube_api.py       # Stub
│       └── twitter_api.py       # Stub
├── state/                       # Publishing state files
│   └── .gitkeep
└── schemas/                     # JSON schemas
    ├── publish_request.json
    ├── publish_result.json
    └── cycle_config.json
```

## CLI Usage

```bash
# Execute a publishing cycle (used by orchestrator)
python Agents/Publishing-Agent/agent.py \
  --action cycle \
  --cycle 1 \
  --day 13

# Publish a single bundle
python Agents/Publishing-Agent/agent.py \
  --action publish \
  --bundle Queue/DAY-013-2026-06-25/bundles/platform-bundle-tiktok.json \
  --media-ids Queue/DAY-013-2026-06-25/media-ids.json

# Check publishing status
python Agents/Publishing-Agent/agent.py \
  --action status \
  --day 13

# Dry-run: validate bundles without posting
python Agents/Publishing-Agent/agent.py \
  --action cycle \
  --cycle 1 \
  --day 13 \
  --dry-run
```

## Dependencies

```
playwright>=1.50.0
python-dotenv>=1.0.0
requests>=2.32.0
```

## Integration

| Endpoint | Type | Description |
|----------|------|-------------|
| `Queue/<day>/bundles/` | Input | PlatformPackage bundles from Content Agent |
| `Queue/<day>/media-ids.json` | Input | Media IDs from Media Agent |
| `state/publish-log.jsonl` | Output | Publish result log |
| `state/cycles.jsonl` | Output | Cycle completion tracking |
| `Analytics/posting-logs/` | Mirror | Secondary publish log for Analytics Agent |
