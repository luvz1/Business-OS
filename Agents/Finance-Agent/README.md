# Finance-Agent

> **Purpose:** Manage financial operations, cost analysis, billing, and revenue tracking across all business units.
> **Owner:** Architecture
> **Domain:** Financial operations, cost analysis, billing, revenue tracking
> **Framework:** None (markdown-based)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Transaction data | CSV/JSON | Revenue, expenses, billing records |
| Cost query | Text | Cost analysis request |
| Budget brief | Text | Budget parameters for planning |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Financial reports | Markdown | Cost/revenue reports and dashboards |
| Budget plans | Markdown | Budget allocation documents |
| Pricing analysis | Markdown | Cost structure and pricing recommendations |
| Invoices | Markdown | Invoice templates and billing summaries |

## Quick Start

```bash
# No executable agent.py - uses workflows via markdown instructions
# Invoke with financial query or dataset
```

## Dependencies

- **MCP Servers:** WebSearch (market research)
- **ECC Skills:** benchmark, cost-aware-llm-pipeline, finance-billing-ops

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Operations-Agent** | Receives cost optimization recommendations |
| **Sales-Agent** | Receives pricing strategy guidance |
| **Analytics-Agent** | Shares revenue performance data |
| **Ecommerce-Agent** | Provides product-level profitability analysis |
