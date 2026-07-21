# 🛠️ Product-Agent — Memory System

---

## 1. What Information Gets Stored

Every product decision and signal is logged to memory. The following types of information are always captured:

| Type | Description | Example |
|---|---|---|
| **Product Decisions** | Strategy choices, feature decisions, pricing changes | "Decided to move premium feature to Growth tier based on usage data" |
| **Validation Results** | Concept test outcomes, experiment results, customer feedback | "Concept A scored 72% intent-to-purchase vs 45% for Concept B" |
| **Roadmap Changes** | Prioritization shifts, new items, deprioritized items | "Moved enterprise SSO from Now to Next due to resource constraints" |
| **Pricing Actions** | Price changes, tier adjustments, discount framework updates | "Increased Growth tier by $10/mo; grandfathered existing customers" |
| **Positioning Updates** | Messaging changes, category definitions, differentiation | "Refined positioning from 'best analytics tool' to 'analytics for product teams'" |
| **Customer Signals** | Usage patterns, churn drivers, feature requests, feedback themes | "Churn analysis shows 40% of cancellations cite lack of reporting" |
| **Competitive Reactions** | How competitors responded to our moves | "Competitor X matched our pricing within 2 weeks of launch" |
| **Cross-Agent Handoffs** | Product context delivered to other agents | "Briefed Marketing-Agent on Q3 launch positioning on 2026-06-07" |
| **Scaling Decisions** | Architecture, operations, and support scaling choices | "Approved API rate limit increase for Enterprise customers" |
| **Knowledge Gaps** | Questions that need answering before decisions can be made | "Need WTP data for mid-market segment before Q4 pricing review" |
| **Accuracy Corrections** | Updates when prior decisions or assumptions were wrong | "Correction: 2026-05-15 pricing elasticity assumption was overestimated" |

### What is NOT stored

- Routine task completions without strategic significance
- Duplicate entries — reference prior entry rather than re-storing
- Speculation about unverified customer needs
- Transient daily standup notes without decision content

---

## 2. Memory Categories

Entries are tagged with a category prefix for easy filtering and retrieval.

| Category | Tag | Description |
|---|---|---|
| **Strategy Decision** | `[Strategy]` | Major product strategy choices and pivots |
| **Feature Decision** | `[Feature]` | Feature prioritization, design, or deprecation decisions |
| **Pricing Decision** | `[Pricing]` | Price changes, tier adjustments, discount structures |
| **Positioning** | `[Positioning]` | Messaging architecture, category, differentiation |
| **Validation** | `[Validation]` | Experiment results, concept tests, customer research |
| **Roadmap** | `[Roadmap]` | Roadmap changes, horizon shifts, priority updates |
| **Customer Signal** | `[Signal]` | Usage patterns, churn drivers, feedback themes |
| **Competitive Intel** | `[Competitor]` | Competitor product moves and reactions |
| **Scaling** | `[Scaling]` | Scaling decisions, constraints, growth planning |
| **Handoff** | `[Handoff]` | Product context delivered to another agent |
| **Knowledge Gap** | `[Gap]` | Questions requiring research before decisions |
| **Correction** | `[Correction]` | Amendment to a prior entry |
| **Quarterly Review** | `[Quarterly]` | Quarterly product review summaries |

### Tagging Convention

```
[Category] YYYY-MM-DD — Short descriptive title
Body with key details, rationale, evidence, and confidence level.
```

**Example:**
```
[Pricing] 2026-06-05 — Growth tier increased $10/mo
Adjusted Growth tier pricing from $49 to $59/mo based on WTP analysis showing
mid-market customers value the reporting module at $15-20/mo. Existing customers
grandfathered at $49. Projected 12% revenue uplift with 3% churn risk.
Confidence: High (supported by 50+ survey responses and 3 competitor benchmarks).
```

---

## 3. Retention Strategy

| Timeframe | Policy |
|---|---|
| **0–90 days** | Full retention — all entries remain in active `memory.md` |
| **91–365 days** | Archived by quarter — moved to `archive/` as structured quarterly logs |
| **> 365 days** | Summary retained in archive index; raw entries pruned unless tagged `[Permanent]` |
| **Permanent entries** | Tagged `[Permanent]` — never pruned. Reserved for foundational strategy docs, core pricing principles, and permanent product architecture decisions |

### Active Memory Size Limit

`memory.md` is kept to a maximum of **500 entries** or **~50 KB**, whichever comes first. When approaching the limit, older entries are batched and moved to the quarterly archive.

---

## 4. Archive Structure

Archived memory is organized by quarter for easy retrieval.

```
Product-Agent/
├── memory.md                    ← Active memory (current + recent entries)
├── archive/
│   ├── 2026-Q1-memory.md        ← January–March 2026
│   ├── 2026-Q2-memory.md        ← April–June 2026
│   ├── 2026-Q3-memory.md        ← July–September 2026
│   ├── 2026-Q4-memory.md        ← October–December 2026
│   ├── archived-roadmaps/       ← Past roadmap snapshots
│   └── index.md                 ← Searchable index of all archived entries
```

### Archive Index Format

```markdown
# Archived Memory Index: 2026

## Q1 (Jan–Mar)
- [Strategy] 2026-01-10 — Q1 product strategy defined: focus on retention
- [Pricing] 2026-02-14 — Annual billing discount introduced
- ...

## Q2 (Apr–Jun)
- [Validation] 2026-04-05 — Enterprise feature concept tested: 68% positive
- [Roadmap] 2026-05-01 — Q2 roadmap published
- ...
```

### Restoration

If an archived entry becomes relevant again, it is restored to active `memory.md` with a note:

```
[Restored from 2026-Q1-archive] [Strategy] 2026-01-10 — Q1 product strategy
Context: Similar market conditions observed — relevant for Q4 planning.
```

---

## 5. Cross-Agent Memory Sharing

### How Sharing Works

| Mechanism | Description |
|---|---|
| **Read Access** | All agents can read `Product-Agent/memory.md` (read-only) |
| **Dashboard Mirror** | Key product metrics and decisions posted to `Dashboard/memory-status.md` |
| **Handoff Logging** | Product context delivered to another agent logged as `[Handoff]` with output pointer |
| **Task Queue** | When another agent needs product context, task created with relevant memory snippet |
| **Corpus Building** | Product knowledge base can be built from filtered observations via claude-mem |

### What is Shared

- **By default** — All entries tagged `[Strategy]`, `[Pricing]`, `[Positioning]`, `[Roadmap]`, `[Scaling]`
- **On request** — Specific entries pulled and delivered via task queue
- **Not shared** — Internal decision rationale drafts, `[Gap]` entries (unless explicitly requested), validation data still in progress

### Cross-Agent Memory Protocol

```
1. Product-Agent logs product decision or signal with category tag
2. If relevant to another agent → create [Handoff] entry + task
3. Receiving agent acknowledges and acts on the product context
4. Receiving agent logs outcome in their own memory.md
5. Product-Agent tracks whether the product decision achieved its success criteria
```

---

## 6. Memory Update Rules

| Rule | Description |
|---|---|
| **Append-Only** | New entries are always added. Existing entries are never deleted or overwritten. |
| **Date-Stamped** | Every entry begins with the date in `YYYY-MM-DD` format. |
| **Tagged** | Every entry starts with a `[Category]` tag for filtering. |
| **Rationale Required** | Every decision entry includes the "why" — not just the "what." |
| **Timestamp on Edit** | If a prior entry is updated, the update is appended as a new entry referencing the original: `[Correction] 2026-06-08 — Update to 2026-05-15 pricing entry` |
| **No Empty Entries** | Every entry contains substantive content — no placeholders or "TBD." |
| **Evidence Linked** | Every decision entry cites supporting evidence (research brief, validation report, competitive data). |
| **Confidence Scored** | Every entry is scored High / Medium / Low on confidence. |

### Entry Template

```markdown
[Category] YYYY-MM-DD — Short descriptive title
- Decision/Action taken:
- Rationale:
- Evidence: [linked research brief, validation report, or data source]
- Impact: [expected and actual, if measurable]
- Status: Active / Updated / Superseded
- Confidence: High / Medium / Low
```

---

## 7. Stale Memory Handling

### Detection

Memory is considered stale when:
- **Age exceeds 90 days** without being referenced or restored
- **Superseded** by a newer `[Correction]` or `[Update]` entry
- **Context expired** — the market condition, competitor move, or customer segment no longer exists
- **Unreferenced** — no other agent or task has referenced the entry in 90+ days
- **Pricing outdated** — pricing entries overtaken by newer pricing changes

### Handling Process

```
1. IDENTIFY — During quarterly review, flag entries > 90 days old with no recent references
2. CLASSIFY — Determine if the entry is:
   - [Permanent] → Never archive (foundational strategy, core pricing principles)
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
| **Light review** | Weekly | Flag obviously stale entries during roadmap triage |
| **Full review** | Quarterly | Archive all entries > 90 days old during quarterly product review |
| **Deep audit** | Annually | Review archive index, prune permanently irrelevant entries |

### What Survives Archival

The following entry types are always preserved (never pruned):
- `[Permanent]` entries
- All `[Strategy]` entries
- All `[Pricing]` entries
- All `[Correction]` entries
- Any entry referenced within the last 90 days
- Entries related to currently active roadmap items or agents

| 2026-06-28 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-06-28.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-06-28.md) | intelligence |
| 2026-06-29 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-06-29.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-06-29.md) | intelligence |
| 2026-06-30 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-06-30.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-06-30.md) | intelligence |
| 2026-07-01 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-01.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-01.md) | intelligence |
| 2026-07-02 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-02.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-02.md) | intelligence |
| 2026-07-03 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-03.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-03.md) | intelligence |
| 2026-07-04 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-04.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-04.md) | intelligence |
| 2026-07-05 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-05.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-05.md) | intelligence |
| 2026-07-06 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-06.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-06.md) | intelligence |
| 2026-07-07 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-07.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-07.md) | intelligence |
| 2026-07-14 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-14.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-14.md) | intelligence |
| 2026-07-15 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-15.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-15.md) | intelligence |
| 2026-07-16 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-16.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-16.md) | intelligence |
| 2026-07-17 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-17.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-17.md) | intelligence |
| 2026-07-18 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-18.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-18.md) | intelligence |
| 2026-07-19 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-19.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-19.md) | intelligence |
| 2026-07-20 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-20.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-20.md) | intelligence |
| 2026-07-21 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-21.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\product-brief-2026-07-21.md) | intelligence |