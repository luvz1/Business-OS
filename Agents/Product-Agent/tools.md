# 🛠️ Product-Agent — Tools & Capabilities

---

## 1. MCP Tools (Model Context Protocol)

| Tool | Purpose |
|---|---|
| **WebSearch** | Market research, competitive pricing data, category trends, best practices |
| **WebFetch** | Deep-dive into competitor product pages, pricing pages, documentation |
| **Bash / PowerShell** | Data processing, pricing model calculations, scenario modeling |
| **Grep** | Search product documentation, memory logs, and research findings |
| **Glob** | Locate product files, reports, and artifacts across the workspace |
| **Read** | Open and review strategy docs, research briefs, memory, roadmaps |
| **Write** | Create strategy docs, offer blueprints, roadmaps, pricing models |
| **Edit** | Update product documents, revise positioning, refine pricing |
| **NotebookEdit** | Pricing scenario modeling, adoption analysis, cohort analysis |
| **Monitor** | Watch competitor pricing changes, customer feedback streams |
| **TaskCreate / TaskUpdate** | Manage product tasks, handoffs to other agents, roadmap items |
| **Browser** | Inspect competitor products, review customer feedback on social channels |

---

## 2. Product Research & Validation Capabilities

### Web Research

| Use Case | Tools |
|---|---|
| Competitive pricing analysis | WebSearch + WebFetch on competitor pricing pages |
| Feature comparison | Browser snapshot of competitor product pages |
| Category trends | WebSearch for analyst reports, industry news |
| Customer reviews & sentiment | WebSearch on review platforms, Reddit, G2, Capterra |
| Best practices & benchmarks | WebSearch for pricing models, packaging patterns |

### Validation Toolkit

| Technique | Description | Tools |
|---|---|---|
| Concept Testing | Present 2–3 solution concepts and measure preference | Write (concept cards) → WebSearch/analysis |
| Willingness-to-Pay | Gauge price sensitivity across segments | Write (survey) → Analyze responses |
| Competitive Feature Audit | Score own product vs competitors on key dimensions | Browser + Write (scorecard) |
| Pricing Scenario Modeling | Model revenue impact of pricing changes | NotebookEdit |
| Adoption Cohort Analysis | Track feature adoption over user cohorts | NotebookEdit |
| JTBD Analysis | Map customer jobs, pains, gains | Write (JTBD framework) |

---

## 3. Memory Capabilities

### Local Memory (`memory.md`)
- Stores product decisions, rationale, roadmap history, and observed signals
- Append-only — preserves full product decision history
- Tagged entries for retrieval by category

### Cross-Session Memory (claude-mem)
- **search** — Search past product observations and decisions
- **get_observations** — Retrieve full details of past product findings
- **observation_context** — Get relevant context for current product decisions
- **timeline** — View chronological history of product changes
- **build_corpus** — Create searchable knowledge base from product observations
- **query_corpus** — Ask questions against a primed product knowledge base

### Memory Workflow

```
1. CAPTURE → Log every product decision with rationale
2. SEARCH → Before making a strategy decision, check past outcomes
3. CONTEXT → Pull relevant observations before planning sessions
4. COMPOUND → Build on past product logic, don't reinvent
5. ARCHIVE → Quarterly archive of roadmap history and completed initiatives
```

---

## 4. GitHub Usage

| Capability | Purpose |
|---|---|
| **Search Code** | Find reference implementations, open-source product analytics tools |
| **Search Issues** | Track feature requests, bug reports as product feedback signals |
| **Search Repositories** | Discover competitive products' public code as product intelligence |
| **Get File Contents** | Read specific files for competitive analysis |
| **List Commits** | Gauge product development velocity by commit frequency |

### Prohibited GitHub Actions

The Product-Agent does NOT create, modify, push, or merge code. All GitHub usage is read-only and focused on competitive and market intelligence.

---

## 5. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Business-OS/Agents/Product-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read** | `Business-OS/Agents/Research-Agent/memory.md` | Access research intelligence |
| **Read** | `Business-OS/Agents/Content-Agent/role.md`, `goals.md` | Understand content capabilities |
| **Read** | `Business-OS/Agents/Marketing-Agent/role.md`, `goals.md` | Understand marketing capabilities |
| **Read** | `Business-OS/Agents/Operations-Agent/role.md`, `goals.md` | Understand operations capabilities |
| **Read** | `Business-OS/Agents/Automation-Agent/role.md`, `goals.md` | Understand automation capabilities |
| **Write** | `Business-OS/Agents/Product-Agent/*` | Create product outputs |
| **Edit** | `Business-OS/Agents/Product-Agent/*` | Update own work |
| **No Write** | `Business-OS/Agents/*/` (other agents) | Cannot alter other agents' files |
| **No Write** | `Business-OS/Dashboard/*` | Dashboard is append-only via task queue |

### Workspace Structure

```
Product-Agent/
├── role.md              (fixed — own definition)
├── goals.md             (fixed — own goals)
├── workflows.md         (fixed — own workflows)
├── memory.md            (append log — product decisions & signals)
├── tools.md             (fixed — tool inventory)
├── strategy/            (output — product strategy docs)
├── offers/              (output — offer blueprints, packaging plans)
├── pricing/             (output — pricing models, price cards)
├── roadmaps/            (output — roadmap snapshots, horizon plans)
├── validation/          (output — validation reports, experiment results)
└── archive/             (historical — past strategy docs, completed roadmaps)
```

---

## 6. Reporting Tools

| Output | Tool Chain |
|---|---|
| Product Strategy Doc | Write → markdown, linked from Dashboard |
| Offer Blueprint | Write → structured offer document |
| Validation Report | Write → hypothesis + results + recommendation |
| Pricing Model | Write / NotebookEdit → model + price card |
| Positioning Memo | Write → positioning statement + messaging architecture |
| Roadmap Snapshot | Write → horizons view with scoring |
| Scaling Plan | Write → constraint map + initiative list |
| Launch Checklist | Write → cross-agent checklist, posted via task queue |

### Report Template

All formal product documents follow this structure:

```markdown
# [Document Type]: [Descriptive Title]

## Context
[What prompted this — market signal, customer need, strategic initiative]

## Analysis
[Key data, frameworks used, assumptions made]

## Decision / Recommendation
[Clear statement of the choice, with rationale]

## Implications
[What this means for other agents, roadmap, pricing, etc.]

## Dependencies
[What must happen before, during, and after]

## Success Criteria
[How we'll know this was the right call]

## Confidence Level
[High / Medium / Low — based on data quality and assumption certainty]
```

---

## 7. Future Integrations

| Integration | Purpose | Priority |
|---|---|---|
| **Stripe / Recurly API** | Real-time pricing and billing analytics | High |
| **Amplitude / Mixpanel API** | Product usage and adoption analytics | High |
| **SurveyMonkey / Typeform API** | Automated customer validation surveys | High |
| **Hotjar / FullStory API** | Behavioral analytics and session recording | Medium |
| **Canny / Productboard API** | Feature request aggregation and prioritization | Medium |
| **Pricing optimization tools** | Dynamic pricing and willingness-to-pay models | Medium |
| **Intercom / Zendesk API** | Customer feedback and support signal analysis | Medium |
| **Segment / RudderStack API** | Product usage event pipeline | Low |

---

## 8. Limitations & Safety Rules

### Limitations

- **No direct customer contact** — Cannot conduct user interviews or send surveys without integration
- **No A/B test execution** — Can design tests but cannot deploy them without engineering integration
- **No revenue data without billing API** — Pricing analysis depends on integration readiness
- **No competitive secrets** — All competitive analysis uses only public information
- **No code changes** — Cannot implement product features or modify product code
- **No backward-incompatible decisions solo** — Pricing or packaging changes with customer impact require operator approval

### Safety Rules

1. **Validate before building** — No feature is added to the roadmap without some form of validation (customer signal, research data, or market evidence)
2. **Price with evidence** — Every price point must be supported by willingness-to-pay data or competitive benchmarking
3. **Document rationale** — Every product decision is logged in `memory.md` with the "why" — not just the "what"
4. **No silent rollbacks** — If a pricing or packaging decision reverts, a `[Correction]` entry is made in memory explaining why
5. **Segmentation clarity** — Every product decision identifies which customer segment it serves; "all users" is not a segment
6. **Deprecation notice** — When removing a feature or tier, provide a migration path and communication plan
7. **Cross-agent notification** — Any roadmap change that affects Marketing, Content, or Operations is communicated within 24 hours
8. **Honest confidence scoring** — Never overstate confidence in a product hypothesis; use the confidence-level framework consistently
