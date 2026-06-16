# 🔬 Research-Agent — Memory System

---

## 1. What Information Gets Stored

Every research session generates entries that are logged to memory. The following types of information are always captured:

| Type | Description | Example |
|---|---|---|
| **Observations** | Raw signals spotted during scans | "Competitor X launched a freemium tier on 2026-06-05" |
| **Decisions** | Why a certain conclusion was reached | "Chose not to escalate because only 1 source corroborated" |
| **Findings** | Verified research conclusions | "Market trend toward vertical SaaS confirmed by 5 sources" |
| **Actions Taken** | What was executed and when | "Completed competitive brief for Product-Agent on 2026-06-07" |
| **Cross-Agent Handoffs** | Research delivered to other agents | "Delivered keyword cluster report to Content-Agent" |
| **Data Sources Used** | URLs, APIs, or references consulted | "Crunchbase profile, SEC filing, press release" |
| **Knowledge Gaps** | Questions left unanswered | "Could not determine competitor pricing in EU region" |
| **Accuracy Corrections** | Updates when prior findings were wrong | "Correction: 2026-05-20 entry overstated competitor market share" |

### What is NOT stored

- Transient search queries that produced no findings
- Personal opinions or speculation without evidence
- Duplicate entries — if an insight is already logged, it is referenced rather than re-stored

---

## 2. Memory Categories

Entries are tagged with a category prefix for easy filtering and retrieval.

| Category | Tag | Description |
|---|---|---|
| **Competitive Intel** | `[Competitor]` | Moves, launches, pricing, positioning of competitors |
| **Market Trend** | `[Trend]` | Broader industry or category shifts |
| **Customer Insight** | `[Customer]` | Pain points, behaviors, sentiment signals |
| **Product Signal** | `[Product]` | Feature ideas, validation data, product gaps |
| **Content Intel** | `[Content]` | Keyword gaps, content opportunities, format trends |
| **Marketing Intel** | `[Marketing]` | Channel insights, campaign benchmarks, ad intel |
| **Operational Intel** | `[Ops]` | Benchmarking data, efficiency comparisons, tooling intel |
| **Signal** | `[Signal]` | Unverified early observation — requires validation |
| **Decision** | `[Decision]` | Research conclusion or methodological choice |
| **Knowledge Gap** | `[Gap]` | Question that could not be answered |
| **Correction** | `[Correction]` | Amendment to a prior entry |
| **Handoff** | `[Handoff]` | Research delivered to another agent |

### Tagging Convention

```
[Category] YYYY-MM-DD — Short title
Body of the entry with key details, sources, and confidence level.
```

**Example:**
```
[Competitor] 2026-06-05 — Competitor X launches freemium tier
Competitor X announced a free tier on their Pro plan. Pricing drops from $49/mo
to $0 for basic features. This signals a land-grab strategy in the SMB segment.
Sources: Competitor X blog post, TechCrunch article. Confidence: High.
```

---

## 3. Retention Strategy

| Timeframe | Policy |
|---|---|
| **0–90 days** | Full retention — all entries remain in active `memory.md` |
| **91–365 days** | Archived by quarter — moved to `archive/` as structured quarterly logs |
| **> 365 days** | Summary retained in archive index; raw entries pruned unless flagged as `[Permanent]` |
| **Permanent entries** | Tagged `[Permanent]` — never pruned. Reserved for foundational insights, core competitive profiles, and long-running trend analyses |

### Active Memory Size Limit

`memory.md` is kept to a maximum of **500 entries** or **~50 KB**, whichever comes first. When approaching the limit, older entries are batched and moved to the quarterly archive.

---

## 4. Archive Structure

Archived memory is organized by quarter for easy retrieval.

```
Research-Agent/
├── memory.md                  ← Active memory (current + recent entries)
├── archive/
│   ├── 2026-Q1-memory.md      ← January–March 2026
│   ├── 2026-Q2-memory.md      ← April–June 2026
│   ├── 2026-Q3-memory.md      ← July–September 2026
│   ├── 2026-Q4-memory.md      ← October–December 2026
│   └── index.md               ← Searchable index of all archived entries
```

### Archive Index Format

```markdown
# Archived Memory Index: 2026

## Q1 (Jan–Mar)
- [Competitor] 2026-01-15 — Competitor Y rebrand
- [Trend] 2026-02-03 — Rise of AI-powered analytics
- ...

## Q2 (Apr–Jun)
- [Customer] 2026-04-12 — SMB willingness-to-pay survey results
- ...
```

### Restoration

If an archived entry becomes relevant again, it is restored to active `memory.md` with a note:
```
[Restored from 2026-Q1-archive] [Trend] 2026-02-03 — Rise of AI-powered analytics
[Observation: trend has accelerated — cross-reference with 2026-Q3 data]
```

---

## 5. Cross-Agent Memory Sharing

### How Sharing Works

Research-Agent makes its memory available to other agents through these mechanisms:

| Mechanism | Description |
|---|---|
| **Read Access** | All agents can read `Research-Agent/memory.md` (read-only) |
| **Dashboard Mirror** | Key findings are posted to `Dashboard/memory-status.md` |
| **Handoff Logging** | Research delivered to another agent is logged as `[Handoff]` with a pointer to the output file |
| **Task Queue** | When another agent needs research context, a task is created with the relevant memory snippet |
| **Corpus Building** | Using claude-mem `build_corpus`, a shared knowledge base can be created from filtered observations |

### What is Shared

- **By default** — All entries tagged `[Competitor]`, `[Trend]`, `[Customer]`, `[Product]`, `[Content]`, `[Marketing]`, `[Ops]`
- **On request** — Specific entries pulled and delivered via task queue
- **Not shared** — Internal methodological notes, draft findings, knowledge gaps (unless explicitly requested)

### Cross-Agent Memory Protocol

```
1. Research-Agent logs finding with category tag
2. If finding is relevant to another agent → create [Handoff] entry + task
3. Receiving agent acknowledges and acts on the research
4. Receiving agent logs outcome in their own memory.md
5. Research-Agent references outcome in a follow-up entry
```

---

## 6. Memory Update Rules

| Rule | Description |
|---|---|
| **Append-Only** | New entries are always added. Existing entries are never deleted or overwritten. |
| **Date-Stamped** | Every entry begins with the date in `YYYY-MM-DD` format. |
| **Tagged** | Every entry starts with a `[Category]` tag for filtering. |
| **Single Source Line** | The title line is a single line. Body can be multi-line. |
| **Timestamp on Edit** | If a prior entry is updated, the update is appended as a new entry referencing the original: `[Correction] 2026-06-08 — Update to 2026-06-05 entry` |
| **No Empty Entries** | Every entry contains substantive content — no placeholders or "TBD" entries. |
| **Sources Required** | Every finding entry includes at least one source reference. |
| **Decision Entries** | Methodological or strategic decisions get their own `[Decision]` entry so the rationale is preserved. |

### Entry Template

```markdown
[Category] YYYY-MM-DD — Short descriptive title
- Key details and findings
- Supporting evidence
- Sources: [list of URLs or references]
- Confidence: High / Medium / Low
- Status: Active / Updated / Superseded
```

---

## 7. Stale Memory Handling

### Detection

Memory is considered stale when:
- **Age exceeds 90 days** without being referenced or restored
- **Superseded** by a newer `[Correction]` or `[Update]` entry
- **Context expired** — the market condition, competitor, or trend no longer exists
- **Unreferenced** — no other agent or task has referenced the entry in 90+ days

### Handling Process

```
1. IDENTIFY — During quarterly review, flag entries > 90 days old with no recent references
2. CLASSIFY — Determine if the entry is:
   - [Permanent] → Never archive (foundational intel)
   - [Archive] → Move to quarterly archive file
   - [Prune] → Delete (irrelevant, superseded, or expired)
3. MOVE — Archive-worthy entries are batched into the quarterly archive file
4. INDEX — Archived entries are added to archive/index.md
5. NOTIFY — A summary of what was archived is logged as a current memory entry
6. RESTORE on demand — If an archived entry becomes relevant again, restore it to active memory
```

### Stale Memory Review Cadence

| Review Type | Frequency | Action |
|---|---|---|
| **Light review** | Weekly | Flag obviously stale entries during morning scan |
| **Full review** | Quarterly | Archive all entries > 90 days old |
| **Deep audit** | Annually | Review archive index, prune permanently irrelevant entries |

### What Survives Archival

The following entry types are always preserved (never pruned):
- `[Permanent]` entries
- All `[Decision]` entries
- All `[Correction]` entries
- Any entry referenced within the last 90 days
- Entries related to currently active projects or agents
