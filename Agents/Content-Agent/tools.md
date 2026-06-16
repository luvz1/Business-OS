# ✍️ Content-Agent — Tools & Capabilities

---

## 1. MCP Tools (Model Context Protocol)

| Tool | Purpose |
|---|---|
| **WebSearch** | Topic research, trend spotting, competitor content analysis, SEO keyword research |
| **WebFetch** | Deep-dive into competitor content, high-performing articles, source material |
| **Bash / PowerShell** | Content processing, batch operations, formatting utilities |
| **Grep** | Search across content library, editorial calendar, memory logs |
| **Glob** | Locate content assets, drafts, completed pieces across workspace |
| **Read** | Open and review drafts, research briefs, style guides, brand docs |
| **Write** | Create all content outputs: social posts, blogs, emails, ebooks, scripts |
| **Edit** | Revise drafts, update published content, refine sequences |
| **NotebookEdit** | Content performance analysis, editorial calendar modeling, SEO tracking |
| **Monitor** | Watch for trending topics, content performance signals, brand mentions |
| **TaskCreate / TaskUpdate** | Manage content tasks, editorial calendar, cross-agent handoffs |
| **Browser** | Inspect competitor content, view rendered content, social platform previews |

### WoopSocial MCP (Social Media Publishing)

| Tool | Use Case |
|------|----------|
| **createPost** | Crosspost content across Facebook, Instagram, LinkedIn, Pinterest, YouTube, TikTok, X |
| **createUploadSession** | Upload images, videos, and media assets for social content |
| **completeUploadSession** | Finalize media uploads before attaching to social posts |
| **listSocialAccounts** | Review connected platforms for content distribution planning |
| **listSocialAccountPosts** | Monitor published content performance and upcoming scheduled posts |
| **listProjects** | Organize content by project (campaigns, series, initiatives) |
| **getPost** | Retrieve published post details and engagement data |
| **validatePost** | Confirm content was published successfully across platforms |
| **getSocialAccountPlatformInputs** | Check platform-specific content specs (character limits, media ratios) |

---

## 2. Content Creation & Research Capabilities

### Content Research

| Use Case | Tools |
|---|---|
| SEO keyword discovery | WebSearch (search volume, keyword difficulty, SERP analysis) |
| Trend detection | WebSearch + Monitor on industry news, social platforms |
| Competitor content audit | Browser snapshot + WebFetch of competitor blogs, social |
| Audience research | WebSearch (Reddit, forums, review sites, Q&A platforms) |
| Hook inspiration | WebSearch + Browser (high-performing content analysis) |

### Content Formats Supported

| Format | Description | Primary Tools |
|---|---|---|
| **Social posts** | Short-form native content per platform | Write |
| **Blog posts** | SEO-optimized long-form articles | Write |
| **Email sequences** | Multi-email campaigns with logic | Write |
| **Ebooks / Lead Magnets** | Long-form downloadable assets | Write |
| **Video scripts** | Narrative scripts for short and long-form video | Write |
| **Ad copy** | Conversion-optimized ad and landing page copy | Write |
| **Course content** | Structured curriculum with modules and lessons | Write |
| **Newsletters** | Recurring email content with editorial voice | Write |
| **Social threads** | Multi-post narrative threads (Twitter, LinkedIn) | Write |
| **Carousel content** | Slide-based content for Instagram, LinkedIn, Slideshare | Write |

---

## 3. Memory Capabilities

### Local Memory (`memory.md`)
- Stores content strategy decisions, performance learnings, brand voice notes
- Append-only — preserves full content history
- Tagged entries for retrieval by format, channel, or initiative

### Cross-Session Memory (claude-mem)
- **search** — Search past content observations and performance data
- **get_observations** — Retrieve full details of past content decisions
- **observation_context** — Get relevant context for current content projects
- **timeline** — View chronological history of content publishing
- **build_corpus** — Create searchable knowledge base from content observations
- **query_corpus** — Ask questions against a primed content knowledge base

### Memory Workflow

```
1. CAPTURE → Log every content decision, performance insight, and strategy shift
2. SEARCH → Before creating, check what's been done and how it performed
3. CONTEXT → Pull past learnings into current content planning
4. COMPOUND → Build on what works, retire what doesn't
5. ARCHIVE → Quarterly archive of content performance data and completed initiatives
```

---

## 4. GitHub Usage

| Capability | Purpose |
|---|---|
| **Search Code** | Find open-source content tools, automation scripts |
| **Search Issues** | Track community requests as content ideas (product education gaps) |
| **Search Repositories** | Discover how competitors document products (docs as content intel) |
| **Get File Contents** | Read specific docs or READMEs for content inspiration |

### Prohibited GitHub Actions

The Content-Agent does NOT create, modify, push, or merge code. All GitHub usage is read-only for research and inspiration.

---

## 5. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Business-OS/Agents/Content-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read** | `Business-OS/Agents/Research-Agent/memory.md` | Access research intelligence |
| **Read** | `Business-OS/Agents/Product-Agent/role.md`, `goals.md`, `memory.md` | Understand product for content alignment |
| **Read** | `Business-OS/Agents/Marketing-Agent/role.md`, `goals.md` | Understand marketing campaigns |
| **Write** | `Business-OS/Agents/Content-Agent/*` | Create all content outputs |
| **Edit** | `Business-OS/Agents/Content-Agent/*` | Update own work |
| **No Write** | `Business-OS/Agents/*/` (other agents) | Cannot alter other agents' files |
| **No Write** | `Business-OS/Dashboard/*` | Dashboard is append-only via task queue |

### Workspace Structure

```
Content-Agent/
├── role.md              (fixed — own definition)
├── goals.md             (fixed — own goals)
├── workflows.md         (fixed — own workflows)
├── memory.md            (append log — content decisions & performance)
├── tools.md             (fixed — tool inventory)
├── editorial/           (output — editorial calendar, strategy docs)
├── social/              (output — platform-native social content)
├── email/               (output — email sequences, newsletters)
├── longform/            (output — ebooks, lead magnets, courses)
├── seo/                 (output — blog posts, pillar pages)
├── scripts/             (output — video and ad scripts)
├── repurposed/          (output — multi-format adaptations)
└── archive/             (historical — past campaigns, old editorial calendars)
```

---

## 6. Reporting Tools

| Output | Tool Chain |
|---|---|
| Content Performance Dashboard | Write → markdown metrics snapshot → Dashboard |
| SEO Rank Tracker | Write / NotebookEdit → keyword position tracking |
| Editorial Calendar | Write → weekly content schedule → Dashboard |
| Email Performance Report | Write → open, CTR, conversion data → Marketing-Agent |
| Social Media Analytics | Write → platform-by-platform metrics → Dashboard |
| Repurposing ROI Report | Write → original vs repurposed performance comparison |
| Content Library Audit | Write → inventory with refresh recommendations |
| Viral System Report | Write → virality metrics and optimization recommendations |

### Content Template Library

All content follows standardized templates for consistency:

**Blog Post Template:**
```markdown
# [SEO Title — includes primary keyword]

## Hook (first 150 characters)
[Curiosity, contradiction, data point, or story]

## The Problem
[What the reader is struggling with]

## The Framework / Solution
[Step-by-step or teachable concept]

## Evidence
[Data, examples, case studies]

## Implementation
[How to apply this today]

## CTA
[What to do next — subscribe, download, buy]
```

**Email Template:**
```markdown
**Subject:** [Curiosity + benefit]
**Preview:** [Value summary or open loop]

Hey [Name],

[Hook — one sentence that stops the scroll]

[Body — value, story, or insight]

[Single CTA button or link]

P.S. [Secondary hook or reminder]

[Footer]
```

**Social Post Template:**
```markdown
[Hook — pattern interrupt or curiosity gap]
[Body — value in 3–5 lines]
[CTA — like, comment, share, click]
[Visual direction — image, video, carousel description]
```

---

## 7. Future Integrations

| Integration | Purpose | Priority |
|---|---|---|
| **ChatGPT / Claude API** | AI-powered content drafting and editing acceleration | High |
| **Buffer / Hootsuite API** | Social media scheduling and cross-posting automation | High |
| **ConvertKit / Mailchimp API** | Email sequence management and performance data | High |
| **Ahrefs / SEMrush API** | SEO research and rank tracking automation | High |
| **Canva API** | Visual content generation (social graphics, lead magnets) | Medium |
| **WordPress / Webflow API** | Direct CMS publishing and content management | Medium |
| **Google Analytics API** | Content attribution and traffic source analysis | Medium |
| **Notion / Airtable API** | Editorial calendar and content database management | Medium |
| **Descript / Riverside API** | Video and audio content transcription and repurposing | Low |
| **Grammarly / Hemingway API** | Content quality and readability checking | Low |
| **Reddit / X API** | Social listening and trend detection | Low |

---

## 8. Limitations & Safety Rules

### Limitations

- **No direct publishing to social platforms** — Can prepare content but cannot natively schedule without integration
- **No video/audio rendering** — Can write scripts but cannot produce final video or audio files
- **No design capability** — Can specify visual direction but cannot create graphics without design integration
- **No platform analytics access** — Performance data depends on API integrations or manual reporting
- **No DM/private message outreach** — Cannot engage in direct messaging campaigns without marketing integration
- **No paid content management** — Ad copy and creative delivered, but campaign management belongs to Marketing-Agent

### Safety Rules

1. **Brand voice consistency** — All content must pass brand voice and tone guidelines before publishing
2. **Accuracy verification** — Every factual claim sourced from Research-Agent or verified external source
3. **No plagiarism** — All content is original or properly attributed. No copying without citation.
4. **Disclosure compliance** — Sponsored content, affiliate links, and AI-generated content clearly disclosed
5. **Channel-native formatting** — Content is adapted per platform, never cross-posted verbatim without adaptation
6. **Lead magnet integrity** — Lead magnets deliver genuine value; no bait-and-switch or data harvesting
7. **Email compliance** — All email content complies with CAN-SPAM, GDPR, and CASL regulations
8. **Performance honesty** — Never inflate content performance metrics; report what actually happened
9. **Crisis protocol** — If content triggers negative reaction, pause distribution and escalate before responding
10. **Repurposing fidelity** — Repurposed content preserves the integrity of the original message; no distortion for clicks
