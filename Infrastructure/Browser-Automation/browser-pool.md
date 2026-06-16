# 🌐 Browser-Automation — Browser Pool

## Purpose

The **Browser Pool** manages a pool of headless browser instances — handling lifecycle, concurrency, resource allocation, and health monitoring for all browser-based operations.

---

## Pool Architecture

```
                    ┌─────────────────────────────────────┐
│             BROWSER POOL MANAGER       │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Browser Instances         │   │
│  │  ┌────┐ ┌────┐ ┌────┐     │   │
│  │  │ B1 │ │ B2 │ │ B3 │ ... │   │
│  │  └──┬─┘ └──┬─┘ └──┬─┘     │   │
│  │     │      │      │        │   │
│  │  ┌──▼──────▼──────▼──┐    │   │
│  │  │  Instance Pool    │    │   │
│  │  └───────────────────┘    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Health │    │  Resource  │     │
│  │  Check  │    │  Manager   │     │
│  └─────────┘    └────────────┘     │
└─────────────────────────────────────┘
```

---

## Pool Configuration

| Parameter | Default | Min | Max | Scaling |
|---|---|---|---|---|
| **Browser Instances** | 5 | 2 | 20 | Auto (queue-based) |
| **Concurrent Pages** | 3 per instance | 1 | 5 | Per-instance |
| **Instance Memory** | 512MB | 256MB | 1GB | Static |
| **Session Duration** | 30 min | 5 min | 2 hours | Per-task |
| **Idle Timeout** | 5 min | 1 min | 30 min | Per-instance |

---

## Browser Instance Lifecycle

```
LAUNCH → WARM → IDLE → ASSIGNED → IN_USE → RELEASED → IDLE
                       │                            │
                       │                            └→ RECYCLED → LAUNCH
                       │
                       └→ UNHEALTHY → TERMINATED → LAUNCH
```

| Stage | Description |
|---|---|
| **LAUNCH** | Starting browser process, allocating resources |
| **WARM** | Browser ready, pre-warmed with blank page |
| **IDLE** | Available for assignment |
| **ASSIGNED** | Reserved for a specific task |
| **IN_USE** | Executing browser task |
| **RELEASED** | Task complete, ready for cleanup |
| **RECYCLED** | Being cleaned (cookies cleared, memory freed) |
| **UNHEALTHY** | Memory leak, crash, or unresponsive |
| **TERMINATED** | Process killed |

---

## Resource Management

| Resource | Per Instance | Pool Total | Alert Threshold |
|---|---|---|---|
| **CPU** | 1 core | 20 cores | > 80% pool-wide |
| **Memory** | 512 MB | 10 GB | > 85% pool-wide |
| **Network** | 10 Mbps | 200 Mbps | > 70% utilization |
| **Disk (cache)** | 100 MB | 2 GB | > 80% used |
| **File Descriptors** | 50 | 1,000 | > 80% used |

---

## Instance Allocation

```
Task arrives:
1. Check pool for available instance
2. If available:
   ├─ Assign to task
   ├─ Navigate to target URL
   └─ Execute workflow
3. If not available:
   ├─ Check if scale-up allowed
   ├─ If yes: launch new instance (up to max)
   └─ If no: queue task (max wait: 5 min)

Instance release:
1. Task completes → mark as RELEASED
2. Clean session data (cookies, cache, local storage)
3. Return to IDLE pool
```

---

## Health Check Protocol

| Check | Interval | Failure Threshold | Action |
|---|---|---|---|
| **Browser Process** | 5s | Process not found | Restart instance |
| **Page Load** | 10s | Takes > 30s | Terminate, recreate |
| **Memory Leak** | 30s | > 800MB | Recycle instance |
| **JS Console Errors** | Per-page | > 10 errors | Flag for review |
| **Crash Count** | Per-instance | > 3 crashes | Remove from pool |

---

## Governance

1. **Pool Isolation** — Each browser instance runs in isolation. No cross-task state leakage.
2. **Clean Sessions** — Instances are fully cleaned between tasks: cookies, cache, localStorage, service workers.
3. **No Zombie Instances** — Browser processes are monitored. Zombie processes are killed within 30 seconds.
4. **Graceful Scale-Down** — Idle instances are released after 5 minutes, not immediately.
5. **Pool Drain** — On system shutdown, in-progress tasks complete before pool drains.
6. **Anti-Detection Freshness** — Each new instance gets fresh fingerprints. No reused fingerprints.
7. **Resource Limits** — Hard limits prevent any instance from consuming excessive resources.
8. **Pool Monitoring** — Pool metrics: active, idle, launching, terminating, queue depth, avg acquisition time.
