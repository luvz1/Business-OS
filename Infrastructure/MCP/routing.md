# 🛠️ MCP — Request Routing

## Purpose

The **MCP Router** receives every agent request and determines the optimal execution target — selecting the right tool, skill, or API endpoint based on the request type, agent identity, capacity, and availability.

---

## Routing Architecture

```
                    ┌─────────────────────────────────────┐
                    │         INCOMING REQUESTS            │
                    └───────────────┬─────────────────────┘
                                    │
                    ┌───────────────▼─────────────────────┐
                    │           ROUTING ENGINE             │
                    │                                      │
                    │  ┌──────────────────────────────┐   │
                    │  │      Intent Classifier        │   │
                    │  │  What is being requested?    │   │
                    │  └────┬───────────────┬─────────┘   │
                    │       │               │             │
                    │  ┌────▼────┐    ┌─────▼──────┐     │
                    │  │  Tool   │    │   Skill    │     │
                    │  │  Matcher│    │   Matcher  │     │
                    │  └────┬─────┘   └──────┬──────┘     │
                    │       │                │            │
                    │  ┌────▼────────────────▼──────┐    │
                    │  │    Capacity Checker         │    │
                    │  │  (rate limits, load)        │    │
                    │  └────┬───────────────────────┘    │
                    │       │                            │
                    │  ┌────▼───────────────────────┐    │
                    │  │    Route Selector          │    │
                    │  │  (primary, fallback, queue)│    │
                    │  └────────────────────────────┘    │
                    └─────────────────────────────────────┘
```

---

## Routing Decision Flow

```
1. Parse Request
   ├─ Extract agent identity
   ├─ Extract intent (what tool/skill to use)
   └─ Extract parameters

2. Classify Intent
   ├─ Tool request? → Route to Tool Registry
   ├─ Skill request? → Route to Skill Registry
   ├─ API request?  → Route to API Gateway
   └─ Unknown?      → Route to error handler

3. Check Access
   ├─ Agent authorized for target? → Proceed
   └─ Agent not authorized → Return access denied

4. Check Capacity
   ├─ Rate limit available? → Proceed
   ├─ Rate limit exceeded? → Queue or throttle
   └─ Circuit breaker open? → Route to fallback

5. Select Route
   ├─ Primary route available → Execute
   ├─ Primary unavailable → Route to fallback
   ├─ All routes unavailable → Queue request
   └─ Queue full → Return capacity error
```

---

## Routing Rules

| Rule | Priority | Condition | Action |
|---|---|---|---|
| **Exact Match** | 1 | Tool name matches registered tool | Route to registered tool |
| **Semantic Match** | 2 | Intent matches skill capability | Route to skill |
| **API Proxy** | 3 | Intent matches external API | Route to API gateway |
| **Fallback** | 4 | Primary tool unavailable | Route to fallback tool |
| **Defer** | 5 | No route available | Queue for async processing |

---

## Capacity Management

| Signal | Threshold | Action |
|---|---|---|
| **Rate Limit** | 90% of configured limit | Throttle requests, add jitter |
| **Queue Depth** | >100 pending | Activate secondary route |
| **Circuit Breaker** | 10% error rate | Open breaker, route fallback |
| **Latency** | >2x P99 baseline | Graceful degradation |

---

## Governance

1. **Deterministic Routing** — Same request + same state → same route. No randomness in routing.
2. **Access First** — Capacity is checked AFTER access. No capacity reservation for unauthorized requests.
3. **Fallback Chain** — Every primary route has at least one fallback. No silent failures.
4. **Routing Logs** — Every routing decision is logged: request, route selected, reason, fallback used.
5. **Capacity Transparency** — Agents receive capacity feedback (rate limits, queue positions) in responses.
6. **Hot Reload** — Routing rules are hot-reloadable without pipeline interruption.
7. **Weighted Routing** — When multiple routes match equally, weight distributes load proportionally.
8. **Routing Audits** — Routing decision accuracy reviewed monthly. Misroutes trigger rule refinement.
