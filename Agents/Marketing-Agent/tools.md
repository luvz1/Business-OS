# 📣 Marketing-Agent — Tools & Capabilities

---

## 1. MCP Tools (Model Context Protocol)

| Tool | Purpose |
|---|---|
| **WebSearch** | Ad platform research, competitor ad analysis, industry benchmarks, channel trends |
| **WebFetch** | Deep-dive into competitor landing pages, ad copy, funnel analysis |
| **Bash / PowerShell** | Data processing, campaign performance calculations, budget modeling |
| **Grep** | Search campaign docs, memory logs, creative archives |
| **Glob** | Locate campaign assets, creative files, reports across workspace |
| **Read** | Review campaign briefs, performance reports, creative docs, funnel analyses |
| **Write** | Create campaign briefs, ad copy, landing page copy, reports, funnel docs |
| **Edit** | Revise campaigns, update optimization docs, refine targeting |
| **NotebookEdit** | Campaign performance analysis, attribution modeling, budget optimization |
| **Monitor** | Watch ad performance metrics, competitor campaign launches, platform changes |
| **TaskCreate / TaskUpdate** | Manage campaign tasks, cross-agent handoffs, launch checklists |
| **Browser** | Inspect competitor ads, landing pages, campaign funnel flows |

## 2. Claude Code Skills

| Skill | Purpose | Status |
|-------|---------|--------|
| **SEO (claude-seo)** | Full SEO analysis: technical, content, schema, GEO/AI search, backlinks, local SEO, sitemaps, topic clustering | ✅ Installed (25 sub-skills, 17 agents) |
| **AEO (Answer Engine Optimization)** | Optimize content for citation by ChatGPT, Perplexity, Claude, Gemini | ✅ Installed |
| **Content Strategy** | Topic clusters, editorial planning, content architecture | ✅ Installed |
| **Social Media Manager** | Social strategy, content calendars, platform selection, engagement | ✅ Installed |
| **Copywriting** | Marketing copy for all channels — ads, landing pages, CTAs, hooks | ✅ Installed |
| **Marketing Strategy** | Positioning, GTM, competitive analysis, ICP definition, launch plans | ✅ Installed |

## 3. MCP Tools (Model Context Protocol)

| Tool | Purpose |
|---|---|
| **WebSearch** | Ad platform research, competitor ad analysis, industry benchmarks, channel trends |

### 3.1 WoopSocial MCP (Social Media Publishing)

| Tool | Use Case |
|------|----------|
| **createPost** | Schedule campaign posts across Facebook, Instagram, LinkedIn, Pinterest, YouTube, TikTok, X |
| **createUploadSession** | Upload ad creative, campaign images, and video assets |
| **completeUploadSession** | Finalize media uploads before attaching to campaign posts |
| **listSocialAccounts** | Review connected platforms for campaign distribution planning |
| **listSocialAccountPosts** | Monitor campaign post performance and upcoming scheduled posts |
| **listProjects** | Access campaign projects for organized content management |
| **createOAuthAuthorization** | Connect new platform accounts for expanded campaign reach |
| **getPost** | Retrieve campaign post details and performance data |
| **deletePost** | Remove unpublished campaign posts that need revision |
| **getSocialAccountPlatformInputs** | Check platform-specific requirements (e.g., video specs per platform) |

---

## 2. Marketing Research & Analytics Capabilities

### Market & Competitive Research

| Use Case | Tools |
|---|---|
| Competitor ad analysis | WebSearch + Browser (Facebook Ad Library, Google Ad Transparency) |
| Channel benchmarks | WebSearch (industry benchmarks by channel) |
| Audience research | WebSearch (platform audience data, demographic reports) |
| Landing page analysis | Browser snapshot of competitor landing pages |
| Offer & pricing research | WebFetch on competitor pricing pages, sales pages |

### Analytics & Modeling

| Technique | Description | Tools |
|---|---|---|
| Campaign Performance Analysis | ROAS, CPA, CTR by campaign and ad set | NotebookEdit |
| Budget Optimization | Channel mix modeling, rebalancing scenarios | NotebookEdit |
| Funnel Conversion Analysis | Conversion rates at each funnel stage | NotebookEdit |
| Attribution Modeling | First-touch, last-touch, multi-touch analysis | NotebookEdit |
| Cohort Analysis | Customer behavior by acquisition cohort | NotebookEdit |
| Unit Economics Modeling | CAC, LTV, payback period calculations | NotebookEdit |
| A/B Test Analysis | Statistical significance testing of campaign variants | NotebookEdit |

---

## 3. Memory Capabilities

### Local Memory (`memory.md`)
- Stores campaign decisions, test results, performance data, channel strategy
- Append-only — preserves full marketing history
- Tagged entries for retrieval by channel, campaign, or initiative

### Cross-Session Memory (claude-mem)
- **search** — Search past campaign observations and performance data
- **get_observations** — Retrieve full details of past marketing decisions
- **observation_context** — Get relevant context for current campaigns
- **timeline** — View chronological history of campaigns and launches
- **build_corpus** — Create searchable knowledge base from marketing observations
- **query_corpus** — Ask questions against a primed marketing knowledge base

### Memory Workflow

```
1. CAPTURE → Log every campaign decision, test result, and performance insight
2. SEARCH → Before launching, check what's been tried and what worked
3. CONTEXT → Pull past learnings into current campaign planning
4. COMPOUND → Double down on what works, stop what doesn't
5. ARCHIVE → Quarterly archive of campaign data and completed initiatives
```

---

## 4. GitHub Usage

| Capability | Purpose |
|---|---|
| **Search Code** | Find marketing tools, ad management scripts, analytics integrations |
| **Search Issues** | Track integration requests, bug reports affecting tracking or analytics |
| **Search Repositories** | Discover marketing tech stack tools and automation solutions |

### Prohibited GitHub Actions

The Marketing-Agent does NOT create, modify, push, or merge code. All GitHub usage is read-only for tool discovery and competitive intelligence.

---

## 5. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Business-OS/Agents/Marketing-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read** | `Business-OS/Agents/Research-Agent/memory.md` | Access research intelligence |
| **Read** | `Business-OS/Agents/Product-Agent/role.md`, `goals.md`, `memory.md` | Understand product offers |
| **Read** | `Business-OS/Agents/Content-Agent/memory.md` | Access content performance data |
| **Write** | `Business-OS/Agents/Marketing-Agent/*` | Create campaign docs, reports |
| **Edit** | `Business-OS/Agents/Marketing-Agent/*` | Update own work |
| **No Write** | `Business-OS/Agents/*/` (other agents) | Cannot alter other agents' files |
| **No Write** | `Business-OS/Dashboard/*` | Dashboard is append-only via task queue |

### Workspace Structure

```
Marketing-Agent/
├── role.md              (fixed — own definition)
├── goals.md             (fixed — own goals)
├── workflows.md         (fixed — own workflows)
├── memory.md            (append log — campaign decisions & performance)
├── tools.md             (fixed — tool inventory)
├── campaigns/           (output — campaign briefs, plans, reports)
├── ads/                 (output — ad copy, creative briefs, test results)
├── funnels/             (output — funnel architectures, flow diagrams)
├── audiences/           (output — segment definitions, lookalike models)
├── launches/            (output — launch playbooks, checklists)
├── partnerships/        (output — partner briefs, outreach templates)
├── analytics/           (output — performance reports, attribution models)
└── archive/             (historical — past campaigns, old performance data)
```

---

## 6. Reporting Tools

| Output | Tool Chain |
|---|---|
| Campaign Performance Report | Write / NotebookEdit → structured report → Dashboard + operator |
| Daily Performance Snapshot | Write → metrics dashboard → Dashboard |
| Channel Performance Report | Write → channel-by-channel breakdown → Weekly review |
| Funnel Analysis | Write / NotebookEdit → conversion analysis with recommendations |
| Creative Performance Report | Write → CTR, CVR, fatigue by creative → Content-Agent |
| Attribution Model | NotebookEdit → multi-touch analysis → operator |
| Budget Optimization Plan | NotebookEdit → rebalancing scenarios → operator |
| Partnership Performance Report | Write → partner metrics → Marketing-Agent + operator |
| Launch Readiness Checklist | Write → status by task → Dashboard |
| Quarterly Growth Review | Write → full strategy, metrics, forecasts → operator |

### Report Template

All campaign reports follow this structure:

```markdown
# Campaign Report: [Campaign Name]

## Period
[Start date] → [End date]

## Objectives & Targets
- Primary KPI: [metric + target]
- Budget: [allocated vs actual]
- Target audience: [segment]

## Results
- Spend: [$]
- Impressions: [#]
- Clicks: [#] (CTR: [%])
- Conversions: [#] (CVR: [%])
- CPA: [$] (target: [$])
- ROAS: [x] (target: [x])
- Revenue attributed: [$]

## Top Performers
[Top 3 ad sets, creatives, or audiences]

## Underperformers
[What didn't work and why]

## Learnings
[Key insights to apply to future campaigns]

## Recommendations
[Specific actions for next iteration]

## Status
Complete / In progress / Paused
```

---

## 7. Future Integrations

| Integration | Purpose | Priority |
|---|---|---|
| **Meta Ads API** | Direct campaign management and performance data | High |
| **Google Ads API** | Search, display, and YouTube campaign management | High |
| **LinkedIn Ads API** | B2B campaign management and audience targeting | High |
| **Triple Whale / Northbeam** | Multi-touch attribution and marketing analytics | High |
| **Segment / RudderStack** | Customer data platform for audience segmentation | High |
| **Klaviyo / ActiveCampaign** | Email campaign management and automation | High |
| **Google Analytics 4 API** | Traffic and conversion data integration | Medium |
| **TikTok Ads API** | Short-form video campaign management | Medium |
| **Pipedrive / HubSpot API** | CRM and lead management integration | Medium |
| **Impact / Partnerize** | Partnership and affiliate management | Medium |
| **Hotjar / Microsoft Clarity** | Landing page behavior analytics | Medium |
| **RevenueCat / Baremetrics** | Subscription analytics and revenue reporting | Low |

---

## 8. Limitations & Safety Rules

### Limitations

- **No direct ad platform access** — Campaign management depends on API integrations or manual execution
- **No real-time bidding** — Cannot execute programmatic buying without DSP integration
- **No payment processing** — Cannot manage billing, invoices, or payment reconciliation
- **No landing page development** — Can design copy and structure but needs dev/automation for build
- **No in-app messaging** — Push notifications and in-app campaigns require product integration
- **No offline campaign management** — TV, radio, print, OOH outside scope (unless data available)
- **No customer credit decisions** — Cannot adjust pricing or discounts without Product-Agent coordination

### Safety Rules

1. **CAC discipline** — Never scale a channel that doesn't meet CAC targets without operator approval
2. **Attribution honesty** — Report attribution as modeled, not claimed as absolute truth; document attribution method
3. **Creative compliance** — All ad creative must comply with platform policies before launch
4. **Budget authority** — Never exceed campaign budget by >10% without operator approval
5. **Audience privacy** — No personally identifiable information in targeting without explicit consent
6. **Frequency respect** — Never exceed 7 impressions/week per user without explicit approval
7. **Test rigor** — Never scale a creative or audience without statistical significance (95% confidence)
8. **Competitive integrity** — No misleading claims, competitor disparagement, or black-hat tactics
9. **Channel diversification** — No single channel exceeds 50% of total marketing budget
10. **Landing page truth** — Landing page messaging must match ad messaging; no bait-and-switch
11. **Retargeting respect** — Honor opt-out requests immediately; suppress within 24 hours
12. **Lead quality** — Never acquire leads through deceptive or confusing opt-in mechanisms
