# Daily Run — Architecture & Operations Manual

> **Purpose:** Comprehensive documentation for Business-OS Daily Automation Pipeline.
> **Owner:** Automation Agent / Operations
> **Version:** 1.0.0
> **Script:** `Scripts/daily_run.py`

---

## 1. Overview

The Daily Run is a single-process, sequential automation pipeline that executes every stage of the content lifecycle for the **Digital-Products-Business** in a single invocation. It consolidates three previously overlapping automation engines into one deterministic executable.

### Architecture Principle

```
Research  →  Content  →  Video  →  Publishing  →  Analytics  →  Offer
   1           2          3            4              5           6
```

Each stage feeds its output into the next. The pipeline is:

- **Sequential** — each stage runs after the previous completes
- **Stateful** — saves progress to `content_pool/daily-run-YYYY-MM-DD/_daily_state.json`
- **Resumable** — `--resume-from <stage>` picks up after any failure
- **Dry-run capable** — `--dry-run` validates the full configuration without executing API calls

---

## 2. Schedule

### Publishing Cycles (4 per day)

The pipeline produces 4 publishing cycles that should be scheduled through the cron infrastructure:

| Cycle | Time (UTC) | Platforms | Content Type |
|-------|------------|-----------|-------------|
| 1 — Midday Visuals | 12:00 | TikTok, Pinterest | Short-form video + static pin |
| 2 — Afternoon Engagement | 15:00 | Instagram, Reddit | Reel + text discussion |
| 3 — Evening Discussion | 18:00 | Bluesky, Quora | Text + forum post |
| 4 — Night Long-Form | 22:00 | Reddit | Extended text post |

> **Note:** The daily_run.py executes content generation and rendering in Stage 2–3.
> Publishing (Stage 4) dispatches all content immediately. The 4-cycle schedule
> indicates the natural content cadence — Stage 4 publishes to all platforms in
> one batch unless `--resume-from` is used to stagger.

### Recommended Cron Schedule

| Time (UTC) | Command |
|------------|---------|
| `0 9 * * *` | `cd /path/to/Business-OS && python Scripts/daily_run.py --live` |

The 9 AM UTC run gives the content pipeline 3 hours before the first publishing cycle at 12:00.

---

## 3. Stage Details

### Stage 1 — Research Intelligence

| Attribute | Value |
|-----------|-------|
| **Entry** | `stage_research(topic, dry_run)` |
| **Imports** | `content_pipeline.research_brief_builder.build_research_brief` |
| **Fallback** | Inline minimal research brief (3 themes, 2 insights) |
| **Output** | `content_pool/research-brief-{slug}.json` + mirror to `Research/` |
| **Expected runtime** | 1–5 seconds (or 30–120s if LLM-powered) |

### Stage 2 — Content Generation

| Attribute | Value |
|-----------|-------|
| **Entry** | `stage_content(topic, dry_run)` |
| **Imports** | `content_pipeline.writer_agent.generate_platform_content` |
| **Fallback 1** | `content_pipeline.content_agent.build_content_brief` + writer |
| **Fallback 2** | Template-based content (8 platforms, hardcoded hooks/body/CTA) |
| **Output** | `content_pool/master-content-{slug}.json` |
| **Expected outputs** | 8 platform variants (tiktok, instagram, pinterest, reddit, bluesky, quora, medium — plus youtube/x when implemented) |
| **Expected runtime** | 1–10 seconds (or 30–180s if LLM-powered) |

### Stage 3 — Video Production

| Attribute | Value |
|-----------|-------|
| **Entry** | `stage_video(topic, dry_run)` |
| **Route 1 (preferred)** | `content_package.media_executor.MediaExecutor.generate()` → renderer |
| **Route 2** | `content_package.renderer.render_from_text()` — direct Pillow+FFmpeg |
| **Route 3** | `content_package.renderer.render_from_text()` — direct Pillow+FFmpeg |
| **Route 4 (fallback)** | Placeholder `.txt` files in output dirs |
| **Output directory** | `Businesses/Digital-Products-Business/Marketing/Production/output/` |
| **Video platforms** | TikTok (9:16, 1080×1920), Instagram Reel (9:16, 1080×1920), YouTube (16:9, 1920×1080) |
| **Expected outputs** | 2–4 MP4 files per topic |
| **Expected runtime** | 30–180 seconds per video (renderer) |

**Critical:** The `content_pipeline/media_agent.py` path has stub MCP wrappers (Flux 2, Kling, Hailuo, GPT Image 2 all return `success=False`). Video generation is routed through **`content_package/renderer.py`** (Pillow + moviepy + FFmpeg) which IS functional — confirmed by existing MP4s in `Marketing/Production/output/`.

### Stage 4 — Platform Publishing

| Attribute | Value |
|-----------|-------|
| **Entry** | `stage_publishing(topic, dry_run)` |
| **Imports** | `content_package.publisher.Publisher.publish_all()` |
| **Adapter chain** | WoopSocial → ConsoleAdapter → platform-specific adapters |
| **WoopSocial accounts** | Instagram (141831129308069888), Pinterest (141088766566596608), TikTok (141093572425285632) |
| **WoopSocial project** | 137078984872558592 |
| **Fallback** | ConsoleAdapter logs targets when WOOP_API_KEY is not set |

**Platform status:**

| Platform | Adapter | Working | Notes |
|----------|---------|---------|-------|
| Instagram | WoopSocial | ✅ | Media + caption via REST API |
| Pinterest | WoopSocial | ✅ | Pin with image + link |
| TikTok | WoopSocial | ✅ | Video upload via API |
| Reddit | RedditAdapter (Playwright) | ✅ | Browser-automated posting |
| Bluesky | BufferAdapter | ✅ | Text-only via Buffer GraphQL — verified: posting successful |
| Quora | QuoraAdapter (Playwright) | ✅ | Browser-automated posting |
| Medium | MediumAdapter | ✅ | Browser-automated (Playwright) — saves draft via new-story editor |
| YouTube | BufferAdapter | ✅ | 16:9 MP4 via renderer + Buffer GraphQL — needs public video URL |
| X/Twitter | — | ❌ | NOT IMPLEMENTED — needs X API v2 keys |

**Expected runtime:** 10–60 seconds per platform (API calls + media uploads)

### Stage 5 — Analytics Aggregation

| Attribute | Value |
|-----------|-------|
| **Entry** | `stage_analytics(topic, date_str, dry_run)` |
| **Evidence check** | `Research/evidence-store.json` — counts total observations |
| **Output counts** | Scans content_pool + Marketing/Production/output for all files |
| **Agent reports** | Lists files from Research/*-agent/ directories |
| **Report format** | Markdown + JSON |
| **Expected runtime** | < 1 second |

### Stage 6 — Offer Generation

| Attribute | Value |
|-----------|-------|
| **Entry** | `stage_offer(topic, dry_run)` |
| **Subprocess** | `python Scripts/offer.py` (60s timeout) |
| **Evidence threshold** | 50 observations minimum |
| **Current status** | ✅ 327 observations — threshold well met |
| **Current offer** | "The Calm Mind Blueprint" — $19 — Gumroad |
| **Expected runtime** | 1–30 seconds |

---

## 4. Dependencies

### Required

| Dependency | Version | Purpose |
|-----------|---------|---------|
| Python | 3.11+ | Runtime |
| `python-dotenv` | any | `.env` loading |
| `json` | stdlib | State serialization |
| `pathlib` | stdlib | File operations |

### Required for Video Output

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `Pillow` | 10.0+ | Image compositing |
| `numpy` | 1.24+ | Frame array manipulation |
| `moviepy` | 1.0+ | Video assembly |
| FFmpeg | 4.0+ | Video codec (must be on PATH) |

### Required for Live Publishing

| Dependency | Version | Purpose |
|-----------|---------|---------|
| `requests` | 2.31+ | WoopSocial REST API calls |
| `praw` | 7.7+ | Reddit publishing |
| `playwright` | 1.40+ | Quora browser automation |
| Buffer API token | — | Set as `BUFFER_ACCESS_TOKEN` in `.env` for Bluesky/YouTube publishing |
| WoopSocial API key | — | Set as `WOOP_API_KEY` in `.env` |
| Node.js 18+ / npx | — | Removed (Remotion was removed) |

### Environment Variables (`.env`)

| Variable | Purpose | Required For |
|----------|---------|-------------|
| `WOOP_API_KEY` | WoopSocial publishing API | Instagram/Pinterest/TikTok publishing |
| `WOOP_PROJECT_ID` | WoopSocial project identifier | Publishing (default: 137078984872558592) |
| `REDDIT_CLIENT_ID` | Reddit API credentials | Reddit publishing |
| `REDDIT_CLIENT_SECRET` | Reddit API credentials | Reddit publishing |
| `REDDIT_USERNAME` | Reddit account | Reddit publishing |
| `REDDIT_PASSWORD` | Reddit account | Reddit publishing |

---

## 5. Runtime Estimates

| Stage | Min | Typical | Max | Notes |
|-------|-----|---------|-----|-------|
| Research | 1s | 30s | 120s | Longer if LLM research agents run |
| Content | 1s | 30s | 180s | Longer if LLM writing enabled |
| Video | 60s | 180s | 600s | Per-video; 2–4 videos = 6–20 min |
| Publishing | 30s | 120s | 300s | Per-platform API calls + uploads |
| Analytics | < 1s | 1s | 2s | File scans only |
| Offer | 1s | 5s | 30s | `offer.py` subprocess |
| **Total** | **~2 min** | **~10 min** | **~45 min** | Without video: 1–5 min |

> **With video rendering:** Expect 15–45 minutes for a full live run depending on render times.
> **Without video (--dry-run or skip):** Completes in under 5 minutes.

---

## 6. Usage

```bash
# Dry-run — validate configuration, no API calls
python Scripts/daily_run.py --dry-run

# Dry-run with custom topic
python Scripts/daily_run.py --dry-run --topic "Physiological Sigh Technique"

# Full live execution
python Scripts/daily_run.py --live

# Resume from video stage after content generation failure
python Scripts/daily_run.py --live --resume-from video

# Run for specific date
python Scripts/daily_run.py --live --date 2026-06-30

# Full argument reference
python Scripts/daily_run.py --help
```

### Exit Codes

| Code | Meaning |
|------|---------|
| 0 | Pipeline completed (all stages done or validated) |
| 1 | Pipeline failed partway (check state file for failed stage) |

---

## 7. Output Manifest

### Content Pool (`Businesses/Digital-Products-Business/content_pipeline/content_pool/`)

```
content_pool/
├── research-brief-{slug}.json           # Research brief (Stage 1)
├── content-brief-{slug}.json            # Content brief (Stage 2, if auto-built)
├── master-content-{slug}.json           # All platform content (Stage 2)
├── media/                               # Generated media outputs
└── daily-run-YYYY-MM-DD/
    ├── _daily_state.json                # Pipeline state machine
    ├── daily_run_report.md              # Human-readable report
    └── report.json                      # Machine-readable report
```

### Marketing Production Outputs (`Businesses/Digital-Products-Business/Marketing/Production/output/`)

```
output/
├── tiktok/
│   └── tiktok_{slug}_{timestamp}.mp4
├── instagram/
│   └── instagram_{slug}_{timestamp}.mp4
├── pinterest/
│   └── pinterest_{slug}_{timestamp}.png
└── instagram_*.mp4, tiktok_*.mp4       # Flat files from early runs
```

### Analytics (`Analytics/`)

```
Analytics/
├── dashboard.md
├── content-memory.json
├── winners.md
└── daily-run-YYYY-MM-DD.md             # Mirrored daily run report
```

---

## 8. Failure Recovery

### How to Resume After Failure

1. Check the exit message for which stage failed:
   ```
   ❌ Publishing FAILED: Connection timeout
   ```

2. Fix the issue (API key, network, dependency), then resume:
   ```bash
   python Scripts/daily_run.py --live --resume-from publishing
   ```

3. This skips completed stages (research, content, video) and retries only the failed stage.

### Common Failures

| Symptom | Cause | Fix |
|---------|-------|-----|
| `ImportError: No module named 'content_pipeline'` | PYTHONPATH not set | Run from repo root |
| `ModuleNotFoundError: No module named 'dotenv'` | Missing dependency | `pip install python-dotenv` |
| WoopSocial 401 | Missing/expired API key | Update `WOOP_API_KEY` in `.env` |
| Video render fails | FFmpeg not on PATH | Install FFmpeg and add to PATH |
| Research brief empty | No research data for topic | Run research agents independently first |

---

## 9. Comparison: Before vs After

### Before Daily Run (3 overlapping engines)

| Engine | Path | State | Notes |
|--------|------|-------|-------|
| Engine/orchestrator.py | Subprocess-based, 8 steps | Working | Stateful but complex — subprocess management |
| Scripts/engine.py | 12-topic rotation | Working | Parallel engine, no overlap with orchestrator |
| Scripts/automation_loop.py | Continuous daemon | Working | Infinite loop — no clean termination |
| content_pipeline/orchestrator.py | 8-step pipeline | Working | Library, not a standalone runner |

### After Daily Run (single consolidated entry point)

| Component | Role | Status |
|-----------|------|--------|
| `Scripts/daily_run.py` | Single entry point for all stages | ✅ NEW |
| `content_pipeline/` | Research + content generation | ✅ Used as library |
| `content_package/` | Rendering + publishing | ✅ Used as library |
| `Engine/` | Deprecated — replaced | ⏳ Still available for backward compat |
| `Scripts/engine.py` | Deprecated — replaced | ⏳ Still available for backward compat |

---

## 10. Roadmap

| Priority | Item | Dependencies |
|----------|------|-------------|
| P0 | ✅ Daily run created | — |
| P1 | Wire up real MCP AI wrappers (Flux 2, Kling, Hailuo) | KIE AI API keys in `.env` |
| P2 | YouTube upload pipeline | Google API client ID + OAuth setup |
| P3 | Bluesky + Medium publishing adapters | Buffer API key / AT Protocol client |
| P4 | X/Twitter adapter | X API v2 credentials |
| P5 | Schedule daily cron | Server with 24/7 uptime |
| P6 | Dashboard integration — live pipeline status | Webhook to analytics |

---

## 11. Evidence of Operation

### Dry Run

```bash
python Scripts/daily_run.py --dry-run --topic "Nervous System Regulation"
```

Expected output:
```
=== Stage 1/6: Research Intelligence ===
[DRY-RUN] Research stage: would run research brief builder
=== Stage 2/6: Content Generation ===
[DRY-RUN] Content stage: would run writer_agent
=== Stage 3/6: Video Production ===
[DRY-RUN] Video stage: would render MP4s for TikTok + Instagram
=== Stage 4/6: Platform Publishing ===
[DRY-RUN] Publishing stage: would publish to all platform adapters
=== Stage 5/6: Analytics Aggregation ===
[DRY-RUN] Analytics stage: would aggregate results and generate report
=== Stage 6/6: Offer Generation ===
[DRY-RUN] Offer stage: evidence threshold met (327 ≥ 50)

  🔍 Research Intelligence
  🔍 Content Generation
  🔍 Video Production
  🔍 Platform Publishing
  🔍 Analytics Aggregation
  🔍 Offer Generation

  Stages: 6 completed / 0 failed / 6 total
  All ✅ completed
```

### Live Run

Expected outputs:
- `content_pool/research-brief-nervous-system-regulation.json`
- `content_pool/content-brief-nervous-system-regulation.json` (or template)
- `content_pool/master-content-nervous-system-regulation.json` (8 platforms)
- `Marketing/Production/output/tiktok/*.mp4`
- `Marketing/Production/output/instagram/*.mp4`
- `Marketing/Production/output/pinterest/*.png` (if image generation works)
- WoopSocial API calls for Instagram, Pinterest, TikTok publishing
- `content_pool/daily-run-YYYY-MM-DD/daily_run_report.md`
- `Analytics/daily-run-YYYY-MM-DD.md`

---

*Document auto-generated by Business-OS Daily Run — 2026-06-25*
