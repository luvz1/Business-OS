# Business-OS

> A multi-business operating system built on Claude Code infrastructure.

Business-OS is a governed, extensible platform for building and operating digital businesses through AI-augmented workflows, agents, and automations. It is not a product — it is an operating system for business operations.

---

## Quick Start

1. **Clone and open** the repository with Claude Code.
2. **Read** `CLAUDE.md` — the authoritative operating document.
3. **Set up** your environment by copying `.env.example` to `.env` and filling in API keys.
4. **Explore** the current agent roster in `Dashboard/active-agents.md`.
5. **Check** system health in `Dashboard/system-overview.md`.
6. **View** the daily task queue in `Dashboard/task-queue.md`.

---

## Repository Structure

```
├── .claude/              # Claude Code configuration
├── Memory/               # Persistent context (survives sessions)
├── docs/                 # Governance and standards
├── Agent-Frameworks/     # AI framework sandboxes
├── Agents/               # Agent role definitions
├── Analytics/            # Performance data and insights
├── Assets/               # Brand and creative assets
├── Automations/          # Automation definitions
├── Business-Templates/   # Business model blueprints
├── Businesses/           # Live business entities
├── Content/              # Content library
├── Dashboard/            # System monitoring
├── Infrastructure/       # Technical infrastructure
├── Knowledge-Base/       # Business intelligence
├── MCP/                  # MCP server configuration
├── Offer/                # Offer and messaging assets
├── Product/              # Product profiles
├── Queue/                # Daily tasks
├── Research/             # Market research
├── Sales/                # Sales assets
├── Scripts/              # Operational scripts
├── Skills/               # Skill inventory
├── Stack/                # Technology registry
├── Systems/              # Business systems
└── Templates/            # Reusable document templates
```

---

## Core Principles

- **Foundation First** — Infrastructure before agents. Standards before automation.
- **Separation of Concerns** — One directory, one purpose. No root-level clutter.
- **Explicit Over Implicit** — Every convention documented. No tribal knowledge.
- **Sustainable Growth** — Design for tomorrow's scale today.
- **Deterministic Governance** — Claude Code follows rules, not guesses.

---

## Quick Reference

| What | How |
|------|-----|
| Read the rules | `CLAUDE.md` |
| View system status | `Dashboard/system-overview.md` |
| Check task queue | `Dashboard/task-queue.md` |
| Browse agents | `Agents/` |
| Add a new agent | See `CLAUDE.md` Section 8.1 |
| Add MCP server | See `CLAUDE.md` Section 15.3 |
| Set environment | Copy `.env.example` → `.env` |

---

## Requirements

- **Claude Code** (primary interface)
- **Python 3.11+** (agent runtimes)
- **Node.js 18+** (MCP servers)
- **API Keys** — see `.env.example` for required keys

---

## License

Private — Business-OS is a proprietary operating system for internal use.
