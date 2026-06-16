# 🧠 Knowledge — Context Sharing

## Purpose

**Context Sharing** manages how agents share and inherit knowledge context — enabling context transfer between agents, cross-agent memory access, and consistent context injection for collaborative workflows.

---

## Context Sharing Architecture

```
                    ┌─────────────────────────────────────┐
│          CONTEXT SHARING              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Context Store             │   │
│  │  (shared, per-agent,        │   │
│  │   session, permanent)       │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Context│    │  Subscribe │     │
│  │  Injected│    │  & Notify  │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Context Policy          │    │
│  │  (scope, permissions,     │    │
│  │   retention)              │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Context Scopes

| Scope | Description | Example | TTL |
|---|---|---|---|
| **Agent** | Agent-specific knowledge | Content-Agent's writing style | Permanent |
| **Session** | Current conversation context | Active research findings | Session |
| **Task** | Task-specific context | Lead scoring parameters | Task lifetime |
| **Shared** | Cross-agent accessible | Market research findings | 24 hours |
| **Global** | All agents, all sessions | System policies | Permanent |

---

## Context Categories

| Category | Content | Shared | Example |
|---|---|---|---|
| **Entity Context** | Entity data and relationships | Yes | Lead profile, company info |
| **Task Context** | Current task state | Per task | Task progress, dependencies |
| **Domain Context** | Industry/market knowledge | Yes | Market trends, competitor data |
| **Operational Context** | System state, health | Yes | System status, active incidents |
| **Preference Context** | Agent style, thresholds | Per agent | Writing style, quality standards |
| **Policy Context** | Rules, constraints, guidelines | Yes | Governance rules, compliance |

---

## Context Injection Flow

```
1. Agent initiates action → requests context
2. Context Sharing evaluates:
   ├─ What context does the agent need?
   ├─ What context is the agent authorized to access?
   └─ What context is relevant and fresh?

3. Context assembled:
   ├─ Global context (policies, system state)
   ├─ Shared context (relevant cross-agent knowledge)
   ├─ Agent context (personal preferences, history)
   └─ Task context (current task, active session)

4. Context prioritized:
   ├─ Critical: must include (entity data, task state)
   ├─ Supporting: include if space (background info)
   └─ Optional: include if relevant (historical patterns)

5. Context injected:
   ├─ Slot: context window budget (max 7K tokens)
   ├─ Format: structured, compressed for efficiency
   └─ Validation: agent confirms context receipt
```

---

## Context Budget Allocation

| Context Tier | Token Budget | Description | Included When |
|---|---|---|---|
| **Critical** | 3,000 tokens | Entity data, task state, policy | Always |
| **Supporting** | 2,000 tokens | Domain context, historical data | Space available |
| **Optional** | 1,500 tokens | Patterns, preferences, trends | Available + relevant |
| **Realtime** | 500 tokens | System state, active alerts | Always |

---

## Subscribe & Notify

```
Agents can subscribe to context changes:
├─ By entity: "notify me about Acme Corp updates"
├─ By type: "notify me on market intelligence"
├─ By source: "notify me from Research-Agent"
└─ By event: "notify me when campaign completes"

Delivery:
├─ Push: immediate (context change event)
├─ Scheduled: digest (daily, weekly)
└─ On-demand: agent requests context
```

---

## Context Sharing Governance

| Rule | Description | Enforcement |
|---|---|---|
| **Need-to-Know** | Only relevant context is shared | Automated filter |
| **Authorization** | Context access checked against permissions | Automated check |
| **Freshness** | Stale context is flagged or excluded | TTL-based |
| **No Context Dumping** | Scoped to what's needed | 7K token budget |
| **No Circular Context** | No infinite context loops | Cycle detection |
| **Context Attribution** | Sources are tracked | Metadata |
| **Consent** | Agent preferences respected | Per-agent policy |
| **Audit Trail** | Every context share is logged | Write audit |

---

## Governance

1. **Context Relevance** — Shared context is relevant to the agent's current task. No irrelevant injection.
2. **Context Freshness** — Stale context is excluded. Context TTL is respected per scope.
3. **Context Security** — Context access is authorized per scope. No unauthorized context sharing.
4. **Context Budget** — Context injection respects token budgets. No context overflow.
5. **Context Attribution** — Every context item has a source. No untraceable context.
6. **Context Audit** — Every context share is logged: agent, scope, items, size, source.
7. **Context Feedback** — Agents can rate context usefulness. Low-rated context is refined.
8. **Context Optimization** — Context injection patterns are reviewed monthly for efficiency.
