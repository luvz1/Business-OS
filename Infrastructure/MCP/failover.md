# 🛠️ MCP — Failover Manager

## Purpose

The **Failover Manager** ensures MCP execution continuity when tools, skills, or APIs become unavailable — detecting failures, routing around them, queuing work, and recovering automatically.

---

## Failover Architecture

```
                    ┌─────────────────────────────────────┐
                    │        FAILOVER MANAGER              │
                    │                                      │
                    │  ┌──────────────────────────────┐   │
                    │  │    Failure Detector          │   │
                    │  │  (timeout, error, circuit)   │   │
                    │  └────┬───────────────┬─────────┘   │
                    │       │               │             │
                    │  ┌────▼────┐    ┌─────▼──────┐     │
                    │  │  Route  │    │   Queue    │     │
                    │  │  Switch │    │  Manager   │     │
                    │  └────┬─────┘   └──────┬──────┘     │
                    │       │                │            │
                    │  ┌────▼────────────────▼──────┐    │
                    │  │    Recovery Orchestrator     │    │
                    │  │  (health checks, retry)     │    │
                    │  └─────────────────────────────┘    │
                    └─────────────────────────────────────┘
```

---

## Failure Detection

| Signal | Detection Method | Threshold | Action Time |
|---|---|---|---|
| **Timeout** | Wall-clock exceeded | >tool timeout | Immediate |
| **Error Rate Spike** | Rolling window | >10% in 5 min | 30s |
| **Circuit Breaker** | Consecutive failures | 5 in a row | After 5th |
| **Heartbeat Missed** | Periodic health check | 3 missed intervals | After 3rd |
| **Latency Degradation** | P99 latency tracking | >3x baseline | 2 min window |

---

## Failover Strategies

| Strategy | Description | Recovery |
|---|---|---|
| **Fallback Tool** | Route to alternative tool with same capability | Switch back when primary healthy |
| **Queue & Retry** | Queue request, retry with exponential backoff | Execute when primary recovers |
| **Degraded Mode** | Return best-effort result with quality warning | Resume full capability on recovery |
| **Cache Hit** | Return cached result if available and fresh | Switch back immediately |
| **Fail Open** | Allow request but return "unavailable" with diagnostic | N/A |
| **Manual Escalation** | Route to Operations-Agent for manual handling | Ops reviews and decides |

---

## Circuit Breaker States

```
                    ┌─────────────┐
                    │   CLOSED    │ ← Normal operation
                    │  (healthy)  │
                    └──────┬──────┘
                           │ Failure threshold exceeded
                           ▼
                    ┌─────────────┐
                    │    OPEN     │ ← Rejecting requests
                    │  (failing)  │
                    └──────┬──────┘
                           │ Cooldown timer expires
                           ▼
                    ┌─────────────┐
                    │  HALF-OPEN  │ ← Testing recovery
                    │  (probing)  │
                    └──────┬──────┘
                     ┌─────┴─────┐
                     │           │
                  Success      Failure
                     │           │
                     ▼           ▼
              ┌──────────┐ ┌──────────┐
              │  CLOSED  │ │   OPEN   │
              └──────────┘ └──────────┘
```

---

## Fallback Tool Mapping

| Primary Tool | Fallback(s) | Degraded Behavior |
|---|---|---|
| WebSearch | Cached results, WebFetch | Stale results (≤24h) |
| WebFetch | Cached page, Archive.org | May be outdated |
| SendGrid (email) | SES (email) | Different deliverability |
| HubSpot API | Local cache | Stale CRM data |
| OpenAI API | Local model | Lower quality output |
| Browser Automation | Manual SOP | Manual intervention required |
| Data Sync Engine | Queued sync | Eventual consistency delay |

---

## Governance

1. **Redundancy** — Every critical tool has at least one fallback. No single point of failure.
2. **Failure Transparency** — All failures are returned to the caller: error type, cause, remediation hint.
3. **Circuit Breaker Hygiene** — Breakers stay open minimum 30 seconds. Premature closing risks repeated failure.
4. **Queue Bounds** — Failover queues are bounded. Overflow triggers manual escalation, not unbounded queuing.
5. **Recovery Probes** — Recovery probes run every 15 seconds during open breaker state.
6. **Failure Logging** — Every failure is logged with full context: tool, input, error, stack trace, fallback used.
7. **Failure Budget** — Each integration has a monthly failure budget (target: 99.9% uptime). Breaches trigger review.
8. **Manual Override** — Operations-Agent can manually trip or reset any circuit breaker.
