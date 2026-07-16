# Landing Page Layout

> **Purpose:** Conversion-optimized landing page for marketing campaigns and product launches.
> **Owner:** Marketing

---

## Layout Structure

```
┌─────────────────────────────────┐
│           Nav Bar               │  ← fixed, z-index: 100
├─────────────────────────────────┤
│           Hero                  │  ← 40vh min, gradient-hero bg
├─────────────────────────────────┤
│     Social Proof / Logos        │  ← optional, logos row
├─────────────────────────────────┤
│        Feature Grid             │  ← 3-column feature cards
├─────────────────────────────────┤
│        Benefits                │  ← alternating image/text sections
├─────────────────────────────────┤
│        Testimonials            │  ← 2-3 column grid
├─────────────────────────────────┤
│         Pricing                │  ← 3-4 column pricing grid
├─────────────────────────────────┤
│           FAQ                  │  ← accordion, 720px max
├─────────────────────────────────┤
│        CTA Section             │  ← gradient-cta bg, full-width
├─────────────────────────────────┤
│          Footer                │  ← charcoal bg
└─────────────────────────────────┘
```

---

## Structural Components

| Section | Component | Variant |
|---------|-----------|---------|
| Navigation | `navigation.md` | Default (fixed dark) |
| Hero | `hero-sections.md` | Hero with media (optional) |
| Social Proof | Logos row (inline CSS) | Grayscale logo strip |
| Features | `feature-cards.md` | Feature grid, 3-column |
| Benefits | Custom section | Split layout, image + text |
| Testimonials | `testimonials.md` | 2-3 column grid |
| Pricing | `pricing-cards.md` | 3-tier, featured middle |
| FAQ | `faq-sections.md` | Accordion, 720px |
| CTA | `ctas.md` | Full-width amber gradient |
| Footer | `footers.md` | Standard charcoal |

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Background | `--bp-color-off-white` (#F7F5F0) |
| Max content width | `1200px` |
| Section padding | `80px 24px` |
| Content max-width | `720px` (text-heavy sections) |
| Container class | `.container` with `max-width: 720px/900px/1200px` |

```html
<section class="section">
  <div class="container">
    <!-- section content -->
  </div>
</section>
```

- First section after hero uses `section-alt` for visual break
- Section backgrounds alternate: transparent → white → transparent
- CTA section is always the section before the footer
- No sidebar — single-column flow
- Mobile: stack all multi-column grids to single column
