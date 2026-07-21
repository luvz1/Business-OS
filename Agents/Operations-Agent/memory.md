# ⚙️ Operations-Agent — Memory System

---

## 1. What Information Gets Stored

Every operational decision, process change, project outcome, and efficiency insight is logged to memory.

| Type | Description | Example |
|---|---|---|
| **Operational Decisions** | Process changes, workflow redesigns, tooling choices | "Standardized task intake across all agents with unified priority scoring" |
| **Process Changes** | New or modified SOPs, workflow improvements, cycle time reductions | "Reduced QA cycle time 35% by implementing batch review vs per-item review" |
| **Project Outcomes** | Project completions, milestone achievements, lessons learned | "Q3 product launch project completed on time — 92% milestone adherence" |
| **Efficiency Gains** | Measurable improvements in speed, cost, or quality | "Task assignment cycle time reduced from 4 hrs to 30 min with automated routing rules" |
| **Quality Data** | QA pass rates, error trends, recurrence patterns by domain | "Content-Agent QA pass rate improved from 72% to 89% after SOP update" |
| **Bottleneck Analysis** | Identified constraints, root causes, resolution actions | "Campaign launch bottleneck: creative approval — reduced from 3 days to 8 hrs with parallel reviews" |
| **Capacity Signals** | Utilization trends, overload events, resource gaps | "All agents at >85% utilization entering Q4 — hiring trigger recommended" |
| **Resource Allocation** | Budget decisions, capacity planning, reallocation rationale | "Shifted 15% of content ops budget from production tooling to QA automation" |
| **Compliance Events** | Audit results, regulatory filings, compliance status changes | "GDPR data audit passed with zero findings — all data handling SOPs current" |
| **Scaling Actions** | Infrastructure upgrades, process standardization, capacity additions | "Implemented parallel task processing to handle 3x task volume without adding headcount" |
| **Scheduling Decisions** | Calendar changes, timeline adjustments, resource reallocation | "Moved Q4 product launch to January — Q3 campaign calendar was overcommitted" |
| **Coordination Outcomes** | Cross-agent sync results, conflict resolutions, alignment decisions | "Resolved scheduling conflict between Product launch and Marketing campaign with phased rollout plan" |
| **Incident Responses** | Issues detected, responses executed, resolutions achieved | "Task queue backlog reached 3x normal — implemented surge processing and root-cause analysis" |
| **Automation Impact** | Processes automated, time saved, error reduction | "Automated weekly report generation saved 8 hrs/week across all agents" |
| **Cross-Agent Handoffs** | Operational context delivered to other agents | "Delivered Q4 capacity forecast to all agents for planning alignment" |
| **Knowledge Gaps** | Questions requiring research before operational decisions | "Need benchmark data on ops staffing ratios for 10x scale planning" |
| **Corrections** | Amendments to prior entries | "Correction: 2026-05-20 efficiency gain was 25% not 35% — corrected calculation methodology" |

### What is NOT stored

- Routine task completions (tracked in task queue, not memory)
- Duplicate entries — reference prior entry rather than re-storing
- Transient meeting notes without decisions or actions
- Personal performance data about individuals (only aggregate capacity data)
- Raw operational logs from external systems (summary findings only)

---

## 2. Memory Categories

Entries are tagged with a category prefix for easy filtering and retrieval.

| Category | Tag | Description |
|---|---|---|
| **Operational Decision** | `[Decision]` | Process changes, workflow redesigns, tooling and methodology choices |
| **Process Change** | `[Process]` | New/modified SOPs, workflow improvements, cycle time changes |
| **Project Outcome** | `[Project]` | Project completions, milestones, lessons learned |
| **Efficiency Gain** | `[Efficiency]` | Measurable improvements in speed, cost, or quality |
| **Quality Signal** | `[Quality]` | QA pass rates, error trends, recurrence patterns |
| **Bottleneck** | `[Bottleneck]` | Identified constraints, root causes, resolutions |
| **Capacity Signal** | `[Capacity]` | Utilization trends, overload events, resource gaps |
| **Resource Decision** | `[Resource]` | Budget decisions, capacity planning, reallocations |
| **Compliance Event** | `[Compliance]` | Audit results, regulatory filings, status changes |
| **Scaling Action** | `[Scaling]` | Infrastructure upgrades, process standardization, capacity additions |
| **Scheduling Decision** | `[Schedule]` | Timeline adjustments, calendar changes, resource shifts |
| **Coordination** | `[Coordination]` | Cross-agent syncs, conflict resolutions, alignment decisions |
| **Incident** | `[Incident]` | Issues detected, responses executed, resolutions achieved |
| **Automation Impact** | `[Automation]` | Processes automated, time saved, error reduction |
| **Handoff** | `[Handoff]` | Operational context delivered to another agent |
| **Knowledge Gap** | `[Gap]` | Questions requiring research before operational decisions |
| **Correction** | `[Correction]` | Amendment to a prior entry |

### Tagging Convention

```
[Category] YYYY-MM-DD — Short descriptive title
Body with key details, metrics, decisions made, and impact.
```

**Example:**
```
[Process] 2026-06-05 — QA review cycle reduced from 24hr to 4hr with batch review
Redesigned QA process from per-item sequential review to batched parallel review.
Before: avg 24hr cycle time, 12% error miss rate. After: avg 4hr cycle time, 6%
error miss rate. Key change: reviewers process all items in one batch pass instead
of individual pick-and-review. SOP v2.1 published. Estimated annual time savings: 280 hrs.
```

---

## 3. Retention Strategy

| Timeframe | Policy |
|---|---|
| **0–90 days** | Full retention — all entries remain in active `memory.md` |
| **91–365 days** | Archived by quarter — moved to `archive/` as structured quarterly logs |
| **> 365 days** | Summary retained in archive index; raw entries pruned unless tagged `[Permanent]` |
| **Permanent entries** | Tagged `[Permanent]` — never pruned. Reserved for foundational process frameworks, core SOPs, compliance baselines, scaling playbooks, and architectural operational decisions |

### Active Memory Size Limit

`memory.md` is kept to a maximum of **500 entries** or **~50 KB**, whichever comes first. When approaching the limit, older entries are batched and moved to the quarterly archive.

---

## 4. Archive Structure

Archived memory is organized by quarter for easy retrieval.

```
Operations-Agent/
├── memory.md                         ← Active memory (current + recent entries)
├── archive/
│   ├── 2026-Q1-memory.md             ← January–March 2026
│   ├── 2026-Q2-memory.md             ← April–June 2026
│   ├── 2026-Q3-memory.md             ← July–September 2026
│   ├── 2026-Q4-memory.md             ← October–December 2026
│   ├── completed-projects/           ← Archived project artifacts
│   └── index.md                      ← Searchable index of all archived entries
```

### Archive Index Format

```markdown
# Archived Memory Index: 2026

## Q1 (Jan–Mar)
- [Decision] 2026-01-10 — Unified task intake process implemented across all agents
- [Efficiency] 2026-02-14 — Automated weekly report generation saved 8 hrs/week
- [Compliance] 2026-03-05 — GDPR audit passed with zero findings
- ...

## Q2 (Apr–Jun)
- [Process] 2026-04-08 — QA batch review reduced cycle time from 24hr to 4hr
- [Scaling] 2026-05-12 — Parallel task processing implemented for 3x volume handling
- [Bottleneck] 2026-06-03 — Campaign creative approval bottleneck resolved
- ...
```

### Restoration

If an archived entry becomes relevant again, it is restored to active `memory.md` with a note:

```
[Restored from 2026-Q1-archive] [Decision] 2026-01-10 — Unified task intake process
Context: Scaling to new agents — relevant process framework for onboarding.
```

---

## 5. Cross-Agent Memory Sharing

### How Sharing Works

| Mechanism | Description |
|---|---|
| **Read Access** | All agents can read `Operations-Agent/memory.md` (read-only) |
| **Dashboard Mirror** | Key operational metrics and process changes posted to `Dashboard/memory-status.md` |
| **Handoff Logging** | Operational context delivered to another agent logged as `[Handoff]` with output pointer |
| **Task Queue** | When another agent needs operational context, task created with relevant memory snippet |
| **Corpus Building** | Operations knowledge base can be built from filtered observations via claude-mem |

### What is Shared

- **By default** — All entries tagged `[Process]`, `[Efficiency]`, `[Capacity]`, `[Resource]`, `[Scaling]`, `[Quality]`, `[Coordination]`
- **On request** — Specific entries pulled and delivered via task queue
- **Not shared** — Internal process audit notes, `[Gap]` entries (unless explicitly requested), compliance findings before remediation

### Cross-Agent Memory Protocol

```
1. Operations-Agent logs operational decision or process change with category tag
2. If relevant to another agent → create [Handoff] entry + task
3. Receiving agent acknowledges and acts on the operational context
4. Receiving agent logs outcome in their own memory.md
5. Operations-Agent tracks whether the operational change achieved its success metrics
```

---

## 6. Memory Update Rules

| Rule | Description |
|---|---|
| **Append-Only** | New entries are always added. Existing entries are never deleted or overwritten. |
| **Date-Stamped** | Every entry begins with the date in `YYYY-MM-DD` format. |
| **Tagged** | Every entry starts with a `[Category]` tag for filtering. |
| **Metrics Required** | Process and efficiency entries include before/after metrics or measurable impact. |
| **Timestamp on Edit** | If a prior entry is updated, appended as new entry referencing original: `[Correction] 2026-06-08 — Update to 2026-05-15 efficiency entry` |
| **No Empty Entries** | Every entry contains substantive content — no placeholders or "TBD." |
| **Process Linked** | Every decision entry cites the relevant SOP, process, or project it affects. |
| **Action-Oriented** | Every entry includes what was done or changed and the measurable result. |

### Entry Template

```markdown
[Category] YYYY-MM-DD — Short descriptive title
- Signal/Observation:
- Data: [before/after metrics, trend comparisons, impact measurements]
- Decision/Action:
- Processes Affected: [SOPs or workflows impacted]
- Impact: [measured time/cost/quality improvement]
- Status: Active / Updated / Superseded
```

---

## 7. Stale Memory Handling

### Detection

Memory is considered stale when:
- **Age exceeds 90 days** without being referenced or restored
- **Superseded** by a newer `[Correction]` or `[Update]` entry
- **Context expired** — the process, project, or operational condition no longer exists
- **Outperformed** — a newer process replaced the approach documented in the entry
- **Project closed** — the related project is complete and artifacts archived
- **Unreferenced** — no other agent or task has referenced the entry in 90+ days

### Handling Process

```
1. IDENTIFY — During quarterly review, flag entries > 90 days old with no recent references
2. CLASSIFY — Determine if the entry is:
   - [Permanent] → Never archive (core process frameworks, compliance baselines, scaling playbooks)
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
| **Light review** | Weekly | Flag stale entries during weekly ops review |
| **Full review** | Quarterly | Archive all entries > 90 days old during quarterly ops audit |
| **Deep audit** | Annually | Review archive index, prune permanently irrelevant entries |

### What Survives Archival

- `[Permanent]` entries
- All `[Decision]` entries (strategic operational decisions)
- All `[Process]` entries (core process definitions)
- All `[Compliance]` entries (compliance history)
- All `[Correction]` entries
- Any entry referenced within the last 90 days
- Entries related to currently active projects or scaling initiatives

| 2026-06-28 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-28.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-28.md) | intelligence |
| 2026-06-29 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-29.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-29.md) | intelligence |
| 2026-06-30 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-30.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-06-30.md) | intelligence |
| 2026-07-01 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-01.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-01.md) | intelligence |
| 2026-07-02 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-02.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-02.md) | intelligence |
| 2026-07-03 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-03.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-03.md) | intelligence |
| 2026-07-04 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-04.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-04.md) | intelligence |
| 2026-07-05 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-05.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-05.md) | intelligence |
| 2026-07-06 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-06.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-06.md) | intelligence |
| 2026-07-07 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-07.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-07.md) | intelligence |
| 2026-07-14 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-14.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-14.md) | intelligence |
| 2026-07-15 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-15.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-15.md) | intelligence |
| 2026-07-16 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-16.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-16.md) | intelligence |
| 2026-07-17 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-17.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-17.md) | intelligence |
| 2026-07-18 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-18.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-18.md) | intelligence |
| 2026-07-19 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-19.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-19.md) | intelligence |
| 2026-07-20 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-20.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-20.md) | intelligence |
| 2026-07-21 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-21.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\coo-brief-2026-07-21.md) | intelligence |