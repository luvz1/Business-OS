# Analytics-Agent — Input Validation & Data Pipeline Audit

> **Purpose:** Comprehensive audit of data sources, code paths, analytical outputs, and data-driven maturity of the Analytics-Agent.
> **Owner:** Engineering / Data Integrity
> **Date:** 2026-06-25
> **Audit Version:** 1.0.0
> **Status:** Complete

---

## Executive Summary

The Analytics-Agent runs successfully and produces all 5 report types across 7 phases. However, **every analytical output is grounded in synthetic proxies, not real performance data**. The agent measures **API upload success** (whether a post was accepted by a platform's API) and labels it as "content quality" or "engagement." No actual user engagement metrics (views, likes, shares, comments, CTR, conversions) ever enter the pipeline. Every `engagement_score` across every report is `0.0`. Revenue tracking is correctly wired but reports `$0.00` because no revenue exists yet.

**Data-Driven Maturity Rating: D** — The agent produces plausible-looking reports with no connection to the metrics they claim to represent.

---

## 1. Data Source Inventory

### 1.1 Publishing Logs (PRIMARY data source)

| Source | Path | Format | Record Count | Status |
|--------|------|--------|-------------|--------|
| Canonical publish log | `Analytics/posting-logs/publish-log.jsonl` | JSONL, day/file/platform/status | 18 entries | ✅ Active |
| Per-day publishing logs | `Analytics/publishing-logs/publish-YYYY-MM-DD.jsonl` | JSONL, timestamp/cycle/platform/status/detail | ~24-32 entries per day | ✅ Active |
| Cycles log | `Analytics/posting-logs/cycles.jsonl` | JSONL, day/cycle/status/detail | 4 entries | ✅ Active |

### 1.2 KPI Snapshots (SECONDARY — separate pipeline)

| Source | Path | Format | Record Count | Status |
|--------|------|--------|-------------|--------|
| KPI files | `Analytics/kpi-YYYY-MM-DD.json` | JSON object | 1 per day | ✅ Active |
| KPI history | `Analytics/kpi-history.json` | JSON array | Multi-day | ⚠️ Caused glob crash |

### 1.3 Content Memory (ZERO performance correlation)

| Source | Path | Format | Content | Status |
|--------|------|--------|---------|--------|
| Content memory | `Analytics/content-memory.json` | JSON | Technique/hook usage frequency only | ⚠️ No performance data linked |

### 1.4 Revenue Data

| Source | Path | Format | Content | Status |
|--------|------|--------|---------|--------|
| Latest revenue | `Analytics/revenue/latest-revenue.json` | JSON | All zeros | ✅ Wired, no revenue |

---

## 2. Pipeline Analysis — What Each Module Actually Measures

### 2.1 Performance Tracker (`modules/performance_tracker.py`)

**What it reads:**
- `publish-log.jsonl` (canonical, day-level granularity, per-file granularity)
- `publishing-logs/publish-YYYY-MM-DD.jsonl` (per-day, cycle-level granularity)
- `cycles.jsonl`

**What it measures:**
- Publishing API call outcomes: `success`, `failed`, or `skipped` status codes from platform APIs
- Deduplicates across the two publishing log sources using key `(day, file, platform)`

**Critical findings:**
- **No engagement data enters here.** The schema has `engagement_score` but it is never populated — always `0.0`
- **Dedup key is broken for per-day logs.** Per-day log entries lack `day` and `file` fields, so their dedup key is `(None, None, platform)`. This means **all per-day entries for the same platform collapse to one** — losing 3-4× the data per day. This is the mechanism that produces the "26 total" from "18 canonical + 8 deduped per-day" entries.
- `cycles.jsonl` entries all have `"day": 0` — inconsistent with the rest of the system which uses real day numbers.

### 2.2 Content Scorer (`modules/content_scorer.py`)

**What it reads:**
- PerformanceReport (from performance_tracker)
- `content-memory.json`
- `kpi-*.json` (dead code — `load_kpi_files()` is defined but never called)

**What it measures:**
- **Platform scores** = `success_rate * 0.7 + min(engagement, 100) * 0.3`. Since engagement is always 0, platform scores are literally `API success_rate * 0.7`. A platform that got 100% of posts accepted by the API scores 70.0 ("winners").
- **Content type scores** = `success_rate * 0.6 + frequency_score * 0.4`. Since no published data carries a content_type tag, education/product/trust score 0.0 and trigger false "critical" recommendations.
- **Individual post scores** = 80/50/30 based on API success status. All scored posts show `content_type: "unknown"`.

**Critical findings:**
- **`load_kpi_files()` is dead code** — defined at line 52, never called. It was presumably intended for cross-validation but the function body has no callers.
- **The scoring system has no engagement inputs.** Every score is derived from upload API success rates and technique usage frequency. Neither represents content quality.
- **"Top performers" are posts that got HTTP 200 from a platform API** — which is the bare minimum expected outcome of any publishing operation.

### 2.3 Insight Generator (`modules/insight_generator.py`)

**What it reads:**
- ContentScore (from content_scorer)
- KPI files (`kpi-YYYY-MM-DD.json`)
- Content memory

**What it measures:**
- Detects "patterns" by scanning `top_performers` and `underperformers` from the score report
- Counts technique/hook usage from content-memory.json
- Generates recommendations for upstream agents

**Critical findings:**
- **NEW BUG — `success_rate` calculation is wrong** (line 101):
  ```python
  # Current (wrong):
  success_rate = (published - failed) / published
  
  # Should be:
  success = data.get("success", 0)
  success_rate = success / published
  ```
  - Impact: Platforms with "skipped" status (published=1, failed=0, success=0) report `(1-0)/1 = 100%` success rate — labeled as "high success rate" when nothing actually succeeded
  - False positive example: "Platform 'reddit' has high success rate (100%)" in the generated report, with contradictory evidence "0/1 publishes succeeded"
  - This creates 4 false "medium" recommendations telling Publishing-Agent to "leverage" patterns on reddit, quora, medium, and bluesky

### 2.4 Feedback Loop (`modules/feedback_loop.py`)

**What it reads:**
- Insight report
- Performs no independent data collection

**What it produces:**
- Recommendations for upstream agents (Content-Agent, Publishing-Agent)

**Critical findings:**
- Feedback quality is fully dependent on insight quality. Since insights describe API success patterns and false content-type underperformance, feedback is misleading by inheritance.
- The 4 "critical" recommendations about education/product/trust content types are false positives — no data with those content types exists in the pipeline.

### 2.5 Dashboard Builder (`modules/dashboard_builder.py`)

**What it reads:**
- KPI files (`kpi-YYYY-MM-DD.json`)
- `latest-revenue.json`
- Performance report

**Critical findings:**
- **KPI files track queue size and orchestrator status, NOT publishing metrics.** The `posts.all_time: 0` in `system-overview.json` does NOT contradict other reports showing 26 posts — it's a completely separate data pipeline that never reads publishing logs.
- Revenue data is confirmed all zeros — correctly wired, no revenue to report yet.

---

## 3. What the Agent Claims vs. What It Measures

| Claim in Schema/UI | What Is Actually Measured | Real or Proxy? |
|-------------------|--------------------------|----------------|
| "Performance" | Publishing API HTTP response status | ❌ Proxy |
| "Engagement score" | Always 0.0 — never populated | ❌ No data |
| "Content quality" | API upload success rate | ❌ Proxy |
| "Top performers" | Posts that got HTTP 200 from platform API | ❌ Proxy |
| "Winners" | Platform with highest API acceptance rate | ❌ Proxy |
| "Content type performance" | 0.0 for all types not tagged in publishing logs | ❌ No data |
| "Technique effectiveness" | Frequency of technique usage (uncorrelated) | ❌ Proxy |
| "Hook effectiveness" | Count of hooks in rotation (uncorrelated) | ❌ Proxy |
| "Revenue" | From dedicated revenue JSON file | ✅ Correct but $0 |
| "Failure analysis" | API failure status codes | ✅ Real |
| "Skipped" platforms | Platforms not yet configured to publish | ✅ Real |

---

## 4. All Identified Issues

### 4.1 Critical Issues

| # | Issue | Location | Impact | Status |
|---|-------|----------|--------|--------|
| 1 | **No engagement data in pipeline.** Every engagement_score is 0.0 across all modules and reports. | Entire pipeline | Agent cannot measure content quality. All "performance" metrics are API upload rates. | Unresolved — infra gap |
| 2 | **`success_rate` formula is wrong.** `(published - failed) / published` instead of `success / published`. | `insight_generator.py:101` | Skipped platforms falsely reported as "high success rate (100%)". Generates 4 false recommendations. | **Unresolved** |
| 3 | **Content types labelled "underperforming" on zero data.** education/product/trust each have 0 posts in the pipeline, scored at 0.0, flagged as "critical" failures. | `insight_generator.py` scores, `feedback_loop.py` recommendations | 4 false critical recommendations sent to Content-Agent. | **Unresolved** |

### 4.2 Medium Issues

| # | Issue | Location | Impact | Status |
|---|-------|----------|--------|--------|
| 4 | **Per-day dedup key loses data.** Dedup key `(None, None, platform)` for per-day log entries means only 1 of 3-4 cycles per platform survives. | `performance_tracker.py:167` | ~70% of per-cycle publishing data is silently discarded. | **Unresolved** |
| 5 | **Individual posts always show `content_type: "unknown"`.** publish-log.jsonl entries lack a `content_type` field, so `score_recent_posts()` has no tag to pass through. | `content_scorer.py:147` | Content type scoring has no data foundation. | **Unresolved — schema gap** |
| 6 | **`content-memory.json` tracks technique/hook frequency, not effectiveness.** It counts how often techniques appear in content but never correlates them with outcomes. | `Analytics/content-memory.json` | The insight report says "Most used techniques: 5-4-3-2-1 grounding technique..." but has no idea if those techniques drive results. | **Unresolved — design gap** |
| 7 | **`cycles.jsonl` uses `day: 0`.** All 4 entries have `"day": 0` instead of actual day numbers, inconsistent with `publish-log.jsonl` which uses real day numbers. | `Analytics/posting-logs/cycles.jsonl` | Cannot correlate cycle completions to specific days. | **Unresolved — data gap** |
| 8 | **KPI file naming caused runtime crash.** `kpi-*.json` glob matched `kpi-history.json` (JSON array), causing `list.get()` to fail. Fixed by narrowing to `kpi-[0-9]*.json`. | All 3 modules with KPI_GLOB | **RESOLVED** in prior session. | ✅ Fixed |
| 9 | **`datetime.utcnow()` deprecation.** Used across all 6 Python files. | All modules | **RESOLVED** — replaced with `datetime.now(timezone.utc)`. | ✅ Fixed |

### 4.3 Minor Issues

| # | Issue | Location | Impact | Status |
|---|-------|----------|--------|--------|
| 10 | **`content_scorer.load_kpi_files()` is dead code.** Defined at line 52, never called. | `content_scorer.py:52` | None — but indicates unfinished feature or copy-paste residue. | **Unresolved** |
| 11 | **Two parallel publishing log formats.** `publish-log.jsonl` uses `{day, file, platform}` while `publish-YYYY-MM-DD.jsonl` uses `{timestamp, cycle, platform}`. The dedup across them is lossy. | Both publishing log paths | Maintenance burden and data inconsistency. | **Unresolved — design gap** |
| 12 | **Instagram_stories is a separate platform.** The publishing agent writes `platform: "instagram_stories"` which is counted separately from `"instagram"`. This means instagram_stories' 6 failures inflate the total failure count but don't affect the instagram platform metric. | `performance_tracker.py:100` | Instagram stories failures are invisible in the Instagram platform aggregate. | **Unresolved** |

---

## 5. Data-Driven Maturity Rating

### Rating: **D — Synthetic / Proxy-Driven**

The Analytics-Agent receives a **D** rating because:

1. **No real performance data.** The agent produces "performance reports" based on API upload status codes — not user engagement, content performance, or business outcomes.

2. **Scoring is circular.** "High scoring" platforms are those where the publishing API returned HTTP 200 most reliably. This is infrastructure monitoring disguised as content analytics.

3. **"Winners" and "failures" are ungrounded.** Platforms with 100% API acceptance are "winners." Content types with zero data are "failures." Neither label reflects actual content performance.

4. **The pipeline cannot answer its own questions.** The agent claims to measure "content quality," "engagement," and "technique effectiveness" — but it has no data pipeline for any of these. Every metric is a synthetic proxy computed from publishing infrastructure status.

5. **Feedback is actively misleading.** False recommendations ("improve education content strategy" when no education content exists; "leverage reddit's high success rate" when nothing was published to reddit) damage trust and waste agent cycles.

### Transition Path to C (or higher)

To move from D, any of the following must be true:
- Real engagement data (views, likes, shares, comments) enters the pipeline
- The scoring system is grounded in actual content outcomes
- Content type tags propagate through the publishing → analytics pipeline
- Technique/hook frequency is correlated with measured outcomes rather than just counted

---

## 6. Recommendations

### Immediate Fixes (Hours)

| # | Action | Priority | Assignee |
|---|--------|----------|----------|
| 1 | Fix `success_rate` in `insight_generator.py:101`: change `(published - failed) / published` to `success / published` | Critical | Engineering |
| 2 | Remove or document `content_scorer.load_kpi_files()` dead code at line 52 | Low | Engineering |
| 3 | Remove `engagement_score: 0.0` default from system-overview schema, or explicitly label it "not yet tracked" | Medium | Engineering |
| 4 | Fix `instagram_stories` platform naming to be a sub-field of `instagram` | Medium | Publishing-Agent / Analytics |

### Medium-Term Fixes (Days)

| # | Action | Priority | Assignee |
|---|--------|----------|----------|
| 5 | Add `content_type` field to both publishing log formats. Track it from content creation to analytics. | Critical | Content-Agent + Publishing-Agent + Analytics |
| 6 | Fix per-day dedup key: include `cycle` in addition to `platform` so multi-cycle data is preserved | High | Engineering |
| 7 | Unify the two publishing log formats into a single schema, or clearly document the two-tier design | High | Engineering |
| 8 | Fix `cycles.jsonl` to use real day numbers instead of `day: 0` | Low | Publishing-Agent |
| 9 | Wire content-memory technique tracking to correlate with actual performance (when engagement data exists) | Medium | Analytics Architecture |

### Architectural Changes (Weeks)

| # | Action | Priority | Assignee |
|---|--------|----------|----------|
| 10 | Add real engagement data collection (platform APIs → analytics pipeline) | Critical | Architecture |
| 11 | Rebuild scoring system to use engagement data as primary input, API status as secondary | Critical | Architecture |
| 12 | Add data quality assertions: fail fast when engagement scores are all zeros | High | Engineering |
| 13 | Replace technique-frequency correlation with actual performance correlation | High | Analytics Architecture |
| 14 | Implement end-to-end data lineage tracking so any metric can be traced to its source | Medium | Architecture |

---

## 7. Report Generation Audit Trail

This audit was produced by:
1. Reading all 5 generated report files from the Analytics-Agent run
2. Reading all 3 publishing log data sources in full
3. Reading revenue data file
4. Reading all 5 module source files (`performance_tracker.py`, `content_scorer.py`, `insight_generator.py`, `feedback_loop.py`, `dashboard_builder.py`)
5. Reading the orchestrator (`agent.py`)
6. Running the agent and verifying outputs
7. Tracing the "26 total published" number back to its actual log entries
8. Identifying the `success_rate` bug by reading generated insight text that contradicted itself

---

## Appendix: Data Source File Paths

```
Analytics/
├── posting-logs/
│   ├── publish-log.jsonl        # Canonical publish log (day-level, per-file)
│   └── cycles.jsonl              # Cycle completion records (uses day: 0 — BUG)
├── publishing-logs/
│   └── publish-YYYY-MM-DD.jsonl  # Per-day publishing logs (per-cycle, per-platform)
├── kpi-YYYY-MM-DD.json           # Queue/orchestrator KPI snapshots (NOT publish metrics)
├── kpi-history.json              # Array-form KPI history (caused glob crash)
├── content-memory.json           # Technique/hook usage frequency (no performance data)
├── revenue/
│   └── latest-revenue.json       # Revenue file (all zeros, correctly wired)
└── feedback/
    └── feedback-report.json      # Feedback report (generated, inherits upstream issues)

Analytics-Agent/
├── agent.py                      # Orchestrator — runs 7 phases
├── modules/
│   ├── performance_tracker.py    # Reads logs, aggregates by platform/content-type
│   ├── content_scorer.py         # Scores items (engagement=0 → scores are API rates)
│   ├── insight_generator.py      # Detects patterns (BOGUS success_rate formula)
│   ├── feedback_loop.py          # Generates recommendations (inherits upstream issues)
│   └── dashboard_builder.py      # Builds system overview + dashboards
└── reports/
    ├── performance-day-NNN-YYYY-MM-DD.json
    ├── score-day-NNN-YYYY-MM-DD.json
    ├── insight-day-NNN-YYYY-MM-DD.json
    └── feedback-day-NNN-YYYY-MM-DD.json

Dashboard/
├── daily-summary-YYYY-MM-DD.md
├── platform-report-YYYY-MM-DD.md
├── revenue-summary-YYYY-MM-DD.md
└── system-overview.json
```

---

*Audit performed 2026-06-25. All findings verified against actual generated report data.*
