# 🚀 Deployments — Feature Flags

## Purpose

**Feature Flags** provide runtime control over feature availability — enabling canary releases, A/B testing, gradual rollouts, instant kill switches, and environment-specific feature toggles without code deployment.

---

## Feature Flag Architecture

```
                    ┌─────────────────────────────────────┐
│           FEATURE FLAGS                │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Flag Definitions          │   │
│  │  (key, type, targeting)     │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Flag   │    │  Targeting │     │
│  │  Store  │    │  Engine    │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Evaluation Context      │    │
│  │  (user, environment,      │    │
│  │   percentage, cohort)     │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Flag Types

| Type | Description | Lifecycle | Example |
|---|---|---|---|
| **Release** | Gradual feature rollout | Short-lived (weeks) | New UI, new endpoint |
| **Experiment** | A/B test variant | Medium-lived (months) | Button color, copy text |
| **Permission** | Role-based access | Long-lived (forever) | Admin-only features |
| **Kill Switch** | Emergency feature disable | Permanent | Feature removal capability |
| **Operational** | System behavior control | Permanent | Max retries, timeout config |

---

## Flag Definitions

| Flag Key | Type | Default | Override | Description |
|---|---|---|---|---|
| **new-lead-scoring** | Release | off | Staging: on, Prod: 10% | New scoring algorithm |
| **dark-mode** | Experiment | off | User cohorts: 50% | Dark mode UI |
| **export-csv** | Permission | off | Admin: on, User: off | CSV export feature |
| **bulk-email-kill** | Kill Switch | on | Global override | Emergency email stop |
| **max-concurrent-jobs** | Operational | 5 | Per environment | Jobs concurrency limit |

---

## Targeting Rules

| Rule Type | Description | Example |
|---|---|---|
| **Percentage** | Percentage of traffic | 10% → 25% → 50% → 100% |
| **User ID** | Specific users | Enable for user_123, user_456 |
| **Cohort** | User segments | Enable for beta users |
| **Environment** | Per environment | On in staging, off in prod |
| **Geo** | Geographic region | Enable in US only |
| **Device** | Device type | Enable for desktop only |

---

## Flag Lifecycle

```
Created → Active → Graduating → Permanent/Removed

├─ Created: Flag defined in flag store, default off
├─ Active: Flag in use for rollout or experiment
├─ Graduating: Rollout complete, flag becoming default-on
└─ Removed: Code stabilized, flag reference removed

Flag cleanup:
├─ Release flags: Remove within 2 weeks of full rollout
├─ Experiment flags: Remove within 2 weeks of decision
├─ Permission flags: Permanent, review annually
├─ Kill switches: Permanent, test quarterly
└─ Operational flags: Permanent, review quarterly
```

---

## Evaluation Flow

```
1. Code calls: isEnabled("new-lead-scoring", context)
2. Flag store returns flag definition
3. Targeting engine evaluates:
   ├─ Check user segment
   ├─ Check environment override
   ├─ Check percentage rollout
   └─ Check kill switch
4. Return: true (enabled) or false (disabled)
5. Cache result: 30-second TTL
```

---

## Governance

1. **No Hard-Coded Flags** — All feature flags are stored in the flag store. No inline boolean constants.
2. **Flag Naming Convention** — Flags follow kebab-case naming. Grouped by domain/module.
3. **Default Off for New Flags** — New flags default to off. No accidental feature exposure.
4. **Kill Switch Priority** — Kill switches override all other flag rules. Highest priority.
5. **Flag Cleanup Schedule** — Release flags are removed within 2 weeks of full rollout.
6. **Flag Audit** — Every flag evaluation and change is logged: flag key, context, result, timestamp.
7. **Flag Ownership** — Every flag has an owner. Owner is responsible for lifecycle management.
8. **Flag Performance** — Flag evaluations are cached (30s TTL). Sub-millisecond evaluation overhead.
