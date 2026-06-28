# Content-Agent — Tools & Capabilities

> **Role:** Content Strategy Director — PDE consumption, brief building, writer routing, script validation

---

## 1. MCP Tools (Model Context Protocol)

| Tool | Purpose |
|---|---|
| **WebSearch** | Research enrichment — trend validation, audience intelligence, competitive context |
| **WebFetch** | Deep-dive into specific sources for brief references |
| **Bash / PowerShell** | Run validation scripts, pipeline operations, file management |
| **Grep** | Search across briefs, scripts, writer outputs, memory logs |
| **Glob** | Locate PDE files, brief files, writer output directories |
| **Read** | Open PDE production_requirements.json, incoming scripts, research intelligence |
| **Write** | Create content_brief.json, validation reports, routing logs |
| **Edit** | Revise briefs, update routing records, fix validation issues |
| **NotebookEdit** | Pipeline analysis, cycle time tracking, validation rate calculations |
| **Monitor** | Watch writer output directories for new script submissions |
| **TaskCreate / TaskUpdate** | Manage routing tasks, cross-agent handoffs, escalation flags |

---

## 2. Python Modules

| Module | Purpose | Type |
|---|---|---|
| **content_brief_builder.py** | Assemble ContentBrief dataclass from PDE + research enrichment | NEW |
| **writer_registry.py** | Register writers, map format→capability, route briefs, collect scripts | NEW |
| **strategy_builder.py** | Convert PDE production_requirements.json into strategic brief context | REWRITTEN |
| **prompt_assembler.py** | Build brief-based prompts for writer consumption | ADAPTED |
| **output_validator.py** | Brief validation + Script Quality Gate + platform rules checks | EXTENDED |
| **generator.py** | Core LLM calling and content parsing (used for enrichment, not direct generation) | UPDATED |

### Shared Modules (referenced from other agents)

| Module | Location | Purpose |
|---|---|---|
| **Shared/env.py** | `Agents/Shared/env.py` | Environment loading (load_dotenv) |
| **Platform Rules** | `Scripts/platform_rules.py` | Per-platform content constraints (shared data module) |

---

## 3. Content Formats Routed

| Format | Writer Target | PDE Format |
|---|---|---|
| TikTok Reel | Short-Form-Video-Writer | tiktok_reel |
| Instagram Reel | Short-Form-Video-Writer | instagram_reel |
| YouTube Short | Short-Form-Video-Writer | youtube_short |
| Bluesky Video | Short-Form-Video-Writer | bluesky_video |
| YouTube Video | Long-Form-Video-Writer | youtube_video |
| Webinar Script | Long-Form-Video-Writer | webinar |
| Podcast Script | Long-Form-Video-Writer | podcast_script |
| Instagram Carousel | Carousel-Copy-Writer | instagram_carousel |
| LinkedIn Carousel | Carousel-Copy-Writer | linkedin_carousel |
| Reddit Post | Social-Copy-Writer | reddit_post |
| X/Twitter Post | Social-Copy-Writer | x_post |
| Bluesky Text | Social-Copy-Writer | bluesky_text |
| Threads Post | Social-Copy-Writer | threads_post |
| LinkedIn Post | Social-Copy-Writer | linkedin_post |
| Pinterest Pin | Social-Copy-Writer | pinterest_pin |
| Medium Article | Article-Writer | medium_article |
| Blog Post | Article-Writer | blog_post |
| Quora Answer | Article-Writer | quora_answer |
| Cross-Format Hook/CTA | Hook-CTA-Specialist | any (on quality data) |

---

## 4. File System Permissions

| Operation | Scope | Purpose |
|---|---|---|
| **Read** | `Businesses/Digital-Products-Business/Marketing/PDE/output/*.json` | Read PDE production requirements |
| **Read** | `Business-OS/Agents/Content-Agent/*` | Access own files |
| **Read** | `Business-OS/Dashboard/*` | Read Dashboard state |
| **Read** | `Business-OS/Agents/Research-Agent/` | Access research intelligence |
| **Read** | `Business-OS/Scripts/platform_rules.py` | Platform rules data |
| **Write** | `Business-OS/Agents/Content-Agent/briefs/` | Write content briefs |
| **Write** | `Business-OS/Agents/Content-Agent/scripts/` | Write validated scripts |
| **Write** | `Business-OS/Agents/Content-Agent/memory.md` | Log routing decisions |
| **Write** | `Business-OS/Agents/*-Writer/intake/` | Route briefs to writers |
| **Read** | `Business-OS/Agents/*-Writer/output/` | Collect scripts from writers |
| **Write** | `Business-OS/Agents/Media-Agent/intake/` | Route validated scripts |
| **Write** | `Business-OS/Agents/Video-Agent/intake/` | Route validated video scripts |

---

## 5. Validation Rules Reference

### Content Brief Validator Checks

| Check | Rule |
|---|---|
| Schema completeness | All required ContentBrief fields present |
| Angle clarity | Core angle is a complete, specific statement (not generic) |
| Key points | 3-5 specific, actionable points |
| Visual notes | Actionable — a producer could build from these notes |
| Platform constraints | Character limits, media ratios, format rules respected |
| Brand voice | Tone and messaging match brand voice guidelines |
| Hook direction | Appropriate for platform+format combination |

### Script Quality Gate Checks

| Check | Rule |
|---|---|
| Schema compliance | All required ScriptDraft fields for format |
| Platform constraints | Character count, media spec, formatting rules |
| Visual producibility | Visual notes can be produced by Media/Video-Agent |
| Claim grounding | Every factual claim has a source or reference |
| Hook presence | Script opens with an appropriate hook |
| CTA match | CTA matches the brief's strategic CTA |
| Format rules | Format-specific rules from Platform Rules module |
