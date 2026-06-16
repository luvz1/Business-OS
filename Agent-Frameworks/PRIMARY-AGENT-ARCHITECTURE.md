# 🏗️ Primary Agent Architecture — Digital Product Business

**Date:** 2026-06-11  
**Designer:** Claude Code  
**Framework Stack:** PydanticAI + OpenAI Agents SDK + CrewAI (specialized)

---

## Architecture Overview

```
                     ┌──────────────────────────────────────────────────────┐
                     │                  BUSINESS-OS SHELL                    │
                     │     Claude Code — Orchestrator & Human Interface     │
                     └──────────┬──────────┬──────────┬────────────────────┘
                                │          │          │
              ┌─────────────────┘          │          └─────────────────┐
              │                            │                            │
     ┌────────▼────────┐        ┌──────────▼──────────┐     ┌──────────▼──────────┐
     │   MCP LAYER     │        │  AGENT FRAMEWORKS   │     │   EXTERNAL APIS     │
     │  (8 Servers)    │        │  (Orchestration)    │     │   (Future)          │
     │                 │        │                     │     │                     │
     │ • Playwright    │        │  PydanticAI ────────┼──┐  │ • Stripe            │
     │ • Firecrawl     │        │  OpenAI Agents SDK ─┼──┤  │ • Gumroad           │
     │ • GSC           │        │  CrewAI ────────────┼──┤  │ • Email API         │
     │ • NotebookLM    │        │  LangGraph ─────────┼──┤  │ • Analytics         │
     │ • GitHub        │        │  AutoGen ────(fix)──┼──┤  │ • Social platforms  │
     │ • Chrome Dev    │        │                     │  │  │                     │
     │ • muapi         │        └─────────────────────┘  │  └─────────────────────┘
     │ • Claude Peers  │                                  │
     └─────────────────┘                                  │
                                                          │
              ┌───────────────────────────────────────────┘
              │
     ┌────────▼────────────────────────────────────────────────────────────────┐
     │                        DIGITAL PRODUCT AGENTS                          │
     │                                                                        │
     │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐ │
     │  │ RESEACH  │  │VALIDATION│  │ PRODUCT  │  │   SEO    │  │ CONTENT  │ │
     │  │  Agent   │  │  Agent   │  │ Creation │  │  Agent   │  │  Agent   │ │
     │  │PydanticAI│  │PydanticAI│  │  Agent   │  │PydanticAI│  │PydanticAI│ │
     │  │          │  │+LangGraph│  │ CrewAI   │  │+GSC MCP  │  │+CrewAI   │ │
     │  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘  └────┬─────┘ │
     │       │              │             │             │             │        │
     │       └──────────────┼─────────────┼─────────────┼─────────────┘        │
     │                      │             │             │                      │
     │  ┌───────────────────▼─────────────▼─────────────▼──────────────────┐  │
     │  │              PUBLISHING AGENT (OpenAI Agents SDK)                │  │
     │  │         Guardrails · Approval Gates · Multi-Channel Dist.        │  │
     │  └────────────────────────────┬────────────────────────────────────┘  │
     │                               │                                       │
     │  ┌────────────────────────────▼────────────────────────────────────┐  │
     │  │              SALES AGENT (OpenAI Agents SDK)                     │  │
     │  │       Handoffs · Campaigns · Analytics · Optimization            │  │
     │  └────────────────────────────────────────────────────────────────┘  │
     └────────────────────────────────────────────────────────────────────┘
```

---

## Agent-to-Framework Mapping

| Agent | Primary Framework | MCP Integration | Key Tools |
|-------|------------------|----------------|-----------|
| **Research** | PydanticAI | Playwright, Firecrawl, NotebookLM | WebSearch, WebFetch, Browser |
| **Validation** | PydanticAI + LangGraph | Firecrawl, NotebookLM | Structured outputs, decision graphs |
| **Product Creation** | CrewAI | GitHub, muapi | Sequential chains, image gen |
| **SEO** | PydanticAI | GSC, Firecrawl, Playwright | GSC analysis, rank tracking |
| **Content** | PydanticAI + CrewAI | muapi, Playwright, NotebookLM | Content gen, image gen, browser |
| **Publishing** | OpenAI Agents SDK | Playwright, GitHub | Guardrails, approval gates, scheduling |
| **Sales** | OpenAI Agents SDK | Playwright, Claude Peers | Handoffs, campaign automation |

---

## 1. Research Agent

**Framework:** PydanticAI (primary)  
**MCP Connections:** Playwright, Firecrawl, NotebookLM, GitHub  

### Architecture

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServer

# Research agent with MCP-powered research tools
research_agent = Agent(
    model='openai:gpt-4o',              # or anthropic:claude-sonnet-4
    system_prompt='You are a market research analyst...',
    tools=[
        MCPServer('npx @playwright/mcp'),     # Browser automation
        MCPServer('npx firecrawl-mcp'),        # Web scraping
        MCPServer('npx notebooklm-mcp'),       # NotebookLM research
    ]
)
```

### Workflow

```
1. DISCOVERY    → Playwright MCP (browse competitor sites, marketplaces)
2. SCRAPE       → Firecrawl MCP (extract competitor data, reviews, pricing)
3. SYNTHESIS    → NotebookLM MCP (organize findings, generate research briefs)
4. OUTPUT       → Pydantic-validated research report (structured, typed)
```

### MCP Tool Usage

| MCP | Purpose |
|-----|---------|
| **Playwright** | Browse competitor landing pages, take screenshots, inspect pricing pages, monitor product listings |
| **Firecrawl** | Deep scrape competitor blogs, knowledge bases, documentation; batch process multiple URLs |
| **NotebookLM** | Organize research into notebooks, generate insights from collected data, maintain research sessions |
| **GitHub** | Search repos for competitor tech stack signals, track open-source tool usage |

---

## 2. Validation Agent

**Framework:** PydanticAI + LangGraph (for decision graphs)  
**MCP Connections:** Firecrawl, NotebookLM, Playwright  

### Architecture

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServer
from langgraph.graph import StateGraph

# Validation agent with structured output
class ValidationResult(BaseModel):
    concept_name: str
    market_demand: Literal['high', 'medium', 'low']
    willingness_to_pay: float  # 0-100 scale
    competitive_intensity: Literal['low', 'medium', 'high']
    viability_score: float     # 0-100
    recommendation: str
    risks: list[str]

validation_agent = Agent(
    model='openai:gpt-4o',
    result_type=ValidationResult,
    tools=[
        MCPServer('npx firecrawl-mcp'),
        MCPServer('npx notebooklm-mcp'),
    ]
)

# LangGraph decision flow for validation pipeline
workflow = StateGraph(ValidationState)
workflow.add_node('research_demand', research_demand)
workflow.add_node('analyze_competition', analyze_competition)
workflow.add_node('assess_viability', assess_viability)
workflow.add_node('human_review', human_review)  # ← human-in-the-loop gate
workflow.add_edge(START, 'research_demand')
workflow.add_conditional_edges('assess_viability', decide_if_review_needed)
```

### Workflow

```
Product Concept
    │
    ▼
┌──────────────────────┐
│ 1. Demand Research   │  PydanticAI + Firecrawl (search volume, trends)
│    (PydanticAI)      │  Playwright (marketplace browse)
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ 2. Competitor Anal.  │  PydanticAI + Firecrawl (competitive landscape)
│    (PydanticAI)      │  Structured output: ValidationResult
└──────────┬───────────┘
           ▼
┌──────────────────────┐
│ 3. Decision Gate     │  LangGraph conditional edge
│    (LangGraph)       │  → HIGH score → auto-approve
│                      │  → MEDIUM score → human review
│                      │  → LOW score → kill with report
└──────────┬───────────┘
           ▼
    Decision: GO / KILL
```

### Human-in-the-Loop

The LangGraph state machine supports pause/resume for human approval at key decision gates. This is critical for validation — the human operator reviews pricing and positioning decisions before they proceed.

---

## 3. Product Creation Agent

**Framework:** CrewAI (sequential chain)  
**MCP Connections:** muapi, GitHub  

### Architecture

```python
from crewai import Agent, Task, Crew, Process

product_strategist = Agent(
    role='Product Strategist',
    goal='Define product features, pricing, and positioning',
    backstory='...',
)

package_designer = Agent(
    role='Package Designer',
    goal='Design product tiers, bundles, and upsell paths',
)

# Sequential product creation pipeline
tasks = [
    Task(description='Research market gap and define MVP features', agent=product_strategist),
    Task(description='Design pricing tiers and packaging', agent=package_designer),
    Task(description='Generate product mockup images', agent=package_designer,
         tools=[MCPServer('npx muapi-cli mcp serve')]),  # muapi for image gen
]

crew = Crew(
    agents=[product_strategist, package_designer],
    tasks=tasks,
    process=Process.sequential,
)
```

### MCP Tool Usage

| MCP | Purpose |
|-----|---------|
| **muapi** | Generate product mockups, feature screenshots, promotional images (flux, Midjourney) |
| **GitHub** | Create product spec repos, track feature requests as issues, manage versioning |

### Production Pipeline

```
┌─────────────────────────────────────────────────────────────────────┐
│                    PRODUCT CREATION PIPELINE                        │
│                                                                     │
│  Research → Feature Definition → Packaging → Mockups → Spec Doc     │
│  (input)    (CrewAI Task 1)      (Task 2)   (Task 3)  (Task 4)    │
│                                                                     │
│  Output: Pydantic-validated ProductSpec                             │
│  { features, tiers, pricing, launch_date, dependencies }            │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 4. SEO Agent

**Framework:** PydanticAI  
**MCP Connections:** GSC, Firecrawl, Playwright  

### Architecture

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServer

seo_agent = Agent(
    model='openai:gpt-4o',
    system_prompt='You are an SEO specialist for digital products...',
    tools=[
        MCPServer('npx suganthan-gsc-mcp'),   # Google Search Console
        MCPServer('npx firecrawl-mcp'),         # Content scraping
        MCPServer('npx @playwright/mcp'),       # Browser SERP inspection
    ]
)
```

### MCP Tool Usage

| MCP | Tools | Purpose |
|-----|-------|---------|
| **GSC** | `site_snapshot`, `quick_wins`, `content_gaps`, `traffic_drops`, `keyword_gap` | SEO performance analysis |
| **Firecrawl** | `scrape`, `search`, `crawl`, `map` | Competitor content analysis |
| **Playwright** | `navigate`, `screenshot`, `evaluate` | SERP position checking |

### Workflows

```
Weekly SEO Audit:
  GSC site_snapshot → identify traffic/ranking changes
  Firecrawl competitor search → find content gaps
  Playwright SERP check → verify actual ranking positions

Content Optimization:
  GSC query_analytics → find underperforming pages
  Firecrawl competitor scrape → benchmark against top results
  PydanticAI → generate optimized meta, headers, structure
```

---

## 5. Content Agent

**Framework:** PydanticAI + CrewAI (for production pipelines)  
**MCP Connections:** muapi, Playwright, NotebookLM  

### Architecture

```python
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServer

# Content creation agent with multi-modal capabilities
content_agent = Agent(
    model='anthropic:claude-sonnet-4-20250514',
    tools=[
        MCPServer('npx muapi-cli mcp serve'),       # Image generation
        MCPServer('npx @playwright/mcp'),            # Browser for research/content preview
        MCPServer('npx notebooklm-mcp'),             # Research organization
    ]
)
```

### Content Production Pipeline

```mermaid
graph LR
    A[Research Brief] --> B[Outline]
    B --> C[Draft]
    C --> D[Image Assets]
    D --> E[SEO Optimize]
    E --> F[Review Gate]
    
    D -->|muapi MCP| G[(Flux/Midjourney)]
    C -->|PydanticAI| H[(Claude/GPT-4o)]
    E -->|GSC MCP| I[(Keyword Data)]
    
    F -->|Approved| J[To Publishing]
    F -->|Revisions| C
```

### MCP Tool Usage

| MCP | Purpose |
|-----|---------|
| **muapi** | Generate feature screenshots, hero images, social graphics, product demos |
| **Playwright** | Preview content rendering, capture reference screenshots |
| **NotebookLM** | Maintain content research notebooks, track editorial ideas |

---

## 6. Publishing Agent

**Framework:** OpenAI Agents SDK (guardrails + approval gates)  
**MCP Connections:** Playwright, GitHub  

### Architecture

```python
from agents import Agent, Runner, InputGuardrail, OutputGuardrail
from agents.mcp import MCPServerStdio
from pydantic import BaseModel

# Publishing approval guardrail
class ContentApproval(BaseModel):
    brand_voice_compliant: bool
    legal_compliant: bool
    seo_optimized: bool
    has_social_draft: bool
    ready_to_publish: bool

publishing_agent = Agent(
    name='Publishing Agent',
    instructions='Review content and manage publishing workflow...',
    output_guardrails=[OutputGuardrail(ContentApproval)],
    tools=[
        MCPServerStdio(params={'command': 'npx', 'args': ['@playwright/mcp']}),
        MCPServerStdio(params={'command': 'npx', 'args': ['@modelcontextprotocol/server-github']}),
    ]
)
```

### Approval Workflow

```
Content Draft from Content Agent
    │
    ▼
┌──────────────────────┐
│ Brand Voice Check    │  InputGuardrail — auto-reject if off-brand
│ (InputGuardrail)     │
└──────────┬───────────┘
           ▼ (pass)
┌──────────────────────┐
│ Legal & Compliance   │  OutputGuardrail — validate before publish
│ (OutputGuardrail)    │
└──────────┬───────────┘
           ▼ (pass)
┌──────────────────────┐
│ Human Approval Gate  │  Manual review step (optional, configurable)
│ (Human-in-the-loop)  │
└──────────┬───────────┘
           ▼ (approved)
┌──────────────────────┐
│ Multi-Channel Push   │  Playwright MCP → publish to platforms
│ (Scheduled)          │  GitHub MCP → commit changelog
└──────────────────────┘
```

### Multi-Channel Distribution

| Channel | Method | Automation |
|---------|--------|------------|
| Website/blog | Playwright MCP (CMS automation) | ✅ Scheduled |
| Email list | Email API (future integration) | 🟡 Pending |
| Social media | Playwright MCP (platform posting) | ✅ Automated |
| Product docs | GitHub MCP (repo update) | ✅ Auto-commit |
| Newsletter | Notify via Publishing Agent | 🟡 Pending |

---

## 7. Sales Agent

**Framework:** OpenAI Agents SDK (handoffs + guardrails)  
**MCP Connections:** Playwright, Claude Peers  

### Architecture

```python
from agents import Agent, Runner, Handoff
from agents.mcp import MCPServerStdio

# Specialized sub-agents with handoffs
email_sales_agent = Agent(
    name='Email Sales',
    instructions='Manage email campaigns, sequences, and automation...',
)

ads_sales_agent = Agent(
    name='Ads Sales',
    instructions='Optimize paid advertising across platforms...',
)

affiliate_agent = Agent(
    name='Affiliate Sales',
    instructions='Manage affiliate partnerships and commissions...',
)

# Main sales agent with handoffs
sales_agent = Agent(
    name='Sales Agent',
    instructions='Orchestrate sales operations and revenue optimization...',
    handoffs=[
        Handoff(agent=email_sales_agent),
        Handoff(agent=ads_sales_agent),
        Handoff(agent=affiliate_agent),
    ],
    tools=[
        MCPServerStdio(params={'command': 'npx', 'args': ['@playwright/mcp']}),
        MCPServerStdio(params={'command': 'npx', 'args': ['claude-peers', 'mcp']}),
    ]
)
```

### Revenue Pipeline

```
┌────────────────────────────────────────────────────────────────────┐
│                        SALES FUNNEL                                │
│                                                                    │
│  Awareness → Interest → Decision → Purchase → Retention → Upsell   │
│    (ads)     (email)   (page)     (auto)    (email)     (offer)   │
│                                                                    │
│  Agent:                                                             │
│  Ads Sales → Email Sales → Sales Agent → Automation → Email → Upsell│
│           (handoff)   (handoff)   (handoff)   (auto)   (handoff)   │
└────────────────────────────────────────────────────────────────────┘
```

### MCP Tool Usage

| MCP | Purpose |
|-----|---------|
| **Playwright** | Monitor ad campaigns, check landing pages, track competitor offers |
| **Claude Peers** | Coordinate with other agent instances, broadcast sales alerts |

### Conversion Optimization Loop

1. **Playwright MCP** → Capture current landing page and ad creatives
2. **PydanticAI** → Analyze conversion friction points (structured output)
3. **OpenAI Agents SDK** → Generate A/B test variants with guardrails
4. **Playwright MCP** → Deploy changes via browser automation
5. **Sales Agent** → Track results, iterate

---

## End-to-End Product Launch Sequence

```
Week 1: Research & Validation
  Research Agent (PydanticAI) → Market analysis, competitor intel, demand signals
  Validation Agent (PydanticAI + LangGraph) → Concept testing, viability score
  Human Gate: Approve concept ✓

Week 2: Product Creation
  Product Creation Agent (CrewAI) → Feature spec, pricing tiers, mockups
  Content Agent (PydanticAI + CrewAI) → Landing page copy, email sequences
  SEO Agent (PydanticAI + GSC MCP) → Keyword strategy, content briefs

Week 3: Production & Review
  Content Agent → Complete all assets (copy, images, videos)
  muapi MCP → Generate product images and promotional visuals
  Publishing Agent (OpenAI Agents SDK) → Guardrail checks, human approval

Week 4: Launch & Sales
  Publishing Agent → Multi-channel distribution
  Sales Agent (OpenAI Agents SDK) → Campaign activation, ad optimization
  SEO Agent → Post-launch monitoring, content optimization
  Claude Peers → Cross-agent coordination
```

---

## Framework Role Summary

| Framework | Role | Why |
|-----------|------|-----|
| **PydanticAI** 🥇 | **Primary** — Research, SEO, Validation, Content creation | Native MCP, typed outputs, multi-provider, lightweight |
| **OpenAI Agents SDK** 🥇 | **Production** — Publishing, Sales | Guardrails, handoffs, tracing, safety gates |
| **CrewAI** 🥈 | **Sequential Pipelines** — Product creation, Content production | Role-based agent chains, training mode |
| **LangGraph** 🥉 | **Decision Graphs** — Validation gates, approval workflows | Human-in-the-loop, conditional branching |
| **AutoGen** ❌ | **Not recommended** — Needs provider packages installed | Broken: no LLM, no MCP, small ecosystem |

---

## MCP-to-Agent Dependency Graph

```
                    ┌──────────────────┐
                    │   Playwright     │◄──── Research, SEO, Content,
                    │   MCP v0.0.76   │       Publishing, Sales
                    └──────────────────┘
                           ▲
                           │
                    ┌──────┴──────┐
               ┌────┤ Firecrawl   ├────┐
               │    │ MCP v3.20.4 │    │
               │    └─────────────┘    │
               │                      │
    ┌──────────▼──┐           ┌───────▼────────┐
    │  GSC MCP    │           │   NotebookLM    │
    │  v2.2.2     │           │   MCP v2.0.0    │
    │  └── SEO    │           │   └── Research  │
    └─────────────┘           └────────────────┘
               ▲                      ▲
               │                      │
    ┌──────────┴──┐           ┌───────┴────────┐
    │   muapi     │           │    GitHub      │
    │   MCP       │           │    MCP         │
    │   v0.2.5    │           │    v2025.4.8   │
    │   └──Content│           │    └──Product  │
    └─────────────┘           └────────────────┘

    Claude Peers MCP v0.8.3 ── Cross-agent communication hub
    Chrome DevTools MCP ────── Debugging & performance analysis
```

---

## Recommended Setup Order

### Phase 1: Foundation (Week 1)
1. [ ] Set API keys for PydanticAI (OPENAI, ANTHROPIC, GEMINI)
2. [ ] Set API key for OpenAI Agents SDK (OPENAI)
3. [ ] Fix AutoGen (install openai + tiktoken) or deprecate
4. [ ] Configure GSC MCP (Google Cloud OAuth)
5. [ ] Configure Firecrawl API key
6. [ ] Configure muapi API key

### Phase 2: Research & Validation (Week 2)
7. [ ] Build Research Agent using PydanticAI + Playwright + Firecrawl
8. [ ] Build Validation Agent using PydanticAI + LangGraph decision gates
9. [ ] Test: Market scan → competitor analysis → viability report

### Phase 3: Product & Content (Week 3)
10. [ ] Build Product Creation Agent using CrewAI sequential pipeline
11. [ ] Build Content Agent using PydanticAI + CrewAI hybrid
12. [ ] Build SEO Agent using PydanticAI + GSC MCP
13. [ ] Test: End-to-end product creation flow

### Phase 4: Publishing & Sales (Week 4)
14. [ ] Build Publishing Agent using OpenAI Agents SDK + guardrails
15. [ ] Build Sales Agent using OpenAI Agents SDK + handoffs
16. [ ] Test: Full launch sequence from concept → published → selling

### Phase 5: Automation & Scale (Ongoing)
17. [ ] Configure Claude Peers for cross-agent communication
18. [ ] Set up recurring workflows (daily SEO audit, weekly content)
19. [ ] Implement A/B testing pipeline via Sales Agent
20. [ ] Add human-in-the-loop approval gates at critical points

---

## Architecture Principles

1. **Framework Right for the Job** — Not one framework to rule them all. Each agent uses the framework best suited to its task (PydanticAI for MCP-heavy agents, OpenAI SDK for safety-critical agents, CrewAI for sequential pipelines).

2. **MCP as Universal Tool Interface** — All agents connect to the same MCP server pool. A server configured once (Playwright, GSC, Firecrawl) is available to any agent that needs it.

3. **Typed Data Between Agents** — Agent outputs are Pydantic-validated schemas. Research → Validation → Product Creation passes structured data, not raw text. This catches errors at boundaries.

4. **Human-in-the-Loop at Gates** — Not every step needs human review. Approval gates are placed at decision points: concept approval, pricing sign-off, publishing authorization.

5. **Safety First for Outbound Actions** — The Publishing and Sales agents use OpenAI Agents SDK guardrails because they touch external systems. Read-only agents (Research, SEO) use lighter frameworks.

6. **Async Where Practical** — Research runs can be async (scan market while content is being created). The architecture supports parallel agent execution via the task queue.

---

## Installation Paths

```powershell
# Framework environments
Agent-Frameworks\PydanticAI\.venv\Scripts\activate
Agent-Frameworks\OpenAI-Agents\.venv\Scripts\activate
Agent-Frameworks\CrewAI\.venv\Scripts\activate

# MCP servers (from any environment)
npx @playwright/mcp           # Browser automation
npx firecrawl-mcp              # Web scraping
npx suganthan-gsc-mcp          # Google Search Console
npx muapi-cli mcp serve        # Image generation
npx @modelcontextprotocol/server-github   # GitHub API
npx notebooklm-mcp             # Research notebooks
npx claude-peers mcp           # Agent communication
npx chrome-devtools-mcp        # Browser debugging
```

---

*Designed by Claude Code · Phase 2 Agent Architecture · Digital Products Business*
