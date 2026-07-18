# Blueprint Studios Design System

> **Purpose:** Reusable design tokens, components, patterns, and rules for all Blueprint Studios products.
> **Owner:** Design Department

---

## Structure

```
Design-System/
├── overview.md              ← This file — system index
├── brand_style.json         ← Canonical source of brand truth (Design root)
├── tokens/                  ← Design tokens (colors, typography, spacing, etc.)
│   ├── _variables.css       ← Compiled CSS custom properties
│   ├── colors.md
│   ├── typography.md
│   ├── spacing.md
│   ├── radius.md
│   ├── shadows.md
│   ├── elevation.md
│   ├── opacity.md
│   ├── motion.md
│   ├── breakpoints.md
│   ├── z-index.md
│   └── grid.md
├── components/              ← 31 reusable UI components with all states
├── patterns/                ← 10 layout patterns
├── motion-system.md         ← Animation, transitions, micro-interactions
├── brand-rules.md           ← Logo, imagery, Pollinations prompt templates
├── ai-design-rules.md       ← Claude Design, Motion.dev, Pollinations usage
├── accessibility.md         ← WCAG AA compliance
└── future-proofing.md       ← Token inheritance, versioning, override tiers
```

---

## Design Tokens

Tokens are defined in `brand_style.json` (canonical source). Key references:

| Token Category | Source | Usage |
|---------------|--------|-------|
| Colors | `tokens/colors.md` | Brand palette, semantic, surfaces, dark mode, WCAG AA |
| Typography | `tokens/typography.md` | Font families, weights, responsive scale |
| Spacing | `tokens/spacing.md` | 8px grid system, spacing scale |
| Radius | `tokens/radius.md` | 4px/8px/12px/16px radius scale |
| Shadows | `tokens/shadows.md` | Elevation shadows (sm, md, lg, xl) |
| Elevation | `tokens/elevation.md` | z-stack elevations (0-5) |
| Opacity | `tokens/opacity.md` | Opacity scale for overlays, disabled states |
| Motion | `tokens/motion.md` | Duration and easing tokens |
| Breakpoints | `tokens/breakpoints.md` | Responsive breakpoints |
| Z-Index | `tokens/z-index.md` | Stacking order hierarchy |
| Grid | `tokens/grid.md` | Column grid, gap system, container widths |

---

## Component Registry

| Component | Status | File | States Covered |
|-----------|--------|------|----------------|
| Buttons | ✅ Complete | `components/buttons.md` | Primary, secondary, ghost, accent, sizes (sm/md/lg), icon, loading, disabled, full-width |
| Inputs | ✅ Complete | `components/inputs.md` | Default, focus, error, disabled, with label, with helper text, with icon |
| Textareas | ✅ Complete | `components/textareas.md` | Default, focus, error, disabled, auto-resize |
| Selects | ✅ Complete | `components/selects.md` | Default, focus, error, disabled, with options groups |
| Checkboxes | ✅ Complete | `components/checkboxes.md` | Unchecked, checked, indeterminate, error, disabled |
| Radio Buttons | ✅ Complete | `components/radio-buttons.md` | Unselected, selected, error, disabled, group layout |
| Toggles | ✅ Complete | `components/toggles.md` | Off, on, disabled off/on, with label |
| Cards | ✅ Complete | `components/cards.md` | Default, hover, feature card, course card, product card, pricing card base |
| Pricing Cards | ✅ Complete | `components/pricing-cards.md` | Single, featured/popular, comparison grid, annual/monthly |
| Feature Cards | ✅ Complete | `components/feature-cards.md` | Icon top, icon left, icon grid, hover states |
| Testimonials | ✅ Complete | `components/testimonials.md` | Single quote card, avatar + text, carousel, grid layout |
| Navigation | ✅ Complete | `components/navigation.md` | Desktop navbar, mobile hamburger, sticky, transparent, dropdown |
| Sidebars | ✅ Complete | `components/sidebars.md` | Default, collapsed, with sections, mobile overlay |
| Tables | ✅ Complete | `components/tables.md` | Default, striped, hover rows, responsive scroll, empty state |
| Accordions | ✅ Complete | `components/accordions.md` | Single open, multiple open, with icons, FAQ variant, borderless |
| Tabs | ✅ Complete | `components/tabs.md` | Horizontal, underline, pill, vertical, scrollable |
| Modals | ✅ Complete | `components/modals.md` | Default, small, large, full-screen, confirm dialog, scrollable body |
| Drawers | ✅ Complete | `components/drawers.md` | Right slide, left slide, with overlay, with form |
| Tooltips | ✅ Complete | `components/tooltips.md` | Top, bottom, left, right, rich content |
| Badges | ✅ Complete | `components/badges.md` | Default, brand, success, warning, danger, dot, count, status |
| Alerts | ✅ Complete | `components/alerts.md` | Success, warning, danger, info, with dismiss, with icon, banner variant |
| Toasts | ✅ Complete | `components/toasts.md` | Success, error, warning, info, with action button, stacked |
| Progress Bars | ✅ Complete | `components/progress-bars.md` | Determinate, indeterminate, steps, with label |
| Loading States | ✅ Complete | `components/loading-states.md` | Spinner (sm/md/lg), full-page loader, inline loader, overlay |
| Skeleton Loaders | ✅ Complete | `components/skeleton-loaders.md` | Text line, card, table row, avatar, custom |
| CTAs | ✅ Complete | `components/ctas.md` | Primary CTA, ghost CTA, hero CTA, inline text link, with arrow |
| Footers | ✅ Complete | `components/footers.md` | Minimal, multi-column, with social icons, sticky footer |
| Headers | ✅ Complete | `components/headers.md` | Default, transparent, fixed, with dropdown, with CTA |
| Hero Sections | ✅ Complete | `components/hero-sections.md` | Text hero, image hero, split layout, video hero, product hero |
| FAQ Sections | ✅ Complete | `components/faq-sections.md` | Accordion FAQ, grid FAQ with CTA, category tabs |
| Forms | ✅ Complete | `components/forms.md` | Single field, multi-field, multi-step, with validation, with layout grid |
| Email Templates | ✅ Complete | `components/email-templates.md` | Welcome, newsletter, freebie delivery, content promo, product launch |

**Coverage:** 32 of 32 requested components fully documented with all states.

---

## Layout Patterns

| Pattern | File | Description |
|---------|------|-------------|
| Landing Page | `patterns/landing-page.md` | Top-of-funnel, scannable, multi-section with hero/features/testimonials/CTA |
| Sales Page | `patterns/sales-page.md` | Long-form conversion: problem → solution → objections → CTA |
| Product Page | `patterns/product-page.md` | Product details, screenshots, features, reviews, add-to-cart |
| Blog Page | `patterns/blog-page.md` | Article layout with sidebar, reading progress, author card, comments |
| Dashboard Page | `patterns/dashboard-page.md` | Sidebar + header + content area, cards grid, stat widgets |
| Admin Page | `patterns/admin-page.md` | Management views, data tables, filters, action bars |
| Documentation | `patterns/documentation.md` | Sidebar nav + content, code blocks, table of contents |
| Funnel Page | `patterns/funnel-page.md` | Single-purpose conversion, minimal navigation, focused CTA |
| Checkout Page | `patterns/checkout-page.md` | Order summary, pricing breakdown, form, trust signals |
| Error Page | `patterns/error-page.md` | 404/500, helpful message, navigation links |

**Coverage:** 10 of 10 requested patterns documented.

---

## Animation Standards

| Animation | Duration | Easing | Usage |
|-----------|----------|--------|-------|
| Fade in | 300ms | ease-out | Content reveals |
| Scroll reveal | 600ms | ease-out | Section entrance (IntersectionObserver) |
| Button hover | 200ms | ease-in-out | Interactive elements |
| Stagger delay | 100ms/item | — | Lists, grids, cards |
| Page transition | 400ms | ease-in-out | Route changes |
| Modal enter | 250ms | ease-out | Backdrop + content scale |
| Toast slide | 300ms | ease-out | Notification enter/exit |

Full animation reference: `motion-system.md` (419 lines)

---

## Responsive Breakpoints

| Breakpoint | Width | Target |
|------------|-------|--------|
| Mobile | < 768px | Phone |
| Tablet | 768px - 1199px | Tablet |
| Desktop | ≥ 1200px | Desktop |
| Wide | ≥ 1440px | Large desktop |

---

## Key Design Principles

1. **Consistency over novelty** — Every component follows the same spacing, color, and typography system
2. **Accessibility by default** — WCAG AA is minimum, not a stretch goal
3. **Mobile-first responsive** — All components work from 320px up
4. **AI-reproducible** — Design system is structured so Claude Design, Motion.dev, and other AI tools can generate consistent output (see `ai-design-rules.md`)
5. **Future products inherit** — Token inheritance model ensures every new product automatically matches brand (see `future-proofing.md`)
