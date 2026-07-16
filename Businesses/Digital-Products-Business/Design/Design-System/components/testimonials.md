# Testimonials

> **Purpose:** Social proof and customer testimonial displays.
> **States:** N/A (display only)

---

## Testimonial Card

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Padding | `28px 24px` |
| Radius | `12px` |
| Shadow | `--bp-shadow-sm` |
| Quote mark | Decorative opening quote (optional) |
| Star rating | 5-star row (optional) |

```html
<figure class="testimonial">
  <blockquote class="testimonial__text">
    "This has completely transformed my morning routine. I feel calmer, more focused, and more present."
  </blockquote>
  <figcaption class="testimonial__attribution">
    <img class="testimonial__avatar" src="..." alt="Sarah K." loading="lazy" width="44" height="44" />
    <div>
      <span class="testimonial__name">Sarah K.</span>
      <span class="testimonial__role">Calm Mind user, 6 months</span>
    </div>
  </figcaption>
</figure>
```

```css
.testimonial {
  background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg);
  padding: var(--bp-space-9) var(--bp-space-8);
  box-shadow: var(--bp-shadow-sm);
  margin: 0;
}

.testimonial__text {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-body-lg);
  font-weight: 400;
  line-height: 1.7;
  color: var(--bp-color-text-primary);
  font-style: italic;
  margin: 0 0 20px;
  quotes: "“" "”" "‘" "’";
}
.testimonial__text::before { content: "“"; color: var(--bp-color-brand-primary); font-size: 2em;
  line-height: 0; vertical-align: -0.3em; margin-right: 4px; }

.testimonial__attribution {
  display: flex; align-items: center; gap: 12px;
}
.testimonial__avatar {
  width: 44px; height: 44px; border-radius: 50%;
  object-fit: cover;
}
.testimonial__name {
  display: block;
  font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-semibold);
  color: var(--bp-color-text-primary);
}
.testimonial__role {
  display: block;
  font-size: var(--bp-font-size-caption);
  color: var(--bp-color-text-secondary);
}

/* Stars */
.testimonial__stars {
  display: flex; gap: 2px; margin-bottom: 12px;
}
.testimonial__star {
  width: 16px; height: 16px;
  color: #E8A87C; /* amber for gold stars */
}
```

---

## Testimonial Variations

### Centered (for hero/testimonial sections)
```css
.testimonial--centered { text-align: center; }
.testimonial--centered .testimonial__attribution { justify-content: center; }
```

### Card with Background
```css
.testimonial--featured {
  background: linear-gradient(135deg, rgba(74,158,142,0.05), rgba(45,42,38,0.02));
  border-left: 4px solid var(--bp-color-brand-primary);
  box-shadow: var(--bp-shadow-md);
}
.testimonial--featured .testimonial__text { font-size: var(--bp-font-size-body-lg); }
```

---

## Testimonial Grid

```css
.testimonials-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: var(--bp-grid-gutter);
}
```

## Usage Rules

- Always use `<figure>` and `<figcaption>` for semantic structure
- Quote attribution: name is required, role/context is recommended
- Avatar is recommended but optional — use `44px` circular with `object-fit: cover`
- Keep testimonial text to 1-3 sentences (display quotes, not paragraphs)
- Star ratings are optional — only show if the product collects star ratings
- Highlighted/featured testimonials (with left border or background) for the strongest quote
- Max 6 testimonials per page — more becomes overwhelming
- Carousel only if there are 4+ testimonials; otherwise use grid
