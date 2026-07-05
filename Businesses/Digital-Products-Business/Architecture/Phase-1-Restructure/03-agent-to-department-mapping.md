# Deliverable 3 — Agent-to-Department Mapping

> **Purpose:** Map every agent to its owning department, with role, code location, and current state.
> **Deliverable:** 3 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Mapping Table

| # | Department | Agent | Role | Code/Config Location | Current State |
|---|-----------|-------|------|---------------------|---------------|
| 1 | CEO | CEO-Agent | Executive decisions, approvals, strategic direction | `Agents/CEO-Agent/` (EMPTY) | ❌ Empty scaffold |
| 2 | Research | Research-Agent | Market intelligence, topic discovery | `Agents/Research-Agent/` (EMPTY) + `Research/research-agents/` (code) | ❌ Dir empty, code exists in sub-agents |
| 3 | Research | Comment-Mining-Agent | Extract buyer language from comments | `Research/comment-mining-agent/agent.py` | ✅ Code exists |
| 4 | Research | Competitor-Intelligence-Agent | Track competitor moves | `Research/competitor-intelligence-agent/agent.py` | ✅ Code exists |
| 5 | Research | Deep-Research-Agent | Comprehensive deep research | `Research/deep-research-agent/agent.py` | ✅ Code exists |
| 6 | Research | Social-Intelligence-Agent | Social media listening | `Research/social-intelligence-agent/agent.py` | ✅ Code exists |
| 7 | Research | Voice-of-Customer-Agent | Extract customer needs | `Research/voice-of-customer-agent/agent.py` | ✅ Code exists |
| 8 | Strategy | Strategy-Agent | Strategic planning, positioning | `Agents/Strategy-Agent/memory.md` (only file) | ⚠️ Partial |
| 9 | Strategy | Content-Strategy-Agent | Content strategy & planning | `Agents/Content-Strategy-Agent/memory.md` | ⚠️ Partial |
| 10 | Product | Product-Agent | Product definition & pipeline | `Agents/Product-Agent/memory.md` | ⚠️ Partial |
| 11 | Product | Product-Builder-Agent | Product building | `Agents/Product-Builder-Agent/memory.md` | ⚠️ Partial |
| 12 | Design | *(Missing)* | Visual design, brand | No agent assigned | ❌ Missing |
| 13 | Marketing | Marketing-Agent | Campaign management | `Agents/Marketing-Agent/memory.md` | ⚠️ Partial |
| 14 | Marketing | Revenue-Agent | Revenue optimization | `Agents/Revenue-Agent/memory.md` | ⚠️ Partial |
| 15 | Creative | Content-Agent | Content generation via LLM | `Agents/Content-Agent/modules/generator.py` + `Agents/Content-Agent/memory.md` | ✅ Code + memory |
| 16 | Creative | Content-Writing-Agent | Writing & copy | `Agents/Content-Writing-Agent/memory.md` | ⚠️ Partial |
| 17 | Production | *(Covered by pipeline code)* | Pipeline execution | `Production/Content-Factory/pipeline.py` | ✅ Verified (12-step) |
| 18 | Publishing | Multi-Platform-Publishing-Agent | Cross-platform publishing | `Agents/Multi-Platform-Publishing-Agent/memory.md` | ⚠️ Partial |
| 19 | Publishing | Daily-Report-Agent | Daily publishing status | `Agents/Daily-Report-Agent/memory.md` (exists) + `daily-report.py` (root) | ⚠️ Partial |
| 20 | Sales | Sales-Agent | Sales & conversion | `Agents/Sales-Agent/memory.md` | ⚠️ Partial |
| 21 | Customer | Support-Agent | Customer support | `Agents/Support-Agent/` (EMPTY) | ❌ Empty scaffold |
| 22 | Analytics | Analytics-Agent | Performance analytics | `Agents/Analytics-Agent/` (EMPTY) | ❌ Empty scaffold |
| 23 | Analytics | Finance-Agent | Financial analysis | `Agents/Finance-Agent/memory.md` | ⚠️ Partial |
| 24 | Reporting | *(Covered by pipeline)* | Report generation | `daily-report.py` (root) + `Reports/` | ✅ Active |
| 25 | Operations | Operations-Agent | Daily operations | `Agents/Operations-Agent/memory.md` | ⚠️ Partial |
| 26 | Operations | Automation-Agent | Automation management | (Referenced in overview.md as assigned) | ⚠️ Not in Agents/ dir |
| 27 | Maintenance | *(Missing)* | Cleanup, refresh | `Production/Content-Factory/cleanup_agent.py` (pipeline step) | ⚠️ Partial (code-only) |

---

## Agent Health Summary

| Status | Count | Details |
|--------|-------|---------|
| ✅ Code exists (agent.py) | 6 | Comment-Mining, Competitor-Intelligence, Deep-Research, Social-Intelligence, Voice-of-Customer, Content-Agent/generator |
| ⚠️ Partial (memory.md only) | 12 | Strategy, Content-Strategy, Product, Product-Builder, Marketing, Revenue, Content-Writing, Multi-Platform-Publishing, Daily-Report, Sales, Finance, Operations |
| ❌ Empty scaffold | 5 | CEO, Research, Support, Analytics, Operations-Agent (empty) |
| ❌ Missing entirely | 2 | Design agent, Maintenance agent |

---

## Root-Level Agents (Agents/) — Not Under Business

These agents exist at the Business-OS root `Agents/` directory and are NOT business-specific:

| Agent | Root Path | Business-Relevant? |
|-------|-----------|--------------------|
| CEO-Agent | `Agents/CEO-Agent/` | ✅ Yes — but should be under business or shared |
| COO-Agent | `Agents/COO-Agent/` | ❌ No — COO is not a business agent |
| CSO-Agent | `Agents/CSO-Agent/` | ❌ No — CSO is not a business agent |
| Content-Agent | `Agents/Content-Agent/` | ✅ Yes — drives Content-Factory pipeline |
| Content-Strategy-Agent | `Agents/Content-Strategy-Agent/` | ✅ Yes |
| Content-Writing-Agent | `Agents/Content-Writing-Agent/` | ✅ Yes |
| Daily-Report-Agent | `Agents/Daily-Report-Agent/` | ✅ Yes |
| Finance-Agent | `Agents/Finance-Agent/` | ✅ Yes — business analytics |
| Marketing-Agent | `Agents/Marketing-Agent/` | ✅ Yes |
| Multi-Platform-Publishing-Agent | `Agents/Multi-Platform-Publishing-Agent/` | ✅ Yes |
| Operations-Agent | `Agents/Operations-Agent/` | ✅ Yes |
| Product-Agent | `Agents/Product-Agent/` | ✅ Yes |
| Product-Builder-Agent | `Agents/Product-Builder-Agent/` | ✅ Yes |
| Revenue-Agent | `Agents/Revenue-Agent/` | ✅ Yes |
| Sales-Agent | `Agents/Sales-Agent/` | ✅ Yes |
| Strategy-Agent | `Agents/Strategy-Agent/` | ✅ Yes |

**Finding:** 16 agents under root `Agents/` are business-relevant. 3 (COO, CSO, Shared) are not. The business should reference these agents but NOT move them — they belong at the OS level.
