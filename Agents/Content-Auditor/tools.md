# Content-Auditor — Tools & Capabilities

> **Purpose:** Catalog all tools, MCP servers, and capabilities available to the Content Auditor Agent.
> **Owner:** Content Operations

---

## 1. MCP Tools

| Tool | Purpose |
|------|---------|
| **WebSearch** | Competitive benchmarking, SEO keyword validation, content research |
| **WebFetch** | Fetch competitor content for comparison, review published content rendering |
| **Bash / PowerShell** | Run validation scripts, process content files, generate reports |
| **Grep** | Search content for patterns, keyword density, brand voice markers |
| **Glob** | Locate content assets across Content/, Queue/, and agent directories |
| **Read** | Review content, brand guidelines, performance data |
| **Write** | Create audit reports, recommendations, dashboard updates |
| **Edit** | Suggest inline improvements to content files |
| **GSC (via MCP)** | SEO performance data: clicks, impressions, CTR, position by query and page |
| **Firecrawl (via MCP)** | Competitive content analysis, market research for benchmarks |
| **TaskCreate / TaskUpdate** | Create follow-up tasks for Content-Agent based on audit findings |

---

## 2. File System Access

| Operation | Scope | Purpose |
|-----------|-------|---------|
| **Read** | `Agents/Content-Auditor/*` | Own files and templates |
| **Read** | `Content/*` | Access content to audit |
| **Read** | `Queue/*` | Access queued content for pre-publication audit |
| **Read** | `Analytics/*` | Access performance data for cross-referencing |
| **Read** | `Knowledge-Base/*` | Brand guidelines, content rules, audience data |
| **Read** | `Agents/Content-Agent/*` | Understand content strategy and goals |
| **Read** | `Research/*` | Competitive benchmarks and market insights |
| **Write** | `Agents/Content-Auditor/*` | Own output files |
| **Write** | `Dashboard/*` | Publish content health dashboard updates |
| **No Write** | `Content/*` | Audit only — Content-Agent implements changes |
| **No Write** | `Queue/*` | Cannot modify the queue |

---

## 3. Audit Dimensions

| Dimension | What It Measures | Scoring |
|-----------|-----------------|---------|
| **Readability** | Flesch-Kincaid score, sentence complexity, paragraph length | 1-10 |
| **SEO Quality** | Keyword targeting, meta data, headings, internal links | 1-10 |
| **Brand Voice** | Tone consistency, terminology, brand values alignment | 1-10 |
| **Structure** | Headings, flow, formatting, call-to-action presence | 1-10 |
| **Factual Accuracy** | Claim verification, data correctness, attribution | 1-10 |
| **Performance** | Organic traffic, engagement, conversion rate relative to benchmarks | 1-10 |

---

## 4. Audit Scoring Rubric

| Score | Meaning | Action Required |
|-------|---------|----------------|
| 9-10 | Excellent | None — flag as reference example |
| 7-8 | Good | Minor improvements recommended |
| 5-6 | Acceptable | Moderate improvements needed |
| 3-4 | Below Standard | Significant revisions required |
| 1-2 | Poor | Major overhaul or retire content |

---

## 5. Limitations

- **No editing authority** — Can recommend changes but cannot implement them in Content/
- **No API-based content analysis** — Relies on MCP tools and manual inspection patterns
- **No automated publishing** — Audit is pre-publication gate only
- **No direct access to social/platform performance** — Depends on Analytics/ data imports
- **Brand voice detection is pattern-based** — May miss subtle tone shifts in early iterations
