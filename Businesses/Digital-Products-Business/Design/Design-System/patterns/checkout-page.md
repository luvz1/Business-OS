# Checkout Page Layout

> **Purpose:** Purchase and order completion page with payment form, order summary, and trust signals.
> **Owner:** Marketing / Sales

---

## Relationship to Funnel Page

The checkout page is a **checkout-specific variant** of the funnel layout documented in `funnel-page.md`. All funnel rules apply:

- Minimal nav (logo only, no links)
- Two-column desktop: value prop left, form right
- Single-column mobile
- Trust badges + guarantee near the CTA
- Removal of ALL distractions (no related products, no blog links, no social sharing)

---

## Layout Structure

```
┌─────────────────────────────────────┐
│         Minimal Nav (logo only)       │
├─────────────────────────────────────┤
│  ┌──────────────┐ ┌──────────────┐   │
│  │              │ │  Order       │   │
│  │  Contact     │ │  Summary     │   │
│  │  Info        │ │              │   │
│  │              │ │  ─────────  │   │
│  │  Payment     │ │  Item 1     │   │
│  │  (Stripe/    │ │  $XX.XX     │   │
│  │  Gumroad)    │ │  ─────────  │   │
│  │              │ │  Item 2     │   │
│  │  Billing     │ │  $XX.XX     │   │
│  │  Address     │ │  ─────────  │   │
│  │              │ │  Total      │   │
│  │  Pay Button  │ │  $XX.XX     │   │
│  │              │ │              │   │
│  │  Trust       │ │  Guarantee   │   │
│  │  Badges      │ │  Badge       │   │
│  └──────────────┘ └──────────────┘   │
├─────────────────────────────────────┤
│         Minimal Footer               │
└─────────────────────────────────────┘
```

---

## Checkout-Specific Components

| Section | Component | Details |
|---------|-----------|---------|
| Order Summary | Custom section | Items, quantities, pricing breakdown, discount code input |
| Contact Info | `forms.md` | Email, optional phone |
| Payment Form | `forms.md` + Stripe Elements | Credit card, Apple Pay, Google Pay |
| Billing Address | `forms.md` | Name, address, country selector |
| Trust Badges | Inline | Secure checkout, money-back, SSL, payment icons |
| Guarantee | Inline | 30/60-day guarantee statement with icon |
| Pay Button | `ctas.md` | Primary CTA, full-width form submit, "Buy Now" |

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Nav bar | Logo only (identical to funnel-page) |
| Layout | Two-column split, 50/50 |
| Container max-width | `960px` |
| Form max-width | `440px` |
| Order summary width | `400px` (sticky on desktop) |
| Background | `--bp-color-off-white` |
| Form surface | `--bp-color-surface-primary` (white card, radius 12px) |
| Section padding | `60px 24px` |

```css
.checkout-layout { padding-top: 64px; }
.checkout-grid { display: grid;
  grid-template-columns: 1fr 1fr; gap: 48px;
  max-width: 960px; margin: 0 auto; padding: 60px 24px;
  align-items: flex-start; }

/* Order summary — sticky sidebar */
.checkout-summary { position: sticky; top: 80px;
  background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg); padding: 32px;
  box-shadow: var(--bp-shadow-sm); }

/* Payment form card */
.checkout-payment-card { background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg); padding: 32px;
  margin-bottom: 24px; }

@media (max-width: 767px) {
  .checkout-grid { grid-template-columns: 1fr; gap: 24px;
    padding: 32px 16px; }
  .checkout-summary { position: static; }
  .checkout-payment-card { padding: 20px; }
}
```

---

## Form Sections

### Order Summary (Right Column — Sticky)

```css
.order-item { display: flex; justify-content: space-between;
  align-items: center; padding: 12px 0;
  border-bottom: 1px solid var(--bp-color-border-light); }
.order-item:last-child { border-bottom: none; }
.order-item__title { font-size: var(--bp-font-size-body); }
.order-item__price { font-weight: var(--bp-font-weight-semibold); }

/* Discount code */
.discount-code { display: flex; gap: 8px; margin: 16px 0; }
.discount-code input { flex: 1; }
.discount-code button { white-space: nowrap; }

.order-total { display: flex; justify-content: space-between;
  padding: 16px 0 0; font-weight: var(--bp-font-weight-bold);
  font-size: var(--bp-font-size-body-lg);
  border-top: 2px solid var(--bp-color-border); }
.order-total__label { color: var(--bp-color-text-primary); }
.order-total__price { color: var(--bp-color-brand-primary); }
```

### Contact Information

```css
.contact-section { margin-bottom: 32px; }
.contact-section__title { font-size: var(--bp-font-size-body-lg);
  font-weight: var(--bp-font-weight-semibold);
  margin-bottom: 16px; padding-bottom: 8px;
  border-bottom: 1px solid var(--bp-color-border-light); }
```

### Payment Form

```css
.payment-section { margin-bottom: 32px; }
.stripe-element { padding: 12px 16px;
  border: 1px solid var(--bp-color-border);
  border-radius: var(--bp-radius-md);
  background: var(--bp-color-surface-primary); }
.stripe-element:focus-within { border-color: var(--bp-color-brand-primary);
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15); }
.stripe-element--error { border-color: var(--bp-color-danger); }

.pay-button { width: 100%; padding: 16px 24px;
  font-size: var(--bp-font-size-body-lg); margin-top: 24px; }
.pay-button--processing { opacity: 0.7; pointer-events: none; }
```

### Trust Elements

```css
.trust-row { display: flex; justify-content: center;
  gap: 24px; flex-wrap: wrap; margin-top: 16px; }
.trust-badge { display: flex; align-items: center;
  gap: 6px; font-size: var(--bp-font-size-caption);
  color: var(--bp-color-text-secondary); }

.guarantee { text-align: center; margin-top: 24px; }
.guarantee__icon { font-size: 32px; display: block;
  margin-bottom: 8px; }
.guarantee__text { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary);
  max-width: 300px; margin: 0 auto; }
.guarantee__link { color: var(--bp-color-text-link);
  text-decoration: underline; cursor: pointer; }
```

---

## Mobile-Specific Behavior

| Element | Desktop | Mobile |
|---------|---------|--------|
| Layout | Two-column | Single column (order summary first, then form) |
| Order summary | Sticky sidebar | Static, collapsed accordion (expandable) |
| Pay button | In form panel | Sticky bottom bar with total + "Buy Now" |
| Nav | Logo only | Logo only |
| Footer | Minimal links | Minimal links |

```css
/* Mobile sticky payment bar */
@media (max-width: 767px) {
  .mobile-pay-bar { position: fixed; bottom: 0; left: 0;
    width: 100%; padding: 12px 16px;
    background: var(--bp-color-surface-primary);
    box-shadow: 0 -2px 8px rgba(0,0,0,0.1);
    display: flex; justify-content: space-between;
    align-items: center; z-index: var(--bp-z-sticky); }
  .mobile-pay-bar__price { font-weight: var(--bp-font-weight-bold);
    font-size: var(--bp-font-size-body-lg); }
  .mobile-pay-bar__button { min-width: 160px; }
}
```

---

## Integration Patterns

### Gumroad Integration
- Embed Gumroad checkout overlay or use Gumroad's API for product validation
- When using overlay: pass product ID and price via URL params
- Order summary should match Gumroad cart state

### Stripe Integration
- Use Stripe Elements for PCI-compliant card collection
- Separate card element from form for flexibility
- Show card brand icon based on `card.brand`
- Handle SCA authentication modal gracefully

### Discord / Community Access
- After successful payment, redirect to community invite page
- Show proper loading state during post-payment processing
- Include "Access your product" button with download links

---

## States

| State | Behavior |
|-------|----------|
| **Loading** | Skeleton placeholders for order summary; form fields disabled |
| **Empty** | Error message "Your cart is empty" with link to products |
| **Validating** | Button shows spinner; all inputs locked; `pointer-events: none` |
| **Success** | Green success banner; redirect to thank-you/delivery page |
| **Error** | Inline error per field + top-level error alert; no data loss |
| **Offline** | Banner: "You appear to be offline. Please check your connection." |
| **Stripe SCA** | Modal dialog for 3D Secure; dimmed background |

---

## Usage Rules

1. **One page, one purpose** — the only action is "complete purchase." No cross-sells, no upsells, no blog links
2. **Sticky order summary on desktop** — customer always sees what they're paying for
3. **Mobile sticky payment bar** — always visible, shows total + buy button
4. **Inline validation** — errors appear per-field, not in a separate error summary
5. **No destructive navigation warnings** — `beforeunload` handler if form has data
6. **Keep payment fields minimal** — auto-detect card type, use ZIP-only for address when possible
7. **Guest checkout** — no forced account creation; offer account creation after purchase
8. **Post-purchase** — redirect to thank-you page with download/access instructions; no cart items remaining
