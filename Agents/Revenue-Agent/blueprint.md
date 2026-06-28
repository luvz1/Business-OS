# 💰 Revenue Agent System — Blueprint

**Date:** 2026-06-11  
**Objective:** Design a 9-agent Digital Product Business revenue system optimized for generating revenue within 30 days.  
**Philosophy:** Reuse skills first. Minimum new code. Fastest path to first sale.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Discovery["🔍 Discovery Layer"]
        TH[Trend Hunter Agent]
        MV[Market Validation Agent]
        PR[Product Research Agent]
    end

    subgraph Creation["⚡ Creation Layer"]
        PC[Product Creation Agent]
        SE[SEO Agent]
    end

    subgraph Distribution["📤 Distribution Layer"]
        CA[Content Agent]
        SM[Social Media Agent]
        PA[Publishing Agent]
    end

    subgraph Monetization["💵 Monetization Layer"]
        SA[Sales Agent]
    end

    TH --> MV --> PR --> PC
    PC --> CA --> SE
    CA --> SM
    PC --> PA
    CA --> PA
    SE --> PA
    PA --> SA
    SM --> SA
    
    style TH fill:#6366f1,color:#fff
    style MV fill:#6366f1,color:#fff
    style PR fill:#6366f1,color:#fff
    style PC fill:#10b981,color:#fff
    style SE fill:#f59e0b,color:#fff
    style CA fill:#3b82f6,color:#fff
    style SM fill:#3b82f6,color:#fff
    style PA fill:#3b82f6,color:#fff
    style SA fill:#ef4444,color:#fff
```

## MCP Tool Matrix

Every agent has access to these MCPs (checkmark = primary, dot = secondary):

| MCP Server | Trend | Validate | Research | Product | SEO | Content | Social | Publish | Sales |
|------------|-------|----------|----------|---------|-----|---------|--------|---------|-------|
| **Web Search** | ✅ | ✅ | ✅ | • | • | ✅ | • | • | • |
| **Firecrawl** | ✅ | ✅ | ✅ | • | ✅ | • | | | |
| **GSC** | | • | | | ✅ | | | | |
| **Playwright** | | | | | | | | ✅ | ✅ |
| **GitHub** | | | | | | | | ✅ | |
| **NotebookLM** | | | | | | • | | | |
| **Claude Peers** | | | | | | | • | | |
| **Muapi** | | | | ✅ | | | | | |

---

## Agent 1: Trend Hunter Agent

| Field | Value |
|-------|-------|
| **Purpose** | Continuously scan web sources to identify emerging trends, product opportunities, and market shifts in digital products |
| **Rank** | 🥉 #8 by direct revenue (🥇 #1 by pipeline — first in the chain) |
| **Framework** | **PydanticAI** — best for research agents, multi-provider, native MCP |
| **Skills Reused** | `skill-creator` (build trend-research skill), `knowledge-agent` (store trend corpus) |
| **New Skills Needed** | `trend-research`, `opportunity-scanner` |
| **MCP Tools** | Firecrawl (web scraping), Web Search |
| **Models** | Claude Opus for analysis, Gemini for broad scanning (cost-effective) |

### Inputs
```
- Niche/market focus (e.g., "AI tools for creators")
- Scan frequency (e.g., daily, weekly)
- Data sources (Twitter, Reddit, ProductHunt, blogs, marketplaces)
- Trend signal thresholds (velocity, volume, novelty)
```

### Outputs
```
- Trending opportunities report (ranked by revenue potential)
- Emerging pattern identification
- Market shift alerts
- Weekly trend digest for validation pipeline
- Product idea briefs (1-page per opportunity)
```

### Workflow

```mermaid
flowchart LR
    A[Scan Sources] --> B[Extract Signals]
    B --> C[Score by Potential]
    C --> D[Build Trend Corpus]
    D --> E[Generate Opportunity Briefs]
    E --> F[Feed to Validation Agent]
    
    style A fill:#6366f1,color:#fff
    style F fill:#6366f1,color:#fff
```

### PydanticAI Architecture

```python
from pydantic_ai import Agent, RunContext
from pydantic_ai.mcp import MCPServer, MCPServerHTTP

class TrendSignal(BaseModel):
    topic: str
    source: str
    velocity: float  # growth rate
    market_size: str
    revenue_potential: int  # 1-10
    evidence_urls: list[str]

class OpportunityBrief(BaseModel):
    title: str
    description: str
    target_audience: str
    estimated_demand: str
    competition_level: str  # low/medium/high
    recommended_product_type: str
    confidence_score: float

trend_agent = Agent(
    'anthropic:claude-opus-4-6',
    deps_type=dict,
    output_type=list[OpportunityBrief],
    capabilities=[
        WebSearch(provider='firecrawl'),
    ],
    instructions="""
    You are a Trend Hunter Agent for a digital product business.
    Scan the web for emerging trends in digital products:
    - AI tools, templates, courses, ebooks, SaaS
    - Identify velocity, market size, and competition level
    - Score each opportunity by revenue potential (1-10)
    - Output ranked opportunity briefs
    """,
)

@trend_agent.tool
def search_trends(ctx: RunContext[dict], niche: str) -> list[TrendSignal]:
    """Search for emerging trends in a specific niche."""
    # Uses Firecrawl MCP to scrape trend sources
    pass

@trend_agent.tool
def analyze_opportunity(ctx: RunContext[dict], signal: TrendSignal) -> OpportunityBrief:
    """Analyze a trend signal and produce an opportunity brief."""
    pass
```

### Revenue Impact
```
Pipeline role:     Feeds ALL agents below → critical but indirect
Revenue timeline:  Week 2-3 (once products are created)
Key metric:        Opportunities identified per week (target: 10+)
```

---

## Agent 2: Market Validation Agent

| Field | Value |
|-------|-------|
| **Purpose** | Validate product ideas through market demand analysis, competition assessment, pricing research, and audience sizing before any product is built |
| **Rank** | 🥇 #3 by revenue impact |
| **Framework** | **PydanticAI + LangGraph** — Pydantic for validation agents, LangGraph for conditional decision gates (pass/fail gates) |
| **Skills Reused** | `make-plan` (validation plan), `knowledge-agent` (build market knowledge corpus) |
| **New Skills Needed** | `demand-validator`, `competitor-analyzer`, `pricing-researcher` |
| **MCP Tools** | Firecrawl (competitor analysis), Web Search, GSC (search demand) |
| **Models** | Claude Opus for deep analysis, Gemini for broad search |

### Inputs
```
- Opportunity briefs (from Trend Hunter)
- Product idea descriptions
- Target niche / audience
- Pricing hypotheses
```

### Outputs
```
- Demand assessment (search volume, trend direction)
- Competitor landscape (positioning, gaps, pricing)
- Audience size estimation
- Price point analysis (willingness to pay)
- GO / PAUSE / PIVOT recommendation
- Ideal customer profile (ICP) document
```

### Workflow

```mermaid
flowchart TB
    A[Receive Opportunity Brief] --> B[Demand Analysis<br/>Search Volume & Trends]
    A --> C[Competitor Analysis<br/>Who exists? What do they offer?]
    A --> D[Audience Sizing<br/>TAM SAM SOM]
    B & C & D --> E{Validation Gate}
    E -->|GO| F[Create ICP Document]
    E -->|PAUSE| G[Return for Refinement]
    E -->|PIVOT| H[Suggest Alternative Direction]
    F --> I[Feed to Product Research]
    
    style A fill:#6366f1,color:#fff
    style E fill:#f59e0b,color:#fff
    style I fill:#6366f1,color:#fff
```

### LangGraph Gate

```python
from langgraph.graph import StateGraph, MessageGraph
from typing import TypedDict, Literal

class ValidationState(TypedDict):
    opportunity: dict
    demand_score: float
    competition_score: float
    audience_size: int
    price_points: list[float]
    verdict: Literal["GO", "PAUSE", "PIVOT"]
    rationale: str

def demand_analysis(state: ValidationState) -> ValidationState:
    """Analyze search demand, trend direction."""
    pass

def competitor_analysis(state: ValidationState) -> ValidationState:
    """Map competitor landscape."""
    pass

def validation_gate(state: ValidationState) -> Literal["GO", "PAUSE", "PIVOT"]:
    """Conditional gate based on combined scores."""
    if state["demand_score"] > 0.7 and state["competition_score"] < 0.8:
        return "GO"
    elif state["demand_score"] > 0.4:
        return "PIVOT"
    return "PAUSE"

# Build graph
graph = StateGraph(ValidationState)
graph.add_node("demand", demand_analysis)
graph.add_node("competitor", competitor_analysis)
graph.add_conditional_edges("demand", validation_gate)
graph.set_entry_point("demand")
```

### Revenue Impact
```
Pipeline role:     Quality gate — prevents bad product investments
Revenue timeline:  Week 1-2
Key metric:        Validation accuracy (target: >80% GO products succeed)
Waste prevented:   Hours saved on unviable products
```

---

## Agent 3: Product Research Agent

| Field | Value |
|-------|-------|
| **Purpose** | Deep-dive research into validated product categories — customer pain points, feature requirements, successful product analysis, differentiation opportunities |
| **Rank** | 🥉 #9 by direct revenue (feeds creation) |
| **Framework** | **PydanticAI** — structured output for research findings |
| **Skills Reused** | `knowledge-agent` (build product research corpus), `mem-search` (find past research) |
| **New Skills Needed** | `niche-researcher`, `pain-point-analyzer`, `feature-extractor` |
| **MCP Tools** | Firecrawl (competitor products), Web Search |
| **Models** | Claude Opus for analysis |

### Inputs
```
- Validated opportunity (from Market Validation)
- ICP document
- Competitor landscape
- Price points
```

### Outputs
```
- Customer pain point inventory
- Feature requirements document
- Competitive differentiation matrix
- Product specification (what to build, what to avoid)
- Content gaps (what competitors aren't covering)
- Keyword opportunities for SEO
```

### Workflow
```mermaid
flowchart LR
    A[Validate Opportunity] --> B[Pain Point Research]
    A --> C[Feature Requirements]
    A --> D[Differentiation Analysis]
    B & C & D --> E[Product Spec Document]
    E --> F[Keyword Opportunity Map]
    F --> G[Feed to Product Creation]
    F --> H[Feed to Content Agent]
    
    style A fill:#6366f1,color:#fff
    style G fill:#10b981,color:#fff
    style H fill:#3b82f6,color:#fff
```

---

## Agent 4: Product Creation Agent

| Field | Value |
|-------|-------|
| **Purpose** | Generate digital products from validated specs — ebooks, templates, courses, software tools, design assets, and packaging (covers, descriptions, sales pages) |
| **Rank** | 🥇 #2 by revenue (creates what you sell) |
| **Framework** | **CrewAI** — sequential agent pipeline: Research → Outline → Draft → Design → Package |
| **Skills Reused** | `do` (execute creation pipeline), `frontend-design` (product pages), `building-pydantic-ai` (software products) |
| **New Skills Needed** | `digital-product-generator`, `packaging-tool`, `sales-materials-creator` |
| **MCP Tools** | Muapi (content gen), Web Search, Playwright (preview rendering) |
| **Models** | Claude Opus for creation, Anthropic Claude for draft |

### Inputs
```
- Product specification (from Product Research)
- Feature requirements
- ICP document
- Template/bundle structure
- Brand guidelines
```

### Outputs
```
- Complete digital product (PDF, template, course, tool)
- Product description & sales copy
- Cover / thumbnail design
- Pricing sheet
- Sales page content
- Thank-you page / delivery content
```

### CrewAI Pipeline

```python
from crewai import Agent, Task, Crew, Process
from crewai.mcp import MCPServerStdio, MCPToolResolver

# Agents in the creation pipeline
researcher = Agent(
    role="Product Researcher",
    goal="Research existing products for inspiration and gaps",
    backstory="You analyze top-selling digital products...",
)

writer = Agent(
    role="Product Creator",
    goal="Create the actual product content",
    backstory="You are a digital product expert...",
)

designer = Agent(
    role="Product Designer",
    goal="Design product packaging, covers, and formatting",
    backstory="You create professional product presentations...",
)

# Tasks
research_task = Task(
    description="Research top products in {niche} for structure and pricing",
    agent=researcher,
    expected_output="Research report with product structures",
)

creation_task = Task(
    description="Create the {product_type} about {topic}",
    agent=writer,
    expected_output="Complete product content",
)

design_task = Task(
    description="Design cover and format the product",
    agent=designer,
    expected_output="Packaged product",
)

# Sequential pipeline
crew = Crew(
    agents=[researcher, writer, designer],
    tasks=[research_task, creation_task, design_task],
    process=Process.sequential,
)

result = crew.kickoff(inputs={
    "niche": "AI productivity",
    "product_type": "ebook",
    "topic": "10 AI workflows for content creators"
})
```

### Revenue Impact
```
Pipeline role:     Creates the sellable asset
Revenue timeline:  Week 1-2 (first product within 5 days)
Key metric:        Products created per week (target: 2-3 digital products)
```

---

## Agent 5: SEO Agent

| Field | Value |
|-------|-------|
| **Purpose** | Drive organic traffic through keyword research, on-page optimization, content optimization, and technical SEO audits |
| **Rank** | 🥈 #4 by revenue impact |
| **Framework** | **PydanticAI** — structured output for keyword clusters, content briefs |
| **Skills Reused** | `knowledge-agent` (keyword corpus), `skill-creator` (build SEO skill) |
| **New Skills Needed** | `keyword-researcher`, `on-page-optimizer`, `technical-seo-auditor` |
| **MCP Tools** | GSC (search analytics), Firecrawl (site crawl), Web Search |
| **Models** | Claude Sonnet (cost-effective for research) |

### Inputs
```
- Product description and topic
- Target audience (ICP)
- Keyword opportunities (from Product Research Agent)
- Existing content (for optimization)
```

### Outputs
```
- Keyword cluster map (head terms + long-tail)
- Content briefs for each keyword target
- On-page optimization recommendations
- Technical SEO audit report
- Internal linking strategy
- Rank tracking baseline
```

### Workflow
```mermaid
flowchart LR
    A[Product Topic] --> B[Keyword Research]
    B --> C[Cluster Keywords]
    C --> D[Create Content Briefs]
    B --> E[Technical SEO Audit]
    D --> F[Feed to Content Agent]
    E --> G[Fix Issues]
    
    style A fill:#f59e0b,color:#fff
    style F fill:#3b82f6,color:#fff
```

---

## Agent 6: Content Agent

| Field | Value |
|-------|-------|
| **Purpose** | Produce SEO-optimized content that drives traffic and converts readers into customers — blog posts, articles, product comparisons, how-to guides |
| **Rank** | 🥈 #5 by revenue impact |
| **Framework** | **PydanticAI + CrewAI** — Pydantic for individual content agents, CrewAI for the writing pipeline (Research → Outline → Draft → Edit → Format) |
| **Skills Reused** | `make-plan` (content calendar), `do` (execute writing pipeline), `building-pydantic-ai` (agent tools) |
| **New Skills Needed** | `content-pipeline`, `blog-writer`, `article-researcher`, `content-editor` |
| **MCP Tools** | Web Search, NotebookLM (audio versions) |
| **Models** | Claude Opus for long-form, Sonnet for drafts |

### Inputs
```
- Content briefs (from SEO Agent)
- Product descriptions
- Target keywords
- Content calendar
- Brand voice guidelines
```

### Outputs
```
- SEO-optimized blog posts (1,500-3,000 words)
- Product comparisons and reviews
- How-to guides and tutorials
- Email newsletter content
- Content for social media repurposing
- Published posts (via Publishing Agent)
```

### Content Pipeline

```mermaid
flowchart TB
    A[Content Brief] --> B[Research Phase]
    B --> C[Outline Creation]
    C --> D{Review Gate}
    D -->|Approved| E[Draft]
    D -->|Revise| C
    E --> F[Edit & Optimize]
    F --> G[SEO Final Check]
    G --> H[Feed to Publishing Agent]
    G --> I[Feed to Social Media Agent]
    
    style A fill:#3b82f6,color:#fff
    style H fill:#3b82f6,color:#fff
    style I fill:#3b82f6,color:#fff
```

---

## Agent 7: Social Media Agent

| Field | Value |
|-------|-------|
| **Purpose** | Repurpose content for social platforms, schedule posts, monitor engagement, grow audience |
| **Rank** | 🥉 #7 by revenue impact |
| **Framework** | **PydanticAI** — simple agent with repurposing tools |
| **Skills Reused** | `skill-creator` (build social repurposing skill) |
| **New Skills Needed** | `social-repurposer`, `post-scheduler` |
| **MCP Tools** | Claude Peers (if social MCP), Web Search (trending topics) |
| **Models** | Claude Sonnet (efficient for short-form) |

### Inputs
```
- Blog posts and content (from Content Agent)
- Platform list (Twitter/X, LinkedIn, Instagram, TikTok)
- Brand voice guidelines
- Posting frequency
- Product promotions calendar
```

### Outputs
```
- Platform-specific posts (adapted from long-form content)
- Posting schedule
- Engagement monitoring reports
- Social growth metrics
- Thread/Tweetstorm content
- LinkedIn articles
```

---

## Agent 8: Publishing Agent

| Field | Value |
|-------|-------|
| **Purpose** | Coordinate publishing across all platforms — blog, email, social, marketplaces — with brand voice compliance and legal checks |
| **Rank** | 🥈 #6 by revenue impact |
| **Framework** | **OpenAI Agents SDK** — guardrails for brand voice and legal compliance |
| **Skills Reused** | `wowerpoint` (presentations), `frontend-design` (web pages) |
| **New Skills Needed** | `multi-platform-publisher`, `content-scheduler` |
| **MCP Tools** | GitHub (static site/Jekyll), Playwright (cross-post verification), Web Search |
| **Models** | Claude Opus for publishing decisions |

### Inputs
```
- Content and posts (from Content + Social Media Agents)
- Product pages (from Product Creation Agent)
- Publishing schedule
- Platform-specific format requirements
- Brand voice guidelines
```

### Outputs
```
- Published blog posts
- Scheduled social media posts
- Email campaigns deployed
- Product listings on marketplaces
- Publishing confirmation + previews
- Analytics tracking links
```

### Guardrails (OpenAI Agents SDK)

```python
from agents import Agent, InputGuardrail, OutputGuardrail
from agents.mcp import MCPServerStdio

publishing_agent = Agent(
    name="Publishing Agent",
    instructions="""Coordinate content publishing across platforms.
    Ensure all content passes brand voice and legal checks before publishing.""",
    input_guardrails=[
        InputGuardrail(
            check="Verify content does not contain competitor mentions, profanity, or off-brand language",
        ),
        InputGuardrail(
            check="Check for legal compliance: no plagiarized content, proper attribution, disclaimers",
        ),
    ],
    output_guardrails=[
        OutputGuardrail(
            check="Verify published content matches brand voice guidelines",
        ),
        OutputGuardrail(
            check="Confirm all links are working and tracking parameters are correct",
        ),
    ],
)
```

---

## Agent 9: Sales Agent

| Field | Value |
|-------|-------|
| **Purpose** | Drive revenue through sales copy, pricing optimization, checkout flow, email sequences, upsells, and affiliate management |
| **Rank** | 🥇 **#1** by direct revenue impact |
| **Framework** | **OpenAI Agents SDK** — handoffs between sub-agents (Email Sales, Ads Sales, Affiliate Sales) |
| **Skills Reused** | `frontend-design` (high-converting landing pages), `wowerpoint` (pitch decks) |
| **New Skills Needed** | `sales-converter`, `pricing-optimizer`, `email-sequencer`, `affiliate-manager` |
| **MCP Tools** | Playwright (checkout testing), Web Search (competitor pricing) |
| **Models** | Claude Opus for sales copy, Sonnet for email sequences |

### Inputs
```
- Products (from Product Creation Agent)
- ICP document (from Market Validation Agent)
- Pricing research (from Market Validation Agent)
- Traffic sources (SEO, social, email)
- Conversion goals
```

### Outputs
```
- Sales page copy (headlines, features, benefits, CTAs)
- Email sequences (welcome, nurture, launch, follow-up, abandoned cart)
- Pricing page (tiers, comparisons, anchoring)
- Upsell/cross-sell recommendations
- Affiliate program materials
- A/B test recommendations
- Revenue forecasts
```

### Multi-Agent Handoff Pipeline

```python
from agents import Agent, Runner, Handoff
from agents.mcp import MCPServerStdio

# Sales sub-agents
email_sales_agent = Agent(
    name="Email Sales Agent",
    instructions="""Create email sequences for:
    - Welcome emails
    - Product launch sequences
    - Nurture sequences
    - Abandoned cart recovery
    - Post-purchase upsells
    """,
)

ads_sales_agent = Agent(
    name="Ads Sales Agent",
    instructions="""Create ad copy and landing pages for:
    - Social media ads
    - Search ads
    - Retargeting campaigns
    """,
)

affiliate_sales_agent = Agent(
    name="Affiliate Sales Agent",
    instructions="""Create affiliate program materials:
    - Affiliate recruitment copy
    - Promotional materials
    - Commission structure
    """,
)

# Main sales agent with handoffs
sales_agent = Agent(
    name="Sales Agent",
    instructions="""Drive revenue through optimized sales processes.
    Hand off to specialized sub-agents for specific tasks.""",
    handoffs=[
        Handoff(agent=email_sales_agent),
        Handoff(agent=ads_sales_agent),
        Handoff(agent=affiliate_sales_agent),
    ],
)
```

### Revenue Impact
```
Pipeline role:     FINAL STAGE — converts traffic into money
Revenue timeline:  Week 1 (immediate with existing products)
Key metric:        Conversion rate (target: 3-5%)
                   Average order value (target: $27-97)
                   Revenue per week (target: $1,000+ by week 4)
```

---

## Cross-Agent Data Flow

```mermaid
flowchart TB
    subgraph Data["📊 Data Store"]
        K[Knowledge Corpus<br/>Markets, Trends, Research]
        M[Memory Store<br/>Past decisions, Results]
    end

    TH -->|Opportunities| K
    MV -->|Validation Data| K
    PR -->|Research Data| K
    PC -->|Products| K
    SE -->|Keywords| K
    CA -->|Content| K
    SA -->|Conversion Data| K

    TH -.->|Recall Past Trends| M
    MV -.->|Past Validation Results| M
    SA -.->|Revenue Data| M
    M -.->|Learn from Results| ALL[All Agents]
    
    style K fill:#10b981,color:#fff
    style M fill:#6366f1,color:#fff
```

---

## Agent Communication Protocol

Agents communicate through **structured markdown handoff documents**:

```markdown
# Handoff: Product Research -> Product Creation

## Product Spec
- **Type:** Digital Template Bundle (Notion)
- **Topic:** AI Project Management for Solopreneurs
- **Target Price:** $47

## Customer Pain Points
1. Too many tools, no integration
2. AI overwhelm - don't know where to start
3. Need templates, not theory

## Features Required
- [x] 10 AI workflow templates
- [x] Tool integration guide
- [x] Quick-start checklist
- [x] Video walkthrough links

## Keywords to Target
- "AI project management template"
- "solopreneur AI workflow"
- "Notion AI setup"

## Deadline
- Create: 3 days
- Publish: 5 days
- Sales start: Day 7
```

---

## Agent Priority Ranking

| Rank | Agent | Revenue Impact | Build Time | First Revenue | Dependencies |
|------|-------|---------------|------------|---------------|--------------|
| 🥇 | **Sales Agent** | 🟢 Direct | 3-4 days | Day 1* | Products |
| 🥇 | **Product Creation** | 🟢 Direct | 3-5 days | Day 5 | Research |
| 🥇 | **Market Validation** | 🟢 Gatekeeper | 2-3 days | Day 5 | Trend Hunter |
| 🥈 | **SEO Agent** | 🟡 Traffic | 2-3 days | Week 3 | Content |
| 🥈 | **Content Agent** | 🟡 Traffic | 2-3 days | Week 2 | SEO |
| 🥈 | **Publishing Agent** | 🟡 Distribution | 2-3 days | Week 2 | Content |
| 🥉 | **Social Media Agent** | 🟡 Awareness | 1-2 days | Week 2 | Content |
| 🥉 | **Trend Hunter Agent** | 🔵 Pipeline fuel | 2-3 days | Week 3 | None |
| 🥉 | **Product Research** | 🔵 Pipeline fuel | 1-2 days | Week 2 | Validation |

*\*Sales Agent can start with manually created products on Day 1*

---

## Success Metrics (30-Day Targets)

| Metric | Target | Primary Agent |
|--------|--------|---------------|
| Products created | 5+ | Product Creation |
| Blog posts published | 15+ | Content + Publishing |
| Social posts | 50+ | Social Media |
| Keyword rankings | 10+ in top 50 | SEO Agent |
| Total revenue | **$1,000+** | Sales Agent |
| Email subscribers | 100+ | Sales Agent |
| Trends identified | 20+ | Trend Hunter |
| Validated opportunities | 5+ | Market Validation |

---

*Generated by Claude Code — Phase C Revenue Agent Blueprint*
