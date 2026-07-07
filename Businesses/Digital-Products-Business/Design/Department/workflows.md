# Design Department Workflows

> **Purpose:** Standard operating procedures for the Design Department.
> **Owner:** Design Department

---

## Workflow 1: New Social Creative

1. Identify platform (TikTok/Instagram/Pinterest/etc.)
2. Reference platform specs from `brand_style.json` → platform_adaptations
3. Apply brand colors from `brand_style.json` → visual_identity → color_palette
4. Ensure aspect ratio matches platform specification
5. Export in correct format
6. Log to `Operations/Skills/<Platform>/`

## Workflow 2: Product Cover Design

1. Reference product definition in `Products/`
2. Apply brand color palette — use `calm_teal` primary, `warm_amber` for accents
3. Use typography: Playfair Display for titles, Inter/system sans for body
4. Export at required aspect ratio
5. Upload to Gumroad product page
6. Save source to `Products/Assets/`

## Workflow 3: Landing Page Design Update

1. Identify section to update from `Sales/Landing-Pages/`
2. Apply brand styles from `Design/brand_style.json`
3. Use Motion library for animations (fade-in, scroll reveals, micro-interactions)
4. Test responsive layout at 3 breakpoints (mobile/tablet/desktop)
5. Preview and deploy via Netlify
6. Verify UTM parameters and tracking

## Workflow 4: Brand Consistency Check

1. Select platform/output to audit
2. Compare colors against brand palette (use hex values from `brand_style.json`)
3. Verify typography matches approved fonts
4. Check logo placement and sizing
5. Document discrepancies and fix
