# 🏢 Business-OS — Master Operating System Overview

## 1. Purpose of Business-OS

Business-OS is a modular, agent-driven operating system for running a business. It replaces siloed tools and ad-hoc workflows with a structured environment where specialized AI agents collaborate to execute strategy, produce content, analyze markets, and automate operations — all governed by a shared set of principles and visible through a central dashboard.

The goal is to **turn business strategy into executable, measurable work** by treating each domain of the business as a first-class "agent" with a clear role, defined tools, and persistent memory.

---

## 2. The Role of Agents

Each agent is a specialized function within the Business-OS. Agents:

- **Own a domain** — marketing, product, research, content, operations, or automation.
- **Act autonomously** within their scope using their assigned tools and workflows.
- **Communicate through shared state** — the Dashboard, task queue, and memory system.
- **Escalate when needed** — complex decisions or cross-domain issues surface to the human operator.

### Agent Directory

| Agent | Domain |
|---|---|
| **Research-Agent** | Market intelligence, competitor analysis, trend spotting |
| **Product-Agent** | Product strategy, roadmap, feature prioritization |
| **Content-Agent** | Content creation, editorial calendar, brand voice |
| **Marketing-Agent** | Campaign execution, channel management, analytics |
| **Operations-Agent** | Process management, resource tracking, compliance |
| **Automation-Agent** | Workflow automation, integration maintenance, system health |
| **Content-Auditor** | Content quality assurance, SEO audit, brand compliance |
| **ViMax-Agent** | Multi-agent video generation pipeline, Script2Video orchestration |

---

## 3. Shared Operating Principles

All agents follow these principles:

1. **Role Clarity** — Each agent stays within its defined domain. Cross-domain work is coordinated via the task queue.
2. **Memory Persistence** — Agents write context and decisions to `memory.md` so nothing is lost between sessions.
3. **Tool-First** — Agents use their declared tools (`tools.md`) before falling back to manual intervention.
4. **Goal Alignment** — Every action ties back to a goal in `goals.md`. Work that doesn't serve a stated goal is deprioritized.
5. **Transparency** — Status, progress, and decisions are reflected in the Dashboard.
6. **Continuous Improvement** — Agents review and update their workflows (`workflows.md`) as processes evolve.
7. **Human-in-the-Loop** — Critical decisions, approvals, and escalations always involve the human operator.

---

## 4. Workflow Structure

Workflows define how an agent executes its responsibilities.

### Workflow Lifecycle

1. **Trigger** — A task enters the queue (scheduled, manual, or event-driven).
2. **Assign** — The task routes to the appropriate agent based on domain.
3. **Execute** — The agent follows its workflow steps, using its tools and memory.
4. **Review** — Output is logged and flagged for human review if needed.
5. **Complete** — The task is marked done, and the result is recorded in memory.

### File Convention

Each agent's `workflows.md` contains:
- A list of active workflows
- Trigger conditions
- Step-by-step execution sequences
- Success criteria and output format

---

## 5. Memory Usage

Memory is the nervous system of Business-OS. It ensures continuity across sessions and agents.

### What Gets Stored

- Decisions and rationale
- Project state and progress
- Agent interaction history
- Key metrics and observations
- Lessons learned and process improvements

### How It Works

- Each agent maintains its own `memory.md` for domain-specific context.
- Cross-agent memory is surfaced in the Dashboard (`memory-status.md`) to avoid duplication and enable coordination.
- Memory is append-only by default — context is added, not overwritten, to preserve history.

---

## 6. Dashboard Purpose

The Dashboard is the command center of Business-OS. It provides a single-pane-of-glass view into:

| File | What It Shows |
|---|---|
| `system-overview.md` | High-level health of the Business-OS |
| `active-agents.md` | Which agents are currently running and their status |
| `workflows.md` | Active workflow instances and their progress |
| `task-queue.md` | Pending, in-progress, and completed tasks |
| `memory-status.md` | Memory health — what's stored, what's stale |
| `automation-status.md` | Status of automated processes and integrations |

The Dashboard surfaces what the human operator needs to know — without requiring them to dig into individual agent folders.

---

## 7. Scalability Goals

Business-OS is designed to grow with the business:

- **Add New Agents** — Drop in a new agent folder with `role.md`, `goals.md`, `workflows.md`, `memory.md`, and `tools.md`. It joins the system immediately.
- **Extend Workflows** — Workflows are modular and composable. New workflows reference existing ones.
- **Parallel Operations** — Agents operate independently, so multiple agents can work concurrently without conflict.
- **Memory Scale** — Memory files are append-only and can be archived by date for long-running systems.
- **Human Scaling** — The Dashboard and task queue give a single operator visibility and control over any number of agents.
- **Integration Ready** — Agents declare their tools in `tools.md`, making it straightforward to connect new APIs, services, or automation triggers.

---

*Business-OS v1 — Structured for clarity. Built to scale.*
