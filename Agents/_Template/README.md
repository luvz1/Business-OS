# _Template — Agent Blueprint

> **Purpose:** Standardized template for creating new Business-OS agents.
> **Owner:** Repository Architecture

---

## Overview

This template defines the required structure for every agent in Business-OS. When creating a new agent, copy this directory to `Agents/<AgentName>/` and fill in each file.

---

## Template Structure

```
Agents/<AgentName>/
├── README.md          — Purpose, inputs, outputs, owner
├── config.json        — Runtime settings, dependencies, MCP requirements
├── role.md            — Agent identity, mission, domain boundaries
├── goals.md           — Objectives, KPIs, success criteria
├── memory.md          — Persistent context store (append-only log)
├── tools.md           — Available tools, APIs, MCP server references
├── workflows.md       — Standard operating workflows
├── workflows/         — Executable workflow scripts (Claude Code Workflow format)
│   ├── ── starter.md  — Starter/example workflow
│   └── *.md           — Additional workflow definitions
├── skills/            — Modular skill definitions (references to Skills/ or inline)
│   └── .gitkeep
├── tests/             — Agent-specific validation and tests
│   └── .gitkeep
└── agent.py           — (Optional) Executable agent code
```

---

## Required Files

| File | Required | Content |
|------|----------|---------|
| `README.md` | ✅ | Purpose, inputs, outputs, owner, quick-start |
| `config.json` | ✅ | Runtime configuration, dependencies, env vars |
| `role.md` | ✅ | Agent identity, mission, domain boundaries |
| `goals.md` | ✅ | Objectives, KPIs, success criteria |
| `memory.md` | ✅ | Append-only persistent context log |
| `tools.md` | ✅ | Available tools, APIs, MCP servers |
| `workflows.md` | ✅ | Standard operating workflows |
| `workflows/` | ✅ | Directory for executable workflow scripts |
| `skills/` | ✅ | Directory for modular skill definitions |
| `tests/` | 📋 | Directory for tests (mandatory for code agents) |

---

## Config Schema

Every `config.json` MUST follow this schema:

```json
{
  "agent": {
    "name": "Agent-Name",
    "version": "1.0.0",
    "domain": "What business domain this agent operates in",
    "owner": "Who owns this agent"
  },
  "runtime": {
    "framework": "pydanticai | crewai | langgraph | openai-agents | none",
    "python_version": "3.11+",
    "entry_point": "agent.py",
    "env_required": ["API_KEY_NAME"],
    "env_optional": ["OPTIONAL_KEY"]
  },
  "dependencies": {
    "python": ["package>=version"],
    "mcp_servers": ["server-name"],
    "system": ["any-system-dependency"]
  },
  "workflows": [
    {
      "name": "workflow-name",
      "file": "workflows/workflow-name.md",
      "trigger": "manual | scheduled | event",
      "schedule": "cron-expression-or-null"
    }
  ],
  "skills": [
    {
      "name": "skill-name",
      "source": "Skills/reference | inline | ecc",
      "description": "What this skill does"
    }
  ],
  "inputs": {
    "primary": "Primary input source (e.g., task queue, research findings)",
    "secondary": ["Other input sources"]
  },
  "outputs": {
    "primary": "Primary output destination",
    "formats": ["markdown", "json", "csv"]
  }
}
```

---

## File Creation Checklist

When scaffolding a new agent:

- [ ] Copy `_Template/` to `Agents/<AgentName>/`
- [ ] Fill `README.md` with agent-specific content
- [ ] Fill `config.json` with agent-specific configuration
- [ ] Fill `role.md` with agent identity, mission, and boundaries
- [ ] Fill `goals.md` with measurable objectives and KPIs
- [ ] Fill `memory.md` with initial context
- [ ] Fill `tools.md` with available tooling
- [ ] Fill `workflows.md` with standard operating procedures
- [ ] Create at least one workflow in `workflows/`
- [ ] Register agent in `Agents/AGENTS.md`
- [ ] Register in `Stack/Installed-Agents.md`
- [ ] Add to `Dashboard/active-agents.md`
- [ ] Add relevant skills to `skills/`
- [ ] Run validation: `python Scripts/validate_agents.py`
