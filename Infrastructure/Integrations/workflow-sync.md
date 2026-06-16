# 🔗 Integrations — Workflow Sync

## Purpose

**Workflow Sync** coordinates multi-system workflows — managing cross-system dependencies, state propagation, workflow chaining, and distributed transaction consistency.

---

## Workflow Sync Architecture

```
                    ┌─────────────────────────────────────┐
│          WORKFLOW SYNC ENGINE         │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Workflow Definitions      │   │
│  │  (multi-system DAGs)       │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  State  │    │  Dependency│     │
│  │  Propag.│    │  Tracker   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Saga Coordinator        │    │
│  │  (compensating actions)    │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Multi-System Workflows

| Workflow | Systems Involved | Trigger | Duration |
|---|---|---|---|
| **Lead-to-Opportunity** | Lead-Gen, Sales, Client-Acquisition | New lead created | Minutes |
| **Content-to-Publish** | Content, Distribution, Analytics | Content approved | Minutes |
| **Campaign-to-Analysis** | Marketing, Lead-Gen, Analytics | Campaign ends | Hours |
| **Research-to-Strategy** | Research, Product, Offer | Research brief complete | Days |
| **Deal-to-Onboarding** | Sales, Client-Acquisition, Operations | Deal won | Days |
| **Enrichment Pipeline** | Client-Acquisition, Sales, Analytics | New prospect | Minutes |

---

## Workflow: Lead-to-Opportunity

```
1. Lead-Gen: New lead captured
   ├─ Deduplicate against existing contacts
   └─ Create contact record

2. Client-Acquisition: Prospect scoring
   ├─ Enrichment (Clearbit/ZoomInfo)
   ├─ Fit score calculation
   ├─ Intent score calculation
   └─ Composite score

3. Sales: Route to SDR
   ├─ Assign to territory SDR
   ├─ Create task sequence
   └─ Notify SDR

4. Analytics: Track pipeline
   ├─ Create pipeline event
   ├─ Attribution tracking
   └─ Dashboard update
```

---

## Dependency Tracking

```
Workflow DAG:
├─ Nodes: Individual system operations
├─ Edges: Dependencies between operations
├─ Gates: Must-complete-before-proceeding points
└─ Compensations: Rollback actions for failures

Dependency types:
├─ Hard: B cannot start until A completes
├─ Soft: B prefers A to complete but can proceed
├─ Data: B needs data from A
└─ Timing: B must start within N minutes of A
```

---

## Saga Pattern

```
A distributed saga coordinates multi-system operations:

1. Execute Step A (System 1)
2. If success, Execute Step B (System 2)
3. If step B fails:
   ├─ Execute compensating action for Step B
   ├─ Execute compensating action for Step A
   └─ Return to initial state

Compensating Actions:
├─ Create contact → Delete contact
├─ Update score → Revert to previous score
├─ Assign SDR → Reassign to pool
├─ Send notification → Send cancellation
└─ Create pipeline entry → Archive entry
```

---

## State Propagation

```
State changes propagate through the workflow:
├─ State change in System A → Event published
├─ Event received by Workflow Sync → Check downstream
├─ If downstream depends on this state → Trigger next step
├─ If downstream is independent → Log state for reference
└─ If no downstream → Workflow complete

State consistency:
├─ Eventual consistency (default)
├─ Strong consistency for critical paths
└─ Read-your-writes for agent-driven workflows
```

---

## Governance

1. **Saga Completeness** — Every workflow step has a compensating action. No irrecoverable steps.
2. **Dependency Declaration** — All cross-system dependencies are declared in the workflow definition.
3. **No Circular Dependencies** — Workflow DAGs are acyclic. Circular dependencies are detected and rejected.
4. **Timeout Enforcement** — Each workflow step has a timeout. Step timeout triggers compensation.
5. **Idempotent Steps** — All workflow steps are idempotent. Retry-safe.
6. **Workflow Audit** — Every workflow execution is logged: DAG, step results, compensations, duration.
7. **Concurrent Workflow Limit** — No more than 10 instances of the same workflow run simultaneously.
8. **Workflow Recovery** — Failed workflows can be retried from the last completed step (not from the start).
