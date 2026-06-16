# 🔌 APIs — Rate Limiter

## Purpose

The **Rate Limiter** ensures the Business-OS never exceeds the rate limits of any external API — tracking usage, throttling requests, managing burst capacity, and preventing service degradation.

---

## Rate Limit Architecture

```
                    ┌─────────────────────────────────────┐
│           RATE LIMIT CONTROLLER       │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Token Bucket Store        │   │
│  │  (per-API, per-key)         │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Rate   │    │  Throttle  │     │
│  │  Check  │    │  Queue     │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Limit Monitoring        │    │
│  │  (usage, headroom, trends) │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## API Rate Limits

| API | Limit | Window | Burst | Headroom Target |
|---|---|---|---|---|
| **SendGrid** | 100/s | per second | 200 | 90% utilization |
| **SES** | 14/s | per second | 50 | 85% utilization |
| **HubSpot** | 100/10s | per 10 seconds | 150 | 85% utilization |
| **Salesforce** | 100/60s | per minute | 200 | 80% utilization |
| **OpenAI** | 3,000/min | per minute | 5,000 | 80% utilization |
| **GitHub** | 5,000/hour | per hour | 10,000 | 85% utilization |
| **Slack** | 1/s | per second | 50 | 90% utilization |
| **Clearbit** | 200/hour | per hour | 400 | 80% utilization |
| **LinkedIn** | 100/day | per day | — | 75% utilization |
| **Stripe** | 100/s | per second | 500 | 90% utilization |

---

## Throttle Strategies

| Strategy | Behavior | Best For |
|---|---|---|
| **Wait & Retry** | Hold request, execute when slot available | Low-latency tolerant |
| **Queue & Batch** | Queue requests, send in batch | Non-urgent operations |
| **Degrade Quality** | Reduce request frequency/volume | Streaming data |
| **Skip & Log** | Skip non-critical requests, log for later | Optional operations |
| **Circuit Break** | Stop all requests until cooldown | Error-rate triggered |

---

## Token Bucket Algorithm

```
For each API:
  tokens = MAX_TOKENS (refill capacity)
  last_refill = timestamp
  rate = TOKENS_PER_SECOND

On each request:
  now = current_timestamp
  elapsed = now - last_refill
  tokens = min(MAX_TOKENS, tokens + elapsed * rate)
  last_refill = now

  if tokens >= 1:
    tokens -= 1
    allow request
  else:
    throttle request
```

---

## Rate Limit Monitoring

| Metric | Alert Threshold | Action |
|---|---|---|
| **Utilization > 80%** | Warning | Review capacity needs |
| **Utilization > 90%** | Critical | Increase limit or reduce usage |
| **Throttle Rate > 5%** | Warning | Review request patterns |
| **Rate Limit Hit** | Alert | Log, backoff, avoid retry storm |
| **Burst Usage > 50%** | Info | Note peak traffic patterns |

---

## Governance

1. **Hard Cap at 90%** — No API usage exceeds 90% of documented rate limit. Safety buffer always maintained.
2. **Per-Key Rate Limiting** — Each credential has independent rate tracking. No cross-credential interference.
3. **Burst Protection** — Bursts are limited to 5 seconds at full rate, then throttled to 60% of limit.
4. **Backoff Compliance** — When rate-limited by provider, backoff time is doubled as safety measure.
5. **Rate Limit Discovery** — Rate limits auto-discovered via API headers where possible. Static config otherwise.
6. **Throttle Transparency** — Throttled requests return estimated wait time to caller.
7. **Headroom Monitoring** — Rate limit headroom is monitored. Persistent low headroom triggers capacity review.
8. **Graceful Saturation** — When all rate limit capacity is saturated, requests queue with bounded depth.
