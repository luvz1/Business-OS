# 🧠 Knowledge — Retrieval Engine

## Purpose

The **Retrieval Engine** provides fast, accurate knowledge retrieval — combining semantic search, full-text search, and entity graph traversal to deliver the most relevant context for any query.

---

## Retrieval Architecture

```
                    ┌─────────────────────────────────────┐
│           RETRIEVAL ENGINE            │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Query Processor           │   │
│  │  (parse intent, extract     │   │
│  │   entities, categorize)     │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │ Semantic│    │  Full-Text │     │
│  │  Search │    │   Search   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Result Fusion           │    │
│  │  (rank, dedupe, filter)   │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Retrieval Methods

| Method | Strength | Speed | Best For |
|---|---|---|---|
| **Semantic Search** | Understanding meaning | < 100ms | Natural language queries |
| **Full-Text Search** | Exact keyword match | < 50ms | Specific terms, names |
| **Entity Graph Traversal** | Relationship discovery | < 200ms | Entity context, impact analysis |
| **Hybrid Search** | Combined relevance | < 150ms | General knowledge queries |
| **Time-Range Query** | Temporal scope | < 100ms | Recent events, trends |
| **Pattern Match** | Behavior recognition | < 200ms | Anomaly detection, trends |

---

## Query Processing

```
1. Parse:
   ├─ Extract query intent (question, lookup, compare)
   ├─ Identify entities (people, companies, concepts)
   ├─ Detect temporal scope (recent, specific date, range)
   └─ Categorize domain (marketing, sales, operations)

2. Search Strategy Selection:
   ├─ Entity present → graph traversal + semantic
   ├─ Keywords present → full-text + semantic
   ├─ Complex query → hybrid (all methods)
   └─ Simple lookup → direct entity retrieval

3. Execute:
   ├─ Run selected search methods in parallel
   ├─ Collect and fuse results
   ├─ Deduplicate by content hash
   └─ Rank by relevance score

4. Format:
   ├─ Top-N results (max 10 per query)
   ├─ Context window optimized for prompt injection
   └─ Include source, confidence, timestamp
```

---

## Relevance Ranking

| Signal | Weight | Description |
|---|---|---|
| **Semantic Similarity** | 0.35 | Embedding cosine distance |
| **Keyword Match** | 0.20 | Full-text TF-IDF score |
| **Recency** | 0.15 | Newer results rank higher |
| **Source Authority** | 0.10 | Agent/system reliability score |
| **Entity Overlap** | 0.10 | Shared entities with query |
| **Pattern Match** | 0.10 | Matches known query patterns |

```
Final score = Σ(weight × normalized_signal)
Threshold: results with score < 0.3 are excluded
Max results: 10 per query
```

---

## Retrieval Performance Targets

| Metric | Target | Warning | Critical |
|---|---|---|---|
| **P95 Latency** | < 150ms | > 300ms | > 500ms |
| **Recall@10** | > 90% | < 85% | < 80% |
| **Precision@5** | > 85% | < 80% | < 70% |
| **Cache Hit Rate** | > 40% | < 30% | < 20% |
| **Empty Results** | < 1% | > 3% | > 5% |
| **Query Volume** | < 1000/min | > 2000/min | > 5000/min |

---

## Caching Strategy

```
Cache layers:
├─ Query result cache: identical queries (5 min TTL)
├─ Embedding cache: pre-computed embeddings (1 hour TTL)
├─ Entity cache: entity data (15 min TTL)
└─ Graph traversal cache: relationship paths (5 min TTL)

Cache invalidation:
├─ Time-based TTL (per layer)
├─ Write-based: new memory invalidates related cache entries
└─ Manual: operator clears cache
```

---

## Governance

1. **Retrieval Completeness** — Every query returns relevant results when knowledge exists. No missing context.
2. **Query Diversity** — Multiple retrieval methods are tried. No single-point-of-failure retrieval.
3. **Result Relevance** — Irrelevant results are filtered below threshold. No noise in agent context.
4. **Performance SLA** — P95 retrieval latency < 150ms. Slow queries are optimized.
5. **Cache Freshness** — Cache TTLs balance freshness and performance. No stale context injection.
6. **Retrieval Audit** — Every query is logged: query, strategy, top result IDs, latency, cache hit.
7. **Retrieval Quality** — Retrieval quality is monitored. Recall/precision degradation triggers model update.
8. **Continuous Improvement** — Query patterns are analyzed weekly. Retrieval strategy is refined.
