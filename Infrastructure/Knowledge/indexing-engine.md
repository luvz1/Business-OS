# 🧠 Knowledge — Indexing Engine

## Purpose

The **Indexing Engine** processes incoming knowledge into searchable, structured indexes — managing embedding generation, full-text indexing, entity extraction, and index maintenance.

---

## Indexing Architecture

```
                    ┌─────────────────────────────────────┐
│           INDEXING ENGINE             │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Document Processor        │   │
│  │  (parse, normalize, chunk)  │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │Embedding│    │  Entity    │     │
│  │ Generator│    │  Extractor│     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Index Writer            │    │
│  │  (vector, inverted,       │    │
│  │   graph)                  │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Index Types

| Index | Storage | Purpose | Update Strategy |
|---|---|---|---|
| **Vector Index** | Approximate nearest neighbor | Semantic search | Incremental + periodic rebuild |
| **Inverted Index** | Token → document mapping | Full-text search | Incremental (write-through) |
| **Entity Index** | Entity → memory mapping | Entity queries | Incremental (write-through) |
| **Time Index** | Timestamp → memory mapping | Time-range queries | Incremental (write-through) |
| **Graph Index** | Entity → relationship mapping | Graph traversal | Incremental + periodic rebuild |

---

## Indexing Pipeline

```
1. Receive:
   ├─ Memory created (observation, decision, entity)
   ├─ Document ingested (external content)
   └─ Relationship updated (graph change)

2. Process:
   ├─ Parse: extract structured fields
   ├─ Normalize: standardize formatting, dates, entities
   ├─ Chunk: split long content into segments (512 token chunks)
   └─ Clean: remove duplicates, low-quality content

3. Embed:
   ├─ Generate embedding vector (model: text-embedding-3-small)
   ├─ Normalize embedding to unit vector
   ├─ Batch: process in groups of 100
   └─ Validate: embedding dimension match (1536)

4. Extract Entities:
   ├─ Named Entity Recognition (people, companies, concepts)
   ├─ Relationship extraction (connection between entities)
   ├─ Disambiguation (resolve duplicates)
   └─ Confidence check (entity confidence > 0.8)

5. Write Indexes:
   ├─ Vector: upsert to vector DB
   ├─ Inverted: tokenize and update inverted index
   ├─ Entity: update entity store
   └─ Graph: update relationship graph
```

---

## Embedding Model

| Property | Value |
|---|---|
| **Model** | text-embedding-3-small |
| **Dimensions** | 1536 |
| **Max Input Tokens** | 8192 |
| **Chunk Size** | 512 tokens |
| **Chunk Overlap** | 50 tokens |
| **Batch Size** | 100 |
| **Distance Metric** | Cosine similarity |
| **Update Frequency** | Model updated quarterly |

---

## Index Maintenance

```
Routine tasks:
├─ Hourly: Flush write buffer, update vector index
├─ Daily: Rebuild inverted index (optimize segments)
├─ Weekly: Full graph consistency check
├─ Monthly: Vector index optimization (re-cluster)
└─ Quarterly: Index health report, schema evolution

Health checks:
├─ Index size vs. allocated capacity
├─ Query latency trends
├─ Index fragmentation level
├─ Entity resolution accuracy
└─ Vector index recall rate
```

---

## Index Performance

| Index | Build Throughput | Query Latency (p95) | Storage Per Record |
|---|---|---|---|
| **Vector** | 1,000 embeddings/min | < 50ms | 12 KB |
| **Inverted** | 10,000 documents/min | < 30ms | 5 KB |
| **Entity** | 5,000 entities/min | < 20ms | 2 KB |
| **Graph** | 2,000 relationships/min | < 100ms | 1 KB |

---

## Governance

1. **Index Coverage** — Every memory is indexed in all applicable indexes. No unindexed knowledge.
2. **Index Freshness** — New memories are indexed within 1 minute. No indexing backlog.
3. **Index Consistency** — All indexes reflect the same data. Cross-index consistency verified daily.
4. **Index Performance** — Index rebuilds run during low-traffic periods. No production impact.
5. **Embedding Quality** — Embedding model is updated quarterly. Outdated models are replaced.
6. **Index Maintenance** — Index health is monitored weekly. Degraded indexes trigger rebuild.
7. **Index Cost** — Storage per index is monitored. Index growth > 20% per month triggers review.
8. **Index Schema** — Index schema changes are versioned. Backward-compatible changes only.
