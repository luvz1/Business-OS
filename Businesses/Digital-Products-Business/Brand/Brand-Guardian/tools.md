# Brand Guardian Agent — Tools & Capabilities

> **Purpose:** Tools, reference sources, and outputs for brand consistency enforcement.
> **Owner:** Brand Guardian Agent

---

## Reference Sources

| Source | Location | Purpose |
|--------|----------|---------|
| Brand Style Guide | `Brand/guidelines/colors.md` | Color palette reference |
| Brand Typography | `Brand/guidelines/typography.md` | Font specifications |
| Brand Voice | `Brand/guidelines/voice.md` | Voice and tone guidelines |
| Brand Logo Guidelines | `Brand/guidelines/logo.md` | Logo usage rules |
| Full Brand Spec | `Design/brand_style.json` | Complete brand identity definition |
| Design System | `Design/Design-System/` | UI component brand standards |
| Brand Building Skills | `.claude/skills/` (29 skills) | Brand strategy, naming, voice, positioning, messaging, audit, guidelines |

## Installed Brand Skills (arnabbagxd/brand-building-skills)

The following skills are installed in `.claude/skills/` and available for brand operations:

| Skill | Purpose | Use Case |
|-------|---------|----------|
| brand-context | Foundation — stores brand identity, audience, positioning | Read first before any brand work |
| brand-audit | Assess brand health and consistency | Monthly brand audits |
| brand-voice | Define verbal identity, tone, writing style | Voice guideline creation |
| brand-messaging | Messaging hierarchy, value propositions | Taglines, key messages |
| brand-guidelines | Comprehensive brand standards document | Brand book creation |
| brand-positioning | Market positioning, differentiation | Competitive analysis |
| brand-measurement | Brand KPIs, metrics, tracking | Brand health measurement |
| competitor-branding | Competitor brand analysis | Competitive landscape |
| brand-story | Origin story, founder narrative | About page, brand narrative |

## Checking Capabilities

| Check | What It Verifies |
|-------|-----------------|
| Color check | Hex values match brand palette (calm_teal, soft_sage, warm_amber, etc.) |
| Typography check | Font families, weights, sizes match brand specs |
| Logo check | Placement, sizing, spacing, file used |
| Voice check | Tone, personality, word choices align with voice guidelines |
| Format check | Aspect ratios, dimensions match platform specs |
| Consistency check | Does this look like it belongs to the same brand? |

## Outputs

| Output | Format | Recipient |
|--------|--------|-----------|
| Brand Check Report | JSON (brand-audit.json) | Executive Decision + Design |
| Pre-Publish Brand Approval | Status (pass/fail/warn) | Content Factory |
| Brand Violation Alert | JSON | Design Department |
| Weekly Brand Score | Score + Summary | Executive Decision |

## Schema References

| Schema | Location |
|--------|----------|
| Brand Audit Report | `Design/schemas/brand-audit.json` |
