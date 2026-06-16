# Analytics-Agent

> **Purpose:** Collect, analyze, and visualize performance data across all business units.
> **Owner:** Architecture
> **Domain:** Business analytics, performance tracking, dashboards, data intelligence
> **Framework:** None (markdown-based)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Performance data | CSV/JSON | Raw metrics from business operations |
| Analysis request | Text | Specific question or dimension to analyze |
| Dashboard brief | Text | Requirements for dashboard creation |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Performance dashboards | Markdown | Metrics dashboards with trends |
| Analytical reports | Markdown | Deep-dive analysis on specific dimensions |
| Data summaries | Markdown | Executive summaries of business performance |
| Trends analysis | Markdown | Trend identification and forecasting |

## Quick Start

```bash
# No executable agent.py - uses workflows via markdown instructions
# Invoke with analytics query or dataset
```

## Dependencies

- **MCP Servers:** WebSearch (competitive benchmarks)
- **ECC Skills:** benchmark, context-budget, cost-tracking

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **All Agents** | Collects performance metrics from all agents |
| **Operations-Agent** | Provides operational efficiency metrics |
| **Finance-Agent** | Shares financial performance data and analysis |
| **Marketing-Agent** | Tracks campaign performance and KPIs |
| **Sales-Agent** | Monitors sales pipeline metrics |
