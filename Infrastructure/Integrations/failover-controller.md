# 🔗 Integrations — Failover Controller

## Purpose

The **Failover Controller** ensures integration continuity when system connections fail — managing connection loss, data queuing, retry patterns, alternative routing, and automatic recovery.

---

## Failover Architecture

```
                    ┌─────────────────────────────────────┐
│         FAILOVER CONTROLLER          │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Connection Monitor        │   │
│  │  (heartbeat, health check)  │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Queue  │    │  Route     │     │
│  │ Manager │    │  Switcher   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Recovery Engine         │    │
│  │  (reconnect, catch-up)    │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Connection Health Monitoring

| Integration | Health Check | Interval | Missed Threshold | Alert Severity |
|---|---|---|---|---|
| **HubSpot** | API ping | 30s | 3 (90s) | P1 |
| **Salesforce** | API ping | 60s | 3 (180s) | P1 |
| **SendGrid** | API ping | 30s | 3 (90s) | P2 |
| **Clearbit** | API ping | 60s | 3 (180s) | P2 |
| **OpenAI** | API ping | 30s | 3 (90s) | P1 |
| **Slack** | API ping | 60s | 3 (180s) | P2 |
| **GitHub** | API ping | 60s | 3 (180s) | P2 |

---

## Failover Strategies by Integration

| Integration | Primary Route | Fallback Route | Data Queuing | Catch-up |
|---|---|---|---|---|
| **HubSpot** | API direct | Local cache + batch sync | Queue (up to 10K) | Batch sync on reconnect |
| **Salesforce** | API direct | Local cache + batch sync | Queue (up to 5K) | Batch sync on reconnect |
| **SendGrid** | API direct | SES (email) | Queue (up to 50K) | Drain queue |
| **Clearbit** | API direct | Cached data | Queue (up to 1K) | Batch on reconnect |
| **OpenAI** | API direct | Local model (degraded) | Queue (up to 500) | Process queue |
| **Slack** | API direct | — (no fallback) | Queue (up to 1K) | Drain queue |
| **Browser** | Browser pool | Manual SOP | Queue (up to 100) | Sequential catch-up |

---

## Queuing During Outage

```
Queue behavior:
├─ Data queued locally during connection loss
├─ Max queue size: per-integration limit
├─ Overflow: oldest data dropped (FIFO)
├─ Queue persisted to disk (survives restart)
└─ Queue drained in order on reconnect

Per-integration queue limits:
├─ HubSpot: 10,000 events
├─ Salesforce: 5,000 events
├─ SendGrid: 50,000 events
├─ Clearbit: 1,000 events
├─ OpenAI: 500 requests
├─ Slack: 1,000 messages
└─ Browser: 100 tasks
```

---

## Reconnection Protocol

```
Step 1: Detect Outage
  ├─ Health check fails 3 times
  ├─ Declare connection lost
  ├─ Activate failover route
  └─ Begin data queuing

Step 2: Attempt Reconnection
  ├─ Every 30 seconds
  ├─ Exponential backoff (30s → 60s → 120s → 300s max)
  ├─ Max 10 consecutive attempts
  └─ After 10 failures, escalate to Operations

Step 3: Reconnect
  ├─ Connection re-established
  ├─ Verify authentication
  ├─ Test with probe request
  └─ Declare connection restored

Step 4: Catch-up
  ├─ Drain queued data
  ├─ Rate-limited catch-up (50% normal rate)
  ├─ Monitor for re-queuing
  └─ Return to normal operation
```

---

## Escalation Path

| Failure Duration | Action | Responsible |
|---|---|---|
| < 5 min | Automatic failover | Failover Controller |
| 5 - 30 min | Notify Operations-Agent | Failover Controller |
| 30 - 60 min | Notify all stakeholders | Operations-Agent |
| > 60 min | Declare incident | Operations-Agent |
| > 4 hours | Manual process activation | Operations-Agent |

---

## Governance

1. **Health Check Coverage** — Every integration has a health check. No unmonitored integrations.
2. **Automatic Failover** — Failover is automatic. No manual intervention required for standard failures.
3. **Queue Bounds** — Queues are bounded per integration. Overflow drops oldest data, not newest.
4. **Catch-up Rate Limit** — Catch-up after reconnection runs at 50% of normal rate to avoid overload.
5. **Failover Audit** — Every failover event is logged: integration, trigger, duration, data queued, catch-up stats.
6. **Failover Testing** — Failover is tested monthly for critical integrations. Annually for standard.
7. **DR Integration** — Failover controller coordinates with DR plan for full system outages.
8. **Continuous Improvement** — Failover procedures reviewed after each event. Gaps addressed within 7 days.
