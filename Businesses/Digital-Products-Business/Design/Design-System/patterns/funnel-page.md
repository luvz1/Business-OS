# Funnel / Checkout Page Layout

> **Purpose:** Conversion-focused funnel pages with minimal distractions.
> **Owner:** Marketing / Sales

---

## Layout Structure

```
┌─────────────────────────────────┐
│       Minimal Nav (logo only)   │  ← no menu links, no CTA
├─────────────────────────────────┤
│  ┌───────────┐ ┌─────────────┐  │
│  │           │ │             │  │
│  │  Value    │ │  Order      │  │  ← 60/40 or 50/50 split
│  │  Propo-   │ │  Summary    │  │
│  │  sition   │ │  + Form     │  │
│  │           │ │             │  │
│  │  Benefits │ │  Trust      │  │
│  │           │ │  Badges     │  │
│  └───────────┘ └─────────────┘  │
├─────────────────────────────────┤
│       Trust Signals / FAQ       │  ← minimal
├─────────────────────────────────┤
│      Minimal Footer             │  ← logo + legal only
└─────────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Nav bar | Logo only (no navigation links) |
| Layout | Two-column split on desktop |
| Max-width | `960px` (wider than standard) |
| Background | `--bp-color-off-white` |
| Body padding | `120px 24px 60px` (accounting for nav) |

```css
.checkout-layout { padding-top: 64px; }
.checkout-grid { display: grid;
  grid-template-columns: 1fr 1fr; gap: 48px;
  max-width: 960px; margin: 0 auto; padding: 60px 24px; }
.checkout-form { max-width: 440px; }
.checkout-summary { background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg); padding: 32px;
  box-shadow: var(--bp-shadow-sm); }

@media (max-width: 767px) {
  .checkout-grid { grid-template-columns: 1fr; gap: 24px; padding: 32px 16px; }
  .checkout-form { max-width: 100%; }
}
```

---

## Funnel-Specific Patterns

### Order Summary
```css
.order-item { display: flex; justify-content: space-between;
  align-items: center; padding: 12px 0;
  border-bottom: 1px solid var(--bp-color-border-light); }
.order-item:last-child { border-bottom: none; }
.order-total { display: flex; justify-content: space-between;
  padding: 16px 0 0; font-weight: var(--bp-font-weight-semibold);
  font-size: var(--bp-font-size-body); }
```

### Trust Badges
```css
.trust-badges { display: flex; justify-content: center; gap: 16px;
  flex-wrap: wrap; margin-top: 24px; }
.trust-badge { display: flex; align-items: center; gap: 6px;
  font-size: var(--bp-font-size-caption);
  color: var(--bp-color-text-secondary); }
```

### Guarantee
```css
.guarantee { text-align: center; padding: 24px 0;
  font-size: var(--bp-font-size-body-sm); color: var(--bp-color-text-secondary); }
.guarantee__icon { font-size: 24px; margin-bottom: 8px; display: block; }
```

---

## Usage Rules

- Funnel/checkout pages remove ALL navigation links — only logo in the nav bar
- No sidebar, no top nav links, no footer links (minimal footer with copyright only)
- Two-column on desktop: value prop left, order form right
- Single column on mobile: value prop collapses to top
- Include trust badges near the CTA (secure checkout, money-back guarantee, etc.)
- Order summary on the right shows items, totals, and any discount codes
- Include a guarantee statement near the payment button
- Background is off-white; form area is a white card
- Remove all distractions — no related products, no blog links, no social sharing
- Mobile: sticky "Buy" button at bottom of viewport for cart value summary
