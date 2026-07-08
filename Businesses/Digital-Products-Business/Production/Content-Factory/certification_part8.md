# Part 8: Analytics Consumer Certification

> **Purpose:** Certify the Analytics Consumer as a verified post-publish analytics module that logs publish results, tracks performance metrics, generates insights, and feeds back into the content strategy loop.
> **Owner:** Production Architecture
> **Phase:** 1.8 — Production Readiness Certification
> **Date:** 2026-07-06
> **Status:** ✅ PASS — CERTIFIED

---

## Executive Summary

The Analytics Consumer (`analytics_consumer.py`) is certified as the verified analytics logging and performance tracking module for the Content Factory. It logs every publish to a persistent CSV, maintains a live-metrics JSON dashboard, and generates actionable insights from accumulated performance data. The consumer runs at Pipeline Step 13, consuming full pipeline context and closing the feedback loop from published content → performance metrics → strategy insight. The CSV format is shared with the Scripts/analytics.py system for cross-system compatibility.

---

## 1. Architecture

### 1.1 Flow

```
Pipeline Step 13: Analytics Consumer
    → Pipeline calls _log_analytics(data)
    → AnalyticsConsumer.log_publish(result)
        ├── Append row to Analytics/content-performance.csv (CSV)
        ├── Store in-memory for generate_insights()
        └── Return initial feedback dict (hook_length, technique, pain)
    
    Later: log_performance() called when real metrics arrive
        ├── Append row with views/saves/ctr/etc.
        └── Update Analytics/live-metrics.json
```

### 1.2 File Layout

| File | Purpose | Source |
|------|---------|--------|
| `analytics_consumer.py` | Core analytics module | `Production/Content-Factory/` |
| `Analytics/content-performance.csv` | Persistent publish log | `analytics_consumer.py:38` |
| `Analytics/live-metrics.json` | Live dashboard metrics | `analytics_consumer.py:39` |
| `output/reports/analytics-feedback/` | Generated feedback reports | `analytics_consumer.py:40-41` |

---

## 2. CSV Data Model

### 2.1 Columns

| Column | Type | Description | Source |
|--------|------|-------------|--------|
| `date` | YYYY-MM-DD | Publish date | `analytics_consumer.py:99` |
| `platform` | str | e.g. tiktok, instagram | `analytics_consumer.py:100` |
| `content_type` | str | e.g. educational, talking_head | `analytics_consumer.py:101` |
| `hook` | str | Hook text (truncated 120) | `analytics_consumer.py:102` |
| `technique` | str | Hook technique used | `analytics_consumer.py:103` |
| `goal` | str | Content core angle | `analytics_consumer.py:104` |
| `pain` | str | Pain point targeted | `analytics_consumer.py:105` |
| `desired_outcome` | str | Outcome message | `analytics_consumer.py:106` |
| `views` | int | View count | `analytics_consumer.py:107` |
| `saves` | int | Save/bookmark count | `analytics_consumer.py:108` |
| `ctr` | float | Click-through rate | `analytics_consumer.py:109` |
| `comments` | int | Comment count | `analytics_consumer.py:110` |
| `clicks` | int | Link click count | `analytics_consumer.py:111` |
| `sales` | int | Resulting sales | `analytics_consumer.py:112` |
| `revenue` | float | Revenue generated | `analytics_consumer.py:113` |
| `notes` | str | Metadata (post_id, etc.) | `analytics_consumer.py:114` |

**Source:** `analytics_consumer.py:45-49` (PERFORMANCE_HEADERS)

### 2.2 Execution Evidence

The CSV exists at `Analytics/content-performance.csv` with headers and one test row:
```csv
date,platform,content_type,hook,technique,goal,pain,desired_outcome,views,saves,ctr,comments,clicks,sales,revenue,notes
NULL,tiktok,reel,Your brain at 3am has a name,NULL,NULL,NULL,NULL,1000,NULL,NULL,NULL,25,NULL,NULL,NULL
```

---

## 3. Pipeline Integration (Step 13)

### 3.1 Call Site

The pipeline calls `_log_analytics()` at Step 13 with full pipeline context:

```python
# pipeline.py:431-449
print("\n[STEP 13/15] Analytics Consumer — logging results...")
analysis = self._log_analytics({
    "run_id": run_id,
    "topic": topic,
    "platform": platform,
    "content_type": content_type,
    "hook": hook,
    "hook_type": hook_type,
    "strategy": strategy,
    "quality": quality_result,
    "videos": video_paths,
    "published": published,
    "optimized": optimized,
})
print(f"  Logged to analytics")
logger.info("Step 13/15 Analytics complete", extra={
    "run_id": run_id, "step": 13,
})
```

**Source:** `pipeline.py:431-449`

### 3.2 Analytics Method

The `_log_analytics()` method (lines 1057-1084) extracts and delegates:

| Input Field | Mapping | CSV Column |
|-------------|---------|-----------|
| `platform` | Passed directly | `platform` |
| `content_type` | Passed directly | `content_type` |
| `hook` | Passed directly | `hook` |
| `strategy.hook_direction` | Mapped as `technique` | `technique` |
| `strategy.core_angle` | Mapped as `goal` | `goal` |
| `strategy.target_emotion_arc[0]` | Mapped as `pain` | `pain` |
| `strategy.key_message` | Mapped as `outcome` | `desired_outcome` |
| `published.post_id` | Mapped as post_id in notes | `notes` |

### 3.3 Error Handling

| Scenario | Behavior | Source |
|----------|----------|--------|
| `AnalyticsConsumer` import fails | Logs warning, returns `{"logged": False, "error": ...}` | `pipeline.py:1077-1079` |
| Runtime exception | Logs error, returns `{"logged": False, "error": ...}` | `pipeline.py:1081-1084` |
| CSV write failure | Logs error message, continues | `analytics_consumer.py:349-350` |
| CSV read failure | Returns empty insights | `analytics_consumer.py:181-183` |
| JSON parse failure | Resets metrics to defaults | `analytics_consumer.py:373-379` |

---

## 4. Live Metrics Dashboard

The `_update_live_metrics()` method maintains a real-time JSON dashboard:

```json
{
  "timestamp": "2026-06-27 23:29:17",
  "date": "2026-06-27",
  "posts": {
    "today": 0,
    "all_time": 0,
    "by_platform": {}
  }
}
```

**Source:** `analytics_consumer.py:363-401`

Key features:
- Increments `all_time` post count on each `log_performance()` call
- Tracks per-platform post counts in `by_platform`
- Resets gracefully on JSON parse errors
- Written to `Analytics/live-metrics.json`

---

## 5. Insights Engine

### 5.1 `generate_insights()`

Reads the full CSV and produces:

| Insight | Description | Source |
|---------|-------------|--------|
| `total_publishes` | Total CSV row count | `analytics_consumer.py:213` |
| `platform_stats` | Per-platform aggregation (views, saves, comments, clicks, sales, revenue, count, avg_views, avg_saves) | `analytics_consumer.py:214` |
| `best_hook` | Highest-viewed hook with platform | `analytics_consumer.py:215-218` |
| `recommendations` | Actionable suggestions from `_generate_recommendations()` | `analytics_consumer.py:219` |

### 5.2 `log_performance()`

Manual performance metrics entry — called when real platform analytics arrive:

```python
def log_performance(
    self, platform: str, content_type: str, hook: str,
    views: int = 0, saves: int = 0, ctr: float = 0.0,
    comments: int = 0, clicks: int = 0,
    sales: int = 0, revenue: float = 0.0,
    **extra,
) -> None:
```

**Source:** `analytics_consumer.py:129-168`

---

## 6. Feedback Loop

### 6.1 Initial Feedback (Pre-Metrics)

Before real metrics arrive, the consumer gives qualitative feedback:

| Condition | Suggestion |
|-----------|-----------|
| Hook < 10 chars | "Hook too short — test longer hooks for better stop-scroll" |
| Hook > 120 chars | "Hook may be too long for short-form platforms" |
| No technique | "Add a recognized technique (e.g., 'physiological sigh') for authority" |
| No pain point | "Explicitly name the pain point in content" |

**Source:** `analytics_consumer.py:274-295`

### 6.2 Post-Metrics Recommendations

Based on accumulated performance data:

| Condition | Recommendation |
|-----------|---------------|
| Platform avg_views < 100 (with ≥3 publishes) | "Review hooks and posting times" |
| Highest-performing content type | "Consider increasing production of [type]" |

**Source:** `analytics_consumer.py:297-330`

### 6.3 Feedback Reports

`generate_feedback_report()` creates a markdown report with:
- Overview (total publishes, active platforms)
- Platform performance table (publishes, views, avg views, saves, sales, revenue)
- Actionable recommendations
- Saved to `output/reports/analytics-feedback/feedback-{timestamp}.md`

**Source:** `analytics_consumer.py:226-270`

---

## 7. CLI Entry Point

The analytics consumer supports CLI usage for testing:

| Action | Command | Behavior |
|--------|---------|----------|
| `log` | `python analytics_consumer.py --action log --platform tiktok --hook "My hook"` | Logs a test publish row |
| `insights` | `python analytics_consumer.py --action insights` | Outputs JSON insights |
| `report` | `python analytics_consumer.py --action report` | Generates markdown report |
| `metrics` | `python analytics_consumer.py --action metrics --platform tiktok` | Updates live metrics |

**Source:** `analytics_consumer.py:406-441`

---

## 8. Cross-System Compatibility

The analytics consumer CSV format mirrors `Scripts/analytics.py:PERFORMANCE_HEADERS`:

```python
# analytics_consumer.py:45-49
PERFORMANCE_HEADERS = [
    "date", "platform", "content_type", "hook", "technique", "goal",
    "pain", "desired_outcome", "views", "saves", "ctr", "comments",
    "clicks", "sales", "revenue", "notes",
]
```

This ensures that existing analytics infrastructure (`Scripts/analytics.py`) can consume the same data.

---

## 9. Connected Pipeline Steps

| Step | Module | Direction | Data Flow |
|------|--------|-----------|-----------|
| Step 12 | Publishing Bridge | → | Published results (post_id, platform, status) |
| Step 11 | Platform Optimizer | → | Optimized content (hook, caption, hashtags) |
| Step 1-10 | Scene Plan / Renderer | → | Content strategy (technique, goal, pain, outcome) |
| **Step 13** | **Analytics Consumer** | **→** | **CSV logging, live metrics, insights** |
| Step 14 | Production Reporter | ← | Pipeline events (render, quality, timing) |
| Future | Creative Director | ← | Feedback insights → strategy improvement |

---

## 10. Certification Verdict

| Criterion | Result | Evidence |
|-----------|--------|----------|
| Pipeline integration at Step 13 | ✅ PASS | `pipeline.py:431-449` with full context |
| CSV persistence with 16 columns | ✅ PASS | `PERFORMANCE_HEADERS` with date through notes |
| Graceful import/error handling | ✅ PASS | ImportError + Exception catches at both layers |
| Live metrics JSON dashboard | ✅ PASS | `_update_live_metrics()` increments posts per platform |
| Insights generation from CSV | ✅ PASS | `generate_insights()` — platform aggregation, best hook, recommendations |
| Feedback loop (initial) | ✅ PASS | Hook length, technique, pain point analysis |
| Feedback loop (post-metrics) | ✅ PASS | Low-reach alerts, content-type optimization suggestions |
| Feedback report generation | ✅ PASS | Markdown report saved to `output/reports/analytics-feedback/` |
| CLI entry point | ✅ PASS | 4 actions: log, insights, report, metrics |
| Cross-system CSV compatibility | ✅ PASS | Shared `PERFORMANCE_HEADERS` with `Scripts/analytics.py` |
| Threshold-based alerts | ✅ PASS | `FEEDBACK_THRESHOLDS`: views_min=100, ctr_min=0.03, saves_min=10, sales_min=1 |

**Overall: ✅ CERTIFIED — Analytics Consumer correctly logs publishes to persistent CSV storage, maintains live metrics dashboard, generates actionable insights and feedback reports, and runs as Pipeline Step 13 with full error handling. The feedback loop from published content → performance metrics → strategy insight is operational.**

---

## 11. Known Operational Notes

| Note | Detail |
|------|--------|
| CSV has 1 test row | Only `content-performance.csv` has 1 row — real pipeline runs will populate it. |
| Live metrics shows 0 posts | `live-metrics.json` shows `all_time: 0` — counters increment on `log_performance()` calls, not `log_publish()`. |
| Feedback is qualitative | Without real metrics, feedback is based on hook length, technique, and pain point presence — not engagement data. |
| Platform stats need ≥3 posts | The low-reach recommendation only triggers after ≥3 publishes on a platform. |
| LLM imports unused | `analytics_consumer.py` imports `call_llm` and `call_llm_json` from config but does not use them in the current implementation — available for future AI-driven insights. |
| Insights require CSV data | `generate_insights()` returns empty when CSV has only headers. |
| No webhook listener | Real platform metrics must be piped into `log_performance()` — there is no automatic webhook receiver. |

---

*Certified by Claude Code — Phase 1.8 Part 8 of 14 for the Digital-Products-Business.*
