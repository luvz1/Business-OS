# Business-OS Architecture

> **Purpose:** Document the architectural decisions, system relationships, and design patterns for Business-OS.
> **Owner:** Repository Architecture

---

## 1. Architectural Overview

Business-OS is structured as a **layer-cake architecture**, where each layer builds on the foundation below:

```
┌─────────────────────────────────────────────┐
│              Business Entities               │  Businesses/
├─────────────────────────────────────────────┤
│               Business Systems               │  Systems/
├─────────────────────────────────────────────┤
│              Operational Agents              │  Agents/
├─────────────────────────────────────────────┤
│           Infrastructure Layer              │  Infrastructure/
├─────────────────────────────────────────────┤
│           MCP / API Integration             │  MCP/, Stack/
├─────────────────────────────────────────────┤
│         Knowledge & Research Base           │  Knowledge-Base/, Research/
├─────────────────────────────────────────────┤
│           Repository Foundation             │  CLAUDE.md, docs/, Memory/
└─────────────────────────────────────────────┘
```

---

## 2. Relationship Map

```
                     ┌──────────────┐
                     │  Dashboard   │
                     │ (Monitoring) │
                     └──────┬───────┘
                            │ reports to
         ┌──────────────────┼──────────────────┐
         │                  │                   │
   ┌─────▼──────┐   ┌──────▼───────┐   ┌──────▼─────┐
   │  Agents    │   │  Systems     │   │Automations │
   │ (Workers)  │   │ (Processes)  │   │ (Triggers) │
   └─────┬──────┘   └──────┬───────┘   └──────┬─────┘
         │                  │                   │
         └──────────────────┼───────────────────┘
                            │
                    ┌───────▼────────┐
                    │ Infrastructure │
                    │  (APIs, MCP)   │
                    └───────┬────────┘
                            │
               ┌────────────┼────────────┐
               │            │            │
         ┌─────▼────┐ ┌────▼─────┐ ┌────▼─────┐
         │ Research │ │Knowledge │ │  Stack   │
         │          │ │  Base    │ │Registry  │
         └──────────┘ └──────────┘ └──────────┘
```

---

## 3. Data Flow

1. **Research** → discovers market opportunities → stored in `Research/`
2. **Knowledge-Base** → retains processed intelligence → cross-referenced by agents
3. **Agents** → use MCP tools and APIs → execute operational workflows
4. **Systems** → define business processes → orchestrated by agents
5. **Automations** → triggered by time or events → invoke agent workflows
6. **Dashboard** → aggregates status from all layers → presents system health

---

## 4. Agent-System Relationship

Each agent maps to one or more systems:

| Agent | Primary System(s) | Domain |
|-------|-------------------|--------|
| Content-Agent | Content-System | Content creation and optimization |
| Marketing-Agent | Client-Acquisition-System, Distribution-System | Marketing and promotion |
| Product-Agent | Monetization-System, Offer-System | Product development |
| Research-Agent | (Knowledge) | Market research |
| Operations-Agent | Automation-System, Analytics-System | Operations management |
| Automation-Agent | Automation-System | Automation execution |
| Launch-Agent | Client-Acquisition-System | Product launches |

---

## 5. Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| AI Orchestration | Claude Code | Primary interface and agent runtime |
| Agent Framework | PydanticAI, CrewAI, LangGraph, OpenAI Agents SDK | Agent implementation |
| Browser Automation | Playwright MCP | Web interaction |
| Web Scraping | Firecrawl MCP | Data extraction |
| DevTools | Chrome DevTools MCP | Debugging |
| Research | NotebookLM MCP | Deep research |
| Source Control | GitHub MCP | Repository management |
| SEO | Google Search Console MCP | Performance monitoring |

---

## 6. Design Decisions

### Decision 1: Foundation-First Architecture
**Status:** Adopted
**Context:** The repository was built with many top-level directories but no governance foundation.
**Decision:** Create CLAUDE.md as the authoritative operating document before building any new features.
**Consequence:** All future development must follow the documented governance.

### Decision 2: Root-Level File Restriction
**Status:** Adopted
**Context:** 18 root-level Markdown files were cluttering the repository root.
**Decision:** Only allow CLAUDE.md, README.md, .gitignore, .env.example, requirements.txt, engine.py, and config files at root.
**Consequence:** Documentation must be organized into its domain directory.

### Decision 3: Pascal-Case Directory Convention
**Status:** Adopted
**Context:** Mixed naming conventions across directories (Pascal-Case, kebab-case).
**Decision:** Top-level directories use Pascal-Case with hyphens; sub-content uses kebab-case.
**Consequence:** Consistent navigation and discoverability.

### Decision 4: Agent Template Standardization
**Status:** Adopted
**Context:** Agents had inconsistent documentation structures.
**Decision:** Every agent must have role.md, goals.md, memory.md, tools.md, workflows.md.
**Consequence:** Uniform agent development and easier onboarding.

---

## 7. Future Architecture Considerations

These patterns are designed to be extendable:

- **New agent type**: Create `Agents/<Name>/` with required files
- **New business type**: Create `Businesses/<Name>/` with blueprints in `Business-Templates/`
- **New system**: Create `Systems/<Name>/` with required files
- **New automation**: Add to `Automations/` and trigger map
- **New skill**: Add to `Stack/Installed-Skills.md`
- **New MCP server**: Add to `MCP/.mcp.json` and `Stack/Installed-MCPs.md`
