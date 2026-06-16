# 🤖 Automation-Agent — Memory System

---

## 1. What Information Gets Stored

Every automation decision, implementation, error post-mortem, and performance data point is logged to memory.

| Type | Description | Example |
|---|---|---|
| **Automation Decisions** | Architecture choices, tool selections, design patterns | "Chose cron-based scheduling over event-driven for Research-Agent morning scan due to API reliability concerns" |
| **Implementation Records** | New automations built, modifications made, versions deployed | "Implemented automated Research-Agent morning scan — chains WebSearch, log analysis, and memory update" |
| **Error Post-Mortems** | Failure analysis, root cause, resolution, recurrence prevention | "Scheduled task failed at 03:00 — upstream API returned 503 for 12 min. Added retry with 5min backoff." |
| **Performance Data** | Execution times, success rates, resource usage, throughput | "Browser automation avg execution time improved from 45s to 22s after page wait optimization" |
| **Integration Status** | Connections established, health changes, deprecations | "Google Ads API integration health check passed — rate limit at 62%, auth token expires in 30 days" |
| **Scheduled Job History** | Job executions, durations, failures, cadence changes | "Daily dashboard update: 100% success rate over last 30 days, avg execution 3.2s" |
| **Error Pattern Data** | Recurring errors, error catalog additions, threshold changes | "Rate limit errors increased 40% this week — reviewing all API integrations for efficiency improvements" |
| **Coverage Changes** | New automations added, coverage percentage increases, gaps identified | "Added task routing automation — now at 55% automation coverage across all operational workflows" |
| **Time Saved Metrics** | Hours saved per automation, per agent, cumulative totals | "Content repurposing pipeline saved 12 hrs/week — cumulative automation time savings: 340 hrs" |
| **Alert Configuration Changes** | Threshold adjustments, new alert rules, channel changes | "Adjusted alert threshold for data sync lag from 15min to 5min — was missing transient failures" |
| **System Maintenance Logs** | Updates performed, dependencies upgraded, cache cleared | "Rotated API credentials for all 12 integrations — no downtime" |
| **MCP Orchestration Records** | Multi-tool sequences designed, tested, and deployed | "Designed 7-step MCP orchestration for weekly competitive report: WebSearch × 5 → WebFetch → Write" |
| **Scalability Events** | Volume changes, capacity adjustments, scaling triggers | "Automation execution volume hit 2,500/week — monitoring latency for signs of saturation" |
| **Cross-Agent Handoffs** | Automation context delivered to other agents | "Delivered morning scan automation spec to Research-Agent for output validation" |
| **Knowledge Gaps** | Questions requiring research before automation decisions | "Need best practice for handling partial webhook deliveries in data sync pipelines" |
| **Corrections** | Amendments to prior entries | "Correction: 2026-05-18 time saved metric was overstated — included setup time in savings" |

### What is NOT stored

- Full execution logs (stored in logs/ directory, not memory)
- Raw error stack traces (summary findings only)
- Duplicate entries — reference prior entry rather than re-storing
- Temporary test data or intermediate outputs
- Credentials, API keys, or secrets of any kind

---

## 2. Memory Categories

Entries are tagged with a category prefix for easy filtering and retrieval.

| Category | Tag | Description |
|---|---|---|
| **Automation Decision** | `[Decision]` | Architecture choices, tool selections, design pattern decisions |
| **Implementation** | `[Implementation]` | New automations built, modified, or versioned |
| **Error Post-Mortem** | `[Error]` | Failure analysis, root cause, resolution, prevention |
| **Performance Data** | `[Performance]` | Execution times, success rates, resource metrics |
| **Integration Status** | `[Integration]` | Connection health, auth status, deprecation notices |
| **Scheduled Job** | `[Schedule]` | Job execution history, cadence changes, availability data |
| **Error Pattern** | `[Pattern]` | Recurring errors, catalog additions, threshold changes |
| **Coverage** | `[Coverage]` | Automation coverage changes, gaps identified |
| **Time Saved** | `[TimeSaved]` | Hours saved per automation, cumulative totals |
| **Alert** | `[Alert]` | Alert configuration changes, threshold adjustments |
| **Maintenance** | `[Maintenance]` | System updates, dependency upgrades, credential rotation |
| **Orchestration** | `[Orchestration]` | MCP orchestration sequences designed and deployed |
| **Scaling Event** | `[Scaling]` | Volume changes, capacity adjustments, scaling triggers |
| **Handoff** | `[Handoff]` | Automation context delivered to another agent |
| **Knowledge Gap** | `[Gap]` | Questions requiring research before automation decisions |
| **Correction** | `[Correction]` | Amendment to a prior entry |

### Tagging Convention

```
[Category] YYYY-MM-DD — Short descriptive title
Body with key details, metrics, decisions, and impact.
```

**Example:**
```
[Implementation] 2026-06-05 — Automated Research-Agent morning scan pipeline
Designed and deployed 5-step MCP orchestration for daily research sweep:
1. WebSearch (5 competitor queries in parallel)
2. WebFetch (top 3 results per query for detail extraction)
3. Classification logic (critical/important/informational)
4. Write (log findings to Research-Agent memory.md)
5. TaskCreate (route critical findings to Dashboard)
Execution time: avg 4.2 min (target was <5 min). Success rate: 100% over first 7 days.
Time saved: ~3 hrs/week previously spent on manual scanning.
Coverage increase: 45% → 48% automation coverage.
```

---

## 3. Retention Strategy

| Timeframe | Policy |
|---|---|
| **0–90 days** | Full retention — all entries remain in active `memory.md` |
| **91–365 days** | Archived by quarter — moved to `archive/` as structured quarterly logs |
| **> 365 days** | Summary retained in archive index; raw entries pruned unless tagged `[Permanent]` |
| **Permanent entries** | Tagged `[Permanent]` — never pruned. Reserved for core automation architecture, integration playbooks, reliability standards, scaling frameworks, and foundational design patterns |

### Active Memory Size Limit

`memory.md` is kept to a maximum of **500 entries** or **~50 KB**, whichever comes first. When approaching the limit, older entries are batched and moved to the quarterly archive.

---

## 4. Archive Structure

Archived memory is organized by quarter for easy retrieval.

```
Automation-Agent/
├── memory.md                         ← Active memory (current + recent entries)
├── archive/
│   ├── 2026-Q1-memory.md             ← January–March 2026
│   ├── 2026-Q2-memory.md             ← April–June 2026
│   ├── 2026-Q3-memory.md             ← July–September 2026
│   ├── 2026-Q4-memory.md             ← October–December 2026
│   ├── retired-automations/          ← Documentation of decommissioned automations
│   └── index.md                      ← Searchable index of all archived entries
```

### Archive Index Format

```markdown
# Archived Memory Index: 2026

## Q1 (Jan–Mar)
- [Implementation] 2026-01-15 — Automated content cross-posting pipeline deployed
- [Schedule] 2026-02-03 — Daily dashboard update 100% success rate over Q1
- [Error] 2026-03-10 — Rate limit cascade failure — circuit breaker pattern implemented
- ...

## Q2 (Apr–Jun)
- [Orchestration] 2026-04-05 — 7-step MCP orchestration for competitive reports
- [TimeSaved] 2026-05-01 — Cumulative automation time savings exceeded 500 hrs
- [Scaling] 2026-06-03 — Automation volume hit 2,500/week — auto-scaled infrastructure
- ...
```

### Restoration

If an archived entry becomes relevant again, it is restored to active `memory.md` with a note:

```
[Restored from 2026-Q1-archive] [Implementation] 2026-01-15 — Automated content cross-posting pipeline
Context: New platform added — relevant pipeline architecture for adaptation.
```

---

## 5. Cross-Agent Memory Sharing

### How Sharing Works

| Mechanism | Description |
|---|---|
| **Read Access** | All agents can read `Automation-Agent/memory.md` (read-only) |
| **Dashboard Mirror** | Key automation metrics and deployment updates posted to `Dashboard/memory-status.md` |
| **Handoff Logging** | Automation context delivered to another agent logged as `[Handoff]` with output pointer |
| **Task Queue** | When another agent needs automation context, task created with relevant memory snippet |
| **Corpus Building** | Automation knowledge base can be built from filtered observations via claude-mem |

### What is Shared

- **By default** — All entries tagged `[Implementation]`, `[Performance]`, `[Coverage]`, `[TimeSaved]`, `[Integration]`, `[Orchestration]`
- **On request** — Specific entries pulled and delivered via task queue
- **Not shared** — Internal error analysis with sensitive system details, `[Gap]` entries (unless requested), pre-deployment testing records

### Cross-Agent Memory Protocol

```
1. Automation-Agent logs automation decision or implementation with category tag
2. If relevant to another agent → create [Handoff] entry + task
3. Receiving agent acknowledges and validates the automation output
4. Receiving agent logs impact in their own memory.md (time saved, quality improved)
5. Automation-Agent tracks whether the automation achieved its success metrics
6. Quarterly: joint review of automation impact across all agents
```

---

## 6. Memory Update Rules

| Rule | Description |
|---|---|
| **Append-Only** | New entries are always added. Existing entries are never deleted or overwritten. |
| **Date-Stamped** | Every entry begins with the date in `YYYY-MM-DD` format. |
| **Tagged** | Every entry starts with a `[Category]` tag for filtering. |
| **Metrics Required** | Implementation and performance entries include measured data (time, rate, throughput). |
| **Timestamp on Edit** | If a prior entry is updated, appended as new entry referencing original: `[Correction] 2026-06-08 — Update to 2026-05-15 automation implementation entry` |
| **No Empty Entries** | Every entry contains substantive content — no placeholders or "TBD." |
| **Reliability Context** | All implementation entries include success rate or reliability data from monitoring. |

### Entry Template

```markdown
[Category] YYYY-MM-DD — Short descriptive title
- Automation/Event:
- Data: [metrics — execution time, success rate, time saved, coverage impact]
- Decision/Action:
- Systems Affected: [automations, integrations, agents impacted]
- Reliability: [success rate, errors encountered, uptime]
- Status: Active / Updated / Superseded / Retired
```

---

## 7. Stale Memory Handling

### Detection

Memory is considered stale when:
- **Age exceeds 90 days** without being referenced or restored
- **Superseded** by a newer `[Correction]` or `[Update]` entry
- **Context expired** — the automation, integration, or system it references no longer exists
- **Outperformed** — a newer automation replaced the approach documented in the entry
- **Automation retired** — the related automation has been decommissioned
- **Integration deprecated** — the related API integration is no longer in use
- **Unreferenced** — no other agent or task has referenced the entry in 90+ days

### Handling Process

```
1. IDENTIFY — During quarterly review, flag entries > 90 days old with no recent references
2. CLASSIFY — Determine if the entry is:
   - [Permanent] → Never archive (core architecture, integration playbooks, reliability standards)
   - [Archive] → Move to quarterly archive file
   - [Prune] → Delete (irrelevant, superseded, expired context)
3. MOVE — Archive-worthy entries are batched into the quarterly archive file
4. INDEX — Archived entries are added to archive/index.md
5. NOTIFY — A summary of what was archived is logged as a current memory entry
6. RESTORE on demand — If an archived entry becomes relevant again, restore it to active memory
```

### Stale Memory Review Cadence

| Review Type | Frequency | Action |
|---|---|---|
| **Light review** | Weekly | Flag stale entries during automation health check |
| **Full review** | Quarterly | Archive all entries > 90 days old during quarterly automation audit |
| **Deep audit** | Annually | Review archive index, prune permanently irrelevant entries |

### What Survives Archival

- `[Permanent]` entries
- All `[Decision]` entries (architectural automation decisions)
- All `[Orchestration]` entries (orchestration design patterns)
- All `[Error]` entries (failure knowledge base)
- All `[Correction]` entries
- Any entry referenced within the last 90 days
- Entries related to currently active automations or integrations
