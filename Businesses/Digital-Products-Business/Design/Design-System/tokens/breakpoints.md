# Breakpoint Tokens

> **Purpose:** Responsive breakpoint definitions for all devices and screen sizes.
> **Token Pattern:** `--bp-breakpoint-{name}`

---

## Breakpoint Scale

| Token | Min Width | Target Device | Usage |
|-------|-----------|---------------|-------|
| `--bp-breakpoint-xs` | `0` | Small phones (320px+) | Base styles (mobile-first) |
| `--bp-breakpoint-sm` | `480px` | Large phones | Minor layout adjustments |
| `--bp-breakpoint-md` | `768px` | Tablets | Multi-column layouts begin |
| `--bp-breakpoint-lg` | `1024px` | Small laptops / landscape tablets | Desktop navigation |
| `--bp-breakpoint-xl` | `1200px` | Standard desktops | Full layout, max-width containers |
| `--bp-breakpoint-2xl` | `1440px` | Large desktops | Max-width constraint |
| `--bp-breakpoint-3xl` | `1920px` | Ultra-wide | Horizontal layout optimization |

## Container Max-Widths

| Container Type | Max Width | Usage |
|----------------|-----------|-------|
| Content container | `640px` | Long-form reading, privacy, terms |
| Standard container | `720px` | Sections, forms, contact |
| Wide container | `900px` | Feature grids, benefit sections |
| Full-width | `100%` | Hero, nav bar, footer |

## Responsive CSS Pattern

```css
/* Mobile-first: base styles apply to all, overrides at breakpoints */

/* Mobile (< 768px) — default, no media query needed */
.section { padding: 40px 20px; }
.container { max-width: 100%; padding: 0 20px; }

/* Tablet (768px - 1023px) */
@media (min-width: 768px) {
  .section { padding: 60px 24px; }
  .container { max-width: 720px; margin: 0 auto; }
}

/* Small Desktop (1024px - 1199px) */
@media (min-width: 1024px) {
  .nav-links a { display: inline; }
}

/* Desktop (1200px+) */
@media (min-width: 1200px) {
  .section { padding: 80px 24px; }
}
```

## Navigation Visibility by Breakpoint

| Breakpoint | Nav Links | Hamburger Menu | CTA Button |
|------------|-----------|----------------|------------|
| < 768px | Hidden | Visible | Visible |
| 768px - 1023px | Hidden | Visible | Visible |
| 1024px+ | Visible | Hidden | Visible |

## Grid Columns by Breakpoint

| Breakpoint | Columns | Gutter |
|------------|---------|--------|
| < 768px | 1 | 16px |
| 768px - 1199px | 2 | 20px |
| 1200px+ | 2-3 (auto-fit) | 24px |
