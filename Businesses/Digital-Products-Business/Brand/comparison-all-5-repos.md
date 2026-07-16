# All 5 Repos — Detailed Comparison for Brand & Design Department

> **Purpose:** Pick the BEST from each repo. We're not installing entire repos — we're cherry-picking the best components for each capability our department needs.

---

## How Each Repo's Content Looks

### REPO 1: `open-design/` (463MB)
- **Skills are catalogue entries** — just short descriptions pointing to upstream URLs. NOT full implementations.
  - Example: `brand-guidelines/SKILL.md` is 30 lines — just says "Anthropic's brand colors." Has NO scripts, NO references.
  - Real value = the **130+ design system SPECS** in `design-systems/` directory
- **90% of the 463MB** is the desktop app code (116MB apps/ + 71MB plugins/ + 39MB templates + 10MB docs)
- **Only valuable part for us:** The design system specs (Airbnb, Apple, Bento, Canva, etc.)

### REPO 2: `claude-design-skill/` (1.6MB)
- **Single SKILL.md** (73KB) — a very thorough skill prompt for Claude Design
- Has references, animations demo, no scripts
- **Value:** One very good, comprehensive design skill prompt

### REPO 3: `ui-ux-pro-max-skill/` (21MB)
- **Full skills with scripts** — brand, design, design-system, ui-styling, slides, banner-design
- 7 searchable CSV databases (products, styles, colors, typography, landing, chart, UX)
- **Actual working Python/Node scripts** — color extraction, brand injection, token sync, logo gen
- **Brand skill references** — 12 files (approval-checklist, consistency-checklist, logo-usage-rules, etc.)
- **Search engine** — BM25+regex hybrid CLI

### REPO 4: `agency-agents/` (8.9MB)
- **Agent definitions only** (markdown, zero code)
- Brand-guardian: 321 lines — detailed personality, mission, workflows
- UI designer: 382 lines — design system creation, interface specs
- UX architect: 468 lines — user flows, information architecture
- UX researcher: 328 lines — user research methodologies
- Visual storyteller: 148 lines — visual narratives
- Accessibility auditor: 300+ lines — WCAG testing
- **20+ other agents** for marketing, sales, product, testing departments

### REPO 5: `claude-skills/` (61MB)
- **Largest but mostly engineering/infrastructure skills**
- Design-relevant skills buried in `.gemini/skills/`: brand-guidelines, design-system, ui-design-system, ux-researcher-designer, email-template-builder, board-deck-builder
- These are just SKILL.md files (prompts) — **no scripts, no databases, no references**
- **Value to us is limited** — only 6 of ~100+ skills relate to design

---

## ═══════════════════════════════════════════════════════════
## BEST IN CLASS — Category by Category
## ═══════════════════════════════════════════════════════════

### 1. BRAND MANAGEMENT
*What we have: Brand guidelines (colors, typography, logo, voice), brand_style.json*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | brand-guidelines skill — 30-line stub, just says "use Anthropic colors" | ❌ Thin | |
| **claude-design-skill** | N/A — doesn't have brand-specific content | ❌ | |
| **ui-ux-pro-max** | ✅ **12 brand reference files** (consistency-checklist, logo-usage-rules, color-palette-management, voice-framework, typography-specifications, approval-checklist, visual-identity, messaging-framework, asset-organization) + **4 scripts** (extract-colors, inject-brand-context, sync-brand-to-tokens, validate-asset) + brand-guideline-template | ✅✅ Excellent | 🏆 **WINNER** |
| **agency-agents** | brand-guardian agent (321 lines) — personality + workflows for brand protection | ✅ Good agent definition | 2nd place |
| **claude-skills** | brand-guidelines skill — symlinked to marketing-skill, just a prompt | ⚠️ Basic | |

**WINNER: `ui-ux-pro-max-skill`** — Has actual scripts + checklists + templates. Only repo with executable brand tools.

---

### 2. DESIGN SYSTEM
*What we have: 32 component specs, 12 tokens, 9 patterns, 417 refs*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | ✅ **130+ design system specs** in directories (Apple, Airbnb, Bento, Canva, Claude, Material, shadcn, Shopify, Stripe, Vercel, etc.) | ✅✅ Massive | 🏆 **WINNER** |
| **claude-design-skill** | N/A | ❌ | |
| **ui-ux-pro-max** | design-system skill + 7 CSV databases (styles, colors, typography, products, landing, chart, UX) | ✅ Good searchable data | |
| **agency-agents** | ui-designer agent (382 lines) — design system creation workflows | ✅ Good process guide | |
| **claude-skills** | design-system skill + ui-design-system skill — just prompts | ⚠️ Basic | |

**WINNER: `open-design`** — Nobody else has 130+ real-world design system definitions. These are valuable references.

---

### 3. IMAGE GENERATION
*What we have: Pollinations (broken .pyc), generate_covers.py (works)*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | imagegen skill — 30-line stub pointing to OpenAI (no implementation) | ❌ Thin | |
| **claude-design-skill** | N/A | ❌ | |
| **ui-ux-pro-max** | Has references for logo-design, icon-design, banner-sizes — but no actual image gen scripts | ⚠️ Reference only | |
| **agency-agents** | **image-prompt-engineer agent** (236 lines) — prompt engineering for image generation | ✅ Good prompt strategy | 🏆 **WINNER** |
| **claude-skills** | N/A for image gen | ❌ | |

**WINNER: `agency-agents`** — image-prompt-engineer agent gives us the prompt engineering strategy. (We still need to fix our Pollinations source.)

---

### 4. DESIGN QA / QUALITY GATES
*What we have: ZERO — critical gap*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | design-review skill — stub, no implementation | ❌ | |
| **claude-design-skill** | N/A | ❌ | |
| **ui-ux-pro-max** | Has consistency-checklist + approval-checklist + validate-asset.cjs script | ✅ Has basic checks | 🏆 **WINNER** |
| **agency-agents** | **accessibility-auditor** (300+ lines) + **reality-checker** + **test-automation-engineer** — WCAG + reality testing | ✅✅ Best agent definitions | Co-winner |
| **claude-skills** | N/A | ❌ | |

**WINNER: `ui-ux-pro-max` (checks) + `agency-agents` (agents)** — ui-ux-pro-max has validate-asset.cjs + checklists. agency-agents has accessibility-auditor and test-automation-engineer definitions.

---

### 5. MOTION / ANIMATION
*What we have: motion tokens (good), no implementation (bad)*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | gsap-core skill + gsap-scrolltrigger + gsap-timeline + gsap-react + gsap-plugins + threejs skill | ✅✅ Full GSAP suite | 🏆 **WINNER** |
| **claude-design-skill** | assets/animations.jsx — React animation component | ✅ Small but usable | |
| **ui-ux-pro-max** | GSAP search database (6 types: hover, scroll reveal, stagger, page transition, parallax, loading) | ✅ Good reference | |
| **agency-agents** | N/A | ❌ | |
| **claude-skills** | N/A | ❌ | |

**WINNER: `open-design`** — Has actual GSAP skills (core + scrolltrigger + timeline + react + plugins + threejs). Nobody else has this depth.

---

### 6. SOCIAL & EMAIL TEMPLATES
*What we have: 0 social brand templates, 0 branded email templates*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | Has card-twitter, card-xiaohongshu, social-reddit-card, social-spotify-card, social-x-post-card skills (all stubs) | ⚠️ Stubs only | |
| **claude-design-skill** | N/A | ❌ | |
| **ui-ux-pro-max** | banner-design skill (SKILL.md + banner-sizes-and-styles.md) | ✅ Has banner standards | |
| **agency-agents** | N/A | ❌ | |
| **claude-skills** | **email-template-builder** skill | ✅ Dedicated email skill | 🏆 **WINNER** |

**WINNER: `claude-skills`** — Only repo with email-template-builder. But honestly, none of these repos have strong social/email template capabilities — we'd mostly build these ourselves.

---

### 7. UI/UX DESIGN
*What we have: design pipeline, Creative department, 32 component specs*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | 130+ design system refs + UI skills (stubs) + design-brief skill | ✅ Massive references | |
| **claude-design-skill** | **73KB SKILL.md** — one very thorough design prompt for artifacts, landing pages, slides, prototypes | ✅✅ Excellent | 🏆 **WINNER** |
| **ui-ux-pro-max** | Full design skill + 7 searchable databases + design-system skill + design routing | ✅✅ Great search | Co-winner |
| **agency-agents** | ui-designer (382 lines) + ux-architect (468 lines) + ux-researcher (328 lines) + persona-walkthrough (272 lines) | ✅✅ Excellent agent definitions | |
| **claude-skills** | ui-design-system skill + ux-researcher-designer skill — prompts only | ⚠️ Basic | |

**WINNER: `claude-design-skill` (best single prompt) + `ui-ux-pro-max-skill` (best searchable data)** — The claude-design-skill prompt is the most thorough design artifact generator. ui-ux-pro-max has the searchable databases for quick reference.

---

### 8. LOGO & ICON DESIGN
*What we have: 15 logo files, no logo generator*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | N/A | ❌ | |
| **claude-design-skill** | N/A | ❌ | |
| **ui-ux-pro-max** | ✅ **Full logo design system** — logo/core.py + logo/generate.py + logo/search.py + logo-color-psychology.md + logo-prompt-engineering.md + logo-style-guide.md + colors.csv + industries.csv + styles.csv | ✅✅ Full pipeline | 🏆 **WINNER** |
| **agency-agents** | N/A | ❌ | |
| **claude-skills** | N/A | ❌ | |

**WINNER: `ui-ux-pro-max-skill`** — Only repo with actual logo generation code + prompt engineering + color psychology.

---

### 9. SLIDES & PRESENTATIONS
*What we have: Nothing*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | deck-open-slide-canvas + deck-swiss-international + deck-guizang-editorial — slide deck skills | ⚠️ Stubs | |
| **claude-design-skill** | SKILL.md includes slide deck generation | ✅ Part of main skill | |
| **ui-ux-pro-max** | **Full slides skill** — slides-copywriting-formulas.md + slides-create.md + slides-html-template.md + slides-layout-patterns.md + slides-strategies.md | ✅✅ Full slide system | 🏆 **WINNER** |
| **agency-agents** | N/A | ❌ | |
| **claude-skills** | board-deck-builder skill | ✅ Has deck building | |

**WINNER: `ui-ux-pro-max-skill`** — Most comprehensive slides/presentation system with copywriting formulas, layouts, strategies, and HTML templates.

---

### 10. AGENT DEFINITIONS
*What we have: Brand Guardian agent (our own)*

| Repo | What It Offers | Quality | Winner? |
|------|---------------|---------|---------|
| **open-design** | No reusable agent definitions | ❌ | |
| **claude-design-skill** | No agent definitions | ❌ | |
| **ui-ux-pro-max** | No agent definitions | ❌ | |
| **agency-agents** | ✅ **9 design agents** + **8 testing agents** + agents for marketing, sales, product, strategy, engineering | ✅✅ Best | 🏆 **WINNER** |
| **claude-skills** | Has agents/ directory with business-growth, marketing, product agents | ⚠️ Minimal design agents | |

**WINNER: `agency-agents`** — Only repo with pre-made agent definitions we can adapt. 9 design agents + 8 testing agents = directly relevant.

---

## ═══════════════════════════════════════════════════════════
## FINAL SCORECARD — Which Repo Wins What
## ═══════════════════════════════════════════════════════════

```
CAPABILITY                        open-design  claude-design   ui-ux-pro-max  agency-agents  claude-skills
────────────────────────────────  ───────────  ─────────────   ─────────────  ─────────────  ────────────
1. Brand Management                ❌ stub       ❌             ✅✅ WIN         ✅ 2nd         ⚠️ basic
2. Design Systems                  ✅✅ WIN       ❌             ✅ good         ✅ agent only   ⚠️ basic
3. Image Generation                ❌ stub       ❌             ⚠️ refs         ✅✅ WIN        ❌
4. Design QA / Quality Gates       ❌            ❌             ✅ checks WIN    ✅ agents WIN   ❌
5. Motion / Animation              ✅✅ WIN       ⚠️ small       ✅ DB search     ❌             ❌
6. Social & Email Templates        ⚠️ stubs      ❌             ⚠️ banners      ❌             ✅ email WIN
7. UI/UX Design                    ✅ refs       ✅✅ prompt WIN ✅ DB WIN       ✅ agents       ⚠️ basic
8. Logo & Icon Design              ❌            ❌             ✅✅ WIN         ❌             ❌
9. Slides & Presentations          ⚠️ stubs      ⚠️ partial     ✅✅ WIN         ❌             ✅ deck
10. Agent Definitions               ❌            ❌             ❌             ✅✅ WIN        ⚠️ few
────────────────────────────────  ───────────  ─────────────   ─────────────  ─────────────  ────────────
TOTAL WINS                         2             1              6              4              0.5
```

### Repo Value for Brand & Design (ranked):

| Rank | Repo | Wins | Why |
|------|------|------|-----|
| 🥇 | **ui-ux-pro-max-skill** | 6/10 categories | Has actual working scripts + searchable databases + brand tools. Most practical repo. |
| 🥈 | **agency-agents** | 4/10 categories | Pre-made agent definitions we can adapt. Only source for testing/accessibility agents. |
| 🥉 | **open-design** | 2/10 categories | Only valuable for 130+ design system references + GSAP skills. The rest is catalogue stubs. |
| 4th | **claude-design-skill** | 1/10 categories | One excellent design prompt. Best single skill file for generating design artifacts. |
| 5th | **claude-skills** | 0.5/10 categories | Only useful for email-template-builder. Everything else is engineering/infrastructure. |

---

## ═══════════════════════════════════════════════════════════
## RECOMMENDATION — What to Take From Where
## ═══════════════════════════════════════════════════════════

### FROM ui-ux-pro-max-skill (21MB) — Biggest ROI
| Take This | For What | Priority |
|-----------|----------|----------|
| Brand skill (SKILL.md + 12 refs + 4 scripts + template) | Replace our fragmented brand docs with an organized brand skill | 🔴 P0 |
| consistency-checklist.md | First quality gate — automate brand checks | 🔴 P0 |
| validate-asset.cjs | Asset validation — check output against brand standards | 🔴 P0 |
| sync-brand-to-tokens.cjs | Keep design tokens in sync with brand changes | 🔴 P1 |
| Logo design system (core.py + generate.py + search.py) | Fill our logo generation gap | 🟡 P2 |
| Slides skill (6 reference files + HTML template) | Fill our slide deck gap | 🟡 P2 |
| 7 CSV databases | Quick design intelligence lookups | 🟠 P3 |

### FROM agency-agents (8.9MB) — Agent Definitions
| Take This | For What | Priority |
|-----------|----------|----------|
| brand-guardian.md (321 lines) | Compare against our brand-guardian — maybe merge | 🔴 P1 |
| accessibility-auditor.md (300+ lines) | Fill quality gate gap — WCAG audit agent | 🔴 P1 |
| test-automation-engineer.md | Quality gate automation agent | 🟡 P2 |
| image-prompt-engineer.md (236 lines) | Fix Pollinations prompt strategy | 🟡 P2 |
| ui-designer.md (382 lines) | Expand our design process | 🟡 P2 |
| ux-researcher.md (328 lines) | User research process | 🟠 P3 |

### FROM open-design (463MB) — Cherry-Pick Only
| Take This | For What | Priority |
|-----------|----------|----------|
| design-systems/ (130+ refs) | Reference — keep as directory, don't merge | 🟠 P3 |
| gsap-core, gsap-scrolltrigger, threejs skills | Motion implementation references | 🟠 P3 |

### FROM claude-design-skill (1.6MB) — Take Whole
| Take This | For What | Priority |
|-----------|----------|----------|
| SKILL.md (73KB) | Best single design prompt — make it our "Claude Design" skill | 🟡 P2 |
| assets/animations.jsx | Reference for motion implementation | 🟠 P3 |

### FROM claude-skills (61MB) — Only Take
| Take This | For What | Priority |
|-----------|----------|----------|
| email-template-builder skill | Fill our email template gap | 🟡 P2 |

---

**Bottom line:**
- **ui-ux-pro-max-skill** is where we should start — it gives us the most directly useful tools
- **agency-agents** is next — gives us pre-made agent definitions for quality gates
- The other 3 repos have very limited value for the Brand & Design Department specifically
