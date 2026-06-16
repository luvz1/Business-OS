# Operations-Agent

> **Purpose:** Manage business operations, optimize workflows, track resources, and ensure compliance across all business units.
> **Owner:** Architecture
> **Domain:** Business operations, workflow management, process optimization
> **Framework:** None (markdown-based)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Process description | Text | Current workflow or process to analyze |
| Metrics | JSON | Performance data and KPIs |
| Resources | List | Available tools, personnel, budget |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Process audits | Markdown | Workflow analysis and optimization plans |
| Resource reports | Markdown | Resource allocation and utilization |
| Compliance docs | Markdown | Policy and regulatory compliance reports |

## Quick Start

```bash
# No executable agent.py - see workflows/ for standard operating procedures
```

## Dependencies

- **MCP Servers:** GitHub, WebSearch
- **ECC Skills:** automation-audit-ops, benchmark

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Automation-Agent** | Sends processes to be automated |
| **Finance-Agent** | Coordinates on budget and resource planning |
| **Analytics-Agent** | Receives operational analytics and metrics |
