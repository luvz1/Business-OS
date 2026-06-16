# 🧠 Skills — Execution Patterns

## Purpose

**Execution Patterns** are reusable flow structures that skills use to orchestrate tool calls — defining how tools are sequenced, how data flows between steps, and how results are aggregated.

---

## Pattern Catalog

| Pattern | Description | Best For |
|---|---|---|
| **Pipeline** | Sequential stages, output feeds next input | Data transformation, enrichment |
| **Fan-Out** | One input → N parallel executions → N outputs | Multi-source research |
| **Fan-In** | N inputs → parallel execution → single aggregate | Multi-source synthesis |
| **Barrier** | N parallel → wait all → continue | Collect-before-proceed scenarios |
| **Loop-Until-Dry** | Repeat until no new results | Exhaustive search, bug finding |
| **Tournament** | N candidates → pairwise compare → winner | Best-of-N selection |
| **Retry** | Execute with backoff and fallback | Unreliable operations |
| **Conditional Branch** | Choose path based on runtime data | Adaptive workflows |
| **Map-Reduce** | N parallel transforms → combine results | Data processing |

---

## Pipeline Pattern

```
INPUT → Stage A → Stage B → Stage C → OUTPUT
           │          │          │
       Tool A:    Tool B:    Tool C:
       Search     Extract    Format
```

```
Execution:
Stage A: WebSearch(query) → raw_results
Stage B: Grep(raw_results, pattern) → extracted_data
Stage C: Write(output_path, extracted_data) → confirmation
```

## Fan-Out / Fan-In Pattern

```

                    ┌──► Branch A ──┐
INPUT ──────────────┤              │
                    ├──► Branch B ──┼──► Aggregate ──► OUTPUT
                    │              │
                    └──► Branch C ──┘
```

```
Branch A: WebSearch("competitor A pricing")
Branch B: WebSearch("competitor B pricing")
Branch C: WebSearch("competitor C pricing")
Aggregate: Combine all results → structured comparison
```

## Loop-Until-Dry Pattern

```
┌─────────────────────────────────────────────────────────┐
│  EXECUTE ──► COLLECT RESULTS ──► ANY NEW? ──► CONTINUE  │
│                │                       │                 │
│                │                      No                  │
│                ▼                       ▼                 │
│           Stored Results           EXIT LOOP            │
└─────────────────────────────────────────────────────────┘
```

```
Iteration 1: Find 3 bugs → store → 3 new → continue
Iteration 2: Find 2 bugs → store → 2 new → continue
Iteration 3: Find 0 bugs → store → 0 new → EXIT
```

---

## Execution Pattern Selection

| Scenario | Pattern | Rationale |
|---|---|---|
| Research a topic across N sources | Fan-Out → Fan-In | Independent queries, aggregate results |
| Generate content with self-review | Pipeline | Sequential stages, quality at each step |
| Find all bugs in codebase | Loop-Until-Dry | Unknown count, exhaust over iterations |
| Select best approach from N | Tournament | Pairwise comparison for ranking |
| Call unreliable external API | Retry | Handle transient failures automatically |
| Data enrichment pipeline | Pipeline | Ordered transformation steps |
| Analyze N competitors | Fan-Out → Fan-In | Independent analysis, combined report |

---

## Governance

1. **Pattern Declaration** — Every skill declares its execution pattern at registration.
2. **No Ad-Hoc Patterns** — All execution flows conform to registered patterns. No unstructured execution.
3. **Observability** — Every stage in a pattern emits telemetry: stage name, duration, input size, output size.
4. **Error Propagation** — Pattern-level errors propagate to the calling agent with stage-level detail.
5. **Pattern Composition** — Patterns can nest (pipeline of fan-outs) with clear boundaries.
6. **Pattern Performance** — Execution patterns are benchmarked. Slow patterns flagged for optimization.
7. **Pattern Reuse** — Common pattern fragments are extracted as reusable sub-patterns.
8. **Pattern Deprecation** — Underperforming patterns are deprecated in favor of better alternatives.
