# 🧠 Installed Skills

> **Owned By:** Infrastructure-Agent · **Last Updated:** 2026-06-10

---

## Active Skills

| Skill | Trigger | Purpose | Status |
|---|---|---|---|
| System Query | `/query` | Query system documentation and status | Active |
| Agent Dispatch | `/agent` | Route tasks to specific agent | Active |
| Content Engine | context | Platform-native content creation (ECC) | Referenced |
| Article Writing | context | Article composition and editing (ECC) | Referenced |
| Brand Voice | context | Voice/style profile creation (ECC) | Referenced |
| Deep Research | context | Multi-source research with synthesis (ECC) | Referenced |
| Data Scraper Agent | context | Automated data collection (ECC) | Referenced |
| Email Ops | context | Email triage, drafting, send verification (ECC) | Referenced |
| Crosspost | context | Multi-platform content distribution (ECC) | Referenced |
| Context Budget | context | Context window auditing (ECC) | Referenced |
| Video Perception | context | Video frame/audio analysis (CVV) | Referenced |
| Frame Describer | context | Frame-to-text descriptions (CVV) | Referenced |

---

## ECC Skills (External Reference)

21 ECC skills mapped to Business-OS agents. See `Skills/ECC-SKILL-MAP.md` and `Skills/ecc/` for details.

| Skill | Agent Mapping | Priority | Source |
|-------|--------------|----------|--------|
| content-engine | Content-Agent, Video-Agent, Education-Agent | High | `Skills/ecc/content-engine/` |
| article-writing | Content-Agent, Education-Agent | High | `Skills/ecc/article-writing/` |
| brand-voice | Content-Agent, Content-Auditor, Education-Agent | High | `Skills/ecc/brand-voice/` |
| deep-research | Research-Agent | High | `Skills/ecc/deep-research/` |
| data-scraper-agent | Research-Agent | High | `Skills/ecc/data-scraper-agent/` |
| email-ops | Marketing-Agent, Sales-Agent, Ecommerce-Agent | High | `Skills/ecc/email-ops/` |
| benchmark | Operations-Agent, Finance-Agent, Analytics-Agent | Medium | `Skills/ecc/benchmark/` |
| crosspost | Content-Agent, Marketing-Agent, Sales-Agent, Ecommerce-Agent | Medium | `Skills/ecc/crosspost/` |
| context-budget | All Agents, Analytics-Agent | Medium | `Skills/ecc/context-budget/` |
| automation-audit-ops | Operations-Agent | Medium | `Skills/ecc/automation-audit-ops/` |
| agent-harness-construction | Automation-Agent | Medium | `Skills/ecc/agent-harness-construction/` |
| continuous-agent-loop | Automation-Agent | Medium | `Skills/ecc/continuous-agent-loop/` |
| agentic-engineering | All Agents | Medium | `Skills/ecc/agentic-engineering/` |
| blueprint | Product-Agent | Medium | `Skills/ecc/blueprint/` |
| architecture-decision-records | Product-Agent | Low | `Skills/ecc/architecture-decision-records/` |
| cost-aware-llm-pipeline | Finance-Agent | High | `Skills/ecc/cost-aware-llm-pipeline/` |
| finance-billing-ops | Finance-Agent | High | `Skills/ecc/finance-billing-ops/` |
| cost-tracking | Analytics-Agent | Medium | `Skills/ecc/cost-tracking/` |
| dynamic-workflow-mode | Automation-Agent | Low | `Skills/ecc/dynamic-workflow-mode/` |
| canary-watch | Automation-Agent | Low | `Skills/ecc/canary-watch/` |
| error-handling | All Agents | Low | `Skills/ecc/error-handling/` |
| coding-standards | All Agents, docs/ | Low | `Skills/ecc/coding-standards/` |

Origin: https://github.com/affaan-m/ecc (MIT license)

---

## Claude Video Vision Skills (External Plugin)

2 CVV skills mapped to Video-Agent. See `Skills/cvv/` for details.

| Skill | Agent Mapping | Priority | Source |
|-------|--------------|----------|--------|
| video-perception | Video-Agent | High | `Skills/cvv/video-perception/` |
| frame-describer | Video-Agent | High | `Skills/cvv/frame-describer/` |

Origin: https://github.com/jordanrendric/claude-video-vision (MIT license)
Requires: ffmpeg, yt-dlp (optional), Gemini/Whisper/OpenAI API key

---

## Planned Skills

| Skill | Target Date | Description |
|---|---|---|
| Audit Runner | 2026-07 | Run system health audits on demand |
| Content Generator | 2026-07 | Generate content from system templates |
| Report Builder | 2026-08 | Build custom metric reports from dashboard data |
| Workflow Designer | 2026-08 | Visual workflow creation and modification |
