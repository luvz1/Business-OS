# Brand Design System

> **Purpose:** Reusable design components, patterns, and tokens for the Calm Mind Blueprint brand.
> **Owner:** Design Department

---

## Structure

```
Design-System/
├── overview.md          ← This file
├── tokens/              ← Design tokens (colors, spacing, typography)
├── components/          ← Reusable UI components
└── patterns/            ← Common layout patterns
```

## Design Tokens

Tokens are defined in `brand_style.json` (canonical source). Key references:

| Token Category | Source | Usage |
|---------------|--------|-------|
| Colors | `brand_style.json → visual_identity → color_palette` | All visual elements |
| Typography | `brand_style.json → visual_identity → typography` | All text |
| Aspect Ratios | `brand_style.json → visual_identity → aspect_ratios` | All media output |
| Spacing | 8px grid system | Layout and component spacing |
| Border Radius | 8px (small), 12px (medium), 16px (large) | Cards, buttons, containers |

## Component Registry

*(To be populated as components are created)*

| Component | Status | Location | Usage |
|-----------|--------|----------|-------|
| — | — | — | — |

## Layout Patterns

*(To be populated as patterns are documented)*

## Animation Standards

| Animation | Duration | Easing | Usage |
|-----------|----------|--------|-------|
| Fade in | 300ms | ease-out | Content reveals |
| Scroll reveal | 600ms | ease-out | Section entrance |
| Button hover | 200ms | ease-in-out | Interactive elements |
| Stagger delay | 100ms/item | — | Lists, grids |

## Responsive Breakpoints

| Breakpoint | Width | Target |
|------------|-------|--------|
| Mobile | < 768px | Phone |
| Tablet | 768px - 1199px | Tablet |
| Desktop | ≥ 1200px | Desktop |
