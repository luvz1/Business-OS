# Sales Page Layout

> **Purpose:** High-conversion sales page for products and services.
> **Owner:** Sales / Marketing

---

## Layout Structure

```
┌─────────────────────────────────┐
│           Nav Bar               │  ← minimal, sticky
├─────────────────────────────────┤
│           Hero                  │  ← product-focused, image + text
├─────────────────────────────────┤
│       Problem / Agitation       │  ← emotional hook section
├─────────────────────────────────┤
│      Solution / Product         │  ← product showcase
├─────────────────────────────────┤
│        Benefits                │  ← feature benefit grid
├─────────────────────────────────┤
│      Social Proof              │  ← testimonials + stats
├─────────────────────────────────┤
│       Objections               │  ← FAQ-style concerns
├─────────────────────────────────┤
│        Pricing / Offer         │  ← single CTA card or grid
├─────────────────────────────────┤
│      Scarcity / Urgency        │  ← timer or limited availability
├─────────────────────────────────┤
│           CTA                  │  ← final conversion push
├─────────────────────────────────┤
│          Footer                │  ← minimal footer
└─────────────────────────────────┘
```

---

## Page-Level Guidelines

| Property | Value |
|----------|-------|
| Background | `--bp-color-off-white` |
| Container max-width | `900px` (content), `1200px` (features) |
| Section padding | `80px 24px` (desktop), `48px 20px` (mobile) |
| Typography | Headlines in Playfair Display, body in Inter |

### Key Differences from Landing Page

| Aspect | Landing Page | Sales Page |
|--------|-------------|------------|
| Length | Scannable, shorter | Longer, deep copy |
| Emotion | Inspiration | Problem → solution |
| CTAs | Multiple soft CTAs | Single hard CTA |
| Pricing | Pricing table | Single offer card |
| Testimonials | 2-3 cards | 4-6 + video |
| Objection handling | FAQ section | Dedicated objection section |

---

## Section Patterns

### Problem/Agitation Section
```css
.problem-section { max-width: 720px; margin: 0 auto; text-align: center; }
.problem-section__text { font-size: var(--bp-font-size-body-lg);
  line-height: 1.8; color: var(--bp-color-text-secondary); }
```

### Objection Handling Section
```css
.objection { border-bottom: 1px solid var(--bp-color-border-light);
  padding: 20px 0; }
.objection__question { font-weight: var(--bp-font-weight-semibold);
  margin-bottom: 8px; }
.objection__answer { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary); }
```

---

- Sales pages are longer-form — use anchor links in nav for section jumping
- Include a floating CTA button on mobile that scrolls with the page
- Testimonials should include results/numbers where possible
- Objection handling is not an FAQ — it preemptively addresses buying objections
- Scarcity/urgency elements use amber accent color to draw attention
