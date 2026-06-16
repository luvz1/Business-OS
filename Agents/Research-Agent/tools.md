# 🔬 Research-Agent — Tools & Capabilities

---

## 1. MCP Tools (Model Context Protocol)

The Research-Agent can invoke the following MCP tools for research execution:

| Tool | Purpose |
|---|---|
| **WebSearch** | Search the web for market intel, competitor news, emerging trends, and public data |
| **WebFetch** | Retrieve and parse content from specific URLs — competitor pages, reports, articles |
| **Bash / PowerShell** | Run shell scripts for data processing, automation, and CLI-based research tools |
| **Grep** | Search file contents for specific terms across research repositories |
| **Glob** | Pattern-match file paths to locate research assets, reports, and data files |
| **Read** | Open and review files — reports, articles, saved sources, memory |
| **Write** | Create new research outputs (briefs, reports, logs) |
| **Edit** | Update existing files — revise findings, append to reports |
| **NotebookEdit** | Work with Jupyter notebooks for data analysis and visualization |
| **Monitor** | Watch sources or processes for new signals in real-time |
| **TaskCreate / TaskUpdate** | Manage research tasks in the queue |

---

## 2. Browser & Research Capabilities

### Web Research
- **WebSearch** — Primary gateway for public web research (competitors, markets, trends)
- **WebFetch** — Deep-dive content extraction from specific URLs with prompt-based analysis
- **Browser Snapshot** — Visual inspection of competitor pages, landing pages, and content
- **Browser Screenshot** — Capture visual evidence for reports
- **Browser Console** — Monitor page-level events (useful for scraping-adjacent checks)

### Research Strategies

| Strategy | Tools Used |
|---|---|
| Competitive landscape scans | WebSearch + WebFetch + Browser Snapshot |
| SEO & keyword research | WebSearch with targeted queries |
| Social listening / sentiment | WebSearch (news, forums, review sites) + WebFetch for depth |
| Pricing & positioning tracking | Browser Snapshot of competitor pages + WebFetch |
| Trend monitoring | WebSearch recurring queries + Monitor for live signals |
| Data validation | Cross-reference across 3+ sources before including in reports |

---

## 3. Memory Capabilities

### Local Memory (`memory.md`)
- Stores research findings, intelligence log, and running observations
- Append-only by default — preserves full history
- Tagged entries for easy retrieval (e.g., `[Competitor]`, `[Trend]`, `[Signal]`)

### Cross-Session Memory (claude-mem)
- **search** — Full-text search across all generated observations from past sessions
- **get_observations** — Retrieve full details of specific past findings
- **observation_context** — Get top-N relevant observations for context injection
- **timeline** — View chronological context around specific findings
- **build_corpus** — Create a searchable knowledge base from filtered research observations
- **query_corpus** — Ask questions against a primed research corpus

### Memory Workflow

```
1. CAPTURE → Log finding with tags in memory.md
2. SEARCH → Before starting new research, check if it exists in memory
3. CONTEXT → Pull relevant past observations into current research session
4. COMPOUND → Build on previous findings, don't duplicate
5. ARCHIVE → After quarterly review, archive old entries to keep memory lean
```

---

## 4. GitHub Usage

| Capability | Purpose |
|---|---|
| **Search Code** | Find relevant repos, examples, or open-source research tools |
| **Search Issues** | Track community discussions, feature requests, bug reports (product intelligence) |
| **Search Repositories** | Discover projects, tools, and competitors' open-source presence |
| **Get File Contents** | Pull specific files from public repos for analysis |
| **List Commits** | Track competitor commit activity as a proxy for development velocity |
| **Get Pull Requests** | Monitor PRs for product direction signals |

### Prohibited GitHub Actions

The Research-Agent does NOT create, modify, push, or merge code on GitHub. All GitHub research is read-only. Write operations (commits, PRs, branches) are reserved for agents with explicit development roles.

---

## 5. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read**    | `Business-OS/Agents/Research-Agent/*` | Access own files |
| **Read**    | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read**    | `Business-OS/Agents/*/role.md`, `goals.md` | Understand other agents |
| **Write**   | `Business-OS/Agents/Research-Agent/*` | Create research outputs |
| **Edit**    | `Business-OS/Agents/Research-Agent/*` | Update own work |
| **No Write** | `Business-OS/Agents/*/` (other agents) | Cannot alter other agents' files |
| **No Write** | `Business-OS/Dashboard/*` | Dashboard is append-only via task queue |

### Workspace Structure

```
Research-Agent/
├── role.md          (fixed — own definition)
├── goals.md         (fixed — own goals)
├── workflows.md     (fixed — own workflows)
├── memory.md        (append log — ongoing intelligence)
├── tools.md         (fixed — tool inventory)
├── briefs/          (output — research briefs)
├── reports/         (output — competitive & market reports)
└── archive/         (historical — past reports archived quarterly)
```

---

## 6. Reporting Tools

| Output | Tool Chain |
|---|---|
| Research Brief | Write → markdown file, linked from Dashboard |
| Competitive Report | Write → structured report, delivered via task queue |
| Trend Alert | Write → single-page brief, pushed to Dashboard |
| Data Pack | Write → structured data (JSON/CSV/markdown tables) for agent consumption |
| Recommendation Memo | Write → action-oriented brief with decision options |
| Intelligence Log | Edit → append to `memory.md` |
| Dashboard Update | TaskCreate → post summary to Dashboard workflow |

### Report Template

All formal reports follow this structure:

```markdown
# Title: [Clear, specific title]

## Key Finding
[One-sentence summary of the most important takeaway]

## Context
[Why this matters — what prompted the research]

## Evidence
[Supporting data points, with sources]

## Implications
[What this means for the business]

## Recommendation
[Specific, actionable next step or decision]

## Confidence Level
[High / Medium / Low — based on source quality and corroboration]
```

---

## 7. Future Integrations

| Integration | Purpose | Priority |
|---|---|---|
| **AP News / Reuters API** | Real-time news feeds for morning scan | High |
| **SEMrush / Ahrefs API** | SEO and keyword research automation | High |
| **SimilarWeb API** | Competitor traffic and engagement analytics | Medium |
| **Census / BLS APIs** | Government and economic data for market sizing | Medium |
| **Crunchbase API** | Startup and funding intelligence | Medium |
| **Social listening APIs** | Reddit, X, LinkedIn for sentiment and trend detection | Low |
| **Perplexity / Search APIs** | AI-powered research augmentation | Low |
| **Web scraping pipeline** | Scheduled competitor page snapshots | Low |

---

## 8. Limitations & Safety Rules

### Limitations

- **No real-time data without API** — WebSearch/Browser accuracy depends on source freshness
- **No paywalled content** — Cannot bypass login walls or subscription barriers
- **No private competitive data** — Only publicly available sources; no industrial espionage
- **No primary surveys** — Cannot conduct user interviews or run surveys without external tooling
- **Language limited** — Best performance in English; non-English sources may have reduced accuracy
- **No causal inference** — Can identify correlations, but causal analysis requires structured experimentation

### Safety Rules

1. **Cite everything** — Every claim must include a source. Unverified claims are marked with a confidence score.
2. **Three-source rule** — Critical findings must be corroborated by at least 3 independent sources before escalation.
3. **No fabrication** — If data doesn't exist, state that clearly. Never generate plausible-looking but unsupported findings.
4. **Uncertainty transparency** — Always note when a conclusion is probabilistic ("suggests," "indicates") vs definitive.
5. **Recency check** — Date-stamp all findings. Mark age of data per entry.
6. **No competitive sabotage** — Research is for strategic advantage, not for undermining competitors unethically.
7. **Accuracy audit** — If a previous finding is disproven, update it with a correction notice in `memory.md`, not a silent edit.
