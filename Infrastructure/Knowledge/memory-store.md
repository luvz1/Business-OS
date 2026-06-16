# 🧠 Knowledge — Memory Store

## Purpose

The **Memory Store** provides persistent long-term memory for all agents — storing observations, decisions, entity relationships, and learned patterns for context-aware, consistent operation.

---

## Memory Store Architecture

```
                    ┌─────────────────────────────────────┐
│            MEMORY STORE               │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Memory Types              │   │
│  │  (observations, entities,   │   │
│  │   patterns, preferences)    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Write  │    │   Read     │     │
│  │  Engine │    │   Engine   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Index & Query           │    │
│  │  (semantic, full-text,    │    │
│  │   entity)                 │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Memory Types

| Memory Type | Description | TTL | Example |
|---|---|---|---|
| **Observation** | Factual records from operations | 90 days | "Campaign A CTR improved 15%" |
| **Decision** | Reasoning behind choices | Permanent | "Chose HubSpot over Salesforce for cost" |
| **Entity** | Objects, people, companies | Permanent | "Acme Corp — 50 employees, SaaS" |
| **Pattern** | Recurring behaviors, trends | 180 days | "Lead quality drops on weekends" |
| **Preference** | Agent-level style guidance | Permanent | "Content-Agent prefers AP style" |
| **Error** | Failure records, solutions | 90 days | "Timeout on large sync, fixed with batching" |

---

## Memory Schema

```json
{
  "id": "mem_20250609_001",
  "type": "observation",
  "timestamp": "2025-06-09T14:30:00Z",
  "source": {
    "agent": "marketing-agent",
    "system": "analytics",
    "workflow": "campaign-analysis"
  },
  "content": {
    "summary": "Campaign A email open rate improved 22% week-over-week",
    "detail": "Subject line A/B test variant B outperformed variant A. Open rate: 24.3% vs 19.9%.",
    "entities": ["Campaign A", "Email"],
    "metrics": {"open_rate": 24.3, "improvement": 0.22}
  },
  "context": {
    "related_memories": ["mem_20250602_001"],
    "confidence": 0.95,
    "tags": ["email", "campaign", "ab-test"]
  }
}
```

---

## Memory Write Pipeline

```
1. Capture:
   ├─ Agent produces observation/decision
   ├─ System event generates context
   └─ Manual entry from operator

2. Index:
   ├─ Extract entities (NER)
   ├─ Generate embeddings (semantic search)
   ├─ Categorize (type, tags, source)
   └─ Link to related memories

3. Store:
   ├─ Primary: vector DB (for semantic search)
   ├─ Secondary: document store (for full-text)
   ├─ Entity: graph DB (for relationships)
   └─ Time-series: sorted by timestamp

4. Notify:
   ├─ Update knowledge graph
   ├─ Index for search
   └─ Alert on pattern match (anomaly detection)
```

---

## Memory Read Pipeline

```
1. Query:
   ├─ Agent requests context (natural language)
   ├─ System requests entity information
   └─ Pattern match request

2. Retrieve:
   ├─ Semantic search (embedding similarity)
   ├─ Full-text search (keyword match)
   ├─ Entity graph traversal
   └─ Time-range filter

3. Rank:
   ├─ Relevance score
   ├─ Recency boost (newer = higher)
   ├─ Source authority boost
   └─ Confidence threshold (> 0.6)

4. Return:
   ├─ Top-N results (max 10)
   ├─ Formatted for agent context injection
   └─ Included in prompt augmentation
```

---

## Memory Capacity

| Storage Type | Capacity | Performance | Cost |
|---|---|---|---|
| **Vector store** | 10M embeddings | < 50ms query | High |
| **Document store** | 100M documents | < 100ms query | Medium |
| **Graph store** | 50M relationships | < 100ms traversal | Medium |
| **Time-series** | Unlimited (compressed) | < 200ms range query | Low |

---

## Governance

1. **Memory Completeness** — Every meaningful event creates a memory. No knowledge gaps.
2. **No Memory Duplication** — Memories are deduplicated by content hash. Duplicates are merged.
3. **Memory Freshness** — Stale memories decay in relevance. Recent memories are preferred.
4. **Memory Accuracy** — Memories record what happened, not interpretations. Confidence scoring.
5. **Memory Retention** — Memories expire per type TTL. No indefinite storage of low-value data.
6. **Memory Audit** — Every memory write is logged: source, type, entities, confidence.
7. **Memory Privacy** — Sensitive memories are access-controlled. No unauthorized memory access.
8. **Memory Maintenance** — Memory health is checked weekly. Corrupt memories are flagged for review.
