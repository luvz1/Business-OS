# Pricing Cards

> **Purpose:** Plan/package comparison cards for conversion-focused pricing sections.
> **States:** default, featured, hover

---

## Pricing Card

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Radius | `12px` |
| Padding | `40px 28px` |
| Shadow | `--bp-shadow-sm` |
| Featured border | `2px solid --bp-color-brand-primary` |
| Featured badge | "Most Popular" overline badge |
| Transition | `all var(--bp-motion-duration-reveal) var(--bp-motion-ease-out)` |

```html
<div class="pricing-card">
  <div class="pricing-card__header">
    <h3 class="pricing-card__name">Pro</h3>
    <p class="pricing-card__price"><span class="pricing-card__amount">$29</span><span class="pricing-card__period">/mo</span></p>
    <p class="pricing-card__description">For growing teams</p>
  </div>
  <ul class="pricing-card__features">
    <li class="pricing-card__feature">✓ Unlimited projects</li>
    <li class="pricing-card__feature">✓ 100 GB storage</li>
    <li class="pricing-card__feature">✓ Priority support</li>
  </ul>
  <div class="pricing-card__cta">
    <a href="#" class="btn btn-primary btn-lg btn--full">Get Started</a>
  </div>
</div>
```

---

## Featured Pricing Card (Most Popular)

```css
.pricing-card--featured {
  border: 2px solid var(--bp-color-brand-primary);
  position: relative;
  transform: scale(1.03);
  box-shadow: var(--bp-shadow-md);
}
.pricing-card--featured .pricing-card__badge {
  position: absolute; top: -13px; left: 50%; transform: translateX(-50%);
  background: var(--bp-color-brand-primary);
  color: white;
  font-size: var(--bp-font-size-caption);
  font-weight: var(--bp-font-weight-semibold);
  letter-spacing: 0.05em;
  padding: 4px 16px; border-radius: 9999px;
  white-space: nowrap;
}
@media (max-width: 767px) {
  .pricing-card--featured { transform: none; }
}
```

---

## CSS Implementation

```css
.pricing-card {
  display: flex; flex-direction: column;
  background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg);
  padding: var(--bp-space-10) var(--bp-space-9);
  box-shadow: var(--bp-shadow-sm);
  transition: all var(--bp-motion-duration-reveal) var(--bp-motion-ease-out);
}
.pricing-card:hover {
  transform: translateY(-3px);
  box-shadow: var(--bp-shadow-md);
}

.pricing-card__header { text-align: center; padding-bottom: 24px;
  border-bottom: 1px solid var(--bp-color-border-light); margin-bottom: 24px; }
.pricing-card__name { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h4); color: var(--bp-color-text-primary);
  margin-bottom: 8px; }
.pricing-card__price { margin-bottom: 4px; }
.pricing-card__amount { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h1); font-weight: 800;
  color: var(--bp-color-text-primary); }
.pricing-card__period { font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-secondary); }
.pricing-card__description { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary); }

.pricing-card__features { list-style: none; padding: 0; margin: 0 0 32px;
  display: flex; flex-direction: column; gap: 12px; }
.pricing-card__feature { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-primary); }
.pricing-card__feature::before { content: '✓'; color: var(--bp-color-brand-primary);
  font-weight: bold; margin-right: 10px; }

.pricing-card__cta { margin-top: auto; }
```

---

## Pricing Grid Layout

```css
.pricing-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--bp-grid-gutter);
  align-items: center;
}
```

## Usage Rules

- Max 4 pricing tiers — 3 is ideal (Basic, Pro, Enterprise)
- Featured card ("Most Popular") should be the middle card
- Featured card uses `scale(1.03)` on desktop; collapses to normal on mobile
- Features should be 4-8 per card — fewer seems sparse, more seems overwhelming
- Use consistent feature sets across tiers (tier A has feature X, tier B has more of X)
- The CTA on the featured card should be Primary; others use Secondary
- Annual pricing should show savings: "Save 20%" badge or strikethrough monthly price
