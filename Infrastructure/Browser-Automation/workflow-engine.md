# 🌐 Browser-Automation — Workflow Engine

## Purpose

The **Workflow Engine** orchestrates multi-step browser workflows — defining navigation paths, interactions, data extraction, and error recovery for complex browser automation tasks.

---

## Workflow Architecture

```
                    ┌─────────────────────────────────────┐
│          WORKFLOW ENGINE              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Workflow Definitions      │   │
│  │  (YAML/JSON step sequences) │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Step   │    │  Selector  │     │
│  │ Executor│    │   Engine   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Wait & Retry Engine    │    │
│  │  (element wait, timeout)  │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Workflow Definition

```yaml
name: "competitor-price-monitoring"
version: "1.0.0"
description: "Extract pricing data from competitor website"

steps:
  - id: navigate
    action: navigate
    url: "https://competitor.com/pricing"
    wait_until: "networkidle"
    timeout: 30000

  - id: accept_cookies
    action: click
    selector: "#cookie-accept"
    optional: true
    wait_after: 1000

  - id: extract_pricing
    action: extract
    selector: ".pricing-table"
    extract:
      - plan: ".plan-name"
      - price: ".plan-price"
      - features: ".feature-list li"
    multiple: true

  - id: screenshot
    action: screenshot
    output: "competitor-pricing-{date}.png"
    full_page: true
```

---

## Step Types

| Step Type | Description | Parameters |
|---|---|---|
| **navigate** | Go to URL | url, wait_until, timeout, referrer |
| **click** | Click element | selector, wait_after, offset |
| **type** | Type text into field | selector, text, delay, clear_first |
| **select** | Select option | selector, value, index |
| **extract** | Extract data | selector, extract config, multiple |
| **wait** | Wait for condition | selector, timeout, state |
| **scroll** | Scroll page | direction, amount, selector |
| **screenshot** | Take screenshot | output, full_page, selector |
| **evaluate** | Run JS in page | code, args |
| **download** | Download file | selector, output_dir |
| **assert** | Assert condition | selector, expected, timeout |

---

## Wait Strategies

| Strategy | Description | Max Wait |
|---|---|---|
| **domcontentloaded** | HTML parsed | 10s |
| **load** | Full page load | 30s |
| **networkidle** | No network for 500ms | 30s |
| **element_visible** | Element visible on page | 15s per element |
| **element_present** | Element in DOM | 15s per element |
| **custom_timeout** | Hard wait (ms) | 60s max |

---

## Error Recovery

| Error | Recovery Strategy | Max Retries |
|---|---|---|
| Element not found | Wait longer, try alternate selector | 3 |
| Navigation timeout | Retry with longer timeout | 2 |
| Page crash | Restart browser, retry workflow | 2 |
| Captcha detected | Rotate proxy, retry or skip | 1 |
| Rate limited | Wait with exponential backoff | 3 |
| Auth required | Refresh session, retry | 2 |

---

## Workflow Composition

```
Workflows can compose:
├─ Sequential: WF_A → WF_B → WF_C
├─ Parallel: WF_A + WF_B (simultaneous)
├─ Conditional: IF condition THEN WF_A ELSE WF_B
├─ Loop: REPEAT WF_A UNTIL condition
└─ Sub-workflow: WF_A calls WF_B as a step

Composition Rules:
├─ Sub-workflows share the same browser session
├─ Sub-workflow errors propagate to parent
├─ Max composition depth: 3 levels
└─ Loop max iterations: 10
```

---

## Governance

1. **Workflow Validation** — Every workflow definition is validated before execution. No invalid workflows.
2. **Selector Robustness** — Primary selectors must have fallback selectors. No single-selector dependency.
3. **Timeout Enforcement** — Every step has a timeout. No infinite waits.
4. **Idempotent Workflows** — Workflows should be idempotent where possible. Running twice = same result.
5. **Screenshots on Failure** — Failed workflows preserve screenshots for debugging.
6. **Workflow Versioning** — Workflows are versioned. Breaking changes require new version.
7. **Resource Cleanup** — Workflows clean up after themselves: close tabs, clear data, release memory.
8. **Workflow Metrics** — Every workflow emits: steps executed, duration, success/failure, data extracted.
