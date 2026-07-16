# Future-Proofing — Multi-Product Design System Architecture

> **Purpose:** Guide for extending the Blueprint Studios design system to new products without fragmentation.
> **Owner:** Brand & Design Department / Architecture

---

## 1. Why This Matters

The Blueprint Studios brand will launch multiple digital products over time. Each product needs to feel distinct while remaining unmistakably part of the same brand family. This document defines how to achieve that without forking the design system.

**The goal:** A new product should require **no more than 20 token overrides** and **zero new component files** to feel branded and complete.

---

## 2. Token Inheritance Model

Every product inherits ALL base tokens from `tokens/_variables.css`. Products add a `data-product` attribute on the `<html>` element and override only what differentiates them.

```
:root                          ← ALL products inherit these (brand identity)
  └── [data-product="calm-mind"]  ← Calm Mind token overrides
  └── [data-product="future-x"]   ← Future product X token overrides
```

### Product Token Override File

Each product has a small CSS file in its own directory:

```css
/* Products/calm-mind/assets/css/tokens.css */
[data-product="calm-mind"] {
  /* Override only what differs from base brand */
  --bp-color-brand-primary: #4A9E8E;   /* Same as brand — no override needed */
  --bp-color-brand-accent: #E8A87C;    /* Same as brand — no override needed */
  --bp-font-family-heading: 'Playfair Display', serif;  /* Same — no override */
}
```

A product that only uses brand defaults might need 0 overrides.

---

## 3. What Can Be Overridden vs. What Must Stay

### Overridable (product personality)

| Token | Why override |
|-------|-------------|
| `--bp-color-brand-primary` | Product gets its own accent color |
| `--bp-color-brand-accent` | Distinct CTA color |
| `--bp-font-family-heading` | Different heading voice |
| `--bp-gradient-hero` | Custom hero background |
| `--bp-shadow-glow` | Custom glow accent |
| `--bp-color-brand-charcoal` | Slightly lighter/darker text |
| `--bp-color-brand-off-white` | Slightly different background |
| `--bp-font-size-display` | More/less dramatic headline |
| `--bp-radius-*` | Rounder/sharper corners |
| `--bp-space-*` | Tighter/looser spacing |

### Must NOT override (brand non-negotiables)

| Token | Why it must stay |
|-------|-----------------|
| `--bp-color-success/success-bg` | User expectations for green=success |
| `--bp-color-danger/danger-bg` | User expectations for red=error |
| `--bp-color-warning/warning-bg` | User expectations for amber=warning |
| `--bp-color-info/info-bg` | User expectations for blue=info |
| `--bp-z-*` | Stacking consistency across products |
| `--bp-elevation-*` | Layering consistency |
| `--bp-opacity-*` | Accessibility consistency |
| `--bp-motion-duration-*` | Timing consistency |
| `--bp-motion-ease-*` | Feel consistency |
| `--bp-breakpoint-*` | Responsive consistency |
| `--bp-font-size-body*` | Readability minimums |
| `--bp-font-weight-*` | Readability minimums |
| `--bp-font-lineheight-*` | Readability minimums |

**Rule of thumb:** If overriding the token would confuse users who use multiple Blueprint Studios products, it must stay.

---

## 4. Product Token Categories

When creating a new product, consider these token groups:

### Tier 1: Quick Identity (10 tokens, 5 minutes)
Sets the visual personality. Enough for most products.

```
--bp-color-brand-primary     # Primary accent
--bp-color-brand-secondary   # Secondary accent
--bp-color-brand-accent      # CTA/highlight color
--bp-font-family-heading     # Heading font (can use Playfair Display = no change)
--bp-gradient-hero           # Hero section background
--bp-gradient-cta            # CTA section background
--bp-color-brand-charcoal    # Text color (minor adjustment)
--bp-color-brand-off-white   # Background color (minor adjustment)
--bp-radius-lg               # Card radius (rounder/sharper)
--bp-space-12 / bp-space-13  # Section spacing (tighter/looser)
```

### Tier 2: Immersion (additional 10 tokens, 10 minutes)
For products needing a more unique feel.

```
--bp-color-brand-coral       # Alternative accent
--bp-font-size-display       # More dramatic or subtle hero text
--bp-color-brand-warm-gray   # Secondary text color
--bp-shadow-glow             # Brand glow
--bp-shadow-glow-accent      # CTA glow
--bp-radius-sm               # Button radius (rounder/sharper)
--bp-color-surface-secondary # Section background
--bp-color-border            # Border color
--bp-color-text-link         # Link color
--bp-font-tracking-wide      # Button letter spacing
```

### Tier 3: Full Experience (additional variable tokens)
For products that need a distinct personality. Still limited to ~30 overrides max.

---

## 5. Creating a New Product

### Step 1: Register the product
```css
/* In your product's CSS file */
[data-product="my-product"] {
  /* Tier 1 overrides */
  --bp-color-brand-primary: #6B4EFF;
  --bp-color-brand-accent: #FF6B6B;
}
```

### Step 2: Add data-product attribute
```html
<html lang="en" data-product="my-product">
```

### Step 3: Use components directly
All design system components consume tokens via variables — they automatically adapt to your product tokens. No component overrides needed.

### Step 4: Override patterns if needed
If a layout pattern needs product-specific adjustments, create a `patterns/my-product-<variant>.md` file that references the base pattern and documents only the changes.

---

## 6. Component Extension Rules

Only create new component variants when the existing components cannot express the new design.

| Situation | Action |
|-----------|--------|
| New color scheme | Override tokens (Tier 1) |
| Different button shape | Override `--bp-radius-*` tokens |
| New card layout | Use existing card variants (horizontal, vertical, interactive) |
| New page type | Use existing pattern or compose from existing components |
| Genuinely new UI pattern | Create new component file, register it in overview.md |

**Composition over creation.** Before creating a new component, ask: "Can I build this by composing 2-3 existing components?" If yes, do that and document the composition.

---

## 7. Versioning Strategy

| Change | Version Bump | Example |
|--------|-------------|---------|
| New component added | Minor | `2.0.0` → `2.1.0` |
| Token value changed (refinement) | Minor | `2.1.0` → `2.2.0` |
| Token naming changed | Major | `2.2.0` → `3.0.0` |
| Component HTML structure changed | Major | `2.2.0` → `3.0.0` |
| New token variable added | Minor | `2.2.0` → `2.3.0` |
| Accessibility fix (no API change) | Patch | `2.2.0` → `2.2.1` |

### Breaking Change Policy
- Token renames: Migrate old tokens as aliases for 1 major version before removal
- Component restructures: Keep old CSS classes as deprecated for 1 major version
- Color changes: Announce 1 minor version ahead

---

## 8. Product Discovery Checklist

When a new product is being designed, run through this checklist:

- [ ] Token overrides defined (Tier 1 minimum)
- [ ] All 35+ components visually verified with overrides
- [ ] Dark mode verified for all overridden tokens
- [ ] Contrast ratios verified (WCAG AA) for new color combinations
- [ ] Product name added to overview.md product registry
- [ ] Brand Guardian updated with new product palette
- [ ] AI design rules updated with new product name
- [ ] Social media templates verified with new palette
- [ ] Product-specific cover generation briefs created
- [ ] `_variables.css` updated with product-scoped [data-product] section

---

## 9. Product Registry

| Product | data-product Value | Token Status | Launch Date |
|---------|-------------------|--------------|-------------|
| Blueprint Studios (parent) | (none — uses :root) | Base brand | — |
| The Calm Mind Blueprint | `calm-mind` | Brand default (no overrides needed) | 2026 |
| *(future)* | `product-name` | Tier 1 overrides | TBD |

---

## 10. Anti-Patterns to Avoid

- **Forking** — Never copy the design system files into a product directory. Share via tokens.
- **Component duplication** — A new product should never create its own button component. Use the shared one.
- **Raw value injection** — Override tokens, don't hardcode values in product-specific CSS.
- **Token overrides in component files** — Overrides belong in the product's CSS, not in component specs.
- **Ignoring the base** — If a token already exists for what you need, use it. Don't create product-specific alternatives.
- **Overriding non-negotiables** — Semantic colors, z-index, breakpoints, motion timing must stay consistent.
