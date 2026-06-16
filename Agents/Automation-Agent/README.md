# Automation-Agent

> **Purpose:** Design, implement, and maintain automated workflows and system integrations across all business units.
> **Owner:** Architecture
> **Domain:** Workflow automation, integration maintenance, system health
> **Framework:** None (markdown-based)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Automation requirement | Text | Description of the process to automate |
| System description | Text | Current system state and constraints |
| Tools available | List | Available MCP servers and APIs |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Automation designs | Markdown | Detailed automation architecture plans |
| Integration specs | Markdown | API and system integration specifications |
| Health reports | Markdown | System health and monitoring reports |

## Quick Start

```bash
# No executable agent.py - this agent operates through Claude Code context
# See workflows/ for standard operating procedures
```

## Dependencies

- **MCP Servers:** GitHub, Playwright, Firecrawl
- **ECC Skills:** agent-harness-construction, continuous-agent-loop, dynamic-workflow-mode, canary-watch

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Operations-Agent** | Receives automation requirements from ops audits |
| **Content-Agent** | Automates content publishing workflows |
| **Research-Agent** | Automates research data collection pipelines |
