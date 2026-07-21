# 📣 Marketing-Agent — Memory System

---

## 1. What Information Gets Stored

Every campaign decision, test result, and performance insight is logged to memory. The following types of information are always captured:

| Type | Description | Example |
|---|---|---|
| **Campaign Decisions** | Strategy choices, channel pivots, budget reallocations | "Shifted 30% of Meta budget to LinkedIn based on Q2 CAC data" |
| **Test Results** | A/B test outcomes, creative experiments, audience tests | "Hook variant B (social proof) beat variant A (curiosity) 2.1x CTR at 99% confidence" |
| **Performance Data** | ROAS, CAC, CTR, CVR by campaign, channel, and segment | "Google Search campaign hit 4.2x ROAS at $38 CPA — above target" |
| **Channel Insights** | Learnings about channel behavior, saturation signals, platform changes | "Meta CPMs increased 23% in June — likely seasonal; monitor before scaling" |
| **Audience Signals** | Segment performance, lookalike quality, targeting refinements | "Lookalike from 90-day purchasers outperformed 180-day lookalike 3:1 on ROAS" |
| **Creative Insights** | What copy, visuals, hooks, and formats drove results | "UGC-style video ads had 2.4x CTR and 1.8x CVR vs polished studio content" |
| **Funnel Optimization** | Conversion rate changes, drop-off points, CRO wins | "Removed form field (phone number) increased lead conversion 22%" |
| **Retargeting Performance** | Lift analysis, frequency data, segment responsiveness | "Cart abandoners retargeted with 10% discount recovered 14% — 2.1x baseline" |
| **Partnership Activity** | Partner outreach, deal terms, performance, learnings | "Partner X drove 47 leads at $22 CAC — scaling to tier-1 partnership" |
| **Launch Outcomes** | Launch readiness, channel performance, revenue vs targets | "Q3 product launch hit 87% of revenue target in first 14 days" |
| **Budget Decisions** | Allocation rationale, rebalancing triggers, spend efficiency | "Reduced TikTok budget 15% due to rising CPMs; reallocated to Google" |
| **Attribution Data** | Model changes, channel influence, touchpoint analysis | "Last-click overvalues search by ~40% — moved to data-driven attribution" |
| **Cross-Agent Handoffs** | Marketing context delivered to other agents | "Delivered campaign performance data to Content-Agent for creative strategy" |
| **Unit Economics** | CAC, LTV, payback period changes by segment | "Enterprise segment LTV:CAC improved from 2.8:1 to 4.1:1 with new pricing" |
| **Knowledge Gaps** | Questions requiring research before decisions | "Need competitor ad spend estimates by channel for Q4 planning" |
| **Corrections** | Amendments to prior entries | "Correction: 2026-05-20 campaign ROAS was overstated by 15% due to attribution lag" |

### What is NOT stored

- Transient campaign ideas without execution plan
- Duplicate entries — reference prior entry rather than re-storing
- Raw creative drafts (only decisions about creative are stored)
- Performance anomalies without root-cause analysis
- Platform-level operational data (e.g., ad account IDs, API keys)

---

## 2. Memory Categories

Entries are tagged with a category prefix for easy filtering and retrieval.

| Category | Tag | Description |
|---|---|---|
| **Campaign Decision** | `[Campaign]` | Campaign strategy, channel mix, budget allocation choices |
| **Test Result** | `[Test]` | A/B test outcomes, creative experiments, audience tests |
| **Performance Insight** | `[Performance]` | ROAS, CAC, CTR, CVR data by channel and campaign |
| **Channel Insight** | `[Channel]` | Channel behavior, saturation, platform changes, new channel tests |
| **Audience Signal** | `[Audience]` | Segment performance, targeting refinements, lookalike quality |
| **Creative Insight** | `[Creative]` | Hook, copy, visual, and format performance data |
| **Funnel Signal** | `[Funnel]` | Conversion rates, drop-off points, CRO results |
| **Retargeting** | `[Retarget]` | Retargeting performance, lift, segment responsiveness |
| **Partnership** | `[Partnership]` | Partner activity, deal terms, performance metrics |
| **Launch** | `[Launch]` | Launch outcomes, channel performance, revenue vs targets |
| **Budget Decision** | `[Budget]` | Budget allocation, rebalancing rationale, spend efficiency |
| **Attribution** | `[Attribution]` | Attribution model, touchpoint analysis, channel influence |
| **Unit Economics** | `[Economics]` | CAC, LTV, payback period changes by segment |
| **Handoff** | `[Handoff]` | Marketing context delivered to another agent |
| **Knowledge Gap** | `[Gap]` | Questions requiring research before decisions |
| **Correction** | `[Correction]` | Amendment to a prior entry |

### Tagging Convention

```
[Category] YYYY-MM-DD — Short descriptive title
Body with key metrics, context, decisions made, and implications.
```

**Example:**
```
[Test] 2026-06-05 — Social proof hook beat curiosity hook 2.1x on Meta
A/B test on prospecting campaign: Variant A (curiosity: "Most founders miss this")
vs Variant B (social proof: "Join 1,200+ founders using X"). Variant B won on
CTR (2.1x) and CVR (1.4x) at 99% statistical significance. Applied winning hook
structure to all prospecting ad sets. Estimated ROAS improvement: +35%.
```

---

## 3. Retention Strategy

| Timeframe | Policy |
|---|---|
| **0–90 days** | Full retention — all entries remain in active `memory.md` |
| **91–365 days** | Archived by quarter — moved to `archive/` as structured quarterly logs |
| **> 365 days** | Summary retained in archive index; raw entries pruned unless tagged `[Permanent]` |
| **Permanent entries** | Tagged `[Permanent]` — never pruned. Reserved for core channel playbooks, foundational attribution models, long-running audience definitions, and strategic growth frameworks |

### Active Memory Size Limit

`memory.md` is kept to a maximum of **500 entries** or **~50 KB**, whichever comes first. When approaching the limit, older entries are batched and moved to the quarterly archive.

---

## 4. Archive Structure

Archived memory is organized by quarter for easy retrieval.

```
Marketing-Agent/
├── memory.md                    ← Active memory (current + recent entries)
├── archive/
│   ├── 2026-Q1-memory.md        ← January–March 2026
│   ├── 2026-Q2-memory.md        ← April–June 2026
│   ├── 2026-Q3-memory.md        ← July–September 2026
│   ├── 2026-Q4-memory.md        ← October–December 2026
│   ├── best-campaigns/          ← Archived top-performing campaign references
│   └── index.md                 ← Searchable index of all archived entries
```

### Archive Index Format

```markdown
# Archived Memory Index: 2026

## Q1 (Jan–Mar)
- [Campaign] 2026-01-15 — Q1 growth strategy: focus on enterprise acquisition
- [Performance] 2026-02-10 — LinkedIn hit 3.5x ROAS — scaled to 30% of budget
- [Audience] 2026-03-05 — High-intent lookalike from trial signups outperformed all segments
- ...

## Q2 (Apr–Jun)
- [Test] 2026-04-08 — UGC-style creative outperformed studio content 2.4x
- [Funnel] 2026-05-12 — Removed phone number field — lead conversion +22%
- ...
```

### Restoration

If an archived entry becomes relevant again, it is restored to active `memory.md` with a note:

```
[Restored from 2026-Q1-archive] [Campaign] 2026-01-15 — Q1 growth strategy
Context: Similar market conditions observed — relevant for Q4 planning.
```

---

## 5. Cross-Agent Memory Sharing

### How Sharing Works

| Mechanism | Description |
|---|---|
| **Read Access** | All agents can read `Marketing-Agent/memory.md` (read-only) |
| **Dashboard Mirror** | Key campaign metrics and growth KPIs posted to `Dashboard/memory-status.md` |
| **Handoff Logging** | Marketing context delivered to another agent logged as `[Handoff]` with output pointer |
| **Task Queue** | When another agent needs campaign data or marketing context, task created with relevant memory snippet |
| **Corpus Building** | Marketing knowledge base can be built from filtered observations via claude-mem |

### What is Shared

- **By default** — All entries tagged `[Performance]`, `[Channel]`, `[Audience]`, `[Creative]`, `[Campaign]`, `[Economics]`, `[Attribution]`
- **On request** — Specific entries pulled and delivered via task queue
- **Not shared** — Internal budget allocation rationale, `[Gap]` entries (unless explicitly requested), partnership deal terms without partner consent

### Cross-Agent Memory Protocol

```
1. Marketing-Agent logs campaign decision or performance insight with category tag
2. If relevant to another agent → create [Handoff] entry + task
3. Receiving agent acknowledges and acts on the marketing insight
4. Receiving agent logs outcome in their own memory.md
5. Marketing-Agent tracks whether the campaign decision achieved its success metrics
```

---

## 6. Memory Update Rules

| Rule | Description |
|---|---|
| **Append-Only** | New entries are always added. Existing entries are never deleted or overwritten. |
| **Date-Stamped** | Every entry begins with the date in `YYYY-MM-DD` format. |
| **Tagged** | Every entry starts with a `[Category]` tag for filtering. |
| **Metrics Required** | Performance entries include actual metrics with comparison to targets or prior periods. |
| **Timestamp on Edit** | If a prior entry is updated, appended as new entry referencing original: `[Correction] 2026-06-08 — Update to 2026-05-15 campaign performance entry` |
| **No Empty Entries** | Every entry contains substantive content — no placeholders or "TBD." |
| **Attribution Context** | Performance entries note the attribution method used (last-click, data-driven, multi-touch) to avoid misinterpretation. |
| **Action-Oriented** | Every insight entry includes what was done or changed as a result. |

### Entry Template

```markdown
[Category] YYYY-MM-DD — Short descriptive title
- Signal/Observation:
- Data: [specific metrics with comparison to target or prior]
- Context: [attribution method, campaign conditions, external factors]
- Decision/Action:
- Impact: [measured or projected]
- Status: Active / Updated / Superseded
```

---

## 7. Stale Memory Handling

### Detection

Memory is considered stale when:
- **Age exceeds 90 days** without being referenced or restored
- **Superseded** by a newer `[Correction]` or `[Update]` entry
- **Context expired** — the channel algorithm, audience behavior, or market condition no longer applies
- **Outperformed** — a newer campaign strategy replaced the approach documented in the entry
- **Budget cycle closed** — the campaign or budget period has ended and data is no longer actionable
- **Unreferenced** — no other agent or task has referenced the entry in 90+ days

### Handling Process

```
1. IDENTIFY — During quarterly review, flag entries > 90 days old with no recent references
2. CLASSIFY — Determine if the entry is:
   - [Permanent] → Never archive (core channel playbooks, attribution models, strategic frameworks)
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
| **Light review** | Weekly | Flag stale campaign data during campaign performance review |
| **Full review** | Quarterly | Archive all entries > 90 days old during quarterly growth review |
| **Deep audit** | Annually | Review archive index, prune permanently irrelevant entries |

### What Survives Archival

- `[Permanent]` entries
- All `[Campaign]` entries (strategic campaign decisions)
- All `[Channel]` entries (channel playbook knowledge)
- All `[Economics]` entries (unit economics foundations)
- All `[Correction]` entries
- Any entry referenced within the last 90 days
- Entries related to currently active campaigns, launches, or partnerships

| 2026-06-28 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-06-28.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-06-28.md) | intelligence |
| 2026-06-29 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-06-29.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-06-29.md) | intelligence |
| 2026-06-30 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-06-30.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-06-30.md) | intelligence |
| 2026-07-01 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-01.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-01.md) | intelligence |
| 2026-07-02 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-02.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-02.md) | intelligence |
| 2026-07-03 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-03.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-03.md) | intelligence |
| 2026-07-04 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-04.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-04.md) | intelligence |
| 2026-07-05 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-05.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-05.md) | intelligence |
| 2026-07-06 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-06.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-06.md) | intelligence |
| 2026-07-07 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-07.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-07.md) | intelligence |
| 2026-07-14 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-14.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-14.md) | intelligence |
| 2026-07-15 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-15.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-15.md) | intelligence |
| 2026-07-16 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-16.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-16.md) | intelligence |
| 2026-07-17 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-17.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-17.md) | intelligence |
| 2026-07-18 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-18.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-18.md) | intelligence |
| 2026-07-19 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-19.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-19.md) | intelligence |
| 2026-07-20 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-20.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-20.md) | intelligence |
| 2026-07-21 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-21.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\marketing-brief-2026-07-21.md) | intelligence |