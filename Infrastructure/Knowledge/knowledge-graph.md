# 🧠 Knowledge — Knowledge Graph

## Purpose

The **Knowledge Graph** models entities, relationships, and their attributes — enabling entity-aware queries, relationship discovery, impact analysis, and context-rich knowledge retrieval.

---

## Knowledge Graph Architecture

```
                    ┌─────────────────────────────────────┐
│           KNOWLEDGE GRAPH             │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Entity Store              │   │
│  │  (people, companies,        │   │
│  │   campaigns, concepts)      │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │Relation │    │  Attribute │     │
│  │  Store  │    │   Store    │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Graph Query Engine      │    │
│  │  (traverse, filter,       │    │
│  │   aggregate)              │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Entity Types

| Entity Type | Description | Examples | Attributes |
|---|---|---|---|
| **Person** | Individual | Lead, prospect, team member | Name, email, company, role |
| **Company** | Organization | Customer, vendor, competitor | Name, industry, size, domain |
| **Campaign** | Marketing effort | Email campaign, ad campaign | Name, type, budget, status |
| **Content** | Published asset | Article, video, landing page | Title, type, author, status |
| **Product** | Product/service offering | SaaS plan, service tier | Name, price, tier, features |
| **Concept** | Abstract idea | AB testing, lead scoring | Name, category, description |
| **System** | Business-OS component | Content-System, Sales-System | Name, status, version |
| **Agent** | Autonomous actor | Research-Agent, Marketing-Agent | Name, specialization, status |

---

## Relationship Types

| Relationship | Source → Target | Description | Examples |
|---|---|---|---|
| **WORKS_AT** | Person → Company | Employment | "John works at Acme Corp" |
| **IS_A** | Entity → Category | Classification | "Acme Corp is a SaaS company" |
| **RELATED_TO** | Entity → Entity | Unspecified relation | "Campaign A related to Product B" |
| **CREATED_BY** | Content → Agent | Authorship | "Article created by Content-Agent" |
| **ASSIGNED_TO** | Task → Agent | Ownership | "Lead assigned to Research-Agent" |
| **DEPENDS_ON** | System → System | Dependency | "Content-System depends on Knowledge" |
| **CAUSED** | Event → Event | Causality | "Trend X caused change Y" |
| **FOLLOWS** | Event → Event | Sequence | "Campaign launch followed by lead increase" |

---

## Graph Query Examples

```
Find all leads at companies in the SaaS industry:
    MATCH (p:Person)-[:WORKS_AT]->(c:Company {industry: "SaaS"})
    RETURN p.name, c.name

Find campaign impact chain:
    MATCH (camp:Campaign {name: "Q1 Launch"})-[:CAUSED*1..3]->(event)
    RETURN camp, event

Find dependency impact of system failure:
    MATCH (sys:System {name: "MCP-Router"})<-[:DEPENDS_ON*]-(dependent:System)
    RETURN sys, dependent
```

---

## Graph Maintenance

```
Entity lifecycle:
├─ Create: New entity observed, added to graph
├─ Update: Attribute changes, relationship updates
├─ Merge: Duplicate entities detected and merged
└─ Archive: Entities inactive for > 1 year (removed from active graph)

Graph health:
├─ Weekly: Entity count, relationship count, connectedness
├─ Monthly: Orphan detection, stale entity identification
├─ Quarterly: Full graph reconciliation, schema evolution
└─ Continuous: Entity resolution, deduplication
```

---

## Governance

1. **Entity Completeness** — All significant entities exist in the graph. No missing entities.
2. **Relationship Accuracy** — Relationships reflect real-world connections. No invented relationships.
3. **Entity Uniqueness** — Every real-world entity has one graph node. No duplicate entities.
4. **Entity Freshness** — Entity attributes are updated from source systems. No stale attributes.
5. **Graph Connectivity** — The graph maintains minimum connectivity. Orphan entities are resolved.
6. **Graph Query Performance** — Graph queries return within 200ms. Slow queries are optimized.
7. **Graph Audit** — Graph changes are logged: entity, action, old/new values, source.
8. **Graph Evolution** — Schema changes are versioned. Backward-compatible changes only.
