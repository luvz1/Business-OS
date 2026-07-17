# Design Department

> **Purpose:** Owns all visual design, brand identity, UI/UX, and creative production for the Digital-Products-Business.
> **Owner:** Design Department
> **Status:** ✅ Operational

---

## Mission

Translate evidence-based anxiety relief into professional, trustworthy, and emotionally resonant visual communication across all platforms — products, landing pages, social media, email, and brand assets.

## Domain

| Area | Ownership |
|------|-----------|
| Brand Identity | Logo, colors, typography, visual guidelines |
| Product Design | Ebook covers, workbook layouts, Canva templates |
| Landing Page UI | Layout, components, animations, responsive design |
| Social Creatives | Image templates, video overlays, thumbnails |
| Email Design | Template styling, responsive email layouts |
| Conversion Design | CTA placement, visual hierarchy, trust signals |

## Boundaries

- Does NOT write content (owned by Content Department)
- Does NOT manage social accounts (owned by Marketing)
- Approves all visual assets before publishing
- All design decisions must reference `brand_style.json`

---

## Cross-Department Communication

### ↔️ Brand Department

The **Brand Department** (`Brand/`) owns brand identity, guidelines, and quality enforcement. Design Department is the executor of the Brand's visual direction.

| Relationship | Brand Component | Design Consumes |
|---|---|---|
| Brand identity source | `Design/brand_style.json` | Every engine loads colors, fonts, and voice from this file |
| Quality enforcement | `Brand/Brand-Guardian/` | Audits design outputs for brand compliance |
| Quality gates | `Brand/Quality-Gates/brand_compliance.py` | Verifies brand rules across all assets |
| AI image prompts | `Brand/Image-Prompt-Engineer/` | Provides structured prompts for cover/template generation |
| Banner specs | `Brand/scripts/banner_generator.py` | Platform-specific dimension templates |

**Communication flow:**
1. Brand defines identity -> stored in `Design/brand_style.json`
2. Design renders assets -> using brand colors/typography from `brand_style.json`
3. Brand-Guardian audits -> scores and findings recorded
4. Brand reports findings -> Design remediates
5. Continuous Learning (`Brand/Continuous-Learning/`) tracks score history and trends

### 🏭 Product Factory

The **Products/Factory** (`Products/Factory/product_factory.py`) is the entry point for product generation. When it generates a product:

1. It creates the product metadata JSON
2. Calls `Design/Product-Factory/product_factory.py` orchestrator
3. The orchestrator chains: Cover -> Interior -> Template -> Export -> Mockup -> Quality Gate
4. Products/Factory's quality gate verifies that Design rendering files actually exist
5. On pass, Products/Factory can publish to Gumroad via `Products/Gumroad/gumroad_manager.py`

**Current rendering status:** Cover Engine and Interior Engine operational. Template, Export, and Mockup engines need Pollinations image integration for full asset generation.
