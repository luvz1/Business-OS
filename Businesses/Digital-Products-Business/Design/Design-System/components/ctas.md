# Call-to-Action Sections

> **Purpose:** Conversion-focused sections designed to drive sign-ups, purchases, or key actions.
> **States:** default, scroll-into-view

---

## CTA Section

| Property | Value |
|----------|-------|
| Background | `--gradient-cta` (135deg, #E8A87C, #D4946A) |
| Padding | `80px 24px` |
| Text alignment | `center` |
| Max-width inner | `640px` |
| Radius | `0` (full-width section) |

```html
<section class="cta-section">
  <div class="container">
    <h2 class="cta-section__title">Ready to Find Your Calm?</h2>
    <p class="cta-section__text">Join thousands of people who have transformed their mental wellness.</p>
    <a href="/get-started" class="btn btn-primary btn-lg">Get Started Free</a>
    <p class="cta-section__footnote">No credit card required • Cancel anytime</p>
  </div>
</section>
```

```css
.cta-section {
  padding: var(--bp-space-15) var(--bp-space-8);
  text-align: center;
  background: linear-gradient(135deg, #E8A87C, #D4946A);
}

.cta-section__title {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-display);
  color: white;
  margin-bottom: 16px;
}
.cta-section__text {
  font-size: var(--bp-font-size-body-lg);
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 32px;
  max-width: 640px;
  margin-left: auto; margin-right: auto;
}
.cta-section__footnote {
  font-size: var(--bp-font-size-caption);
  color: rgba(255, 255, 255, 0.7);
  margin-top: 16px;
}

/* Dark CTA variant (for charcoal brand sections) */
.cta-section--dark {
  background: var(--brand-charcoal);
}
.cta-section--dark .cta-section__text { color: rgba(255, 255, 255, 0.8); }

/* Teal CTA variant */
.cta-section--teal {
  background: linear-gradient(135deg, #4A9E8E, #3D8879);
}

/* Split CTA (text left, button right on desktop) */
.cta-section--split { text-align: left; }
.cta-section--split .container {
  display: flex; align-items: center; justify-content: space-between; gap: 40px;
}
@media (max-width: 767px) {
  .cta-section--split .container { flex-direction: column; text-align: center; }
  .cta-section--split .cta-section__text { margin-left: auto; margin-right: auto; }
}
```

---

## CTA Card (Content-Embedded)

For CTAs placed within content (not full-width section):

```css
.cta-card {
  background: linear-gradient(135deg, rgba(74,158,142,0.05), rgba(232,168,124,0.05));
  border: 1px solid var(--bp-color-border-light);
  border-radius: var(--bp-radius-lg);
  padding: var(--bp-space-10) var(--bp-space-9);
  text-align: center;
}
```

---

## Usage Rules

- Full-width CTA sections use the warm amber gradient (`--gradient-cta`) by default
- Dark/charcoal variant for contrast when amber gradient is already used nearby
- Teal variant for product-focused CTA sections
- Title in Playfair Display, body in Inter — standard typography stack
- Primary CTA button on amber gradient uses white background with charcoal text — see buttons.md for the CTA button variant
- Footnote text (small, low opacity) for objection handling: "No credit card required"
- Split variant for longer conversion copy (text left, button right)
- CTA cards for embedded CTAs in blog posts and content pages — never use full-width sections inline
