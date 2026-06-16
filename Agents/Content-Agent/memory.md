# ✍️ Content-Agent — Memory System

---

## 1. What Information Gets Stored

Every content decision, performance insight, and strategy shift is logged to memory.

| Type | Description | Example |
|---|---|---|
| **Content Decisions** | Strategy choices, format pivots, channel prioritization | "Moved primary focus from Twitter to LinkedIn based on conversion data" |
| **Performance Data** | Engagement, conversions, traffic by piece and channel | "SEO blog 'X' reached #3 for target keyword within 60 days" |
| **Editorial Changes** | Calendar shifts, topic swaps, content kills | "Replaced planned post with trend-response piece on industry news" |
| **Audience Signals** | Comment themes, engagement patterns, content requests | "Top comment theme this week: request for beginner-level tutorials" |
| **Hook & Format Tests** | What hooks and formats performed best | "Curiosity hooks drove 2.3x CTR vs direct hooks on LinkedIn" |
| **SEO Wins & Losses** | Ranking changes, top-performing keywords | "Primary keyword cluster gained 40% organic traffic MoM" |
| **Repurposing Results** | Which formats generated best ROI from core assets | "Thread format drove 4x engagement vs carousel from same blog post" |
| **Viral Experiments** | Shareability mechanics and outcomes | "Contrarian takes had 3x share rate but higher negative comment ratio" |
| **Brand Voice Notes** | Language discoveries, tone refinements, audience reactions | "Audience prefers direct language over corporate tone in email" |
| **Cross-Agent Handoffs** | Content delivered to other agents | "Delivered Q3 launch content to Marketing-Agent on 2026-06-07" |
| **Process Improvements** | Workflow changes that increased velocity or quality | "Repurposing template reduced per-asset adaptation time by 40%" |
| **Knowledge Gaps** | Questions that need answering | "Need competitor email frequency data for channel benchmark" |
| **Corrections** | Amendments to prior entries | "Correction: 2026-05-20 repurposing ROI was overstated — corrected format attribution" |

### What is NOT stored

- Transient brainstorming notes without decision content
- Duplicate entries — reference prior entry rather than re-storing
- Raw draft content (only decisions about content are stored)
- Negative performance data without analysis of cause

---

## 2. Memory Categories

Entries are tagged with a category prefix for easy filtering and retrieval.

| Category | Tag | Description |
|---|---|---|
| **Strategy Decision** | `[Strategy]` | Content strategy, channel mix, editorial direction |
| **Performance Insight** | `[Performance]` | What worked, what didn't, data-backed learnings |
| **SEO Signal** | `[SEO]` | Ranking changes, keyword opportunities, algorithm updates |
| **Audience Signal** | `[Audience]` | Comment themes, engagement patterns, content requests |
| **Format Test** | `[Format]` | Hook, format, and medium experiments |
| **Repurposing** | `[Repurpose]` | Asset adaptation results and format ROI |
| **Viral System** | `[Viral]` | Shareability mechanics, virality coefficient data |
| **Brand Voice** | `[Voice]` | Tone refinements, language discoveries |
| **Editorial Change** | `[Editorial]` | Calendar changes, topic swaps, content kills |
| **Process** | `[Process]` | Workflow improvements and velocity changes |
| **Handoff** | `[Handoff]` | Content delivered to another agent |
| **Knowledge Gap** | `[Gap]` | Questions requiring research before decisions |
| **Correction** | `[Correction]` | Amendment to a prior entry |

### Tagging Convention

```
[Category] YYYY-MM-DD — Short descriptive title
Body with key details, performance data, and implications.
```

**Example:**
```
[Performance] 2026-06-05 — LinkedIn long-form posts outperforming short-form 2:1
LinkedIn posts 1,000+ words averaged 2.3x engagement vs < 300 word posts.
Carousel format had highest share rate. Best performing topics: industry analysis,
contrarian takes. Lowest performing: product announcements.
Action: Shift editorial calendar to 60% long-form, 20% carousel, 20% short-form.
```

---

## 3. Retention Strategy

| Timeframe | Policy |
|---|---|
| **0–90 days** | Full retention — all entries remain in active `memory.md` |
| **91–365 days** | Archived by quarter — moved to `archive/` as structured quarterly logs |
| **> 365 days** | Summary retained in archive index; raw entries pruned unless tagged `[Permanent]` |
| **Permanent entries** | Tagged `[Permanent]` — never pruned. Reserved for brand voice guidelines, core content strategy, evergreen SEO frameworks |

### Active Memory Size Limit

`memory.md` is kept to a maximum of **500 entries** or **~50 KB**, whichever comes first. When approaching the limit, older entries are batched and moved to the quarterly archive.

---

## 4. Archive Structure

Archived memory is organized by quarter for easy retrieval.

```
Content-Agent/
├── memory.md                     ← Active memory (current + recent entries)
├── archive/
│   ├── 2026-Q1-memory.md         ← January–March 2026
│   ├── 2026-Q2-memory.md         ← April–June 2026
│   ├── 2026-Q3-memory.md         ← July–September 2026
│   ├── 2026-Q4-memory.md         ← October–December 2026
│   ├── best-performing/          ← Archived top-performing content references
│   └── index.md                  ← Searchable index of all archived entries
```

### Archive Index Format

```markdown
# Archived Memory Index: 2026

## Q1 (Jan–Mar)
- [Strategy] 2026-01-12 — Q1 content strategy: authority building
- [SEO] 2026-02-03 — Top 3 keyword cluster rankings achieved
- [Audience] 2026-03-10 — Audience requests more beginner-level tutorials
...

## Q2 (Apr–Jun)
- [Performance] 2026-04-05 — LinkedIn long-form outperforming short-form
- [Repurpose] 2026-05-01 — Thread format ROI analysis
...
```

### Restoration

If an archived entry becomes relevant again, it is restored to active `memory.md` with a note:

```
[Restored from 2026-Q1-archive] [Strategy] 2026-01-12 — Q1 content strategy
Context: Similar market conditions — relevant for Q4 planning.
```

---

## 5. Cross-Agent Memory Sharing

### How Sharing Works

| Mechanism | Description |
|---|---|
| **Read Access** | All agents can read `Content-Agent/memory.md` (read-only) |
| **Dashboard Mirror** | Content performance snapshots posted to `Dashboard/memory-status.md` |
| **Handoff Logging** | Content delivered to other agents logged as `[Handoff]` with output pointer |
| **Task Queue** | Content context shared via task queue with relevant memory snippets |
| **Corpus Building** | Content knowledge base built from filtered observations via claude-mem |

### What is Shared

- **By default** — All entries tagged `[Performance]`, `[SEO]`, `[Audience]`, `[Strategy]`, `[Voice]`
- **On request** — Specific entries pulled and delivered via task queue
- **Not shared** — Internal workflow experiments, `[Gap]` entries (unless requested), in-progress content

### Cross-Agent Memory Protocol

```
1. Content-Agent logs content decision or performance insight with category tag
2. If relevant to another agent → create [Handoff] entry + task
3. Receiving agent acknowledges and acts on the content insight
4. Receiving agent logs outcome in their own memory.md
5. Content-Agent tracks whether the content decision achieved its success metrics
```

---

## 6. Memory Update Rules

| Rule | Description |
|---|---|
| **Append-Only** | New entries are always added. Existing entries are never deleted or overwritten. |
| **Date-Stamped** | Every entry begins with the date in `YYYY-MM-DD` format. |
| **Tagged** | Every entry starts with a `[Category]` tag for filtering. |
| **Data-Backed** | Performance entries include actual metrics, not impressions. |
| **Timestamp on Edit** | If a prior entry is updated, appended as new entry referencing original: `[Correction] 2026-06-08 — Update to 2026-05-15 performance entry` |
| **No Empty Entries** | Every entry contains substantive content — no placeholders or "TBD." |
| **Action-Oriented** | Every insight entry includes "so what" — the implication or action taken. |

### Entry Template

```markdown
[Category] YYYY-MM-DD — Short descriptive title
- Signal/Observation:
- Data: [specific metrics with comparison where applicable]
- Implication: [so what — what this means]
- Action: [what was done or changed as a result]
- Status: Active / Updated / Superseded
```

---

## 7. Stale Memory Handling

### Detection

Memory is considered stale when:
- **Age exceeds 90 days** without being referenced or restored
- **Superseded** by a newer `[Correction]` or `[Update]` entry
- **Context expired** — the channel, format trend, or audience behavior no longer applies
- **Outperformed** — a newer strategy replaced the approach documented in the entry
- **Unreferenced** — no other agent or task has referenced the entry in 90+ days

### Handling Process

```
1. IDENTIFY — During quarterly review, flag entries > 90 days old with no recent references
2. CLASSIFY — Determine if the entry is:
   - [Permanent] → Never archive (brand voice, core strategy, evergreen SEO frameworks)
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
| **Light review** | Weekly | Flag stale performance data during content performance review |
| **Full review** | Quarterly | Archive all entries > 90 days old during quarterly content audit |
| **Deep audit** | Annually | Review archive index, prune permanently irrelevant entries |

### What Survives Archival

- `[Permanent]` entries
- All `[Strategy]` entries
- All `[Voice]` entries (brand voice continuity)
- All `[Correction]` entries
- Any entry referenced within the last 90 days
- Entries related to currently active content initiatives or campaigns
