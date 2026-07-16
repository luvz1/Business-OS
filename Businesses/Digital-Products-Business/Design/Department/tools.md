# Design Department Tools

> **Purpose:** Registry of design tools, libraries, and skills available to the Design Department.
> **Owner:** Design Department

---

## Installed Tools

### 1. Open Design (nexu-io/open-design)

| Field | Value |
|-------|-------|
| **Type** | Open-source Claude Design alternative (desktop app) |
| **Source** | https://github.com/nexu-io/open-design |
| **Purpose** | Native desktop design app with agent-native design system, skills, and plugins |
| **Status** | 📖 Reference — 13 craft guides, 11 design systems, 6 templates copied to `Design/References/` |

**Integrated References:**
- **Craft Guides:** Color, typography, animation, accessibility, UX laws, form validation, RTL/BiDi, state coverage (see `Design/References/craft/`)
- **Design Systems:** Apple, Airbnb, Bento, Claude, Canva, Notion, shadcn, Shopify, Stripe, Vercel, Minimal (see `Design/References/design-systems/`)
- **Templates:** Dashboard, blog post, email marketing, docs page, contact widget, gamified app (see `Design/References/templates/`)
- **Workflow Rules:** Design process and agent-native workflow (see `Design/References/design-workflow-rules.md`)

### 2. Motion (motiondivision/motion)

| Field | Value |
|-------|-------|
| **Type** | Animation library for JavaScript, React, and Vue |
| **Source** | https://github.com/motiondivision/motion |
| **Purpose** | Professional web animations, micro-interactions, scroll animations, conversion-focused UI |
| **Use Cases** | Landing page animations, product reveals, CTA animations, scroll-triggered reveals |
| **Status** | ✅ Installed (v1.x, `npm install motion` confirmed in `Operations/Deploy/`) |

**Usage Guidelines:**
- Use for fade-in animations on scroll (replacing current `IntersectionObserver` fade-in)
- Product feature reveals with staggered entrance
- CTA button micro-interactions (hover, pulse, attention)
- Trust badge and testimonial card entrance animations
- Scroll-linked effects and layout transitions

**Verification:** `npm install motion` ran successfully — 5 packages added, 0 vulnerabilities

### 3. Claude Design Skill (jiji262/claude-design-skill)

| Field | Value |
|-------|-------|
| **Type** | Claude Code HTML design skill |
| **Source** | https://github.com/jiji262/claude-design-skill |
| **Purpose** | Landing pages, slide decks, interactive prototypes, animated videos, posters, wireframes, visual explorations |
| **Status** | ✅ Installed (`~/.claude/skills/claude-design/SKILL.md`) |

**Integrated:**
- ✅ Reference guides copied to `Design/References/claude-design-skill/` (brand-context, design-principles, design-styles, fact-verification, output-formats, workflow)
- **Department:** Design — triggers on "design a landing page", "prototype this flow", "build a pitch deck" etc.

### 4. Landing Page Skill (claude-skills)

| Field | Value |
|-------|-------|
| **Type** | Claude Code HTML landing page skill |
| **Source** | https://github.com/nextlevelbuilder/claude-skills (marketing/landing) |
| **Purpose** | Premium single-page HTML landing page with 3D CSS animations, GSAP scroll effects, mouse-parallax depth |
| **Status** | ✅ Installed (`~/.claude/skills/landing/SKILL.md`) |

**Key Features:**
- Configurable brand colors via CSS custom properties
- Forcing intake (product + elevator pitch, audience register, brand overrides, tone)
- Outputs single self-contained HTML file
- GSAP scroll-triggered reveals, 3D CSS animations, mouse-parallax depth

**References:** `Design/References/skills/landing/`

### 5. UI-UX-Pro-Max-Skill

| Field | Value |
|-------|-------|
| **Type** | Design intelligence toolkit |
| **Source** | https://github.com/nextlevelbuilder/ui-ux-pro-max-skill |
| **Purpose** | 161 reasoning rules, 67 UI styles, color palettes, font pairings, chart types |
| **Scope** | Installed in `.claude/skills/ui-ux-pro-max/` |
| **Status** | ✅ Installed (`.claude/skills/`) |

**Available Skills:**
- `banner-design` — 22 banner styles for social/ads/web/print
- `brand` — Brand voice, visual identity, messaging, asset management
- `design` — Logo generation (55 styles), CIP (50 deliverables), HTML presentations, icons
- `design-system` — Token architecture, component specs, slide generation
- `slides` — HTML presentations with Chart.js and design tokens
- `ui-styling` — shadcn/ui + Tailwind CSS interface styling
- `ui-ux-pro-max` — Full design intelligence (50+ styles, 161 color palettes, 57 font pairings)

### 5. Brand Style Guide

| Field | Value |
|-------|-------|
| **File** | `Design/brand_style.json` |
| **Type** | JSON specification |
| **Status** | ✅ Active |
| **Reference** | Single source of truth for all visual decisions |

### 6. Brand-Building-Skills (arnabbagxd)

| Field | Value |
|-------|-------|
| **Type** | 29 brand strategy skill markdown files |
| **Source** | https://github.com/arnabbagxd/Brand-building-skills |
| **Purpose** | Brand strategy, naming, identity, voice, positioning, messaging, launch, packaging |
| **Status** | ✅ Installed (`.claude/skills/`) |

**Available Skills:** brand-audit, brand-messaging, brand-naming, brand-positioning, brand-strategy, brand-voice, brand-identity, brand-guidelines, brand-context, brand-story, brand-manifesto, brand-packaging, brand-partnerships, brand-launch, brand-measurement, brand-architecture, rebranding, personal-brand, competitor-branding, and more

### 7. Claude SEO (AgriciDaniel/claude-seo)

| Field | Value |
|-------|-------|
| **Type** | SEO analysis plugin for Claude Code |
| **Source** | https://github.com/AgriciDaniel/claude-seo |
| **Purpose** | SEO audits, schema markup, content quality, AI search optimization, backlink analysis |
| **Status** | ✅ Installed (`.claude/skills/seo/` + `.claude/agents/` + Python venv at `.venv/`) |

**Verification:** All 25 sub-skills copied, 17 agent defs installed, Python dependencies installed in `.venv/` (playwright, matplotlib, weasyprint, google-api-client, etc.)

**Available Sub-Skills (25):** seo-audit, seo-page, seo-technical, seo-content, seo-schema, seo-sitemap, seo-geo, seo-local, seo-maps, seo-backlinks, seo-cluster, seo-drift, seo-ecommerce, seo-hreflang, and more

## Design References Directory

| Path | Purpose |
|------|---------|
| `Design/brand_style.json` | Brand identity (colors, typography, voice, platforms) |
| `Design/References/craft/` | Open Design craft guides (13 files: color, typography, animation, UX laws, accessibility) |
| `Design/References/design-systems/` | Open Design reference design systems (11 curated) |
| `Design/References/templates/` | Open Design templates (6 curated) |
| `Design/References/context.md` | Open Design workflow context from CONTEXT.md |
| `Design/References/design-workflow-rules.md` | Open Design CLAUDE.md workflow rules |
| `Design/Department/` | Department structure and workflows |
| `Assets/Creatives/` | Generated creative assets (organized by platform) |
| `Products/Assets/` | Product-specific design files (covers, thumbnails) |
| `Design/References/skills/landing/` | Landing Page skill guides (brand overrides, tone, positioning) |
| `Design/References/skills/aeo/` | AEO skill references (AI/LLM citation optimization) |
