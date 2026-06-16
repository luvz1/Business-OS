# 🧠 Skills — Reasoning Frameworks

## Purpose

**Reasoning Frameworks** define structured thinking patterns that agents use to decompose problems, evaluate options, and produce reliable results — transforming raw capability into consistent, high-quality outcomes.

---

## Framework Catalog

| Framework | Best For | Complexity |
|---|---|---|
| **Plan-Then-Execute** | Multi-step tasks with clear goals | Medium |
| **Decompose-and-Conquer** | Complex problems divisible into sub-problems | Medium |
| **Adversarial Verify** | High-stakes outputs needing validation | High |
| **Research Pipeline** | Multi-source investigation and synthesis | High |
| **Funnel Analysis** | Conversion funnel optimization | Medium |
| **Comparative Analysis** | A/B decisions, competitive analysis | Low |
| **Root Cause Analysis** | Incident diagnosis, bug investigation | High |
| **Iterative Refinement** | Creative work, content optimization | Medium |

---

## Framework: Plan-Then-Execute

```
┌─────────────────────────────────────────────────────┐
│                  PLAN-THEN-EXECUTE                   │
│                                                       │
│  1. Understand Requirement                           │
│     ├─ Parse inputs and constraints                  │
│     └─ Identify success criteria                     │
│                                                       │
│  2. Create Execution Plan                            │
│     ├─ Break into sequential steps                   │
│     ├─ Identify tools needed per step                │
│     └─ Define output expectations                    │
│                                                       │
│  3. Execute Plan                                     │
│     ├─ Run each step in order                        │
│     ├─ Validate output at each stage                 │
│     └─ Adjust plan if results deviate                │
│                                                       │
│  4. Verify Results                                   │
│     ├─ Check against success criteria                │
│     └─ Flag discrepancies for review                 │
│                                                       │
│  5. Deliver                                          │
│     ├─ Format results per output schema              │
│     └─ Include confidence score                      │
└─────────────────────────────────────────────────────┘
```

---

## Framework: Decompose-and-Conquer

```
┌─────────────────────────────────────────────────────┐
│              DECOMPOSE-AND-CONQUER                   │
│                                                       │
│  ┌─────────────────────────────────────────────┐    │
│  │           Main Problem                      │    │
│  └──────┬──────────┬──────────┬───────────────┘    │
│         │          │          │                     │
│    ┌────▼──┐  ┌────▼──┐  ┌────▼──┐               │
│    │Sub-P1 │  │Sub-P2 │  │Sub-P3 │               │
│    └───┬───┘  └───┬───┘  └───┬───┘               │
│        │          │          │                     │
│    ┌───▼───┐  ┌───▼───┐  ┌───▼───┐               │
│    │Solve 1│  │Solve 2│  │Solve 3│               │
│    └───┬───┘  └───┬───┘  └───┬───┘               │
│        │          │          │                     │
│    ┌───▼──────────▼──────────▼───┐                │
│    │       Merge Results         │                │
│    └─────────────────────────────┘                │
└─────────────────────────────────────────────────────┘
```

---

## Framework: Adversarial Verify

```
┌─────────────────────────────────────────────────────┐
│                 ADVERSARIAL VERIFY                   │
│                                                       │
│  Phase 1: Generate                                  │
│     ├─ Produce initial result                       │
│     └─ Include supporting evidence                  │
│                                                       │
│  Phase 2: Challenge                                 │
│     ├─ Assume the result is WRONG                   │
│     ├─ Find flaws, gaps, counterexamples            │
│     └─ Rate confidence in each challenge            │
│                                                       │
│  Phase 3: Defend                                    │
│     ├─ Address each challenge                       │
│     ├─ Either fix the result or justify             │
│     └─ Update result with fixes                     │
│                                                       │
│  Phase 4: Final Verdict                             │
│     ├─ All challenges addressed?                    │
│     ├─ Confidence score updated                     │
│     └─ Deliver with caveats if any remain           │
└─────────────────────────────────────────────────────┘
```

---

## Framework Selection Guide

| Situation | Recommended Framework |
|---|---|
| Building a new SOP | Decompose-and-Conquer |
| Analyzing research data | Research Pipeline |
| Making a strategic decision | Adversarial Verify |
| Debugging a system failure | Root Cause Analysis |
| Optimizing a funnel | Funnel Analysis |
| Creating content | Iterative Refinement |
| Comparing two approaches | Comparative Analysis |
| Executing a known workflow | Plan-Then-Execute |

---

## Governance

1. **Framework Assignment** — Skills declare their primary reasoning framework at registration.
2. **Framework Consistency** — Agents use the declared framework for each skill. No ad-hoc reasoning.
3. **Framework Quality** — Reasoning quality tracked per framework. Underperforming frameworks refined.
4. **Cross-Framework** — Complex tasks can compose multiple frameworks with explicit handoff points.
5. **Framework Documentation** — Each framework is documented with examples, anti-patterns, and SOPs.
6. **Framework Audits** — Reasoning quality reviewed quarterly. Agent adherence to frameworks checked.
7. **Framework Evolution** — New frameworks added based on recurring problem patterns.
8. **Tool Integration** — Frameworks map to specific tool chains. Framework selection determines tool sequence.
