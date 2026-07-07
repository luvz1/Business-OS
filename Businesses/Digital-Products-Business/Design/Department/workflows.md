# Design Department — Workflows

> **Purpose:** Standard operating workflows for all design operations.
> **Owner:** Design Department

---

## Workflow 1: New Product Cover Design

```
Trigger: Product Factory requests cover for new product
Inputs:
  ├── Product definition (name, description, category)
  ├── Brand style guide (brand_style.json)
  └── Format specs (PDF, ebook, template)

Process:
  1. Reference product definition from Products/
  2. Apply brand color palette — calm_teal primary, warm_amber accent
  3. Use typography: Playfair Display for titles, Inter for body
  4. Design within required aspect ratio (from brand_style.json aspect_ratios)
  5. Ensure text is readable at thumbnail size (minimum font size 24px for titles)
  6. Export at 2x resolution for retina displays
  7. Save source files to Products/Assets/
  8. Upload to Gumroad product page
  9. Notify Product Factory and Brand Guardian

Output: Cover image files → Products/Assets/ + Gumroad
```

## Workflow 2: Social Media Creative

```
Trigger: Content Factory requests social graphic OR scheduled content requires visual
Inputs:
  ├── Content text/copy
  ├── Platform target (TikTok/Instagram/Pinterest/etc.)
  ├── Brand style guide (brand_style.json)
  └── Post format (image, video, carousel)

Process:
  1. Identify platform and reference platform_adaptations in brand_style.json
  2. Select aspect ratio from brand_style.json → visual_identity → aspect_ratios
  3. Apply brand colors and typography
  4. Design composition: hook, visual, CTA hierarchy
  5. Export in correct format for platform
  6. Save to Assets/Creatives/<Platform>/
  7. Notify Content Factory for publishing

Output: Creative asset files → Assets/Creatives/<Platform>/
```

## Workflow 3: Landing Page Design Update

```
Trigger: Executive Decision or Product Factory requests page update
Inputs:
  ├── Page section to update (from Sales/Landing-Pages/)
  ├── Brand style guide
  ├── Motion library for animations
  └── Conversion optimization goals

Process:
  1. Identify section and update requirements
  2. Apply brand styles from brand_style.json
  3. Use Motion library for animations (fade-in, scroll reveals, micro-interactions)
  4. Ensure responsive layout at 3 breakpoints (mobile 375px, tablet 768px, desktop 1200px)
  5. Verify color contrast meets WCAG AA standards (minimum 4.5:1 for text)
  6. Preview and document changes
  7. Hand off for deployment

Output: Updated page design → Landing Page team for deployment
```

## Workflow 4: Brand Consistency Audit

```
Trigger: Weekly OR before any major publishing push
Inputs:
  ├── All published assets across platforms
  ├── Brand style guide (brand_style.json)
  └── Design system components

Process:
  1. Collect assets from all platforms (social, landing page, products, email)
  2. Compare colors against brand palette (hex values from brand_style.json)
  3. Verify typography matches approved fonts
  4. Check logo placement, sizing, and spacing
  5. Verify voice and tone in any text-based assets
  6. Document discrepancies with specific fix recommendations
  7. Report findings to Brand Guardian and Executive Decision

Output: Brand consistency report → Brand Guardian + Executive Decision
```

## Workflow 5: Design System Component Documentation (As Needed)

```
Trigger: New UI pattern created OR component reused 3+ times
Inputs:
  ├── Component/code reference
  ├── Brand style guide
  └── Usage context

Process:
  1. Extract component into reusable format
  2. Document: component name, purpose, props/variants, usage guidelines
  3. Reference brand tokens (colors, spacing, typography)
  4. Add code example for implementation
  5. Save to Design/Design-System/ directory
  6. Notify relevant departments of new component availability

Output: Component documentation → Design/Design-System/
```

## Workflow 6: Brand Guardian Support (On Demand)

```
Trigger: Brand Guardian requests design review or clarification
Inputs:
  ├── Asset in question
  ├── Brand Guardian finding
  └── Current brand guidelines

Process:
  1. Review asset against brand guidelines
  2. Determine if brand guideline needs clarification or asset needs correction
  3. If guideline needs update → propose change to brand_style.json
  4. If asset needs correction → fix and notify
  5. Document outcome

Output: Updated asset or guideline clarification → Brand Guardian
```
