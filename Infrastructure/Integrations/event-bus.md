# 🔗 Integrations — Event Bus

## Purpose

The **Event Bus** is the central pub/sub messaging system — enabling asynchronous, decoupled communication between all systems, agents, and infrastructure components through typed event channels.

---

## Event Bus Architecture

```
                    ┌─────────────────────────────────────┐
│              EVENT BUS                   │
│                                      │
│  ┌──────────────────────────────┐   │
│  │     Topics / Channels        │   │
│  │  system.state_changed        │   │
│  │  task.completed              │   │
│  │  agent.action                │   │
│  │  alert.triggered             │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Pub    │    │   Sub      │     │
│  │ Engine  │    │  Manager   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Event Router            │    │
│  │  (filter, transform, route)│    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Event Topics

| Topic | Publisher | Subscribers | Event Examples |
|---|---|---|---|
| **system.state_changed** | All systems | Monitoring, Dashboard | system started, degraded, recovered |
| **task.completed** | Runtime | All agents, Operations | task finished, task failed |
| **agent.action** | All agents | Integration, Audit | research completed, content published |
| **data.synced** | Integration | All systems, Knowledge | lead synced, deal updated |
| **alert.triggered** | Monitoring | Operations, Automation | error threshold exceeded |
| **deployment.status** | Deployments | Monitoring, Dashboard | deploy started, deploy succeeded |
| **security.event** | Security | Operations, Monitoring | access denied, threat detected |
| **knowledge.updated** | Knowledge | All agents | new observation, entity updated |

---

## Event Schema

```json
{
  "id": "evt_20250609_001",
  "type": "system.state_changed",
  "version": "1.0",
  "timestamp": "2025-06-09T14:30:00Z",
  "source": {
    "system": "analytics",
    "component": "pipeline",
    "instance": "prod-01"
  },
  "payload": {
    "previous_state": "degraded",
    "current_state": "healthy",
    "duration_degraded": 185
  },
  "metadata": {
    "correlation_id": "corr_abc123",
    "priority": "high",
    "ttl": 3600
  }
}
```

---

## Subscription Model

| Subscription Type | Delivery | Retry | Best For |
|---|---|---|---|
| **Queue** | At-least-once, async | 3 retries + DLQ | Reliable processing |
| **Topic** | Fan-out to all subs | Per-subscriber retry | Broadcast events |
| **Direct** | Point-to-point, sync | Immediate retry | Command patterns |
| **Pattern** | Wildcard topic match | Per-match retry | Flexible subscriptions |

---

## Event Delivery Guarantees

| Guarantee | Behavior | Use Case |
|---|---|---|
| **At-Least-Once** | Event delivered at least once | Standard operations |
| **At-Most-Once** | Event delivered at most once | Telemetry, metrics |
| **Exactly-Once** | Event delivered exactly once | Financial transactions |
| **Ordered** | Events delivered in published order | State change sequences |
| **Prioritized** | High-priority events delivered first | Alerts, critical events |

---

## Event Filtering

```
Subscribers can filter:
├─ By topic: subscribe to specific topics
├─ By source: only events from specific systems
├─ By priority: only events above threshold
└─ By content: events matching payload conditions

Filter examples:
├─ "system.state_changed AND source.system IN [analytics, sales]"
├─ "alert.triggered AND payload.severity IN [critical, high]"
└─ "data.synced AND payload.target = 'hubspot'"
```

---

## Governance

1. **Schema Enforcement** — All events conform to registered schemas. No schema-less events.
2. **Topic Registration** — Topics must be registered before publishing. No ad-hoc topics.
3. **Idempotent Handlers** — Event handlers are idempotent. Duplicate events do not cause duplicate effects.
4. **Bounded Delivery** — Events have TTL. Expired events are dropped without processing.
5. **Event Retention** — Events retained for 7 days for replay and debugging.
6. **Backpressure** — Slow subscribers receive backpressure. Events queue per subscriber (max 1,000).
7. **Dead Letter** — Undeliverable events (after 3 retries) go to dead letter topic.
8. **Event Audit** — Every event is logged: publish, delivery, acknowledgement, failure.
