# Analytics-System — Automations

> **Purpose:** Automated analytics processes within the real pipeline.
> **Owner:** Analytics-Agent

---

## 1. Automation Inventory

| Automation | Trigger | Action | Frequency |
|------------|---------|--------|-----------|
| **Log Ingestion** | Ingest command or orchestrator dispatch | Scan log dirs, deduplicate, normalize, write store | On demand (via pipeline) |
| **KPI Aggregation** | stage_kpi or orchestrator dispatch | Read store, compute KPIs, write JSON files | On demand (via pipeline) |
| **Daily KPI Report** | Daily 4:00 AM (monitor.py --daily-kpi) | Aggregate KPI, write report, update history | Daily |
| **Dashboard Generation** | agent.py --dashboard or orchestrator dispatch | Time segmentation, platform ranking, write JSON + MD | On demand |
| **Trend Analysis** | agent.py --trends or orchestrator dispatch | Week-over-week comparison, platform analysis | On demand |
| **Full Analytics Cycle** | orchestrator dispatch or agent.py --full-cycle | Ingest → KPI → Dashboard → Trends → Summary | On demand |
| **Health Check** | Every 15 min (monitor.py) | Collect metrics, update dashboard files, cache state | Every 15 minutes |
| **Monitor Dashboard** | Health check complete | Update health-summary.md and live-metrics.json | Every 15 minutes |

---

## 2. Orchestrator Integration

The analytics department is called from `Master-Orchestrator/orchestrator.py` via the `dispatch_map`:

```python
"analytics": {
    "script": ROOT_DIR / "Scripts" / "analytics_pipeline.py",
    "args": [],
    "timeout": 120,
}
```

The orchestrator runs this as part of its daily department dispatch cycle (Phase 8 in the 9-phase daily plan).

---

## 3. Automation Pipeline

```
┌──────────────────────────────────────────────────┐
│             ANALYTICS AUTOMATION                  │
│                                                    │
│  ┌──────────┐   ┌──────────┐   ┌───────────────┐ │
│  │ MONITOR  │   │ MONITOR  │   │ MONITOR       │ │
│  │ count_   │──▶│ check_   │──▶│ update_       │ │
│  │ posts()  │   │ mcp()    │   │ dashboard()   │ │
│  └──────────┘   └──────────┘   └───────────────┘ │
│       │                                             │
│       ▼                                             │
│  ┌──────────────────────────────────────────┐      │
│  │ analytics_pipeline.py (orchestrator)      │      │
│  │  ┌────────────┐   ┌────────────────┐     │      │
│  │  │ stage_     │──▶│ stage_kpi()    │     │      │
│  │  │ ingest()   │   │ → kpi-*.json  │     │      │
│  │  │ → store    │   │ → live-metrics│     │      │
│  │  └────────────┘   │ → kpi-history │     │      │
│  │                    └────────────────┘     │      │
│  └──────────────────────────────────────────┘      │
│       │                                             │
│       ▼                                             │
│  ┌──────────────────────────────────────────┐      │
│  │ Analytics-Agent agent.py                  │      │
│  │  ┌────────────┐   ┌────────────────┐     │      │
│  │  │ generate_  │──▶│ analyze_       │     │      │
│  │  │ dashboard()│   │ trends()       │     │      │
│  │  │ → perf     │   │ → trend-      │     │      │
│  │  │   dash     │   │   analysis    │     │      │
│  │  │ → markdown │   └────────────────┘     │      │
│  │  └────────────┘                           │      │
│  └──────────────────────────────────────────┘      │
│                                                    │
│  OUTPUTS:                                          │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐           │
│  │ KPI JSON │ │Dashboard │ │Trends    │           │
│  │ files    │ │ markdown │ │ analysis │           │
│  └──────────┘ └──────────┘ └──────────┘           │
└──────────────────────────────────────────────────┘
```

---

## 4. Cross-System Triggers

| Source System | Trigger | Action in Analytics |
|---------------|---------|-------------------|
| **Publishing Engine** | New JSONL log written | Next ingestion picks it up |
| **Master-Orchestrator** | Daily dispatch cycle | Runs analytics_pipeline.py |
| **Monitor** | 15-minute health check | Updates live-metrics.json |
| **Analytics-Agent** | CLI invocation | Performs dashboard/trends/KPI workflows |
| **CEO Dashboard** | Dashboard request | Reads latest kpi-*.json files |

---

## 5. Error Handling

| Error | Detection | Auto-Recovery | Escalation |
|-------|-----------|---------------|------------|
| Log file missing | collector scans dir, finds nothing | Continue with empty record set | Log warning |
| Malformed JSONL | JSON decode error per line | Skip bad line, continue | Log per-skip count |
| Store file corrupted | JSON decode error on load | Rebuild from logs | Log rebuild |
| No log directories | PathError on scan | Create directories | Log creation |
| KPI file write failure | IOError during write | Log error, return partial data | Log error |
| Monitor import error | ModuleNotFoundError | Use legacy CSV fallback | Log fallback |
| Collector not found | ImportError | Log error, return | Log error |

---

*Last updated: 2026-07-20*
