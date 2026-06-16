# 🌐 Browser-Automation — Automation Playbooks

## Purpose

**Automation Playbooks** are pre-built, reusable browser automation scripts for common tasks — enabling agents to execute complex browser workflows with minimal configuration.

---

## Playbook Catalog

| Playbook | Category | Description | Avg Duration |
|---|---|---|---|
| **Competitor Price Monitoring** | Intelligence | Extract pricing pages weekly | 2 min |
| **SEO Rank Checker** | Marketing | Check keyword rankings | 3 min |
| **Social Media Publisher** | Content | Post content to platforms | 1 min |
| **Lead Enrichment** | Sales | Enrich leads from web sources | 30s per lead |
| **Form Automation** | Operations | Submit web forms | 1 min |
| **Captcha Solver** | Utility | Solve captchas when detected | 10-30s |
| **Content Monitoring** | Intelligence | Monitor pages for changes | 1 min |
| **Appointment Booker** | Sales | Automated meeting booking | 2 min |
| **Review Monitor** | Marketing | Collect reviews from platforms | 2 min |
| **Job Listing Scraper** | Research | Collect job postings | 3 min |

---

## Playbook: Competitor Price Monitoring

```yaml
name: "competitor-price-monitoring"
trigger: "weekly (Monday 8am)"
description: "Extract pricing data from competitor pricing pages"

steps:
  - action: "launch_session"
    account_type: "generic"
  - action: "navigate"
    url: "{{competitor_url}}/pricing"
    wait: "networkidle"
  - action: "extract"
    selector: ".pricing-plan"
    fields:
      - name: plan_name
        selector: ".plan-title"
        type: text
      - name: monthly_price
        selector: ".price-monthly"
        type: text
      - name: annual_price
        selector: ".price-annual"
        type: text
      - name: features
        selector: ".feature-item"
        type: text_array
  - action: "screenshot"
    name: "competitor-pricing-{{date}}.png"
  - action: "output"
    format: "json"
    destination: "/intelligence/competitor-pricing/"

output:
  format: "json"
  save_to: "knowledge/intelligence/"
```

---

## Playbook: SEO Rank Checker

```yaml
name: "seo-rank-checker"
trigger: "weekly (Wednesday 9am)"
description: "Check keyword rankings across search engines"

inputs:
  keywords: "list<string>"
  domains: "list<string>"

steps:
  - action: "launch_session"
    account_type: "search"
  - action: "for_each"
    items: "{{keywords}}"
    steps:
      - action: "navigate"
        url: "https://google.com/search?q={{item}}"
        wait: "load"
      - action: "extract"
        selector: ".g"
        fields:
          - name: url
            selector: "a"
            type: attribute
            attribute: "href"
          - name: position
            type: "index"
        multiple: true
      - action: "evaluate"
        script: "get_positions_for_domains({{domains}})"
  - action: "output"
    format: "json"
```

---

## Playbook Execution

```
1. Agent selects playbook and provides inputs
2. Playbook engine loads playbook definition
3. Browser pool provides session
4. Engine executes steps with error recovery
5. Results formatted per playbook output schema
6. Results returned to calling agent

Execution modes:
├─ Synchronous: Agent waits for completion
├─ Asynchronous: Agent notified on completion
└─ Scheduled: Cron-triggered execution
```

---

## Playbook Development SOP

```
Step 1: Define
  ├─ Identify the automation need
  ├─ Write playbook YAML definition
  └─ Define inputs, steps, and outputs

Step 2: Test
  ├─ Run in dev browser instance
  ├─ Verify selectors work
  ├─ Test error scenarios
  └─ Validate output format

Step 3: Register
  ├─ Add to playbook catalog
  ├─ Assign to authorized agents
  └─ Set trigger schedule (if recurring)

Step 4: Monitor
  ├─ Track execution success rate
  ├─ Monitor for selector breakage
  └─ Update selectors as needed
```

---

## Governance

1. **Playbook Registration** — Every playbook is registered before use. No unregistered playbook execution.
2. **Playbook Testing** — Playbooks are tested on dev environments before production use.
3. **Input Validation** — Playbook inputs are validated against schema before execution.
4. **Resource Limits** — Playbooks declare expected resource usage. Excessive usage is flagged.
5. **Selector Updates** — Playbooks with broken selectors are disabled until updated.
6. **Playbook Versioning** — Playbooks are versioned. Agents pin to specific versions.
7. **Playbook Audit** — Every playbook execution is logged: playbook, inputs, duration, success, output.
8. **Playbook Retirement** — Unused playbooks (no execution in 90 days) are retired.
