# Implementation Blueprint — 5-Agent Shared Architecture

> **Purpose:** Complete, actionable build plan for the 5-agent shared architecture (Research → Content → Media → Publishing → Analytics).
> **Owner:** Lead Systems Engineer
> **Status:** Approved — Ready for Sprint 1
> **Version:** 1.0.0

---

## Table of Contents

1. [Directory Structure](#1-directory-structure)
2. [Agent Responsibilities](#2-agent-responsibilities)
3. [JSON Contracts Between Agents](#3-json-contracts-between-agents)
4. [Orchestrator Design](#4-orchestrator-design)
5. [Failure Handling](#5-failure-handling)
6. [Retry Logic](#6-retry-logic)
7. [Analytics Feedback Loop](#7-analytics-feedback-loop)
8. [Content Generation Flow](#8-content-generation-flow)
9. [Publishing Flow](#9-publishing-flow)
10. [Daily Execution Schedule](#10-daily-execution-schedule)

---

## 1. Directory Structure

```
Business-OS/
├── Agents/
│   ├── Research-Agent/
│   │   ├── agent.py              # CLI entry point
│   │   ├── role.md               # Agent identity
│   │   ├── goals.md              # Objectives and KPIs
│   │   ├── memory.md             # Persistent context
│   │   ├── tools.md              # Available tools
│   │   ├── workflows.md          # SOPs
│   │   ├── requirements.txt      # Dependencies
│   │   ├── README.md             # Usage
│   │   ├── modules/
│   │   │   ├── platform_research.py    # Platform-specific research configs
│   │   │   ├── audience_segments.py    # Audience analysis engine
│   │   │   ├── competitor_tracker.py   # Competitor monitoring
│   │   │   ├── keyword_discovery.py    # Keyword and trend discovery
│   │   │   └── evidence_store.py       # Research evidence storage
│   │   └── schemas/
│   │       ├── research_request.json
│   │       ├── research_report.json
│   │       └── audience_profile.json
│   │
│   ├── Content-Agent/
│   │   ├── agent.py              # CLI entry point (extend existing)
│   │   ├── role.md               # Update existing
│   │   ├── goals.md              # Update existing
│   │   ├── memory.md             # Update existing
│   │   ├── tools.md              # Update existing
│   │   ├── workflows.md          # Update existing
│   │   ├── requirements.txt      # Update existing
│   │   ├── README.md             # Update existing
│   │   ├── platform_prompts/     # NEW — platform-specific prompt files
│   │   │   ├── tiktok.md
│   │   │   ├── instagram.md
│   │   │   ├── pinterest.md
│   │   │   ├── reddit.md
│   │   │   ├── quora.md
│   │   │   ├── medium.md
│   │   │   ├── bluesky.md
│   │   │   ├── youtube.md
│   │   │   └── twitter.md
│   │   ├── modules/              # NEW — content generation modules
│   │   │   ├── generator.py           # Core generation engine
│   │   │   ├── metadata_reader.py     # Reads content-metadata.json
│   │   │   ├── strategy_builder.py    # Builds strategy from metadata + research
│   │   │   ├── prompt_assembler.py    # Assembles platform-specific prompts
│   │   │   └── output_validator.py    # Validates output against schema
│   │   └── schemas/
│   │       ├── content_request.json
│   │       ├── master_content.json    # MasterContent schema
│   │       └── platform_bundle.json   # SerializedPlatformPackage schema
│   │
│   ├── Media-Agent/              # NEW
│   │   ├── agent.py              # CLI entry point
│   │   ├── role.md
│   │   ├── goals.md
│   │   ├── memory.md
│   │   ├── tools.md
│   │   ├── workflows.md
│   │   ├── requirements.txt
│   │   ├── README.md
│   │   ├── modules/
│   │   │   ├── media_planner.py        # Asset planning from content
│   │   │   ├── generator.py            # KIE AI dispatch engine
│   │   │   ├── size_specs.py           # Platform-specific dimensions
│   │   │   ├── uploader.py             # WoopSocial media upload
│   │   │   └── fallback_manager.py     # Fallback media management
│   │   └── schemas/
│   │       ├── media_request.json
│   │       ├── media_asset.json
│   │       └── upload_result.json
│   │
│   ├── Publishing-Agent/         # NEW
│   │   ├── agent.py              # CLI entry point
│   │   ├── role.md
│   │   ├── goals.md
│   │   ├── memory.md
│   │   ├── tools.md
│   │   ├── workflows.md
│   │   ├── requirements.txt
│   │   ├── README.md
│   │   ├── modules/
│   │   │   ├── dispatcher.py          # Route to correct publisher
│   │   │   ├── publishers/
│   │   │   │   ├── woopsocial.py       # API-based (TikTok, Instagram, Pinterest)
│   │   │   │   ├── browser_reddit.py   # Browser automation (Reddit)
│   │   │   │   ├── browser_bluesky.py  # Browser automation (Bluesky)
│   │   │   │   ├── browser_quora.py    # Browser automation (Quora)
│   │   │   │   ├── medium_api.py       # Medium API (if available)
│   │   │   │   ├── youtube_api.py      # YouTube Data API
│   │   │   │   └── twitter_api.py      # X/Twitter API
│   │   │   ├── scheduler.py           # Schedule management
│   │   │   ├── dedup_engine.py        # Centralized dedup
│   │   │   └── cycle_manager.py       # 4-cycle orchestration
│   │   ├── state/
│   │   │   ├── cycles.jsonl           # Cycle completion tracking
│   │   │   ├── publish-log.jsonl       # Dedup tracking
│   │   │   ├── bluesky_state.json
│   │   │   └── quora_state.json
│   │   └── schemas/
│   │       ├── publish_request.json
│   │       ├── publish_result.json
│   │       └── cycle_config.json
│   │
│   └── Analytics-Agent/          # NEW
│       ├── agent.py              # CLI entry point
│       ├── role.md
│       ├── goals.md
│       ├── memory.md
│       ├── tools.md
│       ├── workflows.md
│       ├── requirements.txt
│       ├── README.md
│       ├── modules/
│       │   ├── performance_tracker.py  # Per-platform metrics
│       │   ├── content_scorer.py       # Content performance scoring
│       │   ├── insight_generator.py    # Actionable insights
│       │   ├── feedback_loop.py        # Feed back into Content Agent
│       │   └── dashboard_builder.py    # Dashboard data generation
│       └── schemas/
│           ├── analytics_request.json
│           ├── platform_metrics.json
│           ├── content_score.json
│           └── feedback_report.json
│
├── Engine/                       # NEW — orchestration engine
│   ├── orchestrator.py           # Main daily pipeline orchestrator
│   ├── pipeline.py               # Pipeline execution engine
│   ├── state_manager.py          # Shared state management
│   ├── error_handler.py          # Centralized error handling
│   ├── retry_engine.py           # Retry logic with backoff
│   └── config.py                 # Global configuration
│
└── Scripts/
    └── posting/                  # Migrate into Publishing-Agent gradually
        ├── daily_poster.py       # Phase out in Sprint 2
        ├── woopsocial_post.py    # Phase out in Sprint 2
        └── publishing_orchestrator.py  # Phase out in Sprint 2
```

---

## 2. Agent Responsibilities

### 2.1 Research Agent

**Mission:** Discover what to say. Identify trends, keywords, audience questions, competitor moves, and evidence-backed angles.

| Responsibility | Input | Output | Storage | Trigger | Consumer |
|---|---|---|---|---|---|
| Trend discovery | Platform keywords | Trending topics list | `Research/data/trends/` | Daily cron (06:00) | Content Agent |
| Audience analysis | Platform + topic | Audience profile | `Research/data/audiences/` | Weekly (Monday) | Content Agent |
| Keyword research | Topic + industry | Keyword clusters | `Research/data/keywords/` | On demand | Content Agent, Analytics |
| Competitor monitoring | Competitor URLs | Competitor moves | `Research/data/competitors/` | Weekly (Wednesday) | Content Agent |
| Evidence collection | Topic + question | Evidence snippets | `Research/data/evidence/` | On demand | Content Agent |
| Pain point discovery | Platform + audience | Pain point map | `Research/data/pains/` | Weekly (Friday) | Content Agent |

**Key Design Decisions:**

- Research Agent produces **reference data only** — it does NOT generate content
- All research outputs are JSON with standardized schemas
- Research is cached with TTL — same research question within 7 days returns cached result
- Platform-specific research configs define search keywords, sources, and filter criteria per platform

**CLI Interface:**

```bash
python Agents/Research-Agent/agent.py \
  --action research \
  --topic "anxiety relief" \
  --platform tiktok \
  --output research/data/trends/tiktok-anxiety-2026-06-25.json

python Agents/Research-Agent/agent.py \
  --action audience \
  --platform instagram \
  --topic "nervous system regulation" \
  --output research/data/audiences/instagram-nervous-system.json

python Agents/Research-Agent/agent.py \
  --action pain-points \
  --platform reddit \
  --topic "anxiety" \
  --output research/data/pains/reddit-anxiety-2026-06-25.json
```

**Platform-Specific Research Approach:**

| Platform | Research Method | Key Sources | Frequency |
|---|---|---|---|
| TikTok | Hashtag trending analysis, sound/viral pattern tracking | TikTok Creative Center, Trend discovery | Daily |
| Instagram | Hashtag density, Reel engagement patterns, story polls | Instagram Insights, Hashtag analysis | Daily |
| Pinterest | Search volume trends, seasonal pin patterns, board analysis | Pinterest Trends, Keyword Tool | Weekly |
| Reddit | Subreddit sentiment, question frequency, pain point mining | Reddit search, Subreddit analysis | Daily |
| Quora | Question volume, answer engagement, topic clustering | Quora topic pages, answer analysis | Weekly |
| Medium | Publication topics, read-time patterns, tag performance | Medium tags, publication analysis | Weekly |
| Bluesky | Feed trends, starter pack analysis, network engagement | Bluesky firehose, feed discovery | Daily |
| YouTube | Search volume, CTR patterns, topic saturation, comment mining | YouTube Search, TubeBuddy | Weekly |
| X/Twitter | Topic velocity, conversation volume, influencer patterns | X API trends, list monitoring | Daily |

### 2.2 Content Agent

**Mission:** Generate the right content for the right platform from research evidence.

| Responsibility | Input | Output | Storage | Trigger | Consumer |
|---|---|---|---|---|---|
| Strategy assembly | Research report + metadata + platform config | Content strategy | `Queue/<day>/content-strategy.json` | Daily (07:00) | Content Agent |
| Master content generation | Strategy + topic + product | MasterContent | `Queue/<day>/master-content.json` | Strategy ready | Media Agent |
| Platform bundle creation | MasterContent + platform config | PlatformPackage[] | `Queue/<day>/bundles/` | Master content ready | Publishing Agent |
| Metadata integration | content-metadata.json | Strategy-aware prompts | In-memory during generation | Generation start | Content Agent |

**Key Design Decisions:**

- **Single source of truth**: MasterContent is generated ONCE per topic. Platform packages are **derived** from it.
- **Strategy awareness**: The agent reads `content-metadata.json` to get goal, pain, desired_outcome, objection, category — then tailors output
- **Platform prompts as files**: Each platform has a standalone `.md` prompt file in `platform_prompts/` — not embedded in code
- **Output validation**: Every generated piece is validated against its platform schema before being saved
- **Exactly 4 deliverables:**
  1. `master-content.json` — Single source of truth per topic
  2. `platform-bundle-{platform}.json` — Derived per-platform package
  3. `media-requests.json` — Asset specifications for Media Agent
  4. `publish-instructions.json` — Configuration for Publishing Agent

**How Platform Prompts Differ Structurally:**

```python
# Core architecture — prompt_assembler.py

def assemble_prompt(platform: str, research: ResearchReport, strategy: ContentStrategy) -> str:
    """
    Assembles a complete prompt from:
    1. Base system prompt (shared)
    2. Platform prompt file (platform-specific template)
    3. Research context (from Research Agent)
    4. Strategy context (from content-metadata.json)
    5. Product context (from Product Agent)
    """
    base_system = "You are a world-class content marketer specializing in {platform} content."
    platform_template = read_platform_prompt(platform)
    strategy_context = format_strategy_context(strategy)
    research_context = format_research_context(research, platform)
    product_context = format_product_context()

    return f"""
{base_system}

{platform_template}

--- STRATEGIC CONTEXT ---
Goal: {strategy.goal}
Pain: {strategy.pain}
Desired Outcome: {strategy.desired_outcome}
Objection: {strategy.objection}
Category: {strategy.category}

--- RESEARCH CONTEXT ---
Trending Keywords: {research.keywords}
Audience Pain Points: {research.pain_points}
Competitor Angles: {research.competitor_angles}
Evidence: {research.evidence}

--- PRODUCT CONTEXT ---
Product: {product_context}

Generate {platform} content following the platform template above.
"""
```

**Extended CLI:**

```bash
python Agents/Content-Agent/agent.py \
  --product "The Calm Mind Blueprint" \
  --platform all \
  --topic "Values Clarification" \
  --count 3 \
  --strategy-file Queue/DAY-013-2026-06-25/content-metadata.json \
  --research-dir Research/data/ \
  --output Queue/DAY-013-2026-06-25/
```

### 2.3 Media Agent

**Mission:** Ensure every post has the media it needs — generated, sourced, or fallback.

| Responsibility | Input | Output | Storage | Trigger | Consumer |
|---|---|---|---|---|---|
| Media planning | MasterContent + platform config | Media asset plan | `Queue/<day>/media-plan.json` | Content ready | Media Agent |
| Media generation | Media asset prompts | Generated images/videos | `Media/` library | Plan ready | Media Agent |
| Media upload | Generated files → WoopSocial | Uploaded media IDs | `Queue/<day>/media-ids.json` | Generation complete | Publishing Agent |
| Fallback assignment | No generation possible | Fallback media IDs | `Queue/<day>/media-ids.json` | Generation failed | Publishing Agent |
| Dimension validation | Media asset specs | Validated dimensions | In-memory | Before upload | Media Agent |

**Key Design Decisions:**

- **Does NOT generate media from scratch** — produces structured prompts for KIE-AI (Flux, Veo3, Kling, etc.)
- **Platform-specific size specs** are data, not code — defined in `size_specs.py` as a lookup table
- **Fallback chain**: Try AI generation → Try templated design → Use generic fallback → Skip platform
- **Instagram is mandatory**: If no media, Instagram post is skipped with clear warning
- **Media cache**: Generated media is cached by hash to avoid regenerating identical assets

**Platform Size Specifications:**

```python
# media_agent/modules/size_specs.py

PLATFORM_DIMENSIONS = {
    "tiktok": {
        "aspect_ratio": "9:16",
        "recommended": (1080, 1920),
        "minimum": (540, 960),
        "type": "video",
        "max_duration_s": 180,
    },
    "instagram_post": {
        "aspect_ratio": "1:1",
        "recommended": (1080, 1080),
        "minimum": (320, 320),
        "type": "image",
    },
    "instagram_story": {
        "aspect_ratio": "9:16",
        "recommended": (1080, 1920),
        "minimum": (540, 960),
        "type": "image_or_video",
        "max_duration_s": 15,
    },
    "instagram_reel": {
        "aspect_ratio": "9:16",
        "recommended": (1080, 1920),
        "minimum": (540, 960),
        "type": "video",
        "max_duration_s": 90,
    },
    "pinterest": {
        "aspect_ratio": "2:3",
        "recommended": (1000, 1500),
        "minimum": (600, 900),
        "type": "image",
    },
    "youtube_thumbnail": {
        "aspect_ratio": "16:9",
        "recommended": (1280, 720),
        "minimum": (640, 480),
        "type": "image",
    },
    "youtube_short": {
        "aspect_ratio": "9:16",
        "recommended": (1080, 1920),
        "minimum": (540, 960),
        "type": "video",
        "max_duration_s": 60,
    },
    "youtube_longform": {
        "aspect_ratio": "16:9",
        "recommended": (1920, 1080),
        "minimum": (1280, 720),
        "type": "video",
    },
    "twitter_image": {
        "aspect_ratio": "16:9",
        "recommended": (1200, 675),
        "minimum": (600, 338),
        "type": "image",
    },
    "bluesky_image": {
        "aspect_ratio": "3:2",
        "recommended": (1200, 800),
        "minimum": (600, 400),
        "type": "image",
    },
}
```

**CLI Interface:**

```bash
python Agents/Media-Agent/agent.py \
  --action plan \
  --master-content Queue/DAY-013-2026-06-25/master-content.json \
  --output Queue/DAY-013-2026-06-25/media-plan.json

python Agents/Media-Agent/agent.py \
  --action generate \
  --media-plan Queue/DAY-013-2026-06-25/media-plan.json \
  --output-dir Queue/DAY-013-2026-06-25/media/

python Agents/Media-Agent/agent.py \
  --action upload \
  --media-dir Queue/DAY-013-2026-06-25/media/ \
  --output Queue/DAY-013-2026-06-25/media-ids.json
```

### 2.4 Publishing Agent

**Mission:** Get content to the right platform at the right time through the right channel.

| Responsibility | Input | Output | Storage | Trigger | Consumer |
|---|---|---|---|---|---|
| Dispatch decision | PlatformPackage + Media IDs | Publisher selection | In-memory | Bundle ready | Publishing Agent |
| API-based posting | Content + Media IDs (TikTok, Insta, Pinterest) | Publish result | `publish-log.jsonl` | Dispatch decision | Analytics Agent |
| Browser automation posting | Content (Reddit, Bluesky, Quora) | Publish result | `publish-log.jsonl` | Dispatch decision | Analytics Agent |
| API posting (Medium, YouTube, X) | Content + Media IDs | Publish result | `publish-log.jsonl` | Dispatch decision | Analytics Agent |
| Cycle management | 4-cycle schedule | Cycle completion | `cycles.jsonl` | Daily cron | Publishing Agent |
| Dedup checking | Platform + day + file | Allow/skip decision | In-memory | Before each post | Publishing Agent |
| Scheduler | Schedule config | Scheduled posts | Platform scheduler | Cycle start | Platform |

**Key Design Decisions:**

- **Clean separation** between API-based (reliable, fast) and browser-based (fragile, slow) publishing
- **No temp-script pattern** — browser automation uses direct Playwright calls via a dedicated module
- **Dedup is pre-flight**, not post-hoc — checked before any post action
- **Each publisher is a standalone module** with its own failure handling
- **Publishing state is file-based** for auditability (`cycles.jsonl`, `publish-log.jsonl`)
- **Medium, YouTube, X have no implementation yet** — the agent detects this and reports "not implemented"

**Publisher Dispatch Logic:**

```python
# publishing_agent/modules/dispatcher.py

def dispatch(bundle: PlatformPackage, media_ids: list[str]) -> PublishResult:
    platform = bundle.platform

    if platform in WOOPSOCIAL_PLATFORMS:
        return dispatch_woopsocial(platform, bundle, media_ids)

    elif platform in BROWSER_PLATFORMS:
        return dispatch_browser(platform, bundle)

    elif platform in API_PLATFORMS:
        return dispatch_api(platform, bundle, media_ids)

    else:
        return PublishResult(
            platform=platform,
            status="failed",
            error=f"No publisher configured for platform: {platform}"
        )


WOOPSOCIAL_PLATFORMS = {"tiktok", "instagram", "instagram_story", "pinterest"}
BROWSER_PLATFORMS = {"reddit", "bluesky", "quora"}
API_PLATFORMS = {"medium", "youtube", "x_twitter"}  # NOT YET IMPLEMENTED
```

**CLI Interface:**

```bash
python Agents/Publishing-Agent/agent.py \
  --action publish \
  --bundle Queue/DAY-013-2026-06-25/bundles/platform-bundle-tiktok.json \
  --media-ids Queue/DAY-013-2026-06-25/media-ids.json

python Agents/Publishing-Agent/agent.py \
  --action cycle \
  --cycle 1 \
  --day 13

python Agents/Publishing-Agent/agent.py \
  --action status \
  --day 13
```

### 2.5 Analytics Agent

**Mission:** Measure everything, surface insights, close the feedback loop.

| Responsibility | Input | Output | Storage | Trigger | Consumer |
|---|---|---|---|---|---|
| Performance tracking | Publish log + platform data | Per-platform metrics | `Analytics/per-platform/` | Daily (23:00) | Dashboard |
| Content scoring | Content + performance | Content scores | `Analytics/scores/` | Weekly (Sunday) | Content Agent |
| Insight generation | Metrics + trends | Actionable insights | `Analytics/insights/` | Weekly (Sunday) | Content Agent |
| Feedback report | All analytics data | Feedack to Content Agent | `Analytics/feedback/` | Weekly (Monday) | Content Agent |
| Dashboard data | All analytics data | Dashboard JSON | `Dashboard/data/` | Daily (00:00) | Dashboard |

**Key Design Decisions:**

- **Analytics is the final agent in the pipeline** — it closes the loop by feeding back into Research and Content
- **Platform metrics are normalized** — each platform has the same metric schema, even if the data source differs
- **Insights must be actionable** — "Post at 3pm performs better" not "engagement was 4.2%"
- **Feedback loop is weekly** — not real-time. Real-time would create thrash. Weekly allows pattern emergence.
- **Analytics is entirely backend** — no CLI for normal operation. It runs as the last step of the daily cycle.

**Platform Metrics Schema (Normalized):**

```json
{
  "platform": "tiktok",
  "date": "2026-06-25",
  "posts": 3,
  "metrics": {
    "impressions": 124000,
    "reach": 89000,
    "engagement_rate": 0.042,
    "likes": 5200,
    "comments": 340,
    "shares": 890,
    "saves": 1200,
    "click_through_rate": 0.018
  },
  "content_scores": [
    {
      "post_id": "tiktok-purpose-1",
      "hook_retention": 0.68,
      "completion_rate": 0.31,
      "engagement_score": 0.74,
      "conversion": 0.002
    }
  ],
  "insights": [
    "Educational content outperforms discovery content by 2.3x on completion rate",
    "Values Clarification hooks have highest retention (68%)",
    "Posting at 12:00 shows 1.4x higher engagement than other slots"
  ]
}
```

---

## 3. JSON Contracts Between Agents

### 3.1 Contract Map

```
Research Agent ──research_report──▶ Content Agent
                      │
                      │ research_report
                      ▼
                 Content Agent ──master_content────▶ Media Agent
                      │              │
                      │              ├──media_requests──▶ Media Agent
                      │              │
                      │              └──media_upload_ids─▶ Publishing Agent
                      │
                      │ platform_bundle
                      ▼
                 Publishing Agent ──publish_result──▶ Analytics Agent
                                                           │
                                                           │ feedback_report
                                                           ▼
                                                      Research Agent ◀──┐
                                                      Content Agent ◀───┘
```

### 3.2 Research Report Contract

```json
// Contract: research_report.json
// Producer: Research Agent
// Consumer: Content Agent
// Storage: Research/data/trends/<topic>-<platform>-<date>.json
// Frequency: Daily per active platform

{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": [
    "topic", "platform", "generated_at", "keywords",
    "pain_points", "competitor_angles", "trending_hashtags",
    "audience_signals", "evidence"
  ],
  "properties": {
    "topic": { "type": "string", "description": "Research topic" },
    "platform": { "type": "string", "description": "Target platform" },
    "generated_at": { "type": "string", "format": "date-time" },
    "valid_until": { "type": "string", "format": "date-time", "description": "Cache TTL" },
    "keywords": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["keyword", "volume", "difficulty"],
        "properties": {
          "keyword": { "type": "string" },
          "volume": { "type": "integer" },
          "difficulty": { "type": "number", "minimum": 0, "maximum": 1 },
          "related_terms": { "type": "array", "items": { "type": "string" } }
        }
      }
    },
    "pain_points": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["pain", "frequency", "expression_examples"],
        "properties": {
          "pain": { "type": "string" },
          "frequency": { "type": "number", "minimum": 0, "maximum": 1 },
          "expression_examples": { "type": "array", "items": { "type": "string" } },
          "subreddit_or_source": { "type": "string" }
        }
      }
    },
    "competitor_angles": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["competitor", "angle", "performance_signal"],
        "properties": {
          "competitor": { "type": "string" },
          "angle": { "type": "string" },
          "performance_signal": { "type": "string", "enum": ["high", "medium", "low", "unknown"] },
          "gap": { "type": "string", "description": "What they're NOT covering" }
        }
      }
    },
    "trending_hashtags": {
      "type": "array",
      "items": { "type": "string" },
      "description": "Platform-specific trending hashtags"
    },
    "audience_signals": {
      "type": "object",
      "properties": {
        "active_hours": { "type": "array", "items": { "type": "string" } },
        "content_preferences": { "type": "array", "items": { "type": "string" } },
        "language_tone": { "type": "string" },
        "avg_attention_span_s": { "type": "integer" }
      }
    },
    "evidence": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["claim", "source", "confidence"],
        "properties": {
          "claim": { "type": "string" },
          "source": { "type": "string" },
          "confidence": { "type": "string", "enum": ["high", "medium", "low"] },
          "snippet": { "type": "string" }
        }
      }
    }
  }
}
```

### 3.3 Master Content Contract

```json
// Contract: master_content.json
// Producer: Content Agent
// Consumer: Media Agent (for media requirements), Publishing Agent (via platform bundles)
// Storage: Queue/<day>/master-content.json
// Frequency: Once per topic per day

{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": [
    "topic", "core_message", "target_emotion", "hooks",
    "body_copy", "cta", "content_type", "metadata", "platforms"
  ],
  "properties": {
    "topic": { "type": "string" },
    "core_message": { "type": "string", "description": "Single sentence — the ONE thing to communicate" },
    "target_emotion": { "type": "string", "description": "Emotional target for this content" },
    "content_type": {
      "type": "string",
      "enum": ["educational", "inspirational", "entertaining", "promotional", "trust-building", "storytelling"]
    },
    "metadata": {
      "type": "object",
      "required": ["goal", "pain", "desired_outcome", "objection", "category"],
      "properties": {
        "goal": { "type": "string" },
        "pain": { "type": "string" },
        "desired_outcome": { "type": "string" },
        "objection": { "type": "string" },
        "category": { "type": "string", "enum": ["education", "discovery", "trust", "product"] }
      }
    },
    "hooks": {
      "type": "object",
      "description": "Hook text per platform — keyed by PlatformType",
      "additionalProperties": { "type": "string" }
    },
    "body_copy": {
      "type": "object",
      "description": "Body content per platform — keyed by PlatformType",
      "additionalProperties": { "type": "string" }
    },
    "cta": {
      "type": "object",
      "description": "CTA per platform — keyed by PlatformType",
      "additionalProperties": { "type": "string" }
    },
    "platforms": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["platform", "format", "media_required", "max_length"],
        "properties": {
          "platform": { "type": "string" },
          "format": { "type": "string" },
          "media_required": { "type": "boolean" },
          "max_length": { "type": "integer" }
        }
      }
    },
    "seo": {
      "type": "object",
      "properties": {
        "title": { "type": "string" },
        "keywords": { "type": "array", "items": { "type": "string" } },
        "meta_description": { "type": "string" }
      }
    }
  }
}
```

### 3.4 Platform Bundle Contract

```json
// Contract: platform_bundle.json (SerializedPlatformPackage)
// Producer: Content Agent
// Consumer: Publishing Agent
// Storage: Queue/<day>/bundles/platform-bundle-<platform>.json
// Frequency: One per active platform per day

{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": [
    "platform", "source_topic", "content_type", "hook", "body",
    "cta", "category", "metadata", "media_requirements", "publish_config"
  ],
  "properties": {
    "platform": {
      "type": "string",
      "enum": ["tiktok", "instagram", "instagram_story", "pinterest",
               "reddit", "quora", "medium", "bluesky", "youtube", "x_twitter"]
    },
    "source_topic": { "type": "string" },
    "content_type": { "type": "string" },
    "category": { "type": "string", "enum": ["education", "discovery", "trust", "product"] },
    "hook": { "type": "string" },
    "body": { "type": "string" },
    "cta": { "type": "string" },
    "seo": {
      "type": "object",
      "properties": {
        "title": { "type": "string" },
        "description": { "type": "string" },
        "tags": { "type": "array", "items": { "type": "string" } }
      }
    },
    "metadata": {
      "type": "object",
      "properties": {
        "goal": { "type": "string" },
        "pain": { "type": "string" },
        "desired_outcome": { "type": "string" },
        "objection": { "type": "string" }
      }
    },
    "media_requirements": {
      "type": "object",
      "required": ["media_required", "asset_type", "specs"],
      "properties": {
        "media_required": { "type": "boolean" },
        "asset_type": { "type": "string", "enum": ["image", "video", "none"] },
        "specs": {
          "type": "object",
          "properties": {
            "aspect_ratio": { "type": "string" },
            "dimensions": {
              "type": "object",
              "properties": {
                "width": { "type": "integer" },
                "height": { "type": "integer" }
              }
            },
            "max_duration_s": { "type": "integer" },
            "format": { "type": "string" }
          }
        },
        "prompt": { "type": "string", "description": "AI generation prompt for media" }
      }
    },
    "publish_config": {
      "type": "object",
      "required": ["platform", "publish_now"],
      "properties": {
        "platform": { "type": "string" },
        "publish_now": { "type": "boolean" },
        "schedule_at": { "type": "string", "format": "date-time" },
        "privacy_level": { "type": "string" },
        "allow_comments": { "type": "boolean" },
        "allow_duet": { "type": "boolean" },
        "allow_stitch": { "type": "boolean" },
        "is_brand_content": { "type": "boolean" },
        "auto_add_music": { "type": "boolean" },
        "post_mode": { "type": "string" },
        "social_account_id": { "type": "string" },
        "pinterest_board_id": { "type": "string" },
        "youtube_privacy": { "type": "string" },
        "extra": { "type": "object" }
      }
    }
  }
}
```

### 3.5 Media Request Contract

```json
// Contract: media_request.json
// Producer: Content Agent (via MasterContent media_asset_prompts)
// Consumer: Media Agent
// Storage: Queue/<day>/media-plan.json
// Frequency: Once per content generation cycle

{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["topic", "assets"],
  "properties": {
    "topic": { "type": "string" },
    "assets": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["platform", "asset_type", "purpose", "specs", "prompt"],
        "properties": {
          "platform": { "type": "string" },
          "asset_type": { "type": "string", "enum": ["image", "video", "thumbnail"] },
          "purpose": {
            "type": "string",
            "enum": ["feed_post", "story", "reel", "pin", "thumbnail", "cover"]
          },
          "specs": {
            "type": "object",
            "required": ["width", "height", "aspect_ratio", "format"],
            "properties": {
              "width": { "type": "integer" },
              "height": { "type": "integer" },
              "aspect_ratio": { "type": "string" },
              "format": { "type": "string" },
              "max_size_mb": { "type": "number" }
            }
          },
          "prompt": { "type": "string", "description": "AI image generation prompt" },
          "reference_style": { "type": "string", "description": "Brand style reference" },
          "text_overlay": { "type": "string", "description": "Text to overlay on media" },
          "fallback_allowed": { "type": "boolean", "default": true }
        }
      }
    }
  }
}
```

### 3.6 Media Upload Result Contract

```json
// Contract: upload_result.json / media-ids.json
// Producer: Media Agent (after upload to WoopSocial)
// Consumer: Publishing Agent
// Storage: Queue/<day>/media-ids.json
// Frequency: Once per media generation cycle

{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["topic", "platform_media"],
  "properties": {
    "topic": { "type": "string" },
    "platform_media": {
      "type": "object",
      "description": "Keyed by platform name, value is array of media IDs",
      "additionalProperties": {
        "type": "array",
        "items": {
          "type": "object",
          "required": ["media_id", "status"],
          "properties": {
            "media_id": { "type": "string" },
            "status": { "type": "string", "enum": ["uploaded", "failed", "fallback", "skipped"] },
            "error": { "type": "string" },
            "woopsocial_media_id": { "type": "string" },
            "url": { "type": "string" }
          }
        }
      }
    },
    "fallbacks_used": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "platform": { "type": "string" },
          "fallback_id": { "type": "string" },
          "reason": { "type": "string" }
        }
      }
    }
  }
}
```

### 3.7 Publish Result Contract

```json
// Contract: publish_result.json
// Producer: Publishing Agent
// Consumer: Analytics Agent
// Storage: Analytics/posting-logs/publish-log.jsonl
// Frequency: Once per post attempt

{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": [
    "day", "platform", "file", "status", "timestamp",
    "topic", "category", "technique"
  ],
  "properties": {
    "day": { "type": "integer", "description": "Day number in content cycle" },
    "platform": { "type": "string" },
    "file": { "type": "string", "description": "Source content file path" },
    "status": {
      "type": "string",
      "enum": ["success", "failed", "skipped_dedup", "skipped_no_media", "not_implemented"]
    },
    "timestamp": { "type": "string", "format": "date-time" },
    "topic": { "type": "string" },
    "category": { "type": "string" },
    "technique": { "type": "string" },
    "error": { "type": "string", "description": "Error details if failed" },
    "retry_count": { "type": "integer", "default": 0 },
    "duration_ms": { "type": "integer" },
    "media_ids": { "type": "array", "items": { "type": "string" } },
    "publish_response": { "type": "object", "description": "Platform-specific response" }
  }
}
```

### 3.8 Feedback Report Contract

```json
// Contract: feedback_report.json
// Producer: Analytics Agent
// Consumer: Content Agent, Research Agent
// Storage: Analytics/feedback/week-<number>.json
// Frequency: Weekly

{
  "$schema": "https://json-schema.org/draft-07/schema#",
  "type": "object",
  "required": ["week", "period", "platform_summaries", "global_insights", "recommendations"],
  "properties": {
    "week": { "type": "integer" },
    "period": {
      "type": "object",
      "properties": {
        "start": { "type": "string", "format": "date" },
        "end": { "type": "string", "format": "date" }
      }
    },
    "platform_summaries": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["platform", "posts", "avg_engagement", "top_content", "recommendations"],
        "properties": {
          "platform": { "type": "string" },
          "posts": { "type": "integer" },
          "avg_engagement": { "type": "number" },
          "top_content": {
            "type": "object",
            "properties": {
              "best_hook_style": { "type": "string" },
              "best_category": { "type": "string" },
              "best_technique": { "type": "string" },
              "best_posting_time": { "type": "string" }
            }
          },
          "recommendations": {
            "type": "array",
            "items": { "type": "string" }
          }
        }
      }
    },
    "global_insights": {
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "insight": { "type": "string" },
          "evidence": { "type": "string" },
          "action": { "type": "string" },
          "impact": { "type": "string", "enum": ["high", "medium", "low"] }
        }
      }
    },
    "recommendations": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["agent", "action", "priority"],
        "properties": {
          "agent": { "type": "string", "enum": ["research", "content", "media", "publishing"] },
          "action": { "type": "string" },
          "priority": { "type": "string", "enum": ["critical", "high", "medium", "low"] },
          "rationale": { "type": "string" }
        }
      }
    }
  }
}
```

---

## 4. Orchestrator Design

### 4.1 Daily Orchestrator

```python
# engine/orchestrator.py

"""
Daily Orchestrator — runs the full content pipeline sequentially.
Each step triggers the next via file-based contracts.

Execution flow:
  1. Research → gather intelligence for today's topics
  2. Content  → generate master content + platform bundles
  3. Media    → plan, generate, and upload media assets
  4. Publish  → dispatch to platforms per schedule
  5. Analytics→ collect results and prepare feedback

Design principles:
  - Each agent runs as an independent subprocess
  - Contracts are file-based (JSON on disk)
  - State is tracked in cycles.jsonl + publish-log.jsonl
  - Failure in one step does NOT block downstream for other items
  - Retry logic is handled per-step, not per-pipeline
"""

import subprocess
import json
import sys
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass
from typing import Optional

from engine.config import (
    AGENT_PATHS, QUEUE_DIR, SCHEDULE, MAX_RETRIES, RETRY_DELAY_S
)
from engine.state_manager import PipelineState, load_state, save_state
from engine.error_handler import PipelineError, handle_step_error
from engine.retry_engine import retry_with_backoff


@dataclass
class PipelineStep:
    name: str
    agent: str
    args: list[str]
    timeout_s: int = 300
    retries: int = 2
    critical: bool = False  # If True, failure stops the entire pipeline


@dataclass
class PipelineResult:
    step: str
    success: bool
    output: Optional[dict] = None
    error: Optional[str] = None
    duration_ms: int = 0
    retry_count: int = 0


class DailyOrchestrator:
    """Orchestrates the daily content pipeline for all agents."""

    def __init__(self, day: int, date_str: str, topics: list[str]):
        self.day = day
        self.date_str = date_str
        self.topics = topics
        self.state = PipelineState(day=day, date=date_str)
        self.results: list[PipelineResult] = []

    def build_pipeline(self) -> list[PipelineStep]:
        """Build the pipeline steps for today."""
        return [
            # Step 1: Research
            PipelineStep(
                name="research",
                agent="Research-Agent",
                args=[
                    "--action", "research",
                    "--topic", self._topic_args(),
                    "--platform", "all",
                    "--output", str(self._research_dir()),
                ],
                timeout_s=600,
                retries=1,
            ),

            # Step 2: Content Generation
            PipelineStep(
                name="content",
                agent="Content-Agent",
                args=[
                    "--platform", "all",
                    "--topic", self._topic_args(),
                    "--strategy-file", str(self._metadata_file()),
                    "--research-dir", str(self._research_dir()),
                    "--output", str(self._queue_dir()),
                    "--count", str(SCHEDULE["posts_per_platform"]),
                ],
                timeout_s=600,
                retries=2,
                critical=True,  # No content = nothing to publish
            ),

            # Step 3: Media Generation
            PipelineStep(
                name="media",
                agent="Media-Agent",
                args=[
                    "--action", "full",  # plan + generate + upload
                    "--master-content", str(self._master_content_file()),
                    "--output", str(self._queue_dir()),
                ],
                timeout_s=1200,  # Media generation is slow
                retries=1,
            ),

            # Step 4: Publishing (Cycle 1 — Midday Visuals)
            PipelineStep(
                name="publish_cycle_1",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "1",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 5: Publishing (Cycle 2 — Afternoon Engagement)
            PipelineStep(
                name="publish_cycle_2",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "2",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 6: Publishing (Cycle 3 — Evening Discussion)
            PipelineStep(
                name="publish_cycle_3",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "3",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 7: Publishing (Cycle 4 — Night Long-Form)
            PipelineStep(
                name="publish_cycle_4",
                agent="Publishing-Agent",
                args=[
                    "--action", "cycle",
                    "--cycle", "4",
                    "--day", str(self.day),
                ],
                timeout_s=600,
                retries=2,
            ),

            # Step 8: Analytics
            PipelineStep(
                name="analytics",
                agent="Analytics-Agent",
                args=[
                    "--action", "daily",
                    "--day", str(self.day),
                    "--date", self.date_str,
                ],
                timeout_s=300,
                retries=1,
            ),
        ]

    def run(self) -> list[PipelineResult]:
        """Execute the full pipeline sequentially."""
        steps = self.build_pipeline()
        state = load_state(self.day)

        for step in steps:
            # Skip if already completed (resume support)
            if state.is_completed(step.name):
                print(f"[SKIP] {step.name} — already completed")
                continue

            print(f"[START] {step.name} — {', '.join(step.args)}")
            start = datetime.now()

            try:
                result = retry_with_backoff(
                    fn=lambda: self._run_agent(step),
                    retries=step.retries,
                    base_delay_s=RETRY_DELAY_S,
                )
                result.duration_ms = (datetime.now() - start).total_seconds() * 1000
                self.results.append(result)

                if result.success:
                    state.mark_completed(step.name, result.output)
                    print(f"[DONE]  {step.name} — {result.duration_ms:.0f}ms")
                else:
                    state.mark_failed(step.name, result.error)
                    print(f"[FAIL]  {step.name} — {result.error}")

                    if step.critical:
                        raise PipelineError(
                            f"Critical step failed: {step.name}",
                            step=step.name,
                            error=result.error,
                        )

            except Exception as e:
                handle_step_error(step.name, str(e))
                if step.critical:
                    raise
                # Non-critical: log failure and continue

        save_state(state)
        return self.results

    def _run_agent(self, step: PipelineStep) -> PipelineResult:
        """Run a single agent step as a subprocess."""
        agent_py = AGENT_PATHS[step.agent]
        try:
            result = subprocess.run(
                [sys.executable, agent_py, *step.args],
                capture_output=True,
                text=True,
                timeout=step.timeout_s,
            )
            if result.returncode == 0:
                return PipelineResult(
                    step=step.name,
                    success=True,
                    output=json.loads(result.stdout) if result.stdout else None,
                )
            else:
                return PipelineResult(
                    step=step.name,
                    success=False,
                    error=result.stderr[-1000:] if result.stderr else "Unknown error",
                )
        except subprocess.TimeoutExpired:
            return PipelineResult(
                step=step.name,
                success=False,
                error=f"Timed out after {step.timeout_s}s",
            )
        except Exception as e:
            return PipelineResult(
                step=step.name,
                success=False,
                error=str(e),
            )

    def _topic_args(self) -> str:
        return ",".join(self.topics)

    def _research_dir(self) -> Path:
        return QUEUE_DIR / f"DAY-{self.day:03d}-{self.date_str}" / "research"

    def _queue_dir(self) -> Path:
        return QUEUE_DIR / f"DAY-{self.day:03d}-{self.date_str}"

    def _master_content_file(self) -> Path:
        return self._queue_dir() / "master-content.json"

    def _metadata_file(self) -> Path:
        return self._queue_dir() / "content-metadata.json"
```

### 4.2 State Manager

```python
# engine/state_manager.py

"""
Pipeline state manager — tracks which steps have completed for a given day.
Enables resume: if the pipeline crashes mid-day, it picks up where it left off.
"""

import json
from pathlib import Path
from dataclasses import dataclass, field
from typing import Optional

QUEUE_DIR = Path("Queue")
STATE_FILE = QUEUE_DIR / "_pipeline_state.json"


@dataclass
class PipelineState:
    day: int
    date: str
    completed_steps: dict[str, dict] = field(default_factory=dict)
    failed_steps: dict[str, str] = field(default_factory=dict)

    def is_completed(self, step_name: str) -> bool:
        return step_name in self.completed_steps

    def mark_completed(self, step_name: str, output: Optional[dict] = None):
        self.completed_steps[step_name] = output or {}
        self.failed_steps.pop(step_name, None)

    def mark_failed(self, step_name: str, error: str):
        self.failed_steps[step_name] = error

    def is_day_complete(self) -> bool:
        """Check if all non-optional steps are done."""
        required = ["research", "content", "media", "publish_cycle_1",
                     "publish_cycle_2", "publish_cycle_3", "publish_cycle_4"]
        return all(s in self.completed_steps for s in required)


def load_state(day: int) -> PipelineState:
    """Load pipeline state from disk, or return fresh state."""
    if STATE_FILE.exists():
        try:
            data = json.loads(STATE_FILE.read_text())
            if data.get("day") == day:
                return PipelineState(**data)
        except (json.JSONDecodeError, KeyError):
            pass
    return PipelineState(day=day, date="")


def save_state(state: PipelineState):
    """Save pipeline state to disk."""
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps({
        "day": state.day,
        "date": state.date,
        "completed_steps": state.completed_steps,
        "failed_steps": state.failed_steps,
    }, indent=2))
```

### 4.3 Global Configuration

```python
# engine/config.py

"""
Global configuration for the orchestration engine.
All environment-specific values in one place.
"""

from pathlib import Path

# Agent script paths
AGENT_PATHS = {
    "Research-Agent": "Agents/Research-Agent/agent.py",
    "Content-Agent": "Agents/Content-Agent/agent.py",
    "Media-Agent": "Agents/Media-Agent/agent.py",
    "Publishing-Agent": "Agents/Publishing-Agent/agent.py",
    "Analytics-Agent": "Agents/Analytics-Agent/agent.py",
}

BASE_DIR = Path(".")
QUEUE_DIR = BASE_DIR / "Queue"
ANALYTICS_DIR = BASE_DIR / "Analytics"
RESEARCH_DIR = BASE_DIR / "Research"

# Schedule configuration
SCHEDULE = {
    "posts_per_platform": 3,
    "default_post_count": 3,
    "media_timeout_s": 300,
}

# Retry configuration
MAX_RETRIES = 3
RETRY_DELAY_S = 30  # Base delay for exponential backoff

# Platform dispatch map
# Maps platform -> (publisher_type, publisher_module, requires_media, requires_auth)
PLATFORM_DISPATCH = {
    "tiktok":         ("api", "woopsocial", True, True),
    "instagram":      ("api", "woopsocial", True, True),
    "instagram_story":("api", "woopsocial", True, True),
    "pinterest":      ("api", "woopsocial", True, True),
    "reddit":         ("browser", "browser_reddit", False, True),
    "bluesky":        ("browser", "browser_bluesky", False, True),
    "quora":          ("browser", "browser_quora", False, True),
    "medium":         ("api", None, False, True),         # NOT IMPLEMENTED
    "youtube":        ("api", None, True, True),           # NOT IMPLEMENTED
    "x_twitter":      ("api", None, False, True),          # NOT IMPLEMENTED
}
```

---

## 5. Failure Handling

### 5.1 Failure Taxonomy

| Failure Type | Example | Detection | Handling Strategy |
|---|---|---|---|
| **Missing dependency** | Research data not found | File check before agent run | Skip dependent steps, log warning |
| **Generation failure** | LLM returns invalid JSON | Schema validation | Retry with stricter prompt, fall back to template |
| **Media generation failure** | KIE AI timeout | Timeout/HTTP error | Use fallback media, log warning |
| **API failure** | WoopSocial returns 429 | HTTP status code | Retry with backoff, then skip platform |
| **Auth failure** | Token expired | 401 response | Alert + require re-auth, skip platform |
| **Browser failure** | Playwright selector changed | Element not found | Screenshot + log + retry once, then skip |
| **Validation failure** | TikTok rejects video format | API error | Log format spec, skip platform |
| **Missing media** | Instagram has no media_id | Pre-flight check | Skip platform, log "media required" |
| **Not implemented** | Medium posting called | Platform check | Log "not implemented", move on |
| **Orchestrator crash** | Power loss during cycle | State file incomplete | Resume from last completed step |

### 5.2 Error Handler

```python
# engine/error_handler.py

from enum import Enum
from datetime import datetime
from pathlib import Path

ERROR_LOG = Path("Analytics/errors/error-log.jsonl")


class ErrorSeverity(Enum):
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class PipelineError(Exception):
    """Raised when a critical pipeline step fails."""
    def __init__(self, message: str, step: str, error: str = None):
        super().__init__(message)
        self.step = step
        self.error = error


def handle_step_error(step_name: str, error: str, severity: ErrorSeverity = ErrorSeverity.ERROR):
    """Log an error and determine the appropriate response."""
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "step": step_name,
        "severity": severity.value,
        "error": error,
    }

    # Log to file
    ERROR_LOG.parent.mkdir(parents=True, exist_ok=True)
    with open(ERROR_LOG, "a") as f:
        f.write(json.dumps(entry) + "\n")

    # Console output
    print(f"[{severity.value.upper()}] {step_name}: {error[:200]}")

    # Determine response
    if severity == ErrorSeverity.CRITICAL:
        # Notify human operator
        _notify_operator(entry)
        raise PipelineError(error, step=step_name, error=error)


def _notify_operator(entry: dict):
    """Send notification for critical errors."""
    # Phase 1: Write to Dashboard/errors/
    # Phase 2: Send via Hermes/Telegram
    # Phase 3: Email via Resend
    error_dir = Path("Dashboard/errors")
    error_dir.mkdir(parents=True, exist_ok=True)
    (error_dir / f"critical-{entry['step']}-{entry['timestamp'].replace(':', '-')}.json").write_text(
        json.dumps(entry, indent=2)
    )
```

### 5.3 Per-System Failure Responses

| System | Failure | Response |
|---|---|---|
| **Research Agent** | Search API unavailable | Return cached research (7-day TTL), log warning |
| **Content Agent** | LLM returns invalid schema | Retry with stricter constraints, max 3 attempts |
| **Media Agent** | AI generation fails | Fallback to template/stock media, log details |
| **Publishing Agent** | API rate limit (429) | Exponential backoff, max 3 retries, then skip |
| **Publishing Agent** | Auth expired (401) | Alert operator, skip all posts for that platform |
| **Publishing Agent** | Browser automation fails | Screenshot, log selector state, skip platform |
| **Publishing Agent** | Media required but missing | Skip platform, log "media_required" |
| **Analytics Agent** | Platform API unavailable | Use cached metrics, stale data warning |

---

## 6. Retry Logic

### 6.1 Exponential Backoff

```python
# engine/retry_engine.py

import time
import random
from functools import wraps
from typing import Callable, TypeVar, Any

T = TypeVar("T")


def retry_with_backoff(
    fn: Callable[[], T],
    retries: int = 3,
    base_delay_s: float = 30.0,
    max_delay_s: float = 300.0,
    jitter: bool = True,
) -> T:
    """
    Execute a function with exponential backoff retry.

    Delay pattern: base_delay * (2 ^ attempt) + jitter
    Attempt 0: 30s + jitter
    Attempt 1: 60s + jitter
    Attempt 2: 120s + jitter
    Attempt 3: 240s + jitter (capped at max_delay)

    Returns the function result on success.
    Raises the last exception if all retries exhausted.
    """
    last_exception = None

    for attempt in range(retries + 1):
        try:
            return fn()
        except Exception as e:
            last_exception = e
            if attempt < retries:
                delay = min(base_delay_s * (2 ** attempt), max_delay_s)
                if jitter:
                    delay *= random.uniform(0.8, 1.2)
                print(f"[RETRY] Attempt {attempt + 1}/{retries} failed: {e}")
                print(f"[RETRY] Waiting {delay:.0f}s before retry...")
                time.sleep(delay)
            else:
                print(f"[RETRY] All {retries + 1} attempts exhausted")

    raise last_exception


class RetryableError(Exception):
    """Base exception for retryable operations."""
    pass


class NonRetryableError(Exception):
    """Exception for operations that should NOT be retried."""
    pass


def is_retryable(response_code: int) -> bool:
    """Determine if an HTTP status code warrants a retry."""
    retryable = {429, 500, 502, 503, 504}
    return response_code in retryable


def is_non_retryable(response_code: int) -> bool:
    """Determine if an HTTP status code means 'don't retry'."""
    non_retryable = {400, 401, 403, 404, 422}
    return response_code in non_retryable
```

### 6.2 Platform-Specific Retry Policies

| Platform | Max Retries | Base Delay | Jitter | Notes |
|---|---|---|---|---|
| TikTok (WoopSocial) | 3 | 30s | Yes | 429 rate limits common |
| Instagram (WoopSocial) | 3 | 30s | Yes | Same API gateway |
| Pinterest (WoopSocial) | 3 | 30s | Yes | Same API gateway |
| Reddit (Browser) | 2 | 60s | Yes | Browser more fragile |
| Bluesky (Browser) | 2 | 60s | Yes | Browser more fragile |
| Quora (Browser) | 2 | 60s | Yes | Browser more fragile |
| Medium | N/A | N/A | N/A | Not implemented |
| YouTube | N/A | N/A | N/A | Not implemented |
| X/Twitter | N/A | N/A | N/A | Not implemented |
| AI Generation (KIE) | 2 | 60s | Yes | Generation is slow |

### 6.3 Circuit Breaker Pattern

```python
# engine/circuit_breaker.py

"""
Simple circuit breaker for platform publishing.
Prevents hammering a failing platform with retries.
"""

from enum import Enum
from datetime import datetime, timedelta
from typing import Optional


class CircuitState(Enum):
    CLOSED = "closed"      # Normal operation
    OPEN = "open"          # Failing — skip requests
    HALF_OPEN = "half_open"  # Testing if recovered


class CircuitBreaker:
    """
    Circuit breaker per platform.

    - Starts CLOSED (normal operation)
    - Opens after FAILURE_THRESHOLD consecutive failures
    - Stays OPEN for RECOVERY_TIMEOUT seconds
    - Then transitions to HALF_OPEN
    - One test request determines CLOSED (success) or OPEN (failure again)
    """

    FAILURE_THRESHOLD = 3
    RECOVERY_TIMEOUT_S = 300  # 5 minutes

    def __init__(self, platform: str):
        self.platform = platform
        self.state = CircuitState.CLOSED
        self.failure_count = 0
        self.last_failure_time: Optional[datetime] = None

    def record_success(self):
        self.state = CircuitState.CLOSED
        self.failure_count = 0

    def record_failure(self):
        self.failure_count += 1
        self.last_failure_time = datetime.now()

        if self.failure_count >= self.FAILURE_THRESHOLD:
            self.state = CircuitState.OPEN
            print(f"[CIRCUIT] {self.platform} — OPEN after {self.failure_count} failures")

    def allow_request(self) -> bool:
        if self.state == CircuitState.CLOSED:
            return True

        if self.state == CircuitState.OPEN:
            if self.last_failure_time:
                elapsed = (datetime.now() - self.last_failure_time).total_seconds()
                if elapsed >= self.RECOVERY_TIMEOUT_S:
                    self.state = CircuitState.HALF_OPEN
                    print(f"[CIRCUIT] {self.platform} — HALF_OPEN, testing recovery")
                    return True
            return False

        if self.state == CircuitState.HALF_OPEN:
            return True  # Allow one test request

        return False

    @property
    def summary(self) -> dict:
        return {
            "platform": self.platform,
            "state": self.state.value,
            "failure_count": self.failure_count,
        }
```

---

## 7. Analytics Feedback Loop

### 7.1 Feedback Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        WEEKLY CYCLE                              │
│                                                                  │
│  Sunday 23:00                                                    │
│  ┌──────────────┐    ┌──────────────────┐    ┌───────────────┐  │
│  │  Collect      │───▶│  Score Content   │───▶│  Generate     │  │
│  │  Platform     │    │  by Performance  │    │  Insights     │  │
│  │  Metrics      │    │                  │    │               │  │
│  └──────────────┘    └──────────────────┘    └───────┬───────┘  │
│                                                       │          │
│  Monday 06:00                                         ▼          │
│  ┌──────────────┐    ┌──────────────────┐    ┌───────────────┐  │
│  │  Write        │◀───│  Prioritize      │◀───│  Feedback     │  │
│  │  Feedback     │    │  Recommendations │    │  Report       │  │
│  │  Report       │    │                  │    │               │  │
│  └──────┬───────┘    └──────────────────┘    └───────────────┘  │
│         │                                                        │
│         ▼                                                        │
│  ┌──────────────────────────────────────────────────┐            │
│  │  Research Agent adjusts search strategy           │            │
│  │  Content Agent adjusts prompts and tone           │            │
│  │  Publishing Agent adjusts timing and frequency    │            │
│  └──────────────────────────────────────────────────┘            │
└─────────────────────────────────────────────────────────────────┘
```

### 7.2 Feedback Rules

| Rule | When | Action |
|---|---|---|
| Hook retention < 20% | After 3 posts | Update platform prompt to emphasize hook strength |
| Category imbalance | Weekly | Adjust content-meta.json category distribution |
| Platform dormant > 3 days | Daily | Research Agent investigates platform health |
| Best posting time shift | Weekly | Update cycle schedule for that platform |
| Content type outperforms | Weekly | Increase ratio of that type in next week's plan |
| Format underperforms | Weekly | Update format spec for that platform |
| Engagement trending down | Daily | Alert — potential platform or content fatigue |

### 7.3 Feedback Report to Content Agent

```json
{
  "week": 12,
  "period": { "start": "2026-06-22", "end": "2026-06-28" },
  "content_updates": [
    {
      "platform": "tiktok",
      "current_prompt_ref": "platform_prompts/tiktok.md",
      "recommended_changes": [
        "Increase hook urgency — retention drops below 30% after 2 seconds",
        "Educational content has 2.3x higher completion than discovery — shift ratio",
        "Values Clarification hooks perform best — increase frequency"
      ],
      "new_keywords": ["nervous system regulation", "somatic anxiety relief"],
      "retired_keywords": ["anxiety tips"]  // oversaturated
    },
    {
      "platform": "instagram",
      "current_prompt_ref": "platform_prompts/instagram.md",
      "recommended_changes": [
        "Carousel content outperforms single-image by 3.1x — increase carousel ratio",
        "Story engagement highest at 15:00 — shift story posting to cycle 2",
        "Reel completion rate dropping — shorten to under 30 seconds"
      ]
    }
  ],
  "research_priorities": [
    { "platform": "reddit", "topic": "somatic therapy experiences", "reason": "High engagement signal from last week" },
    { "platform": "quora", "topic": "how to calm nervous system", "reason": "Rising question volume detected" }
  ],
  "publishing_adjustments": [
    { "platform": "pinterest", "suggested_time": "14:00", "reason": "1.7x higher click-through rate at 14:00 vs 12:00" }
  ]
}
```

---

## 8. Content Generation Flow

### 8.1 End-to-End Flow

```
[06:00] Research Agent wakes
  │
  ├──▶ Fetches trending keywords per platform
  ├──▶ Analyzes audience pain points
  ├──▶ Scans competitor content
  └──▶ Saves research_report.json to Research/data/
  │
  ▼
[07:00] Content Agent wakes
  │
  ├──▶ Reads content-metadata.json for today's topics
  ├──▶ Reads research_report.json for intelligence
  ├──▶ Assembles strategy: goal + pain + outcome + objection
  ├──▶ Generates MasterContent (single source of truth per topic)
  │     │
  │     ├──▶ Hook per platform (all 9)
  │     ├──▶ Body copy per platform (all 9)
  │     └──▶ CTA per platform (all 9)
  │
  ├──▶ Derives PlatformPackage per active platform
  │     │
  │     ├──▶ platform-bundle-tiktok.json
  │     ├──▶ platform-bundle-instagram.json
  │     ├──▶ platform-bundle-pinterest.json
  │     ├──▶ platform-bundle-reddit.json
  │     ├──▶ platform-bundle-quora.json
  │     ├──▶ platform-bundle-medium.json
  │     ├──▶ platform-bundle-bluesky.json
  │     ├──▶ platform-bundle-youtube.json
  │     └──▶ platform-bundle-twitter.json
  │
  ├──▶ Extracts Media requests → media-plan.json
  └──▶ Extracts Publish configs per platform
  │
  ▼
[08:00] Media Agent wakes
  │
  ├──▶ Reads media-plan.json
  ├──▶ Generates images/videos via KIE-AI (Flux, etc.)
  ├──▶ Uploads to WoopSocial media library
  ├──▶ Assigns fallbacks for failed generations
  └──▶ Saves media-ids.json
  │
  ▼
[09:00] Publishing Agent primes the day
  │
  ├──▶ Reads all platform bundles
  ├──▶ Matches media IDs to bundles
  ├──▶ Runs dedup check against publish-log.jsonl
  └──▶ Prepares 4 publishing cycles
  │
  ▼
[12:00] Cycle 1 — Midday Visuals
  │   TikTok: API post with video
  │   Pinterest: API post with image
  │
[15:00] Cycle 2 — Afternoon Engagement
  │   Instagram Story: API post with media
  │   Reddit: Browser post with text
  │
[18:00] Cycle 3 — Evening Discussion
  │   Bluesky: Browser post with text
  │   Quora: Browser post with text
  │
[21:00] Cycle 4 — Night Long-Form
  │   Reddit (long-form): Browser post with text
  │
[23:00] Analytics Agent wakes
  │
  ├──▶ Collects publish results
  ├──▶ Aggregates platform metrics
  └──▶ Prepares daily summary
```

### 8.2 Content Generation Sequence (per topic)

```python
# Content-Agent/modules/generator.py

"""
Content generation flow for a single topic across all platforms.
"""

from dataclasses import dataclass


def generate_for_topic(
    topic: str,
    product: str,
    platforms: list[str],
    metadata: ContentMetadata,
    research: ResearchReport,
) -> tuple[MasterContent, list[PlatformBundle]]:
    """
    1. Build strategy from metadata + research
    2. Generate MasterContent (single source of truth)
    3. Derive PlatformBundle for each platform
    """

    # Step 1: Build strategy
    strategy = build_strategy(metadata, research)

    # Step 2: Generate MasterContent (single LLM call per topic)
    master_content = generate_master_content(
        topic=topic,
        product=product,
        strategy=strategy,
        platforms=platforms,
    )

    # Step 3: Derive platform bundles (zero LLM calls — pure transformation)
    bundles = []
    for platform in platforms:
        bundle = derive_platform_bundle(master_content, platform)
        bundles.append(bundle)

    return master_content, bundles


def derive_platform_bundle(master: MasterContent, platform: str) -> PlatformBundle:
    """
    Derive a platform-specific bundle from MasterContent.

    This is a PURE TRANSFORMATION — no LLM call.
    It extracts the right hook, body, and CTA for this platform
    and adds the platform-specific publish config.
    """
    return PlatformBundle(
        platform=platform,
        source_topic=master.topic,
        content_type=master.content_type,
        hook=master.hooks.get(platform, master.hooks["default"]),
        body=master.body_copy.get(platform, master.body_copy["default"]),
        cta=master.cta.get(platform, master.cta["default"]),
        category=master.metadata.category,
        metadata=master.metadata,
        media_requirements=get_media_requirements(platform, master),
        publish_config=get_publish_config(platform),
    )
```

---

## 9. Publishing Flow

### 9.1 Publisher Dispatch

```python
# Publishing-Agent/modules/dispatcher.py

"""
Publishing dispatch engine.
Routes platform bundles to the correct publisher module.
"""


def execute_cycle(cycle_number: int, day: int) -> list[PublishResult]:
    """
    Execute a single publishing cycle.
    
    1. Load bundles for this cycle's platforms
    2. Load media IDs
    3. For each bundle: check dedup → check circuit breaker → dispatch
    4. Log results
    """
    cycle_config = CYCLES[cycle_number]
    day_dir = QUEUE_DIR / f"DAY-{day:03d}-{datetime.now().strftime('%Y-%m-%d')}"
    bundles_dir = day_dir / "bundles"
    media_ids_file = day_dir / "media-ids.json"

    results = []

    for platform in cycle_config["platforms"]:
        bundle_file = bundles_dir / f"platform-bundle-{platform}.json"
        if not bundle_file.exists():
            results.append(PublishResult(
                platform=platform,
                status="skipped",
                error=f"Bundle not found: {bundle_file}"
            ))
            continue

        # Check dedup
        if is_already_posted(day, bundle_file, platform):
            results.append(PublishResult(
                platform=platform,
                status="skipped_dedup"
            ))
            continue

        # Check circuit breaker
        breaker = circuit_breakers.get(platform)
        if breaker and not breaker.allow_request():
            results.append(PublishResult(
                platform=platform,
                status="skipped",
                error="Circuit breaker open"
            ))
            continue

        # Load bundle
        bundle = PlatformBundle.from_file(bundle_file)

        # Load media IDs for this platform
        media_ids = load_media_ids(media_ids_file, platform)

        # Check media requirement
        if bundle.media_requirements.media_required and not media_ids:
            results.append(PublishResult(
                platform=platform,
                status="skipped_no_media"
            ))
            continue

        # Check if implemented
        publisher_type, publisher_module, _, _ = PLATFORM_DISPATCH.get(platform, (None, None, None, None))
        if publisher_module is None:
            results.append(PublishResult(
                platform=platform,
                status="not_implemented"
            ))
            continue

        # Dispatch
        result = dispatch_to_publisher(
            publisher_type=publisher_type,
            publisher_module=publisher_module,
            platform=platform,
            bundle=bundle,
            media_ids=media_ids,
        )

        # Record in circuit breaker
        if result.status == "success":
            if breaker: breaker.record_success()
        else:
            if breaker: breaker.record_failure()

        results.append(result)

    # Log all results
    for result in results:
        log_publish_result(day, result)

    return results


def dispatch_to_publisher(
    publisher_type: str,
    publisher_module: str,
    platform: str,
    bundle: PlatformBundle,
    media_ids: list[str],
) -> PublishResult:
    """Dispatch to the correct publisher based on type."""

    if publisher_type == "api":
        return api_publish(platform, bundle, media_ids)
    elif publisher_type == "browser":
        return browser_publish(platform, bundle)
    else:
        return PublishResult(
            platform=platform,
            status="failed",
            error=f"Unknown publisher type: {publisher_type}"
        )
```

### 9.2 API Publisher (WoopSocial)

```python
# Publishing-Agent/modules/publishers/woopsocial.py

"""
WoopSocial API publisher.
Handles TikTok, Instagram, Pinterest via the WoopSocial MCP.
"""


def api_publish(platform: str, bundle: PlatformBundle, media_ids: list[str]) -> PublishResult:
    """
    Publish via WoopSocial API.

    WoopSocial accounts (from existing codebase):
      Instagram:  141831129308069888
      Pinterest:  141088766566596608
      TikTok:     141093572425285632

    Pinterest boards:
      anxiety-tools:               1095641484287491722
      profile:                     1095641484287491983
      understanding-anxious-brain: 1095641484287505173

    Fallback media IDs:
      "141835084641599488", "141303011732357120"
    """
    # Platform-specific configuration
    PLATFORM_CONFIG = {
        "tiktok": {
            "social_account_id": "141093572425285632",
            "post_type": "VIDEO",
            "privacy_level": "PUBLIC_TO_EVERYONE",
            "allow_comment": True,
            "allow_duet": True,
            "allow_stitch": True,
            "is_branded_content": True,
            "is_your_brand": True,
            "auto_add_music": True,
            "post_mode": "DIRECT_POST",
        },
        "instagram": {
            "social_account_id": "141831129308069888",
            "post_type": "IMAGE",
        },
        "instagram_story": {
            "social_account_id": "141831129308069888",
            "post_type": "STORY",
        },
        "pinterest": {
            "social_account_id": "141088766566596608",
            "default_board_id": "1095641484287491722",
        },
    }

    config = PLATFORM_CONFIG.get(platform)
    if not config:
        return PublishResult(platform=platform, status="failed", error=f"No config for platform: {platform}")

    try:
        # Validate before posting
        validate_result = validate_post(platform, bundle, media_ids, config)

        if not validate_result.is_valid:
            return PublishResult(
                platform=platform,
                status="failed",
                error=validate_result.error,
            )

        # Execute post
        post_result = execute_post(platform, bundle, media_ids, config)

        return PublishResult(
            platform=platform,
            status="success" if post_result.success else "failed",
            publish_response=post_result.response,
            media_ids=media_ids,
        )

    except Exception as e:
        return PublishResult(
            platform=platform,
            status="failed",
            error=str(e),
        )
```

### 9.3 Browser Publisher (Playwright)

```python
# Publishing-Agent/modules/publishers/browser_base.py

"""
Base class for browser-automation publishers.
All browser-based platforms share this foundation.
"""

from playwright.sync_api import sync_playwright
import time


class BrowserPublisher:
    """
    Base class for Playwright-based publishing.
    
    All Browser platforms (Reddit, Bluesky, Quora) follow the same lifecycle:
    1. Launch browser with persistent context (saved login state)
    2. Navigate to platform
    3. Perform platform-specific actions
    4. Verify post succeeded
    5. Close browser
    6. Log result
    """

    STATE_DIR = Path("Agents/Publishing-Agent/state/browser_state")

    def __init__(self, platform: str):
        self.platform = platform
        self.state_file = self.STATE_DIR / f"{platform}_auth.json"
        self.STATE_DIR.mkdir(parents=True, exist_ok=True)

    def publish(self, bundle: PlatformBundle) -> PublishResult:
        """
        Publish content using browser automation.
        
        Unlike the old temp-script pattern, this uses direct Playwright calls:
        - No file writes for code generation
        - No subprocess for browser control
        - Synchronous error handling
        - Screenshot on failure for debugging
        """
        start_time = time.time()

        try:
            with sync_playwright() as p:
                # Launch with persistent context (saved login = no re-auth)
                context = p.chromium.launch_persistent_context(
                    user_data_dir=str(self.STATE_DIR / f"{self.platform}_profile"),
                    headless=True,
                )
                page = context.pages[0] if context.pages else context.new_page()

                # Platform-specific publishing logic
                result = self._do_publish(page, bundle)

                # Screenshot on failure for debugging
                if not result.success:
                    screenshot_dir = Path("Analytics/screenshots/failures")
                    screenshot_dir.mkdir(parents=True, exist_ok=True)
                    page.screenshot(path=str(
                        screenshot_dir / f"{self.platform}-{int(start_time)}.png"
                    ))

                context.close()
                result.duration_ms = (time.time() - start_time) * 1000
                return result

        except Exception as e:
            return PublishResult(
                platform=self.platform,
                status="failed",
                error=f"Browser error: {str(e)}",
                duration_ms=(time.time() - start_time) * 1000,
            )

    def _do_publish(self, page, bundle: PlatformBundle) -> PublishResult:
        """Platform-specific publishing. Override in subclass."""
        raise NotImplementedError
```

---

## 10. Daily Execution Schedule

### 10.1 Agent Wake Cycle

```
Time      Agent           Action                          Duration   Output
───       ─────           ──────                          ────────   ──────
06:00     RESEARCH        Trend & audience research       30 min     Research reports
07:00     CONTENT         Master content generation       30 min     MasterContent + bundles
08:00     MEDIA           Media planning + generation     45 min     Media assets + IDs
09:00     PUBLISHING      Pre-flight checks + dedup       15 min     Ready state
         ─────────────────────────────────────────────────────────
12:00     PUBLISHING      Cycle 1: TikTok + Pinterest     15 min     Publish results
15:00     PUBLISHING      Cycle 2: Instagram + Reddit     15 min     Publish results
18:00     PUBLISHING      Cycle 3: Bluesky + Quora        15 min     Publish results
21:00     PUBLISHING      Cycle 4: Reddit (long-form)     10 min     Publish results
23:00     ANALYTICS       Metrics + daily summary         15 min     Daily metrics
         ─────────────────────────────────────────────────────────
00:00     ORCHESTRATOR    Day rollover + state cleanup     5 min     Ready for next day
```

### 10.2 Weekly Schedule

```
Day       Special Actions
───       ───────────────
Monday    Full pipeline (as above) + Weekly feedback report integration
Tuesday   Full pipeline (as above)
Wednesday Full pipeline (as above) + Competitor research update
Thursday  Full pipeline (as above)
Friday    Full pipeline (as above) + Weekly research deep-dive
Saturday  Full pipeline (as above)
Sunday    Analytics deep-dive + Content scoring + Insight generation
          (Content generation runs but publishing may be reduced)
```

### 10.3 Cycle Configuration

```python
# Publishing-Agent/modules/cycle_manager.py

"""
4-cycle publishing schedule.
Each cycle targets specific platforms based on optimal engagement times.
"""

from datetime import datetime, time
from dataclasses import dataclass


@dataclass
class CycleConfig:
    number: int
    name: str
    time: time
    platforms: list[str]
    description: str


CYCLES = {
    1: CycleConfig(
        number=1,
        name="Midday Visuals",
        time=time(12, 0),
        platforms=["tiktok", "pinterest"],
        description="Visual-first platforms — video and image content"
    ),
    2: CycleConfig(
        number=2,
        name="Afternoon Engagement",
        time=time(15, 0),
        platforms=["instagram", "reddit"],
        description="Engagement-focused — Stories and discussion"
    ),
    3: CycleConfig(
        number=3,
        name="Evening Discussion",
        time=time(18, 0),
        platforms=["bluesky", "quora"],
        description="Discussion platforms — text-first conversations"
    ),
    4: CycleConfig(
        number=4,
        name="Night Long-Form",
        time=time(21, 0),
        platforms=["reddit"],
        description="In-depth — long-form Reddit posts"
    ),
}
```

### 10.4 Day Rollover

```python
# engine/orchestrator.py (continued)

def rollover_day():
    """
    End-of-day cleanup and preparation for the next day.
    Called at 00:00 by the orchestrator.
    """
    today = datetime.now().strftime('%Y-%m-%d')
    day_num = get_current_day_number()

    # 1. Archive completed day
    archive_completed_day(day_num, today)

    # 2. Generate next day's content-metadata.json from the 91-day cycle
    generate_next_day_metadata(day_num + 1)

    # 3. Clear pipeline state
    clear_pipeline_state()

    # 4. Prepare research queue for next morning
    prepare_research_queue(day_num + 1)

    print(f"[ROLLOVER] Day {day_num} complete. Ready for Day {day_num + 1}.")
```

---

## Appendix A: Implementation Priority

### Sprint 1 (Days 1-5) — Foundation

| Priority | Task | Effort | Dependencies |
|---|---|---|---|
| P0 | Create `Media-Agent/` directory structure + modules | 2 hrs | None |
| P0 | Create `Publishing-Agent/` directory structure + modules | 3 hrs | None |
| P0 | Create `Research-Agent/` directory structure + modules | 2 hrs | None |
| P0 | Create `Analytics-Agent/` directory structure + modules | 2 hrs | None |
| P0 | Create `Engine/` directory + orchestrator | 4 hrs | All agents exist |
| P0 | Migrate publishing from temp-script to direct Playwright | 3 hrs | Publishing Agent |
| P0 | Write 4 missing platform prompts (Reddit, Quora, Bluesky, Medium) | 2 hrs | Content Agent |
| P1 | Fix Instagram media requirement | 2 hrs | Media Agent |
| P1 | Add content-metadata.json reading to Content Agent | 2 hrs | Content Agent |
| P1 | Build publisher dispatch logic | 2 hrs | Publishing Agent |
| P1 | Build dedup engine | 1 hr | Publishing Agent |
| P1 | Build media planner + uploader | 3 hrs | Media Agent |
| P2 | Add retry engine + circuit breaker | 2 hrs | Engine |
| P2 | Add state manager | 1 hr | Engine |
| P2 | Build analytics collector | 2 hrs | Analytics Agent |
| P2 | Integrate Research Agent with Content Agent | 2 hrs | Both exist |
| P3 | Build feedback report generator | 2 hrs | Analytics Agent |
| P3 | Add platform-specific schemas as standalone files | 2 hrs | Content Agent |
| P3 | Build output validator | 1 hr | Content Agent |

### Sprint 2 — YouTube Implementation

| Priority | Task | Effort |
|---|---|---|
| P1 | YouTube Data API integration | 3 hrs |
| P1 | YouTube long-form content prompt | 1 hr |
| P1 | YouTube Shorts prompt | 1 hr |
| P1 | YouTube thumbnail generation flow | 2 hrs |

### Sprint 3 — Medium & X/Twitter Implementation

| Priority | Task | Effort |
|---|---|---|
| P2 | Medium API integration | 2 hrs |
| P2 | Medium article prompt | 1 hr |
| P2 | X/Twitter API v2 integration | 2 hrs |
| P2 | Thread prompt for X | 1 hr |

### Sprint 4 — Polish & Optimization

| Priority | Task | Effort |
|---|---|---|
| P2 | Analytics feedback loop integration | 3 hrs |
| P2 | Browser publisher reliability improvements | 3 hrs |
| P3 | Dashboard data pipeline | 2 hrs |
| P3 | Error notification system (Hermes/Telegram) | 2 hrs |

---

## Appendix B: Line Count Estimate

| Component | New Lines | Reused Lines | Total |
|---|---|---|---|
| Research Agent | 250 | 0 | 250 |
| Content Agent updates | 150 | 351 (existing) | 501 |
| Media Agent | 350 | 0 | 350 |
| Publishing Agent | 400 | 250 (from daily_poster.py) | 650 |
| Analytics Agent | 300 | 0 | 300 |
| Engine (orchestrator) | 350 | 0 | 350 |
| **Total** | **1,800** | **601** | **2,401** |

---

## Appendix C: Key Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Browser automation stops working | Medium | High | Screenshot + skip, operator notified |
| Instagram media generation fails | High | Medium | Fallback images always available |
| KIE AI API unavailable | Medium | Medium | Media generation deferred, stock images used |
| WoopSocial rate limit | High | Low | Circuit breaker + staggered cycles |
| LLM returns invalid content | Low | Medium | Schema validation catches it |
| Content cycle runs out of topics | Low | Low | Research Agent generates new angles |
| New platform API changes | Medium | Medium | Isolated publisher module, easy to update |

---

*This blueprint is the authoritative implementation plan for the 5-agent shared architecture. Implementation should follow the Sprint 1 priority order. All agents must be implemented as standalone CLI tools before the orchestrator is tested. Testing should begin with a single topic on a single platform (TikTok), then scale to all platforms.*
