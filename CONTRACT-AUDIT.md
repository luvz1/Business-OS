# Contract Audit — Handoff Chain & Schema Validation

> **Purpose:** Document every inter-agent contract in the content pipeline, including required fields, validation rules, and schema enforcement at each handoff point.
> **Owner:** Marketing Architecture
> **Status:** FINAL — Approved and Frozen Architecture

---

## Table of Contents

1. [Pipeline Overview](#1-pipeline-overview)
2. [Contract 1: PDE → Content-Agent](#2-contract-1-pde--content-agent)
3. [Contract 2: Content-Agent → Writer](#3-contract-2-content-agent--writer)
4. [Contract 3: Writer → Content-Agent](#4-contract-3-writer--content-agent)
5. [Contract 4: Content-Agent → Video-Agent / Media-Agent](#5-contract-4-content-agent--video-agent--media-agent)
6. [Contract 5: Video-Agent → Publishing-Agent](#6-contract-5-video-agent--publishing-agent)
7. [Contract 6: Division Agent → Content-Agent](#7-contract-6-division-agent--content-agent)
8. [Schema Validation Registry](#8-schema-validation-registry)
9. [Pipeline Routing Conventions](#9-pipeline-routing-conventions)
10. [Validation Gate Summary](#10-validation-gate-summary)
11. [Schema Files](#11-schema-files)

---

## 1. Pipeline Overview

### 1.1 Handoff Chain

```
Research ──┐
            ├──▶ PDE ──▶ Division Agent (optional) ──▶ Content-Agent ──▶ Writer
Product Brief ──┘                                              │
                                                               ├──▶ Video-Agent ──▶ Publishing-Agent
                                                               └──▶ Media-Agent ──▶ Publishing-Agent
```

### 1.2 Six Approved Writers

| Writer | Primary Formats | File |
|--------|----------------|------|
| Hook-CTA-Specialist | hook_optimization, cta_optimization | `Agents/Hook-CTA-Specialist/` |
| Social-Copy-Writer | x_post, bluesky_text, threads_post, linkedin_post, instagram_post | `Agents/Social-Copy-Writer/` |
| Carousel-Copy-Writer | carousel, instagram_carousel, linkedin_carousel | `Agents/Carousel-Copy-Writer/` |
| Article-Writer | medium_article, blog_post, quora_answer | `Agents/Article-Writer/` |
| Long-Form-Video-Writer | youtube_video, youtube_short | `Agents/Long-Form-Video-Writer/` |
| Short-Form-Video-Writer | tiktok_reel, instagram_reel, reel | `Agents/Short-Form-Video-Writer/` |

### 1.3 Pipeline Stages

| Stage | Agent | Input | Output |
|-------|-------|-------|--------|
| 1. Decision | PDE | research_package.json + product_brief.json | production_requirements.json |
| 2. Enrichment | Division Agent (optional) | production_requirements.json | content_brief.json (enriched) |
| 3. Briefing | Content-Agent | production_requirements.json | content_brief.json |
| 4. Writing | Writer (one of 6) | content_brief.json | script_draft.json |
| 5. Validation | Content-Agent | script_draft.json + content_brief.json | validated script_draft.json |
| 6. Production | Video-Agent / Media-Agent | script_draft.json | platform_package.json |
| 7. Publishing | Publishing-Agent | platform_package.json | platform publish |

---

## 2. Contract 1: PDE → Content-Agent

### 2.1 File: `production_requirements.json`

**Producer:** `Marketing/pde.py` — `make_decision()` or `build_production_requirements()`
**Consumer:** `Agents/Content-Agent/agent.py` — `cmd_produce()` step 1
**Schema:** `Marketing/schemas/production_requirements.schema.json`

### 2.2 Required Properties (8)

| # | Field | Type | Source | Notes |
|---|-------|------|--------|-------|
| 1 | `_source` | object | PDE | `{ "produced_by": "Marketing/pde.py", "research_package": ..., "product_brief": ... }` |
| 2 | `decision_id` | string | PDE | Unique decision identifier |
| 3 | `platform` | string | PDE decision | Enum: reddit, instagram, tiktok, youtube, pinterest, quora, medium, bluesky, x |
| 4 | `format` | string | PDE decision | Platform-specific format (e.g. reddit_post, x_post, youtube_video) |
| 5 | `content_type` | string | PDE decision | Enum: discovery, education, product, trust, entertainment, community |
| 6 | `cta` | object | PDE decision | `{ "text": "...", "intent": "engage|save|share|click|convert|subscribe" }` |
| 7 | `core_angle` | string | PDE decision | The strategic content angle |
| 8 | `key_points` | array[string] | PDE decision | 3-5 key talking points |

### 2.3 Optional Properties Used by Downstream

| Field | Type | Used By | Notes |
|-------|------|---------|-------|
| `target_audience` | string | strategy_builder | Audience description |
| `hook_direction` | string | content_brief_builder | Hook type: curiosity, contradiction, story, data, aesthetic, question, direct |
| `distribution_strategy` | object | Content-Agent passthrough | Channel and timing metadata |
| `publishing_metadata` | object | passthrough | Platform-specific publishing config |
| `video_personality` | object | strategy_builder | tone, energy, authority for video content |
| `brand_constraints` | object | passthrough | Brand voice, restrictions |
| `research_package` | string | traceability | Source research path |
| `product_brief` | string | traceability | Source product brief path |

### 2.4 Content-Agent Consumption Pattern

```python
# Agents/Content-Agent/agent.py — cmd_produce()
pde = load_json(pde_path)                          # Raw load
brief_obj = build_brief(pde, research)              # Transform to ContentBrief
strategy = build_strategic_context(pde, research)   # Strategic enrichment
# Enriches: core_angle, key_points, hook_direction, visual_notes
```

### 2.5 Validation

```python
# Schema: Marketing/schemas/production_requirements.schema.json
# Validator: Marketing/pde.py — validate_production_requirements()
#   - Type checks on all 8 required fields
#   - Platform enum validation
#   - Content type enum validation
#   - CTA intent enum validation
#   - key_points array min/max validation
```

---

## 3. Contract 2: Content-Agent → Writer

### 3.1 File: `content_brief.json`

**Producer:** `Agents/Content-Agent/modules/content_brief_builder.py` — `build_brief()`
**Consumer:** Writer agent (one of 6) — `load_brief()` at intake
**Routing:** `Agents/Content-Agent/modules/writer_registry.py` — `route_brief_to_writer()`

### 3.2 ContentBrief Dataclass (18 fields)

| # | Field | Type | Required | Source | Notes |
|---|-------|------|----------|--------|-------|
| 1 | `brief_id` | string | ✅ | Generated | `brief-{decision_id}` |
| 2 | `source_pde` | string | ✅ | PDE decision_id | Traceability |
| 3 | `platform` | string | ✅ | PDE | Same enum as PDE |
| 4 | `format` | string | ✅ | PDE | Platform-specific format |
| 5 | `content_type` | string | ✅ | PDE | Enum: discovery, education, product, trust, entertainment, community |
| 6 | `cta` | object | ✅ | PDE | `{ "text": "...", "intent": "..." }` |
| 7 | `target_audience` | string | ✅ | PDE | Audience description |
| 8 | `tone` | string | ✅ | Derived | conversational, professional, authoritative, playful, inspirational |
| 9 | `brand_voice` | string | ✅ | PDE brand_constraints | Brand voice description |
| 10 | `core_angle` | string | ✅ | strategy_builder | Strategic narrative angle |
| 11 | `key_points` | array[string] | ✅ | strategy_builder | 3-5 points |
| 12 | `hook_direction` | string | ✅ | strategy_builder | Hook type for writer |
| 13 | `visual_notes` | string | strategy_builder | Visual/styling guidance |
| 14 | `references` | array[string] | Research enrichment | Source materials |
| 15 | `constraints` | dict | Derived | Platform char limits, media constraints |
| 16 | `created_at` | string | Generated | ISO 8601 timestamp |
| 17 | `video_personality` | dict (optional) | PDE | Visual style guidance |
| 18 | `audience_context` | string | Research enrichment | Audience signals |

### 3.3 Writer Contract (Mandatory Fields Per Writer `load_brief()`)

Every writer's `load_brief()` MUST accept and process these fields:

```python
# From writer_registry.py — WriterCapability contract:
writer_required_fields = [
    "platform",           # Used for format-specific rendering
    "format",             # Used to select output template
    "content_type",       # Used to calibrate tone/depth
    "core_angle",         # The narrative spine — writer MUST follow this
    "key_points",         # Content structure — writer MUST cover all
    "hook_direction",     # Opening hook style — writer MUST use this
    "cta",                # Call to action — writer MUST include
    "target_audience",    # Voice calibration — writer MUST write for this audience
    "tone",               # Tone calibration — writer MUST match
    "brand_voice",        # Voice consistency — writer MUST honor
]
```

### 3.4 Routing Mechanism

```python
# Agents/Content-Agent/modules/writer_registry.py
# Step 1: Find best writer for format
writers = find_writers_by_format(fmt)  # Returns sorted by fastest avg_cycle_hours
writer = writers[0]                     # Best match (exact format + fastest)

# Step 2: Drop brief into writer's intake directory
intake_path = route_brief_to_writer(brief, writer.name)
# Target: Agents/<Writer>/intake/<brief_id>.json

# Step 3: Poll writer's output directory
script = collect_script(writer.name, brief["brief_id"], timeout_hours=4)
# Checks: Agents/<Writer>/output/<brief_id>.json
```

### 3.5 Validation Gate

```python
# Agents/Content-Agent/modules/output_validator.py — validate_content_brief()
REQUIRED_BRIEF_FIELDS = [
    "brief_id", "source_pde", "platform", "format", "content_type",
    "core_angle", "key_points", "hook_direction", "cta",
    "target_audience", "tone", "brand_voice", "visual_notes", "constraints"
]
# Checks: all 15 fields present, core_angle non-empty, key_points 3-5,
# hook_direction valid, visual_notes actionable, constraints populated
```

---

## 4. Contract 3: Writer → Content-Agent

### 4.1 File: `script_draft.json`

**Producer:** Writer agent (`agent.py` produce command)
**Consumer:** `Agents/Content-Agent/modules/output_validator.py` — `validate_script_draft()`
**Also consumed by:** `Agents/Video-Agent/agent.py` — `load_script()`

### 4.2 Required Properties (7)

| # | Field | Type | Validator Source | Notes |
|---|-------|------|-----------------|-------|
| 1 | `script_id` | string | output_validator.py | Unique script identifier |
| 2 | `source_brief` | string | output_validator.py | Brief ID for traceability |
| 3 | `platform` | string | output_validator.py | Target platform |
| 4 | `format` | string | output_validator.py | Format must match brief |
| 5 | `script_body` | string | output_validator.py, Video-Agent load_script() | The actual content |
| 6 | `hook` | string | output_validator.py | Opening hook — must match brief hook_direction |
| 7 | `cta` | object | output_validator.py | CTA must match brief cta intent |

### 4.3 Optional Properties Used Downstream

| Field | Type | Used By | Notes |
|-------|------|---------|-------|
| `title` | string | Video-Agent | Video title passthrough |
| `content_type` | string | Video-Agent | Visual style mapping |
| `sections` | array | Video-Agent | Script section structure |
| `key_points` | array | Video-Agent | Passthrough for production |
| `brand_constraints` | object | Video-Agent | Brand restrictions |
| `decision_id` | string | Video-Agent | PDE decision trace |
| `cta_intent` | string | Video-Agent | Engagement routing |
| `hook_intent` | string | Future | Hook categorization |

### 4.4 Video-Agent load_script() Requirements (3 minimum)

```python
# Agents/Video-Agent/agent.py — load_script()
required = ["platform", "format", "script_body"]
# If any missing → returns None → pipeline error
```

### 4.5 Validation Gate

```python
# Agents/Content-Agent/modules/output_validator.py — validate_script_draft()
REQUIRED_SCRIPT_FIELDS = [
    "script_id", "source_brief", "platform", "format",
    "script_body", "hook", "cta"
]
# Checks:
#   1. All 7 required fields present
#   2. platform matches brief platform
#   3. format matches brief format
#   4. script_body non-empty
#   5. Platform character limits enforced (x=280, bluesky=300, threads=500, linkedin=3000, reddit=40000)
#   6. Hook presence (not empty)
#   7. CTA matches brief cta intent
#   8. Duration sanity checks (video formats: min 30s, max 10min)
#   9. Visual producibility (check script_body has visual cues if format requires media)
#   10. Claim grounding (avoid unsubstantiated claims)
```

---

## 5. Contract 4: Content-Agent → Video-Agent / Media-Agent

### 5.1 Routing Decision

```python
# Agents/Content-Agent/agent.py — _infer_production_target()
video_formats = ["reel", "short", "video", "webinar", "podcast"]
if any(vf in fmt for vf in video_formats):
    return "Video-Agent"
return "Media-Agent"
```

### 5.2 Input to Video-Agent

**File:** Validated script_draft.json (same file as Contract 3)
**Path:** `Agents/Content-Agent/scripts/<brief_id>.json`

**Video-Agent consumption:**

```bash
python Agents/Video-Agent/agent.py --script <script_path> --output-dir <dir>
```

### 5.3 Video-Agent Processing

```python
# Agents/Video-Agent/agent.py — build_video_package()
# Resolved fields from script:
platform    = script.get("platform", "youtube")
format_name = script.get("format", "long_form_video")
content_type = script.get("content_type", "education")
script_body = script.get("script_body", "")
title       = script.get("title", "Untitled Video")

# Additionally resolves from platform_rules.py:
#   - get_tone_guidance(platform) → tone + voice
#   - get_formatting_guidelines(platform) → formatting string
#   - get_key_principles(platform) → principles list
#   - check_constraints(text, platform, format_name, title=title) → validation

# Uses internal tables:
#   _PLATFORM_SPECS[platform] → aspect ratio, resolution, duration, codec, bitrate
#   _CONTENT_VISUAL_STYLES[content_type] → visual style, editing pace, music, color
#   _CAPTION_STYLES[platform] → subtitle format, position, font, style
```

### 5.4 Input to Media-Agent

**File:** Validated script_draft.json (same as Contract 3)
**Format types routed to Media-Agent:** carousel, x_post, linkedin_post, bluesky_text, threads_post, medium_article, blog_post, quora_answer, instagram_post

> **Note:** Media-Agent/agent.py not yet reviewed — assumes same script_draft.json contract.

---

## 6. Contract 5: Video-Agent → Publishing-Agent

### 6.1 File: `platform_package.json`

**Producer:** `Agents/Video-Agent/agent.py` — `build_video_package()`
**Consumer:** `Agents/Publishing-Agent/agent.py` — via dispatcher
**Schema:** `Marketing/schemas/platform_package.schema.json`

### 6.2 Required Properties (9)

| # | Field | Type | Schema Rule | Notes |
|---|-------|------|-------------|-------|
| 1 | `package_id` | string | `"type": "string"` | `video-{script_id}` |
| 2 | `created_at` | string | `"format": "date-time"` | ISO 8601 UTC |
| 3 | `source` | object | `"type": "object"` | `{ script_id, script_path, decision_id, produced_by }` |
| 4 | `platform` | string | `"type": "string"` | Platform name |
| 5 | `format` | string | `"type": "string"` | Format name |
| 6 | `content_type` | string | `"type": "string"` | Content type |
| 7 | `content` | object | `"type": "object"` | Requires `script_drafts` array |
| 8 | `production_notes` | string | `"type": "string"` | Production metadata |
| 9 | `status` | string | `"enum": ["draft", "validated", ...]` | Pipeline status |

### 6.3 Full Package Structure

```json
{
  "package_id": "video-{script_id}",
  "created_at": "2026-06-25T...Z",
  "source": {
    "script_id": "...",
    "script_path": "...",
    "decision_id": "...",
    "produced_by": "Agents/Video-Agent/agent.py"
  },
  "platform": "youtube",
  "format": "long_form_video",
  "content_type": "education",
  "title": "...",
  "script_body": "...",
  "hook": "...",
  "cta": { "text": "...", "intent": "..." },
  "cta_intent": "engage",
  "key_points": [],
  "production_specs": {
    "aspect_ratio": "16:9",
    "resolution": "1920x1080",
    "estimated_duration_seconds": 120,
    "max_duration_seconds": 600,
    "min_duration_seconds": 60,
    "format": "mp4",
    "codec": "h264",
    "framerate": 30,
    "bitrate": "8 Mbps",
    "max_file_size_mb": 0
  },
  "visual_direction": {
    "visual_style": "...",
    "editing_pace": "...",
    "text_overlay_style": "...",
    "music_vibe": "...",
    "color_palette": "...",
    "tone_guidance": "...",
    "voice_guidance": "...",
    "formatting_guidelines": "...",
    "key_principles": []
  },
  "caption_style": {
    "format": "SRT",
    "position": "bottom_center",
    "font_size": "medium",
    "max_lines": 2,
    "style": "..."
  },
  "sections": [],
  "brand_constraints": {},
  "validation": {
    "constraint_checks": [],
    "all_pass": true
  },
  "routing": {
    "target_agent": "Publishing-Agent",
    "target_format": "video_package",
    "pipeline_stage": "video_production"
  }
}
```

### 6.4 Publishing-Agent Consumption

```python
# Publishing-Agent consumes via dispatcher:
#   - platform_package.json → WoopSocial dispatch
#   - State tracked in state/publish-log.jsonl
#   - 4 daily cycles via cycle_manager
```

---

## 7. Contract 6: Division Agent → Content-Agent

### 7.1 File: `reddit_content_brief.json` (Reddit Division)

**Producer:** `Marketing/divisions/reddit/agent.py` — `build_reddit_content_brief()`
**Consumer:** Content-Agent (same intake as PDE production_requirements)

### 7.2 Required Properties

| # | Field | Type | Source | Notes |
|---|-------|------|--------|-------|
| 1 | `brief_id` | string | Generated | `reddit-{decision_id}` |
| 2 | `created_at` | string | Generated | ISO 8601 UTC |
| 3 | `source` | object | Generated | Traceability metadata |
| 4 | `platform` | string | PDE PlatformDecision | Must be "reddit" |
| 5 | `format` | string | PDE PlatformDecision | Typically "reddit_post" |
| 6 | `content_type` | string | PDE PlatformDecision | Content type |
| 7 | `content_angle` / `core_angle` | string | PDE PlatformDecision | Strategic angle |
| 8 | `key_points` | array[string] | PDE PlatformDecision | 3-5 points |
| 9 | `hook_direction` | string | PDE PlatformDecision | Hook type |
| 10 | `cta` | object | PDE PlatformDecision | CTA text + intent |
| 11 | `target_audience` | string | PDE PlatformDecision | "Reddit community" |
| 12 | `tone` | string | PDE PlatformDecision | conversational |
| 13 | `distribution_strategy` | object | PDE PlatformDecision | Channel data |
| 14 | `reddit_strategy` | object | Division Agent | See below |
| 15 | `brand_constraints` | object | PDE PlatformDecision | Passthrough |
| 16 | `routing` | object | Generated | Points to Content-Agent |

### 7.3 Reddit Strategy Object

```json
{
  "suggested_subreddits": ["r/learn<topic>", "r/<topic>", ...],
  "post_type_guide": {
    "post_type": "text",
    "recommended": "Guide-style self-post...",
    "title_style": "How-to or comprehensive guide format",
    "engagement_goal": "Saves and follow-up questions"
  },
  "suggested_flairs": ["Guide", "Tutorial", "Resource", "Tip"],
  "best_posting_times": {
    "weekday": ["07:00 ET", "12:00 ET", "17:00 ET"],
    "weekend": ["09:00 ET", "14:00 ET", "20:00 ET"]
  },
  "title_guidelines": ["Keep titles under 300 characters", ...],
  "community_guidelines": [...],
  "engagement_strategy": {
    "comment_strategy": "...",
    "monitoring_window": "48 hours",
    "escalation_plan": "..."
  },
  "flair_recommendations": [...]
}
```

### 7.4 Routing

```python
# Marketing/divisions/reddit/agent.py — routing metadata
"routing": {
    "target_agent": "Content-Agent",
    "target_format": "content_brief",
    "pipeline_stage": "division_enrichment"
}
```

---

## 8. Schema Validation Registry

### 8.1 PDE Internal Format: `PlatformDecision.json`

**Schema file:** `Marketing/schemas/platform_decision.schema.json`
**25 required properties:**

| # | Field | Type | Validation |
|---|-------|------|------------|
| 1 | `decision_id` | string | pattern: `^decision-` |
| 2 | `created_at` | string | date-time format |
| 3 | `source` | object | required props |
| 4 | `platform` | string | enum: reddit, instagram, tiktok, youtube, pinterest, quora, medium, bluesky, x |
| 5 | `format` | string | non-empty |
| 6 | `content_type` | string | enum: discovery, education, product, trust, entertainment, community |
| 7 | `media_type` | string | non-empty |
| 8 | `publishing_format` | string | non-empty |
| 9 | `content_angle` | string | non-empty |
| 10 | `key_points` | array[string] | minItems: 3, maxItems: 5 |
| 11 | `hook_direction` | string | enum: curiosity, contradiction, story, data, aesthetic, question, direct |
| 12 | `cta` | object | { text: string, intent: string } |
| 13 | `cta_intent` | string | non-empty |
| 14 | `target_audience` | string | non-empty |
| 15 | `distribution_strategy` | object | required |
| 16 | `publishing_metadata` | object | required |
| 17 | `video_personality` | object | required |
| 18 | `brand_constraints` | object | required |
| (plus 7 more sub-object properties) | | | |

### 8.2 PDE Output: `production_requirements.json`

**Schema file:** `Marketing/schemas/production_requirements.schema.json`
**8 required properties** (see Section 2.2)

**Platform enum:** reddit, instagram, tiktok, youtube, pinterest, quora, medium, bluesky, x
**Content type enum:** discovery, education, product, trust, entertainment, community
**CTA intent enum:** engagement, save, share, click, convert, subscribe

### 8.3 Content-Agent Internal: `content_brief.json`

**Schema:** Defined by `ContentBrief` dataclass in `content_brief_builder.py`
**15 minimum required fields** (see Section 3.2)
**Validated by:** `output_validator.validate_content_brief()`

### 8.4 Writer Output: `script_draft.json`

**Schema:** Defined by `output_validator.py` + `Video-Agent/agent.py`
**7 minimum required fields** (see Section 4.2)
**Validated by:** `output_validator.validate_script_draft()`

### 8.5 Video-Agent Output: `platform_package.json`

**Schema file:** `Marketing/schemas/platform_package.schema.json`
**9 required properties** (see Section 6.2)

**Status enum:** draft, validated, in_production, ready_to_publish, published, failed
**Content object:** MUST contain `script_drafts` array
**Publishing targets:** platform, account_id, scheduled_at, status

### 8.6 Validator Implementation

All schema validation uses a **custom draft-07 validator** built into `Marketing/pde.py`:

```python
# No external jsonschema library — pure stdlib implementation.
# Supports:
#   - type checking (string, number, integer, boolean, array, object)
#   - required properties
#   - enum values
#   - minLength / maxLength
#   - minimum / maximum
#   - pattern (regex)
#   - nested objects
#   - array item validation
#   - oneOf / anyOf
```

---

## 9. Pipeline Routing Conventions

### 9.1 Standard Routing Block

Every output artifact carries a `routing` object:

```json
{
  "routing": {
    "target_agent": "<Agent-Name>",
    "target_format": "<format_type>",
    "pipeline_stage": "<stage_name>"
  }
}
```

### 9.2 Routing Table

| Produced By | target_agent | target_format | pipeline_stage |
|-------------|-------------|---------------|----------------|
| PDE (make_decision) | *division agent* | platform_decision | platform_decision |
| PDE (build_production_requirements) | Content-Agent | production_requirements | production_requirements |
| Reddit Division | Content-Agent | content_brief | division_enrichment |
| Content-Agent | *writer* | content_brief | brief_routing |
| Writer | Content-Agent | script_draft | script_production |
| Video-Agent | Publishing-Agent | video_package | video_production |
| Media-Agent | Publishing-Agent | media_package | media_production |

### 9.3 Pipeline Stages

| Stage | Description | Agents Involved |
|-------|-------------|-----------------|
| `platform_decision` | PDE selects platform and format | PDE only |
| `production_requirements` | PDE builds producer-ready brief | PDE → Content-Agent |
| `division_enrichment` | Platform-specific strategy added | Division Agent → Content-Agent |
| `brief_routing` | Content-Agent routes to correct writer | Content-Agent → Writer |
| `script_production` | Writer produces script draft | Writer → Content-Agent |
| `video_production` | Video-Agent enriches with production specs | Video-Agent → Publishing-Agent |
| `media_production` | Media-Agent enriches with media specs | Media-Agent → Publishing-Agent |

---

## 10. Validation Gate Summary

### 10.1 Gate Locations

```
PDE ──▶ [Gate 1: Schema validation] ──▶ production_requirements.json
                                                │
Division Agent ──▶ [Gate 2: Brief validation] ──▶ content_brief.json
                                                     │
Content-Agent ──▶ [Gate 3: Writer routing] ──▶ Writer
                                                     │
Writer ──▶ [Gate 4: Script quality gate] ──▶ script_draft.json
                                                  │
Video-Agent ──▶ [Gate 5: Constraint checks] ──▶ platform_package.json
```

### 10.2 Gate Details

| Gate | Location | Validator | Failure Mode |
|------|----------|-----------|-------------|
| 1. PDE Output | `Marketing/pde.py` → validate_production_requirements() | Schema: `production_requirements.schema.json` | sys.exit(1) in PDE |
| 2. Brief Validation | `Content-Agent/modules/output_validator.py` → validate_content_brief() | 15-field completeness + quality checks | sys.exit(1) in Content-Agent |
| 3. Writer Routing | `Content-Agent/modules/writer_registry.py` → find_writers_by_format() | Format-to-writer mapping exists | sys.exit(1) — "No active writer found" |
| 4. Script Quality | `Content-Agent/modules/output_validator.py` → validate_script_draft() | 7-field + platform constraints + video sanity | sys.exit(1) in Content-Agent |
| 5. Production Validation | `Content-Agent/modules/output_validator.py` → validate_for_production() | Format-specific checks | Warning only (non-fatal) |
| 6. Constraint Checks | `Scripts/platform_rules.py` → check_constraints() | Length, links, hashtags, title | Recorded in package; non-fatal |

### 10.3 Gate 4: Script Quality Gate (Most Critical)

This is the **strictest gate** in the pipeline:

```python
# REQUIRED_SCRIPT_FIELDS check → hard fail if missing
# Platform character limit check → hard fail if exceeded
# Brief alignment check → hard fail if platform/format mismatch
# Hook presence check → hard fail if hook is empty
# CTA intent match → warning if mismatched
# Duration sanity → warning for out-of-range video durations
# Visual producibility → warning if video format missing visual cues
# Claim grounding → warning for unsubstantiated claims
```

### 10.4 Gate 6: Constraint Checks (Video-Agent)

```python
# Scripts/platform_rules.py — check_constraints()
# Returns list of check results: { check, valid, detail }
results = [
    {"check": "length",       "valid": bool, "detail": "230/280 characters"},
    {"check": "links",        "valid": bool, "detail": "1 link(s) — allowed"},
    {"check": "title",        "valid": bool, "detail": "Title 45/100 chars"},
    {"check": "hashtags",     "valid": bool, "detail": "3/5 hashtags"},
    {"check": "platform_exists", "valid": bool, "detail": "platform config found"},
]
```

---

## 11. Schema Files

| Schema | Path | Required Props | Validates |
|--------|------|---------------|-----------|
| PlatformDecision | `Marketing/schemas/platform_decision.schema.json` | 25 | PDE internal decision (before enrichment) |
| ProductionRequirements | `Marketing/schemas/production_requirements.schema.json` | 8 | PDE output → Content-Agent |
| PlatformPackage | `Marketing/schemas/platform_package.schema.json` | 9 | Video-Agent → Publishing-Agent |

### 11.1 Schema Locations for Reference

```
Marketing/
├── schemas/
│   ├── platform_decision.schema.json        # 169 lines — 25 required props
│   ├── production_requirements.schema.json  # 126 lines — 8 required props
│   └── platform_package.schema.json         # 153 lines — 9 required props
├── pde.py                                   # Validator: custom draft-07 (stdlib)
├── platform_configs/                        # Platform config JSON files
└── divisions/
    └── reddit/
        ├── __init__.py                      # Package marker
        └── agent.py                         # 522 lines — Reddit Division pipeline
```

---

## Appendix A: Writer Registry Format Mapping

```python
# Agents/Content-Agent/modules/writer_registry.py
_WRITER_CAPABILITIES = {
    "Hook-CTA-Specialist": {
        "hook_optimization": {"avg_cycle_hours": 0.5},
        "cta_optimization":  {"avg_cycle_hours": 0.5},
    },
    "Social-Copy-Writer": {
        "x_post":            {"avg_cycle_hours": 1.0},
        "bluesky_text":      {"avg_cycle_hours": 1.0},
        "threads_post":      {"avg_cycle_hours": 1.0},
        "linkedin_post":     {"avg_cycle_hours": 1.5},
        "instagram_post":    {"avg_cycle_hours": 1.5},
    },
    "Carousel-Copy-Writer": {
        "carousel":          {"avg_cycle_hours": 2.0},
        "instagram_carousel":{"avg_cycle_hours": 2.0},
        "linkedin_carousel": {"avg_cycle_hours": 2.0},
    },
    "Article-Writer": {
        "medium_article":    {"avg_cycle_hours": 3.0},
        "blog_post":         {"avg_cycle_hours": 3.0},
        "quora_answer":      {"avg_cycle_hours": 1.5},
    },
    "Long-Form-Video-Writer": {
        "youtube_video":     {"avg_cycle_hours": 4.0},
        "youtube_short":     {"avg_cycle_hours": 2.0},
    },
    "Short-Form-Video-Writer": {
        "tiktok_reel":       {"avg_cycle_hours": 2.0},
        "instagram_reel":    {"avg_cycle_hours": 2.0},
        "reel":              {"avg_cycle_hours": 2.0},
    },
}
```

## Appendix B: Publisher Type Inference

```python
# Agents/Content-Agent/agent.py — _infer_production_target()
# Video formats go to Video-Agent:
video_formats = ["reel", "short", "video", "webinar", "podcast"]
# All other formats go to Media-Agent:
#   carousel, x_post, linkedin_post, bluesky_text, threads_post,
#   medium_article, blog_post, quora_answer, instagram_post, reddit_post
```

## Appendix C: Reddit Division Brief Routing

```python
# Marketing/divisions/reddit/agent.py
"routing": {
    "target_agent": "Content-Agent",
    "target_format": "content_brief",
    "pipeline_stage": "division_enrichment"
}
```

---

*This contract audit documents every handoff in the content production pipeline. All schemas, validators, and routing rules are frozen as per the approved Option B architecture. No new handoffs may be introduced without amending this document.*
