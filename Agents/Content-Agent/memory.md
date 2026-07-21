# Content-Agent — Memory System

> **Role:** Content Strategy Director — PDE consumption, brief building, writer routing, validation

---

## 1. What Information Gets Stored

| Type | Description | Example |
|---|---|---|
| **PDE Consumption** | PDE files processed, formats received, strategic requirements | "PDE prod-req-003: 5 briefs across 3 platforms" |
| **Brief Decisions** | Angle choices, research enrichment, tone selections | "Brief b-007 used contrarian angle for LinkedIn carousel" |
| **Routing Decisions** | Writer assignments, format matches, routing successes/failures | "Routed b-007 to Carousel-Copy-Writer — accepted" |
| **Validation Results** | Pass/fail rates, common failure reasons, retry patterns | "Script s-003 failed gate: CTA mismatch between brief and script" |
| **Writer Performance** | Writer acceptance rate, retry rate, average cycle time | "Short-Form-Video-Writer: 94% first-pass rate, avg 2.1h cycle" |
| **Pipeline Metrics** | PDE→Brief, Brief→Script cycle times, bottlenecks | "PDE→Brief avg 1.4h; Brief→Script avg 2.8h" |
| **Platform Rules Updates** | New platform rules, changed constraints | "Instagram carousel max slides updated to 15" |
| **Escalations** | Validation failures, routing gaps, operator interventions | "Escalated: no writer registered for Threads video format" |
| **Integration Notes** | Cross-agent handoff confirmations | "Script s-007 routed to Media-Agent — acknowledged" |
| **Quality Adjustments** | Validation threshold calibrations | "Relaxed visual_notes requirement for social_copy format" |

### What is NOT stored

- Raw PDE files (stored in Businesses/Digital-Products-Business/Marketing/PDE/output/)
- Raw writer script drafts (stored in writer output directories)
- Transient routing attempts rejected by writer acceptance
- Writer creative process notes

---

## 2. Memory Categories

| Category | Tag | Description |
|---|---|---|
| **PDE Processed** | `[PDE]` | PDE files consumed and briefs created |
| **Brief Built** | `[Brief]` | Content brief creation and angle decisions |
| **Routing** | `[Route]` | Writer assignments and routing outcomes |
| **Validation** | `[Validation]` | Script pass/fail, retries, common failures |
| **Writer Performance** | `[Writer]` | Writer metrics, capability changes |
| **Pipeline** | `[Pipeline]` | Cycle times, bottlenecks, throughput |
| **Handoff** | `[Handoff]` | Cross-agent handoffs and acknowledgments |
| **Escalation** | `[Escalation]` | Operator interventions and gap flags |
| **Quality** | `[Quality]` | Validation rule adjustments and calibrations |
| **Correction** | `[Correction]` | Amendments to prior entries |

### Tagging Convention

```
[Category] YYYY-MM-DD — Short descriptive title
Body with key details, metrics, and implications.
```

**Example:**
```
[Pipeline] 2026-06-25 — PDE→Brief cycle time trending up
- Current avg: 1.8h (target ≤2h)
- Research enrichment step taking longest (avg 1.1h)
- Root cause: Research-Agent intelligence not cached for common formats
- Action: Pre-cache research for top-3 most-requested formats
- Status: Active
```

---

## 3. Retention Strategy

| Timeframe | Policy |
|---|---|
| **0–90 days** | Full retention in active `memory.md` |
| **91–365 days** | Archived by quarter |
| **> 365 days** | Summary retained; raw entries pruned unless `[Permanent]` |
| **Permanent** | Brand voice guidelines, core routing rules, validation standards |

---

## 4. Stale Memory Handling

Memory is considered stale when:
- Age exceeds 90 days without reference
- Superseded by a newer entry
- Context expired (format, capability, or rule no longer applies)

### Handling Process

```
1. IDENTIFY — Entries > 90 days with no recent references
2. CLASSIFY — [Permanent], [Archive], or [Prune]
3. MOVE — Archive-worthy entries to quarterly archive
4. RESTORE — Archived entries restored to active if context repeats
```

| 2026-06-26 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\content-brief-2026-06-26.md](/Research\intelligence\routed\content-brief-2026-06-26.md) | intelligence |
| 2026-06-27 06:22 UTC | 📬 Intel brief routed: [Research\intelligence\routed\content-brief-2026-06-27.md](/Research\intelligence\routed\content-brief-2026-06-27.md) | intelligence |
| 2026-06-28 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-06-28.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-06-28.md) | intelligence |
| 2026-06-29 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-06-29.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-06-29.md) | intelligence |
| 2026-06-30 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-06-30.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-06-30.md) | intelligence |
| 2026-07-01 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-01.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-01.md) | intelligence |
| 2026-07-02 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-02.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-02.md) | intelligence |
| 2026-07-03 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-03.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-03.md) | intelligence |
| 2026-07-04 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-04.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-04.md) | intelligence |
| 2026-07-05 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-05.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-05.md) | intelligence |
| 2026-07-06 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-06.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-06.md) | intelligence |
| 2026-07-07 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-07.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-07.md) | intelligence |
| 2026-07-14 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-14.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-14.md) | intelligence |
| 2026-07-15 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-15.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-15.md) | intelligence |
| 2026-07-16 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-16.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-16.md) | intelligence |
| 2026-07-17 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-17.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-17.md) | intelligence |
| 2026-07-18 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-18.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-18.md) | intelligence |
| 2026-07-19 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-19.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-19.md) | intelligence |
| 2026-07-20 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-20.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-20.md) | intelligence |
| 2026-07-21 06:22 UTC | 📬 Intel brief routed: [Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-21.md](/Businesses\Digital-Products-Business\Research\intelligence\routed\content-brief-2026-07-21.md) | intelligence |