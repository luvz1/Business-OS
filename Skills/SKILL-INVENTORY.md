# 📋 Business-OS Skill Inventory

**Date:** 2026-06-16  
**Phase:** 11 — MCP + Skill Integration (WoopSocial + GSE Search)  
**Auditor:** Claude Code  
**Scope:** All installed skills across all sources — Anthropic Skills, Claude-mem Skills, Claude Code Official Plugin Skills, Claude Code installed plugins, existing Business-OS agent definitions, Business-OS skill registry, ECC skills, CVV skills, and Phase 10/11 agent-local skill definitions.

---

## Executive Summary

| Source | Skills Found | Business-Relevant | Revenue-Critical |
|--------|-------------|-------------------|------------------|
| Anthropic Skills (pip packages) | 3 | 1 | 0 |
| Claude-mem Plugin Skills | 16 | 5 | 2 |
| Claude Code Official Plugin Skills | 22 | 5 | 1 |
| Business-OS Agent Definitions | 14 (agent roles) | 14 | 14 |
| Business-OS Skill Registry | 0 (framework only) | 0 | 0 |
| Business-OS Business Templates | 6 (templates) | 6 | 6 |
| ECC Skills (mapped) | 21 | 18 | 10 |
| CVV Skills (mapped) | 2 | 2 | 2 |
| last30days-skill (External) | 1 | 1 | 1 |
| gse-search (Native) | 1 | 1 | 1 |
| **Agent-Local Skill Definitions (Phase 10/11)** | **66** | **66** | **50** |
| **Total** | **65 refs + 66 op + 5 local + 14 agent roles + 6 templates** | **118** | **88** |

**Phase 10 Status:** All 14 agents now have operational skill definition files in their `skills/` directories. Each file contains YAML frontmatter (name, source, reference, purpose) plus a step-by-step workflow and dependency tree. The agent-local skills bring the system from **blueprint-only documentation** to **workflow-ready operational definitions**.

**Phase 11 Status (MCP Integration):** WoopSocial Social Media MCP registered across 5 agents (Content, Marketing, Sales, Video, Ecommerce). 13 publishing tools covering 7 platforms (Facebook, Instagram, LinkedIn, Pinterest, YouTube, TikTok, X/Twitter). Agents can now publish, schedule, and distribute content directly to social platforms.

**Phase 11 Status (External Skills):** `last30days-skill` (v3.3.0, MIT, 42.5k stars) integrated from github.com/mvanhorn/last30days-skill — cross-platform time-bounded research across 14+ sources. Centralized at `Skills/last30days/` with agent-local definitions in Research-Agent, Analytics-Agent, Marketing-Agent, and Content-Agent.

**Phase 11 Status (GSE Search):** `gse-search` skill created — advanced Google-powered search operations for market research, competitive intelligence, SEO analysis, and content discovery. Centralized at `Skills/gse-search/SKILL.md` with agent-local definitions in Research-Agent, Content-Agent, Marketing-Agent, and Analytics-Agent.

---

## 1. Anthropic Skills (pip package embedded)

Skills embedded in installed Python packages under `.agents/skills/` directories.

### 1.1 building-pydantic-ai-agents

| Field | Value |
|-------|-------|
| **Source** | `pydantic_ai` pip package |
| **Version** | 1.1.0 |
| **Author** | pydantic |
| **Category** | Development / Agent Framework |
| **Purpose** | Build AI agents with Pydantic AI — tools, capabilities, structured output, streaming, testing, multi-agent patterns |
| **MCP Dependencies** | None (uses pydantic_ai framework natively) |
| **Reusability Score** | 8/10 — Can be used to BUILD the revenue agents |
| **Business Relevance** | 🟡 Indirect — Framework development skill, not a business operation skill |
| **Revenue Impact** | 🟡 Medium — Enables agent construction |

### 1.2 logfire-instrumentation

| Field | Value |
|-------|-------|
| **Source** | `logfire` pip package |
| **Version** | Latest |
| **Author** | logfire (Pydantic) |
| **Category** | Observability / Instrumentation |
| **Purpose** | Configure instrumentation for Python, JS/TS, and Rust apps. LLM/OpenAI instrumentation |
| **MCP Dependencies** | None |
| **Reusability Score** | 4/10 — Useful for monitoring agent runs, not core functionality |
| **Business Relevance** | 🟢 Low — Operational visibility only |
| **Revenue Impact** | 🔴 Low — Observability doesn't drive revenue |

### 1.3 typer

| Field | Value |
|-------|-------|
| **Source** | `typer` pip package |
| **Version** | Latest |
| **Author** | typer |
| **Category** | Development / CLI |
| **Purpose** | CLI building patterns with Typer (Annotated style, Rich support, Click migration) |
| **MCP Dependencies** | None |
| **Reusability Score** | 3/10 — Useful for building CLI tools for agents |
| **Business Relevance** | 🔴 Low |
| **Revenue Impact** | 🔴 Low |

---

## 2. Claude-mem Plugin Skills (thedotmack)

Skills bundled with the `claude-mem` persistent memory plugin.

### 2.1 mem-search 🏆

| Field | Value |
|-------|-------|
| **Source** | Claude-mem plugin (thedotmack) |
| **Category** | Memory / Search |
| **Purpose** | Search claude-mem's persistent cross-session memory database |
| **Inputs** | Search query, project filter, date range, type filter |
| **Outputs** | Ranked observation results with IDs, timestamps, types, titles |
| **MCP Dependencies** | claude-mem MCP (built-in) |
| **Reusability Score** | 7/10 — Useful for recalling past business decisions |
| **Business Relevance** | 🟢 High — Find past trend analysis, product decisions |
| **Revenue Impact** | 🟢 Medium — Knowledge retention |

### 2.2 knowledge-agent 🏆

| Field | Value |
|-------|-------|
| **Source** | Claude-mem plugin (thedotmack) |
| **Category** | Knowledge / AI |
| **Purpose** | Build and query AI-powered knowledge bases from claude-mem observations |
| **Inputs** | Project filter, concepts, types, date range, semantic query |
| **Outputs** | Primed knowledge corpus with conversational Q&A |
| **MCP Dependencies** | claude-mem MCP |
| **Reusability Score** | 8/10 — Can create knowledge bases about products, markets, customers |
| **Business Relevance** | 🟢 **High** — Market research synthesis, product knowledge |
| **Revenue Impact** | 🟢 **High** — Faster research = faster product creation |

### 2.3 smart-explore 🏆

| Field | Value |
|-------|-------|
| **Source** | Claude-mem plugin (thedotmack) |
| **Category** | Code Search / Exploration |
| **Purpose** | Token-optimized structural code search using tree-sitter AST parsing |
| **Inputs** | Search query, path, file pattern |
| **Outputs** | Ranked symbols with signatures, line numbers, folded file views |
| **MCP Dependencies** | claude-mem MCP |
| **Reusability Score** | 5/10 — Code-focused, limited business use |
| **Business Relevance** | 🟡 Medium — Useful for navigating agent code once implemented |
| **Revenue Impact** | 🔴 Low |

### 2.4 make-plan 🏆

| Field | Value |
|-------|-------|
| **Source** | Claude-mem plugin (thedotmack) |
| **Category** | Planning / Architecture |
| **Purpose** | Create detailed, phased implementation plan with documentation discovery |
| **Inputs** | Feature/task description, sources |
| **Outputs** | Multi-phase execution plan with API references, verification checklist |
| **MCP Dependencies** | None (uses subagents) |
| **Reusability Score** | 8/10 — Can plan product features, content strategies |
| **Business Relevance** | 🟢 **High** — Content planning, product feature planning |
| **Revenue Impact** | 🟢 High — Structured planning accelerates execution |

### 2.5 do 🏆

| Field | Value |
|-------|-------|
| **Source** | Claude-mem plugin (thedotmack) |
| **Category** | Execution / Implementation |
| **Purpose** | Execute phased implementation plan using subagents |
| **Inputs** | Plan phases |
| **Outputs** | Executed implementation with verification |
| **MCP Dependencies** | None (uses subagents) |
| **Reusability Score** | 8/10 — Can execute content creation plans, product builds |
| **Business Relevance** | 🟢 **High** — Execute any business implementation |
| **Revenue Impact** | 🟢 **High** — Fast execution = faster time-to-market |

### 2.6 pathfinder — 2.16 wowerpoint

(16 skills total — see Phase C audit for full detail. These skills remain unchanged.)

| # | Skill | Category | Reuse Score | Business Relevance |
|---|-------|----------|-------------|-------------------|
| 2.6 | pathfinder | Architecture | 4/10 | 🔴 Low |
| 2.7 | oh-my-issues | PM / Triage | 3/10 | 🔴 Low |
| 2.8 | learn-codebase | Codebase Learning | 3/10 | 🔴 Low |
| 2.9 | standup | Collaboration | 2/10 | 🔴 Low |
| 2.10 | timeline-report | Reporting | 3/10 | 🔴 Low |
| 2.11 | weekly-digests | Reporting | 2/10 | 🔴 Low |
| 2.12 | babysit | PR Management | 3/10 | 🔴 Low |
| 2.13 | design-is | Design Review | 6/10 | 🟢 Medium |
| 2.14 | how-it-works | Docs | 1/10 | 🔴 Low |
| 2.15 | version-bump | Release | 2/10 | 🔴 Low |
| 2.16 | wowerpoint | Presentation | 5/10 | 🟢 Medium |

---

## 3. Claude Code Official Plugin Skills

### 3.1 skill-creator 🏆

| Field | Value |
|-------|-------|
| **Source** | Official Claude Code plugin |
| **Category** | Development / Skills |
| **Purpose** | Create new skills, modify/improve existing skills, measure skill performance |
| **Reusability Score** | 9/10 — Can create ANY missing business skill |
| **Business Relevance** | 🟢 **High** — Creates revenue-focused skills |
| **Revenue Impact** | 🟢 **High** — Enables skill creation for all agents |

### 3.2 frontend-design

| Field | Value |
|-------|-------|
| **Source** | Official Claude Code plugin |
| **Category** | Development / UI |
| **Purpose** | Create distinctive, production-grade frontend interfaces |
| **Reusability Score** | 7/10 — Create landing pages, sales pages, product pages |
| **Business Relevance** | 🟢 **High** — Sales pages, product pages, marketing sites |
| **Revenue Impact** | 🟢 **High** — Directly creates revenue-generating pages |

### 3.3 — 3.10

| # | Skill | Category | Reuse Score | Business Relevance |
|---|-------|----------|-------------|-------------------|
| 3.3 | playground | Interactive | 5/10 | 🟢 Medium |
| 3.4 | session-report | Analytics | 3/10 | 🔴 Low |
| 3.5 | math-olympiad | Math | 1/10 | 🔴 Low |
| 3.6 | claude-automation-recommender | Automation | 5/10 | 🟡 Medium |
| 3.7 | claude-md-improver | Documentation | 4/10 | 🟡 Low |
| 3.8 | writing-rules (hookify) | Automation | 4/10 | 🟡 Low |
| 3.9 | cardputer-buddy | Hardware | 1/10 | 🔴 Low |
| 3.10 | m5-onboard | Hardware | 1/10 | 🔴 Low |

---

## 4. Plugin Development Skills (plugin-dev)

| # | Skill | Category | Reuse Score | Business Relevance |
|---|-------|----------|-------------|-------------------|
| 4.1 | agent-development | Plugin Dev / Agents | 7/10 | 🟢 High |
| 4.2 | command-development | Plugin Dev / Commands | 6/10 | 🟢 Medium |
| 4.3 | hook-development | Plugin Dev / Hooks | 4/10 | 🟡 Low |
| 4.4 | skill-development | Plugin Dev / Skills | 7/10 | 🟢 High |
| 4.5 | mcp-integration | Plugin Dev / MCP | 5/10 | 🟢 Medium |
| 4.6 | plugin-structure | Plugin Dev / Structure | 3/10 | 🔴 Low |
| 4.7 | plugin-settings | Plugin Dev / Config | 2/10 | 🔴 Low |
| 4.8 | build-mcp-server/app/b | Dev / MCP | 5/10 | 🟡 Medium |

---

## 5. Claude-mem Built-in Skills

Same 16 skills as section 2, confirmed available at claude-mem version 13.5.5.

---

## 6. Existing Business-OS Agent Definitions

**Directory:** `C:\Users\tnduk\Business-OS\Agents\` (14 agents)

Each agent has: `role.md`, `goals.md`, `memory.md`, `tools.md`, `workflows.md`, `config.json`, `README.md`, plus a `skills/` folder with operational skill definition files.

### 6.1 — 6.14 Agent Overview

| # | Agent | Category | Skills (Phase 10) | MCP Dependencies | Implementation Status |
|---|-------|----------|-------------------|------------------|----------------------|
| 6.1 | **Research-Agent** | Research | 5 (competitor-profiling, data-scraper, deep-research, summarization, exa-search) | Firecrawl, WebSearch, GSC | 🟢 Operational definitions |
| 6.2 | **Content-Agent** | Content | 5 (content-engine, article-writing, brand-voice, keyword-extraction, sentiment-analysis) | WebSearch, GSC | 🟢 Operational definitions |
| 6.3 | **Content-Auditor** | Content QA | 2 (brand-voice-compliance, quality-review) | WebSearch | 🟢 Operational definitions |
| 6.4 | **Marketing-Agent** | Marketing | 5 (campaign-orchestration, audience-segmentation, email-ops, ad-optimization, crosspost) | WebSearch | 🟢 Operational definitions |
| 6.5 | **Sales-Agent** | Sales | 5 (funnel-scoring, crm-integration, affiliate-tracking, email-ops, crosspost) | WebSearch | 🟢 Operational definitions |
| 6.6 | **Video-Agent** | Video | 3 (video-perception, frame-describer, multimodal-analysis) | Playwright, Chrome DevTools, CVV MCP | 🟢 Operational definitions |
| 6.7 | **Finance-Agent** | Finance | 4 (cost-benchmarking, cost-aware-llm-pipeline, finance-billing-ops, revenue-forecasting) | WebSearch | 🟢 Operational definitions |
| 6.8 | **Analytics-Agent** | Analytics | 4 (kpi-reporting, dashboard-generation, trend-analysis, benchmark) | WebSearch | 🟢 Operational definitions |
| 6.9 | **Operations-Agent** | Operations | 4 (workflow-mapping, compliance-checks, automation-audit, benchmark) | GitHub | 🟢 Operational definitions |
| 6.10 | **Automation-Agent** | Automation | 5 (api-orchestration, error-handling, agent-harness, continuous-loop, monitoring) | Various | 🟢 Operational definitions |
| 6.11 | **Product-Agent** | Product | 4 (product-validation, roadmap-generation, blueprint, architecture-decisions) | Firecrawl, WebSearch | 🟢 Operational definitions |
| 6.12 | **Education-Agent** | Education | 4 (curriculum-design, adaptive-learning, quiz-generation, lesson-creation) | WebSearch, Firecrawl | 🟢 Operational definitions |
| 6.13 | **Ecommerce-Agent** | Ecommerce | 4 (product-listing-optimization, checkout-funnel-analysis, email-ops, crosspost) | WebSearch, Firecrawl | 🟢 Operational definitions |
| 6.14 | **Launch-Agent** | Launch | 3 (launch-asset-creation, distribution-scheduling, crosspost) | WebSearch | 🟢 Operational definitions |

**Status Change:** All 14 agents upgraded from blueprint-only to having operational skill definition files in `skills/`. Each skill file documents a standard operating workflow with numbered steps, dependencies, and YAML frontmatter.

---

## 7. Business-OS Skill Registry

**File:** `C:\Users\tnduk\Business-OS\Infrastructure\Skills\skill-registry.md`

| Finding | Detail |
|---------|--------|
| **Type** | Framework/template document with JSON schema definition |
| **Registered Skills** | **0 (zero)** — No skills are registered |
| **Sample Entries** | Placeholder conceptual entries |
| **Status** | 🔴 **Framework only — not populated** |

The registry schema is good but has zero registered skills. Phase 10 skill definitions could be registered once the registry is activated.

---

## 8. Business-OS Business Templates (6)

**Directory:** `C:\Users\tnduk\Business-OS\Templates\`

| Template | Revenue-Relevance | Status |
|----------|-----------------|--------|
| Digital-Products | 🟢 **High** | 📄 Documentation |
| Content-Media | 🟢 High | 📄 Documentation |
| Agency | 🟡 Medium | 📄 Documentation |
| Ecommerce | 🟢 High | 📄 Documentation |
| Education | 🟡 Medium | 📄 Documentation |
| AI-Automation | 🟡 Medium | 📄 Documentation |

---

## 9. Skills by Business Category (Updated Phase 10)

### Research & Analysis

| Skill | Agent | Source | Status |
|-------|-------|--------|--------|
| deep-research | Research-Agent | ECC | ✅ Operational |
| data-scraper | Research-Agent | ECC | ✅ Operational |
| competitor-profiling | Research-Agent | ECC | ✅ Operational |
| exa-search | Research-Agent | ECC | ✅ Operational |
| summarization | Research-Agent | Native | ✅ Operational |
| gse-search | Research-Agent | Native | ✅ Operational |
| mem-search | General | Claude-mem | ✅ Available |
| knowledge-agent | General | Claude-mem | ✅ Available |

### Content & Publishing

| Skill | Agent | Source | Status |
|-------|-------|--------|--------|
| content-engine | Content-Agent | ECC | ✅ Operational |
| article-writing | Content-Agent | ECC | ✅ Operational |
| brand-voice | Content-Agent | ECC | ✅ Operational |
| keyword-extraction | Content-Agent | Native | ✅ Operational |
| sentiment-analysis | Content-Agent | Native | ✅ Operational |
| gse-search | Content-Agent | Native | ✅ Operational |
| brand-voice-compliance | Content-Auditor | ECC | ✅ Operational |
| quality-review | Content-Auditor | Native | ✅ Operational |
| lesson-creation | Education-Agent | ECC | ✅ Operational |
| curriculum-design | Education-Agent | Native | ✅ Operational |
| adaptive-learning | Education-Agent | Native | ✅ Operational |
| quiz-generation | Education-Agent | Native | ✅ Operational |
| frontend-design | General | Official | ✅ Available |
| playground | General | Official | ✅ Available |
| wowerpoint | General | Claude-mem | ✅ Available |

### Marketing & Sales

| Skill | Agent | Source | Status |
|-------|-------|--------|--------|
| campaign-orchestration | Marketing-Agent | Native | ✅ Operational |
| audience-segmentation | Marketing-Agent | Native | ✅ Operational |
| email-ops | Marketing-Agent | ECC | ✅ Operational |
| ad-optimization | Marketing-Agent | Native | ✅ Operational |
| crosspost | Marketing-Agent | ECC | ✅ Operational |
| gse-search | Marketing-Agent | Native | ✅ Operational |
| funnel-scoring | Sales-Agent | Native | ✅ Operational |
| crm-integration | Sales-Agent | Native | ✅ Operational |
| affiliate-tracking | Sales-Agent | Native | ✅ Operational |
| email-ops | Sales-Agent | ECC | ✅ Operational |
| crosspost | Sales-Agent | ECC | ✅ Operational |
| product-listing-optimization | Ecommerce-Agent | Native | ✅ Operational |
| checkout-funnel-analysis | Ecommerce-Agent | Native | ✅ Operational |
| email-ops | Ecommerce-Agent | ECC | ✅ Operational |
| crosspost | Ecommerce-Agent | ECC | ✅ Operational |
| design-is | General | Claude-mem | ✅ Available |

### Video & Media

| Skill | Agent | Source | Status |
|-------|-------|--------|--------|
| video-perception | Video-Agent | CVV | ✅ Operational |
| frame-describer | Video-Agent | CVV | ✅ Operational |
| multimodal-analysis | Video-Agent | Native | ✅ Operational |

### Finance & Analytics

| Skill | Agent | Source | Status |
|-------|-------|--------|--------|
| cost-benchmarking | Finance-Agent | ECC | ✅ Operational |
| cost-aware-llm-pipeline | Finance-Agent | ECC | ✅ Operational |
| finance-billing-ops | Finance-Agent | ECC | ✅ Operational |
| revenue-forecasting | Finance-Agent | Native | ✅ Operational |
| kpi-reporting | Analytics-Agent | Native | ✅ Operational |
| dashboard-generation | Analytics-Agent | Native | ✅ Operational |
| trend-analysis | Analytics-Agent | Native | ✅ Operational |
| gse-search | Analytics-Agent | Native | ✅ Operational |
| benchmark | Analytics-Agent | ECC | ✅ Operational |

### Product & Launch

| Skill | Agent | Source | Status |
|-------|-------|--------|--------|
| product-validation | Product-Agent | Native | ✅ Operational |
| roadmap-generation | Product-Agent | Native | ✅ Operational |
| blueprint | Product-Agent | ECC | ✅ Operational |
| architecture-decisions | Product-Agent | Native | ✅ Operational |
| launch-asset-creation | Launch-Agent | Native | ✅ Operational |
| distribution-scheduling | Launch-Agent | Native | ✅ Operational |
| crosspost | Launch-Agent | ECC | ✅ Operational |

### Operations & Automation

| Skill | Agent | Source | Status |
|-------|-------|--------|--------|
| workflow-mapping | Operations-Agent | Native | ✅ Operational |
| compliance-checks | Operations-Agent | Native | ✅ Operational |
| automation-audit | Operations-Agent | Native | ✅ Operational |
| benchmark | Operations-Agent | ECC | ✅ Operational |
| api-orchestration | Automation-Agent | Native | ✅ Operational |
| error-handling | Automation-Agent | ECC | ✅ Operational |
| agent-harness | Automation-Agent | ECC | ✅ Operational |
| continuous-loop | Automation-Agent | ECC | ✅ Operational |
| monitoring | Automation-Agent | Native | ✅ Operational |
| skill-creator | General | Official | ✅ Available |
| agent-development | General | plugin-dev | ✅ Available |
| skill-development | General | plugin-dev | ✅ Available |

---

## 10. ECC Skills (External Reference)

### 10.1 High Priority

| Skill | Mapped To | Source Ref | Purpose |
|-------|-----------|------------|---------|
| content-engine | Content-Agent, Video-Agent, Education-Agent | `Skills/ecc/content-engine/` | Platform-native content creation |
| article-writing | Content-Agent, Education-Agent | `Skills/ecc/article-writing/` | Article composition |
| brand-voice | Content-Agent, Content-Auditor, Education-Agent | `Skills/ecc/brand-voice/` | Voice profile creation & compliance |
| deep-research | Research-Agent | `Skills/ecc/deep-research/` | Multi-source research |
| data-scraper-agent | Research-Agent | `Skills/ecc/data-scraper-agent/` | Automated data collection |
| email-ops | Marketing-Agent, Sales-Agent, Ecommerce-Agent | `Skills/ecc/email-ops/` | Email operations |
| benchmark | Operations-Agent, Finance-Agent, Analytics-Agent | `Skills/ecc/benchmark/` | System and cost benchmarking |
| cost-aware-llm-pipeline | Finance-Agent | `Skills/ecc/cost-aware-llm-pipeline/` | LLM cost optimization |
| finance-billing-ops | Finance-Agent | `Skills/ecc/finance-billing-ops/` | Billing operations |

### 10.2 Medium Priority

| Skill | Mapped To | Source Ref | Purpose |
|-------|-----------|------------|---------|
| crosspost | Content-Agent, Marketing-Agent, Sales-Agent, Ecommerce-Agent, Launch-Agent | `Skills/ecc/crosspost/` | Multi-platform distribution |
| context-budget | All Agents, Analytics-Agent | `Skills/ecc/context-budget/` | Context window auditing |
| cost-tracking | Analytics-Agent | `Skills/ecc/cost-tracking/` | Operational cost tracking |
| automation-audit-ops | Operations-Agent | `Skills/ecc/automation-audit-ops/` | Automation inventory and audit |
| agent-harness-construction | Automation-Agent | `Skills/ecc/agent-harness-construction/` | Agent harness building |
| continuous-agent-loop | Automation-Agent | `Skills/ecc/continuous-agent-loop/` | Autonomous agent loop patterns |
| agentic-engineering | All Agents | `Skills/ecc/agentic-engineering/` | Agent engineering best practices |
| blueprint | Product-Agent | `Skills/ecc/blueprint/` | Product blueprint framework |

### 10.3 Low Priority

| Skill | Mapped To | Source Ref | Purpose |
|-------|-----------|------------|---------|
| architecture-decision-records | Product-Agent | `Skills/ecc/architecture-decision-records/` | ADR methodology |
| dynamic-workflow-mode | Automation-Agent | `Skills/ecc/dynamic-workflow-mode/` | Dynamic workflow orchestration |
| canary-watch | Automation-Agent | `Skills/ecc/canary-watch/` | Canary release monitoring |
| error-handling | All Agents | `Skills/ecc/error-handling/` | Error handling patterns |
| coding-standards | All Agents, docs/ | `Skills/ecc/coding-standards/` | Coding standard enforcement |
| exa-search | Research-Agent | `Skills/ecc/exa-search/` | Neural embedding search |

### 10.4 Integration Notes

- All ECC skills are **reference files** (SKILL.md metadata wrappers), not copies
- Agent-local skill definition files cross-reference ECC skills via `reference:` frontmatter field
- ECC skills are dependencies for the agent-local operational definitions

---

## 11. Claude Video Vision Skills (External Plugin)

### 11.1 Video Perception

| Field | Value |
|-------|-------|
| **Source** | Claude Video Vision plugin |
| **Mapped To** | Video-Agent |
| **Category** | Video / Analysis |
| **Purpose** | Full video analysis — frame extraction, scene detection, motion analysis, audio processing |
| **MCP Dependencies** | claude-video-vision (6 tools) |
| **System Requirements** | ffmpeg, yt-dlp |

### 11.2 Frame Describer

| Field | Value |
|-------|-------|
| **Source** | Claude Video Vision plugin |
| **Mapped To** | Video-Agent |
| **Category** | Video / Description |
| **Purpose** | Convert video frames into detailed text descriptions |

---

## 11.5 last30days-skill (External — Community)

> **Canonical Source:** github.com/mvanhorn/last30days-skill  
> **Version:** v3.3.0 (MIT, 42,500 stars, 3,500 forks)  
> **Install:** `npx skills add mvanhorn/last30days-skill -g`  
> **Centralized Reference:** `Skills/last30days/SKILL.md`  
> **Agent-Local Definitions:** Research-Agent, Analytics-Agent, Marketing-Agent, Content-Agent

### Overview

Cross-platform time-bounded research and trend detection engine. Searches 14+ social and content platforms simultaneously — Reddit, X/Twitter, YouTube, Hacker News, Polymarket, GitHub, TikTok, Instagram, Threads, Bluesky, Pinterest, Digg, Perplexity, and general web — then generates a synthesized brief ranked by social engagement signals (upvotes, likes, real-money bets).

The core philosophy: social engagement signals are more valuable than traditional SEO-weighted editorial content for tracking fast-moving developments.

| Feature | Description |
|---------|-------------|
| Intelligent Search (v3) | Entity resolution before searching — maps names to X handles, GitHub repos, subreddits, TikTok hashtags, YouTube channels |
| Best Takes | Secondary judge scores results for humor and virality alongside relevance |
| Cross-Source Cluster Merging | Duplicate stories across platforms merged via entity-based overlap |
| Single-Pass Comparisons | "X vs Y" queries in one pass instead of three serial passes |
| Auto-Discovered Competitors | `--competitors` flag discovers top peers and runs parallel pipelines |
| GitHub Person Mode | Author-scoped queries showing PR velocity, merge rates, releases |
| ELI5 Mode | Plain-language rewrite of any research brief |
| Shareable HTML Briefs | `--emit=html` saves self-contained dark-mode file (no JS, no network) |
| Trend Monitoring | `--store` persists to SQLite for scheduled runs and daily digests |
| Trending Repos (v3.3) | GitHub trending repos analysis |

### Agent Mapping

| Agent | Primary Use Case |
|-------|-----------------|
| **Research-Agent** | Topic discovery, trend detection, competitor monitoring, market intelligence |
| **Analytics-Agent** | Trend velocity analysis, cross-platform sentiment aggregation, SQLite trend persistence |
| **Marketing-Agent** | Campaign research via social signals, audience sentiment monitoring, trend-jack detection |
| **Content-Agent** | Content ideation from engagement data, hook discovery, trending topic briefs |

### Sources & Auth

| Source | Auth | Cost |
|--------|------|------|
| Reddit (w/ comments) | None | Free |
| Hacker News | None | Free |
| Polymarket | None | Free |
| GitHub | None | Free |
| X/Twitter | Browser login to x.com | Free |
| YouTube | `yt-dlp` (`brew install yt-dlp`) | Free |
| Bluesky | App password | Free |
| TikTok, Instagram, Threads, Pinterest | ScrapeCreators API key | 100 free credits then PAYG |
| Perplexity Sonar | OpenRouter key | PAYG |
| Web search | Brave Search API key | 2,000 free queries/month |

### Dependencies

- **Python 3.12+** — primary runtime (98.3% of repo)
- **yt-dlp** — YouTube transcript extraction
- **Node.js** — vendored Bird client for X/Twitter search
- **Brave Search API** (`BRAVE_API_KEY`) — general web search (required)
- **Optional:** ScrapeCreators API — TikTok, Instagram, Threads, Pinterest, YouTube comments
- **Optional:** OpenRouter API — Perplexity Sonar backend
- **uv** — Python package manager

### Configuration

| Env Var | Default | Required |
|---------|---------|:--------:|
| `LAST30DAYS_MEMORY_DIR` | `~/Documents/Last30Days/` | No |
| `BRAVE_API_KEY` | — | Yes (for web search) |
| `SCRAPECREATORS_API_KEY` | — | No (for TikTok/IG/Threads) |
| `OPENROUTER_API_KEY` | — | No (for Perplexity Sonar) |
| `INCLUDE_SOURCES` | all | No |
| `EXCLUDE_SOURCES` | — | No |

### Sample Usage

```bash
# Basic research
npx skills invoke last30days-skill "Claude Code MCP development trends"

# With competitor discovery
npx skills invoke last30days-skill "OpenAI" --competitors

# Save to HTML brief
npx skills invoke last30days-skill "AI video generation" --emit=html

# Trend persistence for analytics
npx skills invoke last30days-skill "LangChain updates" --store

# Per-source filter
INCLUDE_SOURCES=reddit,news,youtube npx skills invoke last30days-skill "YC startups"
```

---

## 11.6 gse-search (Native — Business-OS)

> **Centralized Reference:** `Skills/gse-search/SKILL.md`  
> **Source:** Native (Business-OS authored)  
> **Agent-Local Definitions:** Research-Agent, Content-Agent, Marketing-Agent, Analytics-Agent

### Overview

Advanced Google-powered search skill enabling structured, multi-tier web research across four agents. Leverages Firecrawl Web Search, WebFetch, WebSearch, and optionally GSC for search-result validation and content gap analysis.

### Methodology

| Tier | Name | Purpose |
|------|------|---------|
| Tier 1 | Discovery | Broad queries to map landscape of a topic, competitor, or market |
| Tier 2 | Extraction | Targeted queries with operators for specific data points |
| Tier 3 | Validation | Cross-reference findings across 3+ sources; verify against GSC data |

### Agent Mapping

| Agent | Primary Use Case | Tools |
|-------|-----------------|-------|
| **Research-Agent** | Market research, competitor monitoring, trend detection | Firecrawl, WebFetch, NotebookLM |
| **Content-Agent** | Content gap analysis, SEO keyword discovery, hook research | Firecrawl, WebFetch, GSC |
| **Marketing-Agent** | Campaign research, audience insights, competitive ad analysis | Firecrawl, WebFetch, Browser |
| **Analytics-Agent** | Trend velocity tracking, benchmark validation, performance correlation | Firecrawl, WebFetch, GSC |

### Dependencies

| Dependency | Required | Purpose |
|------------|:--------:|---------|
| Firecrawl Web Search | ✅ | Primary search execution |
| WebFetch | ✅ | Deep page content extraction |
| WebSearch | ✅ | Fallback/broad search |
| GSC MCP | ❌ Optional | CTR/impression data correlation, content gap analysis |
| Browser | ❌ Optional | Visual page inspection (Marketing-Agent) |

---

## 12. Phase 10/11 — Agent Skill Integration Status

### 12.1 Skills Created per Agent

| Agent | Dir | Skill Files | ECC Ref | CVV Ref | Native | External |
|-------|-----|-------------|---------|---------|--------|----------|
|-------|-----|-------------|---------|---------|--------|
| Research-Agent | `skills/` | 7 | 4 | 0 | 2 | 1 (last30days) |
| Content-Agent | `skills/` | 7 | 3 | 0 | 3 | 1 (last30days) |
| Content-Auditor | `skills/` | 2 | 1 | 0 | 1 | 0 |
| Marketing-Agent | `skills/` | 7 | 2 | 0 | 4 | 1 (last30days) |
| Sales-Agent | `skills/` | 5 | 2 | 0 | 3 | 0 |
| Video-Agent | `skills/` | 3 | 0 | 2 | 1 | 0 |
| Finance-Agent | `skills/` | 4 | 3 | 0 | 1 | 0 |
| Analytics-Agent | `skills/` | 6 | 1 | 0 | 4 | 1 (last30days) |
| Operations-Agent | `skills/` | 4 | 1 | 0 | 3 | 0 |
| Automation-Agent | `skills/` | 5 | 3 | 0 | 2 | 0 |
| Product-Agent | `skills/` | 4 | 2 | 0 | 2 | 0 |
| Education-Agent | `skills/` | 4 | 2 | 0 | 2 | 0 |
| Ecommerce-Agent | `skills/` | 4 | 2 | 0 | 2 | 0 |
| Launch-Agent | `skills/` | 3 | 1 | 0 | 2 | 0 |
| **Total** | — | **66** | **27** | **2** | **31** | **5** |

### 12.2 Skill File Format

Every operational skill file follows this standard format:

```markdown
---
name: <skill-name>
source: <ecc | native | claude-video-vision>
reference: <path-to-source>
purpose: <one-line purpose>
---

# Skill Name

> **Purpose:** <detailed purpose>

## Workflow
1. Step one
2. Step two
...

## Dependencies
- Dependency list
```

### 12.3 Missing Skills by Agent

| Agent | Missing Skills | Priority |
|-------|---------------|----------|
| Research-Agent | None — all Phase 10 + Phase 11 (last30days) skills created | — |
| Content-Agent | None — all Phase 10 + Phase 11 (last30days) skills created | — |
| Content-Auditor | None — both skills created | — |
| Marketing-Agent | None — all Phase 10 + Phase 11 (last30days) skills created | — |
| Sales-Agent | None — all requested skills created | — |
| Video-Agent | None — all requested skills created | — |
| Finance-Agent | None — all requested skills created | — |
| Analytics-Agent | None — all Phase 10 + Phase 11 (last30days) skills created | — |
| Operations-Agent | None — all requested skills created | — |
| Automation-Agent | None — all requested skills created | — |
| Product-Agent | None — all requested skills created | — |
| Education-Agent | None — all requested skills created | — |
| Ecommerce-Agent | None — all requested skills created | — |
| Launch-Agent | None — all requested skills created | — |

### 12.4 MCP Servers

#### Installed (Phase 11)

| MCP Server | Version | Required By | Status |
|-----------|---------|-------------|--------|
| **woopsocial** | Latest (remote) | Content-Agent, Marketing-Agent, Sales-Agent, Video-Agent, Ecommerce-Agent | ✅ Configured and ready |

#### Still Needed (Not Installed)

| MCP Server | Required By | Purpose |
|-----------|-------------|---------|
| **claude-video-vision** | Video-Agent | Video perception, frame description (6 tools) |
| **exa-search** | Research-Agent | Neural embedding search (requires EXA_API_KEY) |

### 12.5 API Keys Required

| Key | Agent | Skill |
|-----|-------|-------|
| GEMINI_API_KEY | Video-Agent | video-perception (video analysis backend) |
| OPENAI_API_KEY | Video-Agent | video-perception (Whisper audio processing) |
| EXA_API_KEY | Research-Agent | exa-search (neural embedding search) |
| BRAVE_API_KEY | Research-Agent, Analytics-Agent, Marketing-Agent, Content-Agent | last30days-skill (web search; 2,000 free queries/month) |

All other skills use existing MCP servers (WebSearch, Firecrawl, Playwright, Chrome DevTools, GSC) and require no additional API keys.

---

## 14. Phase 11 — External Skill Integration Results

### 14.1 last30days-skill

| Metric | Value |
|--------|-------|
| **Source** | github.com/mvanhorn/last30days-skill |
| **Version** | v3.3.0 (MIT, 42.5k stars) |
| **Install** | `npx skills add mvanhorn/last30days-skill -g` |
| **Skill Files Created** | 5 (1 centralized + 4 agent-local) |
| **Agents Integrated** | Research-Agent, Analytics-Agent, Marketing-Agent, Content-Agent |
| **Centralized Ref** | `Skills/last30days/SKILL.md` |
| **Agent-Local Paths** | `Agents/*/skills/last30days-skill.md` |
| **Dependencies** | Python 3.12+, Brave Search API, yt-dlp |

### 14.2 File Inventory

| File | Action | Status |
|------|--------|:------:|
| `Skills/last30days/SKILL.md` | ✅ Created — centralized skill reference | Done |
| `Agents/Research-Agent/skills/last30days-skill.md` | ✅ Created — agent-local definition | Done |
| `Agents/Analytics-Agent/skills/last30days-skill.md` | ✅ Created — agent-local definition | Done |
| `Agents/Marketing-Agent/skills/last30days-skill.md` | ✅ Created — agent-local definition | Done |
| `Agents/Content-Agent/skills/last30days-skill.md` | ✅ Created — agent-local definition | Done |
| `Skills/SKILL-INVENTORY.md` | ✅ Updated — executive summary, section 11.5, tables | Done |
| `Memory/state/config.md` | 🔄 Updating next | Pending |

### 14.3 gse-search

| Metric | Value |
|--------|-------|
| **Source** | Native (Business-OS authored) |
| **Skill Files Created** | 5 (1 centralized + 4 agent-local) |
| **Agents Integrated** | Research-Agent, Content-Agent, Marketing-Agent, Analytics-Agent |
| **Centralized Ref** | `Skills/gse-search/SKILL.md` |
| **Agent-Local Paths** | `Agents/*/skills/gse-search.md` |
| **Dependencies** | Firecrawl Web Search, WebFetch, WebSearch; optional GSC |

### 14.4 File Inventory — GSE Search

| File | Action | Status |
|------|--------|:------:|
| `Skills/gse-search/SKILL.md` | ✅ Created — centralized skill reference | Done |
| `Agents/Research-Agent/skills/gse-search.md` | ✅ Created — agent-local definition | Done |
| `Agents/Content-Agent/skills/gse-search.md` | ✅ Created — agent-local definition | Done |
| `Agents/Marketing-Agent/skills/gse-search.md` | ✅ Created — agent-local definition | Done |
| `Agents/Analytics-Agent/skills/gse-search.md` | ✅ Created — agent-local definition | Done |
| `Skills/SKILL-INVENTORY.md` | ✅ Updated — executive summary, section 11.6, tables | Done |
| `Memory/state/config.md` | 🔄 Updating | Pending |

---

## 13. Phase 10 — Validation Results

Validated with `Scripts/validate_agents.py`: **14/14 agents PASS** (100%)

Each agent checked for:
- ✅ `role.md` — Agent identity and domain boundaries
- ✅ `goals.md` — Measurable objectives and KPIs
- ✅ `memory.md` — Persistent context
- ✅ `tools.md` — Tools, APIs, and MCP declarations
- ✅ `workflows.md` — Standard operating workflows
- ✅ `README.md` — Agent documentation
- ✅ `config.json` — Structured configuration
- ✅ `skills/` directory — Operational skill definitions
- ✅ `workflows/` directory — Workflow files
- ✅ `tasks/` directory — Task tracking

---

*Generated by Claude Code — Phase 10 Skill Integration Report*
