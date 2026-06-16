# ECC Skill Integration Map

> **Purpose:** Maps relevant skills from the [ECC (Efficient Code Companion)](https://github.com/affaan-m/ecc) repository to Business-OS agents.
> **Owner:** Architecture
> **Origin:** https://github.com/affaan-m/ecc — "The agent harness performance optimization system" (MIT license)
> **Last Updated:** 2026-06-14

---

## 1. Overview

The ECC repository provides ~262 workflow definitions across 100+ skill directories. This document identifies the subset most relevant to Business-OS agents, categorizes them by agent domain, and provides references for integration.

### Integration Pattern

Each mapped ECC skill is documented as a reference file in `Skills/ecc/<skill-name>/SKILL.md`. These are **not** copies — they are metadata wrappers pointing to the canonical ECC source on GitHub, with mapping to the Business-OS agent that should use them.

---

## 2. Agent Skill Map

### Content-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **content-engine** | Platform-native content system creation across X, LinkedIn, TikTok, YouTube, newsletters | `Skills/ecc/content-engine/` | 🔴 High |
| **article-writing** | Article composition, editing, and structuring | `Skills/ecc/article-writing/` | 🔴 High |
| **brand-voice** | Voice/style profile creation from real source material | `Skills/ecc/brand-voice/` | 🔴 High |
| **crosspost** | Multi-platform content distribution (X, LinkedIn, Threads, Bluesky) | `Skills/ecc/crosspost/` | 🟡 Medium |

### Content-Auditor

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **brand-voice** | Voice compliance checking against established profiles | `Skills/ecc/brand-voice/` | 🔴 High |

### Research-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **deep-research** | Multi-source research methodology with synthesis and citations | `Skills/ecc/deep-research/` | 🔴 High |
| **data-scraper-agent** | Automated data collection from public sources (free on GitHub Actions) | `Skills/ecc/data-scraper-agent/` | 🔴 High |

### Product-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **blueprint** | Product blueprint framework and scaffolding | `Skills/ecc/blueprint/` | 🟡 Medium |
| **architecture-decision-records** | ADR methodology for product decisions | `Skills/ecc/architecture-decision-records/` | 🟢 Low |

### Marketing-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **email-ops** | Evidence-first email triage, drafting, send verification, and follow-up | `Skills/ecc/email-ops/` | 🔴 High |
| **crosspost** | Cross-platform content distribution | `Skills/ecc/crosspost/` | 🟡 Medium |

### Operations-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **automation-audit-ops** | Evidence-first automation inventory and overlap audit | `Skills/ecc/automation-audit-ops/` | 🟡 Medium |
| **benchmark** | System benchmarking and performance measurement | `Skills/ecc/benchmark/` | 🟢 Low |

### Automation-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **agent-harness-construction** | Agent harness building and optimization | `Skills/ecc/agent-harness-construction/` | 🟡 Medium |
| **continuous-agent-loop** | Continuous agent execution loops with quality gates | `Skills/ecc/continuous-agent-loop/` | 🟡 Medium |
| **dynamic-workflow-mode** | Dynamic workflow orchestration patterns | `Skills/ecc/dynamic-workflow-mode/` | 🟢 Low |
| **canary-watch** | Canary release monitoring and rollback | `Skills/ecc/canary-watch/` | 🟢 Low |

### Sales-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **email-ops** | Evidence-first email triage, drafting, send verification, and follow-up for outreach | `Skills/ecc/email-ops/` | 🔴 High |
| **crosspost** | Cross-platform content distribution for offers and listings | `Skills/ecc/crosspost/` | 🟡 Medium |

### Video-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **content-engine** | Video script structure and platform-native formatting | `Skills/ecc/content-engine/` | 🔴 High |

### Finance-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **benchmark** | Cost/performance benchmarking across business units | `Skills/ecc/benchmark/` | 🔴 High |
| **cost-aware-llm-pipeline** | LLM cost optimization and monitoring | `Skills/ecc/cost-aware-llm-pipeline/` | 🔴 High |
| **finance-billing-ops** | Billing operations patterns and invoicing | `Skills/ecc/finance-billing-ops/` | 🔴 High |

### Analytics-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **benchmark** | Cross-industry performance benchmarking | `Skills/ecc/benchmark/` | 🟡 Medium |
| **context-budget** | Context window usage monitoring and optimization | `Skills/ecc/context-budget/` | 🟡 Medium |
| **cost-tracking** | Operational cost tracking across agents | `Skills/ecc/cost-tracking/` | 🟡 Medium |

### Education-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **content-engine** | Structured content creation rules for courses | `Skills/ecc/content-engine/` | 🔴 High |
| **article-writing** | Detailed lesson writing and content development | `Skills/ecc/article-writing/` | 🔴 High |
| **brand-voice** | Consistent brand tone across educational materials | `Skills/ecc/brand-voice/` | 🟡 Medium |

### Ecommerce-Agent

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **email-ops** | Email promotion campaigns and announcement sequences | `Skills/ecc/email-ops/` | 🟡 Medium |
| **crosspost** | Multi-platform listing distribution and management | `Skills/ecc/crosspost/` | 🟡 Medium |

### All Agents (Shared Infrastructure)

| ECC Skill | Purpose | Source | Priority |
|-----------|---------|--------|----------|
| **context-budget** | Audit Claude Code context window consumption | `Skills/ecc/context-budget/` | 🟡 Medium |
| **agentic-engineering** | Agentic engineering patterns and best practices | `Skills/ecc/agentic-engineering/` | 🟡 Medium |
| **error-handling** | Error handling patterns for agent workflows | `Skills/ecc/error-handling/` | 🟢 Low |
| **coding-standards** | Coding standard enforcement | `Skills/ecc/coding-standards/` | 🟢 Low |

---

---

## 3. Claude Video Vision Skills

Skills mapped from the [Claude Video Vision](https://github.com/jordanrendric/claude-video-vision) plugin.

| CVV Skill | Mapped To | Purpose | Priority |
|-----------|-----------|---------|----------|
| **video-perception** | Video-Agent | Full video analysis — frame extraction, scene detection, motion analysis, audio processing | 🔴 High |
| **frame-describer** | Video-Agent | Frame-to-text description covering people, text, objects, setting, changes | 🔴 High |

### Usage

Video-Agent uses these skills through the Claude Video Vision plugin MCP server (`claude-video-vision`). The plugin provides 6 tools (`video_watch`, `video_analyze`, `video_detail`, `video_info`, `video_configure`, `video_setup`) and 2 slash commands (`/watch-video`, `/setup-video-vision`).

---

## 4. Skill Priority Definitions

| Priority | Definition | Action |
|----------|-----------|--------|
| 🔴 **High** | Directly enables an agent to perform its core function | Map now, use in agent config.json |
| 🟡 **Medium** | Supports agent workflows but not critical for MVP | Map now, activate when agent is built |
| 🟢 **Low** | Useful for reference but agent works without it | Document only, no active integration needed |

---

## 4. Usage Pattern

### For Agents with mapped ECC skills

Each relevant agent's `config.json` references its ECC skills under `dependencies.mcp_servers` or `skills`:

```json
{
  "skills": ["ecc/content-engine", "ecc/article-writing", "ecc/brand-voice"],
  "dependencies": {
    "mcp_servers": ["firecrawl", "web_search"],
    "external_skills": {
      "ecc/content-engine": "https://github.com/affaan-m/ecc/tree/main/skills/content-engine",
      "ecc/brand-voice": "https://github.com/affaan-m/ecc/tree/main/skills/brand-voice"
    }
  }
}
```

### During agent invocation

When running an agent that uses ECC skills:
1. Load the relevant `Skills/ecc/<skill>/SKILL.md` as context
2. Follow the ECC skill's workflow instructions
3. Reference the canonical ECC repo for updates: `https://github.com/affaan-m/ecc`

---

## 5. Complete ECC Skill Directory (Reference)

The full ECC skills directory contains 100+ skills (listed alphabetically):

```
accessibility                    foundation-models-on-device
agent-architecture-audit         frontend-a11y
agent-eval                       frontend-design-direction
agent-harness-construction       frontend-patterns
agent-introspection-debugging    frontend-slides
agent-payment-x402               fsharp-testing
agent-sort                       gan-style-harness
agentic-engineering              gateguard
agentic-os                      (and more beyond #100)
ai-first-engineering
ai-regression-testing
android-clean-architecture
angular-developer
api-connector-builder
api-design
architecture-decision-records
article-writing
automation-audit-ops
...
```

Full listing: https://github.com/affaan-m/ecc/tree/main/skills

---

## 6. Integration Notes

- **Keep references, not copies.** ECC skills evolve independently. Reference files in `Skills/ecc/` point to the canonical source.
- **Version tracking.** ECC is MIT-licensed. Pull upstream changes periodically.
- **Cross-referencing.** When an ECC skill references another (e.g., `brand-voice` used by `content-engine`), load both skill files.
- **Drift-prone skills.** Some ECC skills (notably `deep-research`) are flagged as drift-prone due to MCP API changes. Validate tool names before use.

---

*Part of Business-OS Phase 7 — Agent and Skill Scaffolding*
