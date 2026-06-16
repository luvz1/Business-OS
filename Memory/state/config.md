# Runtime Configuration

> **Purpose:** Record runtime configuration decisions, agent requirements, and skill mappings.
> **Owner:** Repository Architecture
> **Last Updated:** 2026-06-16

## Base Runtime Settings

| Setting | Value | Notes |
|---------|-------|-------|
| Python version | 3.11+ | All agent venvs |
| MCP config location (canonical) | `Business-OS/.mcp.json` | Portable — NOT in `~/.claude.json` |
| MCP config mirror | `MCP/.mcp.json` | Workspace tool compat |
| Config boundary validator | `Scripts/validate_config_boundary.py` | Run after any MCP change |
| Portal boundary rule | `~/.claude.json` must have `mcpServers: {}` | Governance enforced — see CLAUDE.md §18.8 |
| Agent documentation | `Agents/<Name>/` | Per-agent |
| Agent validation script | `Scripts/validate_agents.py` | Run with `--agent <name>` |
| ECC skill origin | `Skills/ecc/` | External reference files |
| CVV skill origin | `Skills/cvv/` | Claude Video Vision reference files |
| Agent total | 14 | 8 original + 6 new (Phase 9) |
| Agent-local skill definitions | 66 | Phase 10 (56) + Phase 11 last30days (5) + Phase 11 gse-search (5) |
| External skills referenced | 21 ECC + 2 CVV + 1 last30days | Cross-referenced from agent skill files |

---

## Agent Runtime Requirements

### Content-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, Firecrawl, GSC, WoopSocial | Configured |
| ECC Skills | content-engine, article-writing, brand-voice, crosspost | Mapped |
| Phase 10 Skills | 5 (content-engine, article-writing, brand-voice, keyword-extraction, sentiment-analysis) | Operational |
| Phase 11 MCP | WoopSocial (13 tools) | Registered — crossposting, brand voice compliance |
| Phase 11 Skill | last30days-skill (cross-platform trend research, 14+ sources) | Operational — content ideation, hook discovery |
| Phase 11 Skill | gse-search (Google-powered search operations) | Operational — content gap analysis, SEO keyword discovery |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Content-Auditor

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, WebFetch, Grep, Glob, Read, Write, Edit, GSC, Firecrawl | Configured |
| ECC Skills | brand-voice | Mapped |
| Phase 10 Skills | 2 (brand-voice-compliance, quality-review) | Operational |
| Workflow | `.claude/workflows/content-audit-workflow.js` | Executable |
| Framework | Claude Code Workflow | Active |
| Entry Point | `./content-audit-workflow.js` | Path parameter: `--path <content-file>` |

### Research-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | Firecrawl, WebSearch, NotebookLM | Configured |
| ECC Skills | deep-research, data-scraper-agent | Mapped |
| Phase 10 Skills | 5 (competitor-profiling, data-scraper, deep-research, summarization, exa-search) | Operational |
| Phase 11 Skill | last30days-skill (cross-platform trend research, 14+ sources) | Operational — topic discovery, market intelligence |
| Phase 11 Skill | gse-search (Google-powered search operations) | Operational — market research, trend detection |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |
| Env Optional | EXA_API_KEY | For exa-search neural search |

### Product-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, Firecrawl | Configured |
| ECC Skills | blueprint, architecture-decision-records | Mapped |
| Phase 10 Skills | 4 (product-validation, roadmap-generation, blueprint, architecture-decisions) | Operational |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Marketing-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, Firecrawl, Browser, WoopSocial | Configured |
| ECC Skills | email-ops, crosspost | Mapped |
| Phase 10 Skills | 5 (campaign-orchestration, audience-segmentation, email-ops, ad-optimization, crosspost) | Operational |
| Phase 11 MCP | WoopSocial (13 tools) | Registered — campaign scheduling, ad optimization |
| Phase 11 Skill | last30days-skill (cross-platform trend research, 14+ sources) | Operational — campaign research, trend-jack detection |
| Phase 11 Skill | gse-search (Google-powered search operations) | Operational — campaign research, audience insights |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Operations-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | GitHub, WebSearch | Configured |
| ECC Skills | automation-audit-ops, benchmark | Mapped |
| Phase 10 Skills | 4 (workflow-mapping, compliance-checks, automation-audit, benchmark) | Operational |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Automation-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | GitHub, Playwright, Firecrawl | Configured |
| ECC Skills | agent-harness-construction, continuous-agent-loop, dynamic-workflow-mode, canary-watch | Mapped |
| Phase 10 Skills | 5 (api-orchestration, error-handling, agent-harness, continuous-loop, monitoring) | Operational |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Launch-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, Firecrawl | Configured |
| ECC Skills | crosspost, content-engine | Mapped |
| Phase 10 Skills | 3 (launch-asset-creation, distribution-scheduling, crosspost) | Operational |
| Framework | OpenAI Agents SDK | Configured |
| Entry Point | agent.py | Not implemented |
| Env Required | OPENAI_API_KEY | Documented |

### Sales-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, Chrome DevTools, WoopSocial | Configured |
| ECC Skills | email-ops, crosspost | Mapped |
| Phase 10 Skills | 5 (funnel-scoring, crm-integration, affiliate-tracking, email-ops, crosspost) | Operational |
| Phase 11 MCP | WoopSocial (13 tools) | Registered — affiliate promotions, offer distribution |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Video-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | Playwright, Chrome DevTools, WoopSocial | Configured |
| Plugin Server | claude-video-vision | Mapped |
| CVV Skills | video-perception, frame-describer | Mapped |
| ECC Skills | content-engine | Mapped |
| System Deps | ffmpeg, yt-dlp | Documented |
| Phase 10 Skills | 3 (video-perception, frame-describer, multimodal-analysis) | Operational |
| Phase 11 MCP | WoopSocial (13 tools) | Registered — UGC video distribution |
| Framework | None (markdown-based + CVV plugin) | Documentation only |
| Entry Point | `/watch-video` command | Uses CVV plugin |
| Env Optional | GEMINI_API_KEY, OPENAI_API_KEY | For CVV backends |

### Finance-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch | Configured |
| ECC Skills | benchmark, cost-aware-llm-pipeline, finance-billing-ops | Mapped |
| Phase 10 Skills | 4 (cost-benchmarking, cost-aware-llm-pipeline, finance-billing-ops, revenue-forecasting) | Operational |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Analytics-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch | Configured |
| ECC Skills | benchmark, context-budget, cost-tracking | Mapped |
| Phase 10 Skills | 4 (kpi-reporting, dashboard-generation, trend-analysis, benchmark) | Operational |
| Phase 11 Skill | last30days-skill (cross-platform trend research, 14+ sources) | Operational — trend velocity analysis, SQLite persistence |
| Phase 11 Skill | gse-search (Google-powered search operations) | Operational — trend velocity tracking, benchmark validation |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Education-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, Firecrawl | Configured |
| ECC Skills | content-engine, article-writing, brand-voice | Mapped |
| Phase 10 Skills | 4 (curriculum-design, adaptive-learning, quiz-generation, lesson-creation) | Operational |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

### Ecommerce-Agent

| Requirement | Value | Status |
|-------------|-------|--------|
| MCP Servers | WebSearch, Firecrawl, WoopSocial | Configured |
| ECC Skills | email-ops, crosspost | Mapped |
| Phase 10 Skills | 4 (product-listing-optimization, checkout-funnel-analysis, email-ops, crosspost) | Operational |
| Phase 11 MCP | WoopSocial (13 tools) | Registered — product promotions, abandoned cart campaigns |
| Framework | None (markdown-based) | Documentation only |
| Entry Point | None | Not implemented |

---

## ECC Skill Mapping Summary

| ECC Skill | Origin Agent | Business-OS Agent Mapping | Priority |
|-----------|-------------|--------------------------|----------|
| content-engine | ECC | Content-Agent, Video-Agent, Education-Agent | High |
| article-writing | ECC | Content-Agent, Education-Agent | High |
| brand-voice | ECC | Content-Agent, Content-Auditor, Education-Agent | High |
| deep-research | ECC | Research-Agent | High |
| data-scraper-agent | ECC | Research-Agent | High |
| email-ops | ECC | Marketing-Agent, Sales-Agent, Ecommerce-Agent | High |
| benchmark | ECC | Operations-Agent, Finance-Agent, Analytics-Agent | High |
| cost-aware-llm-pipeline | ECC | Finance-Agent | High |
| finance-billing-ops | ECC | Finance-Agent | High |
| crosspost | ECC | Content-Agent, Marketing-Agent, Sales-Agent, Ecommerce-Agent, Launch-Agent | Medium |
| context-budget | ECC | All Agents, Analytics-Agent | Medium |
| cost-tracking | ECC | Analytics-Agent | Medium |
| automation-audit-ops | ECC | Operations-Agent | Medium |
| agent-harness-construction | ECC | Automation-Agent | Medium |
| continuous-agent-loop | ECC | Automation-Agent | Medium |
| agentic-engineering | ECC | All Agents | Medium |
| blueprint | ECC | Product-Agent | Medium |
| architecture-decision-records | ECC | Product-Agent | Low |
| dynamic-workflow-mode | ECC | Automation-Agent | Low |
| canary-watch | ECC | Automation-Agent | Low |
| error-handling | ECC | All Agents | Low |
| coding-standards | ECC | All Agents, docs/ | Low |

**ECC Repository:** https://github.com/affaan-m/ecc (MIT license)
**Local Reference:** `Skills/ecc/<skill-name>/SKILL.md`

---

## Claude Video Vision Skill Mapping

| CVV Skill | Origin Agent | Business-OS Agent Mapping | Priority |
|-----------|-------------|--------------------------|----------|
| video-perception | CVV plugin | Video-Agent | High |
| frame-describer | CVV plugin (agent) | Video-Agent | High |

**CVV Repository:** https://github.com/jordanrendric/claude-video-vision (MIT license)
**Local Reference:** `Skills/cvv/<skill-name>/SKILL.md`

---

## Agent Dependency Relationships

### Content Creation Chain
```
Research-Agent (research) → Product-Agent (validate)
  → Content-Agent (create) → Content-Auditor (review)
    → Marketing-Agent (distribute) → Analytics-Agent (track)
```

### Sales & Revenue Chain
```
Product-Agent (product) → Ecommerce-Agent (list)
  → Sales-Agent (sell) → Finance-Agent (track)
    → Analytics-Agent (report)
```

### Video Production Chain
```
Content-Agent (brief) → Video-Agent (produce)
  → Marketing-Agent (distribute) → Analytics-Agent (measure)
```

### Education Content Chain
```
Research-Agent (research) → Education-Agent (create)
  → Content-Agent (publish) → Marketing-Agent (sell)
    → Video-Agent (video lessons)
```

### Operations & Automation
```
Operations-Agent (audit) → Automation-Agent (implement)
  → Analytics-Agent (monitor)
```

---

## Agent Implementation Status

| Agent | Documentation | Executable Workflow | Phase 10 Skills | ECC Skills | CVV Skills | MCP Servers | Phase 11 MCP | Phase 11 Skill | Framework |
|-------|:------------:|:------------------:|:---------------:|:----------:|:----------:|:-----------:|:------------:|:--------------:|-----------|
| Content-Auditor | ✅ | ✅ `content-audit-workflow.js` | ✅ 2 operational | ✅ 1 | — | 9 base | — | — | Claude Code Workflow |
| Content-Agent | ✅ | ❌ | ✅ 7 operational | ✅ 4 | — | 3 base | ✅ WoopSocial | ✅ last30days + gse-search | Documentation only |
| Research-Agent | ✅ | ❌ | ✅ 6 operational | ✅ 3 | — | 3 base | — | ✅ last30days + gse-search | Documentation only |
| Product-Agent | ✅ | ❌ | ✅ 4 operational | ✅ 2 | — | 2 base | — | — | Documentation only |
| Marketing-Agent | ✅ | ❌ | ✅ 7 operational | ✅ 2 | — | 3 base | ✅ WoopSocial | ✅ last30days + gse-search | Documentation only |
| Operations-Agent | ✅ | ❌ | ✅ 4 operational | ✅ 2 | — | 2 base | — | — | Documentation only |
| Automation-Agent | ✅ | ❌ | ✅ 5 operational | ✅ 5 | — | 3 base | — | — | Documentation only |
| Launch-Agent | ✅ | ❌ | ✅ 3 operational | ✅ 2 | — | 2 base | — | — | OpenAI Agents SDK |
| Sales-Agent | ✅ | ❌ | ✅ 5 operational | ✅ 2 | — | 2 base | ✅ WoopSocial | — | Documentation only |
| Video-Agent | ✅ | ❌ | ✅ 3 operational | ✅ 1 | ✅ 2 | 2 base + CVV plugin | ✅ WoopSocial | — | CVV + docs |
| Finance-Agent | ✅ | ❌ | ✅ 4 operational | ✅ 3 | — | 1 base | — | — | Documentation only |
| Analytics-Agent | ✅ | ❌ | ✅ 6 operational | ✅ 3 | — | 1 base | — | ✅ last30days + gse-search | Documentation only |
| Education-Agent | ✅ | ❌ | ✅ 4 operational | ✅ 3 | — | 2 base | — | — | Documentation only |
| Ecommerce-Agent | ✅ | ❌ | ✅ 4 operational | ✅ 2 | — | 2 base | ✅ WoopSocial | — | Documentation only |

---

## Business Unit → Agent Coverage

| Business Unit | Covered By |
|---------------|------------|
| UGC Business | Research-Agent, Content-Agent, Video-Agent, Marketing-Agent, Analytics-Agent |
| Affiliate Marketing Business | Research-Agent, Sales-Agent, Marketing-Agent, Finance-Agent, Analytics-Agent |
| Agency Business | Sales-Agent, Operations-Agent, Automation-Agent, Finance-Agent, Analytics-Agent |
| AI Automation Business | Automation-Agent, Operations-Agent, Marketing-Agent, Analytics-Agent |
| Content Media Business | Content-Agent, Video-Agent, Marketing-Agent, Analytics-Agent, Research-Agent |
| Digital Products Business | Product-Agent, Ecommerce-Agent, Sales-Agent, Finance-Agent, Analytics-Agent |
| Ecommerce Business | Ecommerce-Agent, Sales-Agent, Marketing-Agent, Finance-Agent, Analytics-Agent |
| Education Business | Education-Agent, Video-Agent, Content-Agent, Marketing-Agent, Analytics-Agent |

---

## MCP Server Requirements

| MCP Server | Used By Agents | Required |
|------------|----------------|----------|
| web_search | All agents | Yes |
| firecrawl | Research-Agent, Content-Agent, Marketing-Agent, Product-Agent, Education-Agent, Ecommerce-Agent, Automation-Agent, Launch-Agent | Yes |
| chrome-devtools | Sales-Agent, Video-Agent, Marketing-Agent | Yes |
| playwright | Video-Agent, Automation-Agent | Yes |
| github | Operations-Agent, Automation-Agent | Yes |
| gsc | Content-Agent, Content-Auditor | Yes |
| notebooklm | Research-Agent | Yes |
| claude-video-vision (plugin) | Video-Agent | Yes (requires plugin install) |
| woopsocial | Content-Agent, Marketing-Agent, Sales-Agent, Video-Agent, Ecommerce-Agent | Yes (requires API key) |

---

## Validation Script Config

The validation script (`Scripts/validate_agents.py`) enforces:

- **Required files:** README.md, config.json, role.md, goals.md, memory.md, tools.md, workflows.md
- **Required directories:** workflows/, skills/, tests/
- **Config validation:** agent.name, agent.domain, runtime.framework, dependencies.mcp_servers, workflows array, inputs.primary, outputs.primary
- **Excluded:** _Template, Shared

Run: `python Scripts/validate_agents.py [--agent <name>] [--fix] [--json]`

---

## Phase 10 — Operational Skill Definition Mapping

### Per-Agent Skill Counts

| Agent | Skill File | Source | Phase 10 Skill |
|-------|-----------|--------|----------------|
| **Research-Agent** | `skills/competitor-profiling.md` | ECC (deep-research) | Competitor Profiling |
| | `skills/data-scraper.md` | ECC (data-scraper-agent) | Data Scraper |
| | `skills/deep-research.md` | ECC (deep-research) | Deep Research |
| | `skills/summarization.md` | Native | Summarization |
| | `skills/exa-search.md` | ECC (exa-search) | Exa Search |
| | `skills/last30days-skill.md` | last30days-skill (external) | Cross-Platform Trend Research |
| **Content-Agent** | `skills/content-engine.md` | ECC | Content Engine |
| | `skills/article-writing.md` | ECC | Article Writing |
| | `skills/brand-voice.md` | ECC | Brand Voice |
| | `skills/keyword-extraction.md` | Native | Keyword Extraction |
| | `skills/sentiment-analysis.md` | Native | Sentiment Analysis |
| | `skills/last30days-skill.md` | last30days-skill (external) | Cross-Platform Trend Research |
| **Content-Auditor** | `skills/brand-voice-compliance.md` | ECC (brand-voice) | Brand Voice Compliance |
| | `skills/quality-review.md` | Native | Quality Review |
| **Marketing-Agent** | `skills/campaign-orchestration.md` | Native | Campaign Orchestration |
| | `skills/audience-segmentation.md` | Native | Audience Segmentation |
| | `skills/email-ops.md` | ECC | Email Ops |
| | `skills/ad-optimization.md` | Native | Ad Optimization |
| | `skills/crosspost.md` | ECC | Crosspost |
| | `skills/last30days-skill.md` | last30days-skill (external) | Cross-Platform Trend Research |
| **Sales-Agent** | `skills/funnel-scoring.md` | Native | Funnel Scoring |
| | `skills/crm-integration.md` | Native | CRM Integration |
| | `skills/affiliate-tracking.md` | Native | Affiliate Tracking |
| | `skills/email-ops.md` | ECC | Email Ops |
| | `skills/crosspost.md` | ECC | Crosspost |
| **Video-Agent** | `skills/video-perception.md` | CVV | Video Perception |
| | `skills/frame-describer.md` | CVV | Frame Describer |
| | `skills/multimodal-analysis.md` | Native | Multimodal Analysis |
| **Finance-Agent** | `skills/cost-benchmarking.md` | ECC (benchmark) | Cost Benchmarking |
| | `skills/cost-aware-llm-pipeline.md` | ECC | Cost-Aware LLM Pipeline |
| | `skills/finance-billing-ops.md` | ECC | Finance Billing Ops |
| | `skills/revenue-forecasting.md` | Native | Revenue Forecasting |
| **Analytics-Agent** | `skills/kpi-reporting.md` | Native | KPI Reporting |
| | `skills/dashboard-generation.md` | Native | Dashboard Generation |
| | `skills/trend-analysis.md` | Native | Trend Analysis |
| | `skills/benchmark.md` | ECC | Benchmark |
| | `skills/last30days-skill.md` | last30days-skill (external) | Cross-Platform Trend Research |
| **Operations-Agent** | `skills/workflow-mapping.md` | Native | Workflow Mapping |
| | `skills/compliance-checks.md` | Native | Compliance Checks |
| | `skills/automation-audit.md` | Native | Automation Audit |
| | `skills/benchmark.md` | ECC | Benchmark |
| **Automation-Agent** | `skills/api-orchestration.md` | Native | API Orchestration |
| | `skills/error-handling.md` | ECC | Error Handling |
| | `skills/agent-harness.md` | ECC | Agent Harness |
| | `skills/continuous-loop.md` | ECC | Continuous Loop |
| | `skills/monitoring.md` | Native | Monitoring |
| **Product-Agent** | `skills/product-validation.md` | Native | Product Validation |
| | `skills/roadmap-generation.md` | Native | Roadmap Generation |
| | `skills/blueprint.md` | ECC | Blueprint |
| | `skills/architecture-decisions.md` | Native | Architecture Decisions |
| **Education-Agent** | `skills/curriculum-design.md` | Native | Curriculum Design |
| | `skills/adaptive-learning.md` | Native | Adaptive Learning |
| | `skills/quiz-generation.md` | Native | Quiz Generation |
| | `skills/lesson-creation.md` | ECC (article-writing) | Lesson Creation |
| **Ecommerce-Agent** | `skills/product-listing-optimization.md` | Native | Product Listing Optimization |
| | `skills/checkout-funnel-analysis.md` | Native | Checkout Funnel Analysis |
| | `skills/email-ops.md` | ECC | Email Ops |
| | `skills/crosspost.md` | ECC | Crosspost |
| **Launch-Agent** | `skills/launch-asset-creation.md` | Native | Launch Asset Creation |
| | `skills/distribution-scheduling.md` | Native | Distribution Scheduling |
| | `skills/crosspost.md` | ECC | Crosspost |

### Skill Source Summary

| Source | Count | Agents Covered |
|--------|-------|----------------|
| **Native** (Business-OS authored) | 27 | All 14 agents |
| **ECC** (external reference) | 27 | 14 agents, 21 unique ECC skills |
| **CVV** (Claude Video Vision) | 2 | Video-Agent |
| **last30days-skill** (external — community) | 1 (×4 agent-local) | Research-Agent, Analytics-Agent, Marketing-Agent, Content-Agent |
| **Total** | **61** | **14 agents** |

---

## Phase 11 — WoopSocial MCP Integration

### WoopSocial Overview

| Field | Value |
|-------|-------|
| **Server** | WoopSocial Social Media MCP |
| **Type** | Remote HTTP MCP |
| **Endpoint** | `https://api.woopsocial.com/mcp?api_key=...` |
| **Auth** | API Key (configured in `.env` as `WOOP_API_KEY`) |
| **Pricing** | $19/month (unlimited posts, 20 accounts) |
| **Supported Platforms** | Facebook, Instagram, LinkedIn, Pinterest, YouTube, TikTok, X/Twitter |

### Available Tools (13)

| Tool | Purpose |
|------|---------|
| `createPost` | Publish or schedule content to connected social accounts |
| `validatePost` | Return status and post ID after creation |
| `createUploadSession` | Upload images/videos to WoopSocial servers |
| `completeUploadSession` | Finalize an upload for attachment to a post |
| `listProjects` | Return project IDs tied to the account |
| `listSocialAccounts` | List all social accounts linked to a project |
| `listSocialAccountPosts` | Overview of upcoming and past posts |
| `createOAuthAuthorization` | Generate sign-in link to connect a platform account |
| `getPost` | Look up a post by ID |
| `getHealth` | Check server connection status |
| `getSocialAccountPlatformInputs` | Platform-specific settings (e.g., TikTok video requirements) |
| `deletePost` | Remove an unpublished post |
| Webhook tools | `createWebhookEndpoint`, `deleteWebhookEndpoint`, `listWebhookEndpoints` |

### Agent Mapping

| Agent | WoopSocial Tools Used | Primary Use Case |
|-------|----------------------|------------------|
| **Content-Agent** | createPost, createUploadSession, completeUploadSession, listSocialAccountPosts, getPost, validatePost | Crossposting content with brand voice compliance |
| **Marketing-Agent** | createPost, createUploadSession, completeUploadSession, listSocialAccountPosts, createOAuthAuthorization, deletePost | Campaign orchestration, ad optimization scheduling |
| **Sales-Agent** | createPost, listSocialAccountPosts, getPost, createOAuthAuthorization | Affiliate promotions, offer distribution on social |
| **Video-Agent** | createUploadSession, completeUploadSession, createPost, getSocialAccountPlatformInputs | UGC video distribution, platform-specific video formatting |
| **Ecommerce-Agent** | createPost, createUploadSession, completeUploadSession, listSocialAccountPosts, getPost | Product listing promotions, abandoned cart campaigns |

---

## Phase 11 (External Skill) — last30days-skill Integration

### Skill Overview

| Field | Value |
|-------|-------|
| **Skill** | last30days-skill |
| **Source** | github.com/mvanhorn/last30days-skill |
| **Version** | v3.3.0 (MIT, 42.5k stars) |
| **Install** | `npx skills add mvanhorn/last30days-skill -g` |
| **Centralized Ref** | `Skills/last30days/SKILL.md` |
| **Purpose** | Cross-platform time-bounded research and trend detection across 14+ sources |
| **Dependencies** | Python 3.12+, Brave Search API key, yt-dlp |
| **Auth Required** | `BRAVE_API_KEY` (2,000 free queries/month); optional: ScrapeCreators, OpenRouter |

### Agent Mapping

| Agent | Local File | Primary Use Case |
|-------|-----------|------------------|
| **Research-Agent** | `skills/last30days-skill.md` | Topic discovery, competitor monitoring, market intelligence |
| **Analytics-Agent** | `skills/last30days-skill.md` | Trend velocity, cross-platform sentiment, SQLite persistence |
| **Marketing-Agent** | `skills/last30days-skill.md` | Campaign research via social signals, trend-jack detection |
| **Content-Agent** | `skills/last30days-skill.md` | Content ideation from engagement data, hook discovery |

### Sources (14+)

Reddit, X/Twitter, YouTube, Hacker News, Polymarket, GitHub, TikTok, Instagram, Threads, Bluesky, Pinterest, Digg, Perplexity Sonar, Web (Brave Search)

### Key Features Mapped to Agents

| Feature | Agent Benefit |
|---------|---------------|
| Intelligent Search (v3) | Research-Agent — identity resolution before searching |
| Best Takes (humor/virality judge) | Content-Agent — discover winning hooks |
| Cross-Source Cluster Merging | Analytics-Agent — deduplicate trend signals across platforms |
| Single-Pass Comparisons | Marketing-Agent — compare competitive positioning |
| Auto-Discovered Competitors | Research-Agent — discover unknown competitors |
| GitHub Person Mode | Research-Agent — competitor dev velocity analysis |
| ELI5 Mode | Content-Agent — simplify complex topics for audiences |
| Trend Monitoring (`--store`) | Analytics-Agent — SQLite persistence for trend analysis |
