# 🛠️ MCP — Memory Injection

## Purpose

The **Memory Injection** system enriches every MCP request with relevant context from the Knowledge base — ensuring agents always have access to past learnings, relevant observations, and cross-session continuity without manual context retrieval.

---

## Injection Flow

```
AGENT REQUEST
       │
       ▼
┌──────────────────────┐
│  1. Extract Context   │  Parse request for entities, intent
│      Signals          │  topics, and knowledge triggers
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  2. Query Knowledge   │  Search Knowledge base for relevant
│      Base             │  observations, patterns, outcomes
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  3. Score Relevance   │  Rank results by relevance score,
│      & Priority       │  freshness, and priority
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  4. Build Context     │  Construct context window with top-N
│      Window           │  observations within token budget
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  5. Inject into       │  Append context to MCP request
│      Request          │  before tool execution
└──────────────────────┘
```

---

## Context Signal Types

| Signal Type | Source | Priority |
|---|---|---|
| **Entity Match** | Named entities in request match knowledge graph | High |
| **Intent Match** | Request intent matches past observations | High |
| **Topic Match** | Topical similarity via semantic search | Medium |
| **Agent Match** | Same agent's past observations | Medium |
| **System Match** | Same system's past execution context | Medium |
| **Pattern Match** | Similar execution patterns from other agents | Low |
| **Time Match** | Recent relevant observations | Variable |

---

## Context Budget Allocation

| Depth | Tokens | Content |
|---|---|---|
| **Critical** | 4,000 | Direct entity/intent matches, past task outcomes |
| **Supporting** | 2,000 | Topically similar observations, agent history |
| **Background** | 1,000 | System-wide patterns, related learnings |
| **Total** | 7,000 max | Never exceeds request token budget |

---

## Freshness Rules

| Observation Age | Inclusion | Notes |
|---|---|---|
| < 1 hour | Always included | Maximum relevance |
| 1-24 hours | High priority | Strong recency bias |
| 1-7 days | Medium priority | Decaying relevance |
| 7-30 days | Low priority | Context-specific only |
| > 30 days | Background only | Only if highly relevant |
| > 90 days | Excluded | Archived, not injected |

---

## Integration with Knowledge Base

| Knowledge Feature | Injection Behavior |
|---|---|
| **Observations** | Top 5 relevant observations included |
| **Knowledge Graph** | Relevant entity relationships injected |
| **Past Decisions** | Decision context and outcomes included |
| **Execution Patterns** | Similar execution histories referenced |
| **Error Patterns** | Past error resolutions injected for failure-prone operations |

---

## Governance

1. **Relevance Threshold** — Only observations with relevance score > 0.6 are injected. No low-quality context.
2. **Token Budget** — Context injection respects a strict token budget. No request exceeds its budget.
3. **Freshness Priority** — Freshest relevant observations are preferred. Stale context is excluded.
4. **No Circular Injection** — Memory injection results are not themselves injected. One level only.
5. **Agent Opt-Out** — Any agent can opt out of memory injection for specific request types.
6. **Audit Trail** — Every injection is logged: what was injected, why, relevance scores, token count.
7. **Context Quality Monitoring** — Injection effectiveness tracked via downstream task success rates.
8. **Continuous Refinement** — Relevance scoring model updated monthly based on quality monitoring data.
