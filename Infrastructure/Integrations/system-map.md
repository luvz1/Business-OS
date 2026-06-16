# 🔗 Integrations — System Map

## Purpose

The **System Map** provides a complete, living visualization of how every system, agent, and infrastructure component connects — documenting data flows, dependencies, integration points, and communication patterns.

---

## System Map Architecture

```
                            ┌──────────────────────────────┐
                            │       AGENT LAYER             │
                            │  Research  Product  Content   │
                            │  Marketing  Operations  Auto  │
                            └────┬───────┬──────┬──────────┘
                                 │       │      │
         ┌───────────────────────┼───────┼──────┼────────────────────┐
         │                       │       │      │                    │
         │              ┌────────▼───────▼──────▼────────┐         │
         │              │    INTEGRATION LAYER            │         │
         │              │  (Event Bus, Data Sync, etc.)   │         │
         │              └────────┬───────┬──────┬────────┘         │
         │                       │       │      │                    │
         │   ┌───────────────────┼───────┼──────┼───────┐          │
         │   │                   │       │      │       │          │
         │   │    ┌──────────────▼───────▼──────▼───┐  │          │
         │   │    │      SYSTEMS LAYER              │  │          │
         │   │    │  Content  Sales  Lead-Gen      │  │          │
         │   │    │  Client-Acq  Offer  Distribution│  │          │
         │   │    │  Analytics  Automation          │  │          │
         │   │    └──────────────┬──────────────────┘  │          │
         │   │                   │                      │          │
         │   │    ┌──────────────▼──────────────────┐  │          │
         │   │    │    INFRASTRUCTURE LAYER          │  │          │
         │   │    │  MCP  Skills  Runtime  APIs      │  │          │
         │   │    │  Browser-Auto  Integrations      │  │          │
         │   │    │  Deployments  Monitoring         │  │          │
         │   │    │  Security  Knowledge             │  │          │
         │   │    └──────────────────────────────────┘  │          │
         └──────────────────────────────────────────────┘
```

---

## Integration Point Inventory

| Integration | Type | Source | Target | Frequency |
|---|---|---|---|---|
| **Lead-to-Sales** | Event | Lead-Gen | Sales | Real-time |
| **Content-to-Distribution** | Event | Content | Distribution | On publish |
| **Research-to-Product** | Data | Research | Product | On complete |
| **Pipeline-to-Analytics** | Stream | Sales | Analytics | Continuous |
| **Campaign-to-LeadGen** | Batch | Marketing | Lead-Gen | Daily |
| **Deal-to-ClientAcq** | Event | Sales | Client-Acquisition | On close |
| **Metrics-to-Monitoring** | Stream | All systems | Monitoring | Continuous |
| **Secrets-to-APIs** | Config | Security | APIs | On rotate |
| **State-to-Runtime** | Stream | All systems | Runtime | Continuous |

---

## Data Flow Documentation

| Data Flow | Contents | Format | Criticality | Latency SLA |
|---|---|---|---|---|
| **Lead → Sales** | Name, email, company, score, source | JSON | Critical | < 30s |
| **Deal → Analytics** | Amount, stage, close date, rep | JSON | High | < 5 min |
| **Content → Distribution** | Asset, metadata, targeting | JSON | High | < 1 min |
| **Metrics → Monitoring** | Time-series data points | Metrics | Medium | < 15s |
| **Events → Knowledge** | Observations, decisions | JSON | Low | < 5 min |

---

## Dependency Graph

```
System dependencies (A → B means A depends on B):

Research ──→ Knowledge, WebSearch, WebFetch
Content  ──→ Knowledge, Distribution, Analytics
Marketing ──→ Analytics, Lead-Gen, Knowledge
Sales    ──→ Lead-Gen, Client-Acq, Analytics, Knowledge
Product  ──→ Research, Knowledge, Offer
Operations → All systems, MCP, Runtime
Automation → All infrastructure, Monitoring

Infrastructure dependencies:
MCP       ──→ Tool Registry, Knowledge
Runtime   ──→ MCP, Skills
APIs      ──→ Security (credentials)
Monitoring ──→ All systems (metrics)
Security  ──→ All systems (audit, access)
Knowledge ←── All agents, all systems (writers)
```

---

## Communication Protocol Matrix

| Source → Target | Protocol | Format | Auth | Reliability |
|---|---|---|---|---|
| **Agent → System** | MCP call | JSON-RPC | Agent token | At-least-once |
| **System → System** | Event bus | CloudEvent | System key | At-least-once |
| **System → Agent** | Notification | Event message | System key | At-least-once |
| **System → API** | HTTP | JSON REST | API key | Retry + circuit |
| **System → Knowledge** | API call | Structured data | System key | At-least-once |

---

## Governance

1. **Map Completeness** — Every integration point is documented. No undocumented connections.
2. **Map Accuracy** — System map is verified monthly against actual traffic patterns.
3. **Change Impact** — Proposed changes consult the system map for impact analysis.
4. **Critical Path Visibility** — Critical data paths are highlighted. No missing critical path documentation.
5. **Indirect Dependencies** — Indirect dependencies (A → C through B) are documented.
6. **Map Maintenance** — System map is updated within 48 hours of any integration change.
7. **Map Access** — System map is accessible to all agents for context and decision-making.
8. **Map Versioning** — System map is versioned. Historical versions retained for reference.
