# Business-OS — Repository Operating Document

> **Version:** 1.0.0
> **Authority:** This file is the authoritative operating document for all Claude Code interactions within Business-OS.

---

## 1. Mission

Business-OS is a multi-business operating system built on Claude Code infrastructure. Its mission is to provide a governed, repeatable, and extensible environment for building and operating digital businesses through AI-augmented workflows, agents, and automations.

This repository is not a product — it is a platform. It contains the infrastructure, knowledge, agents, skills, workflows, and systems that power multiple business entities from a single foundation.

---

## 2. Core Principles

| Principle | Directive |
|-----------|-----------|
| **Foundation First** | Infrastructure before agents. Standards before automation. Governance before scale. |
| **Separation of Concerns** | One directory, one purpose. No files belong at the root unless they are repository-level configuration. |
| **Explicit Over Implicit** | Every convention must be documented. Every standard must be written down. No tribal knowledge. |
| **Sustainable Growth** | Design for tomorrow's scale today. New directories, agents, and workflows must follow established patterns. |
| **Deterministic Governance** | Claude Code follows rules, not guesses. If it is not in CLAUDE.md, it does not exist. |

---

## 3. Repository Architecture

### 3.1 Top-Level Directory Map

```
.claude/                  # Claude Code configuration and runtime state
├── settings.json         # Permission/behavior settings
├── workflows/            # Saved workflow scripts
└── agents/               # Saved agent configurations
|
Memory/                   # Persistent Claude Code context store
├── sessions/             # Per-session memory artifacts
└── state/                # Long-lived state records
|
docs/                     # Governance and standards documentation
├── GOVERNANCE.md         # Repository governance rules
├── STANDARDS.md          # Naming, documentation, code standards
└── ARCHITECTURE.md       # Architecture decisions and system map
|
Agent-Frameworks/         # Framework experiment sandboxes (AutoGen, CrewAI, etc.)
Agents/                   # Agent role definitions (role.md, goals.md, tools.md)
Analytics/                # Performance data, dashboards, intelligence
Assets/                   # Brand assets, creatives, hooks, lead magnets, offers
Automations/              # Automation documentation and definitions
Business-Templates/       # Blueprint templates for each business type
Businesses/               # Live business entity definitions
Content/                  # Content repository and library
Dashboard/                # System health and overview dashboards
Infrastructure/           # Technical infrastructure documentation
Knowledge-Base/           # Business intelligence and reference knowledge
MCP/                      # MCP server configuration (.mcp.json) and health
Offer/                    # Offer definitions, messaging, hooks, objections
Product/                  # Product profiles and definitions
Queue/                    # Daily content and task queue
Research/                 # Market research, competitor analysis, positioning
Sales/                    # Sales-related assets and pipelines
Scripts/                  # Operational Python scripts
Skills/                   # Skill inventory and development records
Stack/                    # Technology stack registry
Systems/                  # Business system documentation
Templates/                # Reusable document templates
```

### 3.2 Purpose of Each Directory

| Directory | Ownership | Content Rule |
|-----------|-----------|--------------|
| `.claude/` | Claude Code | Auto-managed configuration only. Do not manually edit unless directed. |
| `Memory/` | Repository | Persistent context — not ephemeral chat. Core business facts belong here. |
| `Agent-Frameworks/` | Development | One subdirectory per framework experiment. Each owns its own venv. |
| `Agents/` | Architecture | Each agent has its own subdirectory with role.md, goals.md, memory.md, tools.md, workflows.md. |
| `Analytics/` | Operations | Performance data, CSV exports, JSON insights, and machine-generated reports. |
| `Assets/` | Creatives | Branding, images, creatives, hooks, lead magnets, offers, scripts. |
| `Automations/` | Operations | Automation definitions, trigger maps, integration docs, and roadmaps. |
| `Business-Templates/` | Architecture | Blueprint templates — one per business model type. |
| `Businesses/` | Operations | One subdirectory per live business entity with consistent structure. |
| `Content/` | Operations | Content library — drafts, published, archived. |
| `Dashboard/` | Operations | System health, agent status, task queues, memory status. |
| `docs/` | Governance | Governance documents only — not operational content. |
| `Infrastructure/` | Architecture | Technical infrastructure — APIs, browser automation, deployments, integrations, monitoring. |
| `Knowledge-Base/` | Research | Reference data — competitors, personas, market intelligence, playbooks. |
| `MCP/` | Configuration | MCP server registry and health reports. |
| `Offer/` | Marketing | Offer definitions, messaging frameworks, hooks, objection handling. |
| `Product/` | Product | Product profiles and definitions. |
| `Queue/` | Operations | Daily task queues with consistent structure. |
| `Research/` | Research | Market research, buyer psychology, positioning, evidence stores. |
| `Sales/` | Operations | Sales assets, pipelines, scripts, CRM data. |
| `Scripts/` | Engineering | Operational Python scripts — not agent-specific. |
| `Skills/` | Architecture | Skill inventory and gap analysis. |
| `Stack/` | Architecture | Technology stack registry — APIs, MCPs, platforms, skills, agents. |
| `Systems/` | Architecture | One subdirectory per business system with overview, metrics, workflows, automations. |
| `Templates/` | Governance | Reusable document templates for campaigns, content, offers, SOTs, SOPs. |

---

## 4. Naming Conventions

### 4.1 Directory Naming

| Case | Where | Example |
|------|-------|---------|
| **Pascal-Case** (with hyphens) | All top-level directories | `Agent-Frameworks`, `Knowledge-Base`, `Business-Templates` |
| **Pascal-Case** (with hyphens) | System/agent/business directories | `Analytics-System`, `Content-Agent`, `Affiliate-Business` |
| **kebab-case** | Sub-directories, date-prefixed queues | `buyer-research`, `day-001-2026-06-12` |
| **snake_case** | Python files, data files | `research_report.json`, `gumroad_scrape.py` |

**Rules:**
- Top-level directories MUST use Pascal-Case with hyphens (e.g., `Knowledge-Base`)
- Agent directories MUST use Pascal-Case with hyphens (e.g., `Content-Agent`)
- System directories MUST use Pascal-Case with hyphens (e.g., `Analytics-System`)
- Business directories MUST use Pascal-Case with hyphens (e.g., `Affiliate-Business`)
- Data and script files use `snake_case`
- Queue directories use `day-NNN-YYYY-MM-DD` format
- Never use spaces, curly braces, or special characters in directory names

### 4.2 File Naming

| File Type | Case | Example |
|-----------|------|---------|
| Markdown documentation | kebab-case | `content-rules.md` |
| Python scripts | snake_case | `fetch_reddit_posts.py` |
| Configuration files | dot-prefixed | `.env.example`, `.mcp.json` |
| Data files | snake_case | `post-performance.csv`, `winning-hooks.json` |

**Root-Level File Allowlist:**
Only the following files belong at the repository root:
- `CLAUDE.md` — Operating document (mandatory)
- `README.md` — Project overview (mandatory)
- `.gitignore` — Git exclusion rules (mandatory)
- `.env.example` — Environment template (optional)
- `requirements.txt` — Python dependencies (optional)
- `engine.py` — Core engine (if single-file)
- Any GitHub-specific files (`.github/` is a directory)
- Build/dependency files (`package.json`, `pyproject.toml`, etc.)
- License files (`LICENSE`)

All other Markdown documentation MUST be placed in the appropriate directory.

---

## 5. Documentation Standards

### 5.1 Mandatory Headers

Every Markdown file in Business-OS MUST begin with:

```markdown
# Title

> **Purpose:** One sentence describing what this file is for.
> **Owner:** [Role/Domain]
```

### 5.2 Agent Documentation Structure

Every agent directory (`Agents/<Agent-Name>/`) MUST contain:
- `role.md` — Agent identity, mission, and domain boundaries
- `goals.md` — Objectives, KPIs, and success criteria
- `memory.md` — Persistent context and learned information
- `tools.md` — Available tools, APIs, and MCP servers
- `workflows.md` — Standard operating workflows

### 5.3 System Documentation Structure

Every system directory (`Systems/<System-Name>/`) MUST contain:
- `overview.md` — System purpose, scope, boundaries
- `metrics.md` — Performance indicators
- `workflows.md` — Standard operational flows
- `automations.md` — Automation definitions
- `infrastructure.md` — Technical requirements
- `integrations.md` — Connected systems

### 5.4 Business Documentation Structure

Every business directory (`Businesses/<Business-Name>/`) MUST contain:
- `overview.md` — Business model summary
- `business-model.md` — Revenue model and unit economics
- `acquisition.md` — Customer acquisition strategy
- `monetization.md` — Revenue generation
- `content-engine.md` — Content strategy and production
- `metrics.md` — Business KPIs
- `infrastructure.md` — Tools and platforms
- `automations.md` — Automated processes
- `workflows.md` — Standard operating procedures
- `scaling.md` — Growth and scaling plan

---

## 6. Development Standards

### 6.1 Python Standards

- Python 3.11+ required. Each Agent-Framework has its own `.venv`.
- Dependencies documented in `requirements.txt` per agent or at root.
- Prefer `python-dotenv` for environment management.
- Scripts must handle `load_dotenv()` at entry point.
- No credentials in code — use `.env` + `.env.example`.
- Type hints required in all agent code.
- Docstrings required in all public functions.
- Error handling required (try/except with logging) for all network operations.

### 6.2 MCP Standards

- All MCP servers defined in `Business-OS/.mcp.json` (canonical — see Section 19)
- Health checks documented in `MCP/MCP-HEALTHCHECK.md`
- MCP server registrations use the standard `npx` command pattern
- Env vars for MCP auth must reference `.env.example` entries
- New MCP servers must be registered in `Business-OS/.mcp.json` and `Stack/Installed-MCPs.md`
- `~/.claude.json` MUST have `mcpServers: {}` — no inline server definitions allowed

### 6.3 Environment Standards

- All required API keys documented in `.env.example`
- Never commit `.env` files
- Each agent framework manages its own `.venv`
- Global dependencies in root `requirements.txt` only for shared libraries

---

## 7. Memory Standards

### 7.1 Purpose

`Memory/` is the persistent context store for Claude Code. It provides continuity across sessions by storing facts, decisions, and state that should survive conversation restarts.

### 7.2 Structure

| File | Content |
|------|---------|
| `Memory/state/active-projects.md` | Currently active projects and their status |
| `Memory/state/decisions.md` | Architectural decisions (ADR) |
| `Memory/state/config.md` | Runtime configuration decisions |
| `Memory/sessions/` | Per-session memory artifacts (auto-managed) |

### 7.3 Rules

- Claude Code writes to `Memory/` when instructed or when it discovers new persistent facts.
- Never write ephemeral chat state to `Memory/`.
- Session artifacts belong in `Memory/sessions/` only.
- Long-lived business facts belong in the appropriate directory, not in `Memory/`.

---

## 8. Agent Development Rules

### 8.1 Creating a New Agent

1. Create directory: `Agents/<Agent-Name>/`
2. Create mandatory files: `role.md`, `goals.md`, `memory.md`, `tools.md`, `workflows.md`
3. Register in `Agents/AGENTS.md` (update the agent inventory)
4. Register in `Stack/Installed-Agents.md`
5. Add agent to `Dashboard/active-agents.md`
6. If agent uses a framework: add to `Agent-Frameworks/<Framework>/`

### 8.2 Agent Rules

- Every agent MUST have a clearly defined domain boundary — documented in `role.md`
- Agent goals MUST be measurable — documented in `goals.md`
- Every agent MUST have a `workflows.md` with at least one standard operating workflow
- Cross-agent communication MUST be documented in the Shared agent
- Tools MUST be explicitly declared in `tools.md`
- Agent memory must be separated between persistent (`memory.md`) and session-based (in-code)

### 8.3 Code Agents

Agents with executable code (agent.py) MUST:
- Use `load_dotenv()` at startup
- Handle missing API keys gracefully
- Log all major operations
- Support `--help` flag
- Have a `README.md` with usage examples
- Have an independent `requirements.txt`

---

## 9. Skill Development Rules

### 9.1 Creating a New Skill

1. Define in `Skills/<skill-name>/` or document in `Skills/SKILL-INVENTORY.md`
2. Register in `Stack/Installed-Skills.md`
3. Claude Code skills are defined in `.claude/settings.json` or via the Skill management workflow
4. Each skill must have a description, trigger conditions, and clear behavior boundaries

### 9.2 Skill Rules

- Skills are reusable, parameterized operations
- A skill MUST NOT modify files outside its defined scope
- Skills MUST fail gracefully with clear error messages
- Skills MUST be documented with usage examples

---

## 10. Workflow Development Rules

### 10.1 Creating a New Workflow

1. Saved workflows go in `.claude/workflows/<name>.js`
2. Ad-hoc workflows are defined inline using the `Workflow` tool
3. Every workflow must have a `meta` block with `name`, `description`, `phases`
4. Workflows MUST be deterministic — no `Date.now()` or `Math.random()`

### 10.2 Workflow Rules

- Use `pipeline()` as the default for multi-stage processing
- Only use `parallel()` when cross-item context is required at a barrier
- Target wall-clock speed: pipeline > parallel > sequential
- Every workflow agent must have a `label` for progress tracking
- Workflows that produce output must return structured data (JSON-schema validated)

---

## 11. Automation Development Rules

### 11.1 Creating a New Automation

1. Define in `Automations/` directory
2. Register in `Automations/active-automations.md`
3. Add trigger configuration to `Automations/trigger-map.md`
4. Document any needed integrations in `Automations/integrations.md`

### 11.2 Automation Rules

- Automations MUST have documented triggers (time-based, event-based, webhook)
- Every automation MUST have a failure recovery strategy
- Automations MUST NOT create infinite loops — bounded retry only
- Automations MUST log execution results

---

## 12. Infrastructure Rules

- `Infrastructure/` owns ALL technical infrastructure documentation
- API keys and auth configuration live in `.env` (not committed)
- API documentation goes in `Infrastructure/APIs/`
- MCP server configuration goes in `Business-OS/.mcp.json` (canonical), mirrored in `MCP/`
- **`~/.claude.json` is a BOUNDARY — it may NOT contain `mcpServers` definitions. Only `enabledMcpjsonServers` references to the portable config are allowed.**
- Deployment configurations go in `Infrastructure/Deployments/`
- Monitoring configurations go in `Infrastructure/Monitoring/`
- Security configurations go in `Infrastructure/Security/`

---

## 13. Knowledge Management Rules

- Permanent reference knowledge belongs in `Knowledge-Base/`
- Market research belongs in `Research/`
- Competitive intelligence goes in `Knowledge-Base/competitor-database.md` AND `Research/competitors/`
- Customer personas go in `Knowledge-Base/customer-personas.md`
- Growth playbooks go in `Knowledge-Base/growth-playbooks.md`
- Platform strategies go in `Knowledge-Base/platform-strategies.md`
- Research evidence stores go in `Research/` (JSON/MD)

---

## 14. Expansion Standards

### 14.1 Adding a New Business

1. Create directory: `Businesses/<Business-Name>/`
2. Create mandatory files (see Section 5.4)
3. If new business type: create blueprint in `Business-Templates/`
4. Register in `Stack/Revenue-Streams.md`
5. Update `Dashboard/system-overview.md`

### 14.2 Adding a New System

1. Create directory: `Systems/<System-Name>/`
2. Create mandatory files (see Section 5.3)
3. Update `Infrastructure/Integrations/system-map.md`
4. Update `Dashboard/system-overview.md`

### 14.3 Adding a New Asset Type

1. Create directory under `Assets/<Asset-Type>/`
2. Document the asset type standards
3. Update relevant business system documentation

---

## 15. MCP Usage Standards

### 15.1 MCP Server Configuration — Portal Boundary Rule

> **🔒 Critical governance: The config portal boundary MUST NOT be breached.**
>
> `~/.claude.json` is a **pass-through only** for MCP configs. It may contain `mcpServers: {}` and `enabledMcpjsonServers: [...]` but NEVER inline server definitions. All server configs go in `Business-OS/.mcp.json`.

**Enforcement:**
- `~/.claude.json` MUST have `mcpServers: {}` (empty object) in every project section
- All MCP server definitions MUST live in `Business-OS/.mcp.json`
- `enabledMcpjsonServers` in `~/.claude.json` is the ONLY bridge between global and portable config
- Before adding any MCP server: check if `~/.claude.json` has inline `mcpServers` entries → if yes, move them to `.mcp.json` first

### 15.2 MCP Server Types (Current Stack)

| Server | Purpose | Config Location |
|--------|---------|-----------------|
| `github` | GitHub API access | `Business-OS/.mcp.json` |
| `playwright` | Browser automation | `Business-OS/.mcp.json` |
| `firecrawl` | Web scraping | `Business-OS/.mcp.json` |
| `chrome-devtools` | Chrome DevTools protocol | `Business-OS/.mcp.json` |
| `notebooklm` | NotebookLM research | `Business-OS/.mcp.json` |
| `muapi` | Multi-API gateway | `Business-OS/.mcp.json` |
| `claude-peers` | Claude peer sessions | `Business-OS/.mcp.json` |
| `gsc` | Google Search Console | `Business-OS/.mcp.json` |
| `woopsocial` | Social media publishing | `Business-OS/.mcp.json` |

### 15.3 Adding a New MCP Server

1. Add definition to `Business-OS/.mcp.json` (canonical — NOT `~/.claude.json`)
2. Mirror config to `MCP/.mcp.json` for workspace tool compat
3. Add env vars to `.env.example`
4. Register in `Stack/Installed-MCPs.md`
5. Document in `Infrastructure/MCP/`
6. Run health check and record in `MCP/MCP-HEALTHCHECK.md`
7. **Run validation**: `python Scripts/validate_config_boundary.py` to confirm no breach

### 15.4 Config Drift Detection

Every Claude Code session MUST, upon first awareness of an MCP-related task, verify:
1. `~/.claude.json` has `mcpServers: {}` in all project sections
2. All server definitions are in `Business-OS/.mcp.json`
3. If drift is detected → immediately migrate, then run validation

---

## 16. Testing Standards

- Agent code in `Agents/<Agent>/agent.py` should have unit tests in `Agents/<Agent>/tests/`
- Python scripts in `Scripts/` should have test coverage for core functions
- MCP health checks are documented in `MCP/MCP-HEALTHCHECK.md`
- Automation tests validate trigger → action → outcome chains
- Workflow testing is done via the `Workflow` tool in Claude Code

---

## 17. Git and Version Control

- The default branch is `main`
- Feature branches: `feature/<short-description>`
- Fix branches: `fix/<short-description>`
- Commit messages must be descriptive in present tense
- `.gitignore` must exclude: `.env`, `*.pyc`, `__pycache__/`, `.venv/`, `node_modules/`, `.DS_Store`
- Do NOT commit large binary files to the repository

---

## 18. Governance Enforcement

Claude Code MUST enforce the following during all sessions:

1. **No root-level markdown files** beyond the allowlist — file issues belong in their domain directory
2. **No unnamed or non-standard directories** — every directory must follow the naming conventions
3. **New agents must follow the agent template** — no agent without role.md, goals.md, memory.md, tools.md, workflows.md
4. **New systems must follow the system template** — no system without mandatory files
5. **MCP changes must be registered** — any new MCP server must update all registries
6. **Memory must be consulted** — before making architectural decisions, check Memory/state/
7. **Documentation before code** — standards must be established before new subsystems are built
8. **🔒 Config Portal Boundary — NO MCP server definitions in `~/.claude.json`** — The global config file is a pass-through only. All MCP server definitions MUST live in `Business-OS/.mcp.json`. If `~/.claude.json` contains any `mcpServers` entries other than `{}`, that is a boundary breach and MUST be remediated immediately by migrating to `.mcp.json`. Run `python Scripts/validate_config_boundary.py` to verify.

---

## 19. Quick Reference

### Important File Paths

| Purpose | Path |
|---------|------|
| Operating document | `CLAUDE.md` |
| MCP configuration (canonical) | `.mcp.json` (project root) |
| MCP configuration (mirror) | `MCP/.mcp.json` |
| Config boundary validator | `Scripts/validate_config_boundary.py` |
| Environment template | `.env.example` |
| Agent health checks | `MCP/MCP-HEALTHCHECK.md`, `Agent-Frameworks/AGENT-HEALTHCHECK.md` |
| System overview | `Dashboard/system-overview.md` |
| Active agents | `Dashboard/active-agents.md` |
| Task queue | `Dashboard/task-queue.md` |
| Agent inventory | `Stack/Installed-Agents.md` |
| MCP inventory | `Stack/Installed-MCPs.md` |
| Skill inventory | `Stack/Installed-Skills.md` |
| API inventory | `Stack/Installed-APIs.md` |
| Revenue streams | `Stack/Revenue-Streams.md` |
| Claude Code settings | `.claude/settings.json` |
| Persistent memory | `Memory/` |
| Standards | `docs/` |

### Common Operations

```
Review current state:        /Dashboard/system-overview.md
Check agent health:          /MCP/MCP-HEALTHCHECK.md
View task queue:             /Dashboard/task-queue.md
Create new agent:            Follow Section 8.1 of CLAUDE.md
Add MCP server:              Follow Section 15.3 of CLAUDE.md
Create new skill:            Follow Section 9.1 of CLAUDE.md
Validate config boundary:    python Scripts/validate_config_boundary.py
```

---

## 20. Changelog

| Date | Version | Author | Change |
|------|---------|--------|--------|
| 2026-06-14 | 1.0.0 | Repository Architecture | Initial production-grade operating document |

---

*This document is the authoritative source for all Claude Code operations within Business-OS. If any other documentation contradicts this file, this file takes precedence.*
