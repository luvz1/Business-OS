# 🧠 Skills — Memory Augmentation

## Purpose

**Memory Augmentation** enriches skill execution with context from the Knowledge base — enabling skills to reference past outcomes, learn from previous executions, and maintain continuity across sessions.

---

## Augmentation Flow

```
SKILL INVOCATION
       │
       ▼
┌──────────────────────┐
│  1. Extract Memory    │  From skill inputs, determine what
│      Keys             │  knowledge is relevant (entities,
│                       │  topics, past outcomes)
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  2. Query Knowledge   │  Search Knowledge base for:
│      Base             │  - Past skill executions
│                       │  - Related observations
│                       │  - Similar patterns
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  3. Score & Filter    │  Rank by relevance, filter by
│                       │  freshness, prioritize by recency
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  4. Inject Context    │  Inject into skill execution as
│                       │  additional context window
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  5. Execute Skill     │  Skill executes with augmented
│      (augmented)     │  memory context
└──────────────────────┘
```

---

## Memory Types by Skill Category

| Skill Category | Past Outcomes | Patterns | Entity Data | Error History |
|---|---|---|---|---|
| **Research** | Brief quality scores | Source reliability | Competitor entities | API failures |
| **Content** | Performance metrics | Engagement patterns | Audience segments | Publishing errors |
| **Marketing** | Campaign results | Conversion patterns | Channel data | Budget tracking |
| **Operations** | Task completion | Routing patterns | Agent performance | Queue incidents |
| **Product** | Decision outcomes | Market patterns | Competitor intel | Pricing errors |
| **Automation** | Execution history | Failure patterns | Integration state | Error resolutions |

---

## Context Window Allocation

| Content Type | Tokens | Priority | Freshness |
|---|---|---|---|
| Past same-skill outcomes | 2,000 | Highest | < 7 days |
| Entity-specific knowledge | 1,500 | High | < 30 days |
| Similar execution patterns | 1,000 | Medium | < 90 days |
| Error resolutions | 500 | High (if relevant) | < 365 days |
| Agent preferences | 500 | Medium | Current session |

---

## Memory Query Strategies

| Strategy | When Used | Query Construction |
|---|---|---|
| **Exact Match** | Known entity or topic | Direct lookup by ID or name |
| **Semantic Search** | Unstructured or open-ended | Embedding-based similarity |
| **Pattern Match** | Recurring workflow | Execution pattern signature |
| **Time Window** | Recent activity | Recency-scoped filter |
| **Hybrid** | Broad context needs | Combined semantic + filter |

---

## Governance

1. **Relevance First** — Only context with relevance > 0.65 is injected. Low relevance = no injection.
2. **Freshness Bound** — No context older than 90 days is injected unless explicitly requested by the skill.
3. **Token Budget** — Memory augmentation has a separate token budget from skill execution. No double-counting.
4. **No Recursive Augmentation** — Memory augmentation results are not themselves augmented. One level only.
5. **Skill Opt-Out** — Skills can declare themselves as "no memory" for privacy-sensitive operations.
6. **Augmentation Audit** — Every augmentation is logged: skill, memory keys, results injected, token count.
7. **Continuous Improvement** — Augmentation effectiveness tracked via skill quality metrics. Strategies refined.
8. **Cross-Agent Boundaries** — Agents only access their own observations and shared knowledge. No cross-agent private data.
