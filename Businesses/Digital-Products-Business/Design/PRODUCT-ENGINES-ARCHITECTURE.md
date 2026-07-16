# Brand & Design — Product Engines Architecture

> **Purpose:** Defines the internal pipeline architecture for the Brand & Design Department.
> **Owner:** Brand & Design
> **Version:** 1.0.0

---

## Division of Responsibility

```
Content Factory                         Brand & Design
─────────────────                       ─────────────────
Research                                Cover Engine (covers)
Product Planning                        Interior Layout Engine (pages)
Outline & Chapters                      Template Engine (reusable layouts)
Writing & Editing                       Mockup Engine (marketing visuals)
Fact Checking                           Export Engine (PDF/EPUB/DOCX/HTML/ZIP)
Exercises, Prompts, Worksheets          Asset Library (reusable design assets)
```

**Content Factory** writes the words. **Brand & Design** designs the presentation.
Never let Design become a writing department. Never let Content become a design department.

---

## Pipeline Architecture

```
Product Factory (orchestrator)
│
├── 1. Product Definition → Products/*.json
│
├── 2. Content Factory
│     └── Writes: chapters, exercises, prompts, worksheets, checklists
│
├── 3. Brand & Design
│     ├── Cover Engine → Print-ready covers + social thumbnails
│     ├── Interior Layout Engine → Multi-page branded interiors
│     ├── Template Engine → Reusable structured layouts
│     ├── Export Engine → PDF / EPUB / DOCX / HTML / ZIP
│     └── Mockup Engine → Marketing visuals + device frames
│
├── 4. Quality Gates
│     ├── Brand compliance check
│     ├── Color validator
│     └── Export integrity test
│
└── 5. Publishing
      └── Gumroad (primary) → ZIP package delivery
```

---

## Engine Specifications

### 1. Cover Engine (EXISTING, needs upgrade)

**Location:** `Design/design_pipeline.py` → Cover brief generation
**Upgrade needed:** Add print-ready PDF generation with bleed/crop marks/CMYK

### 2. Interior Layout Engine (NEW)

**Location:** `Design/Interior-Layout-Engine/interior_engine.py`
**Responsibility:** Convert structured content into formatted multi-page interiors

**Supported product types (Tier 1):**
- ebook — continuous text with chapters
- workbook — exercises, fill-in spaces, worksheets
- guide — instructional, step-by-step with illustrations
- planner — dated layouts, tables, recurring sections
- journal — date entries, reflection prompts, trackers

**Layout features:**
- Brand typography (Playfair Display headings, Inter body)
- Brand colors (teal, sage, amber, coral, charcoal)
- 8px grid spacing system
- Professional headers/footers with page numbers
- Chapter openers with decorative elements
- Table of contents (auto-generated)
- Exercise/worksheet layouts with dotted lines and checkboxes
- Planner grids (weekly/monthly/daily spreads)

### 3. Template Engine (NEW)

**Location:** `Design/Template-Engine/template_engine.py`
**Responsibility:** Generate reusable structured templates

**Supported types:**
- Checklists — bullet-style with checkable items
- Trackers — grid-style habit/water/intake trackers
- Cheatsheets — single-page reference layouts
- Worksheets — structured with prompts and fillable areas
- Templates (invoice, contract, email scripts, sales scripts)
- SOPs — numbered step-by-step layouts

### 4. Export Engine (NEW)

**Location:** `Design/Export-Engine/export_engine.py`
**Responsibility:** Convert completed designs into final formats

**Formats:**
| Format | Use Case | Library |
|--------|----------|---------|
| PDF (digital) | Gumroad download | fpdf2 |
| PDF (print) | Amazon KDP (CMYK, bleed, crop marks) | fpdf2 + Pillow |
| EPUB | E-readers, Apple Books | markdown → EPUB template |
| DOCX | Editable source | python-docx |
| HTML | Web preview, landing pages | markdown → Jinja2 |
| Markdown | Source format | (input format) |
| ZIP | Gumroad package | zipfile |

### 5. Mockup Engine (NEW)

**Location:** `Design/Mockup-Engine/mockup_engine.py`
**Responsibility:** Generate marketing visuals from finished products

**Outputs:**
- Device frames (iPad, iPhone, laptop)
- 3D book renders (perspective covers)
- Social preview graphics (Instagram, Pinterest)
- Gumroad thumbnail variations

### 6. Asset Library (NEW)

**Location:** `Design/Asset-Library/`
**Responsibility:** Store and provide reuseable design elements

**Contents:**
- Brand icons (illustrations, dividers, ornaments)
- Layout templates (reusable page structures)
- Color palettes (brand + product-specific)
- Typography specs
- Gradient presets

---

## Product Factory Orchestrator (NEW)

**Location:** `Design/Product-Factory/product_factory.py`
**Responsibility:** End-to-end orchestration of product creation

### Flow:

```python
product_factory.run(product_id="PROD-2026-07-07-xxx")
```

1. Load product definition from `Products/*.json`
2. Invoke Content Factory to write content
3. Pass content to Cover Engine → generate cover
4. Pass content to Interior Layout Engine → generate interiors
5. Pass to Template Engine (if applicable) → generate templates
6. Pass to Export Engine → generate all formats
7. Pass to Mockup Engine → generate marketing visuals
8. Package into ZIP
9. Quality Gate → verify exports
10. Report completion, dispatch to publishing

---

## Directory Structure

```
Design/
├── PRODUCT-ENGINES-ARCHITECTURE.md      # This file
├── design_pipeline.py                    # Cover brief generation (existing)
├── render_brief_previews.py              # HTML preview renderer (existing)
├── brand_style.json                      # Brand visual identity
│
├── Cover-Engine/                         # UPGRADE EXISTING
├── Interior-Layout-Engine/               # NEW — this sprint
├── Template-Engine/                      # NEW — this sprint
├── Export-Engine/                        # NEW — this sprint
├── Mockup-Engine/                        # NEW — this sprint
├── Asset-Library/                        # NEW — this sprint
│
├── Product-Factory/                      # NEW — orchestrator
│
├── output/                               # Generated outputs
│   ├── briefs/                           # Cover briefs
│   ├── social/                           # Social briefs
│   ├── assets/                           # Asset briefs
│   ├── interiors/                        # Generated page interiors
│   ├── exports/                          # Final export packages
│   └── mockups/                          # Marketing visuals
│
├── Department/                           # Department docs
└── references/                           # Brand reference files
```

---

## Build Order (This Sprint)

1. **Interior Layout Engine** — ebook/workbook/guide/planner layouts
2. **Template Engine** — checklists, trackers, cheatsheets
3. **Export Engine** — PDF/DOCX/HTML/EPUB/ZIP
4. **Cover Engine v2** — print-ready covers with bleed/CMYK
5. **Mockup Engine** — device frames and 3D book renders
6. **Product Factory** — end-to-end orchestrator + cron
