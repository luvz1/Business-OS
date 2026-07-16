# Feature Cards

> **Purpose:** Icon + heading + description cards used in feature grids and benefits sections.
> **States:** default, hover

---

## Feature Card

| Property | Value |
|----------|-------|
| Background | `transparent` (default) or `--bp-color-surface-primary` |
| Padding | `24px` |
| Icon Size | `32px x 32px` |
| Radius | `12px` (when background present) |
| Transition | `all var(--bp-motion-duration-reveal) var(--bp-motion-ease-out)` |

```html
<div class="feature-card">
  <div class="feature-card__icon">
    <svg width="32" height="32" viewBox="0 0 32 32" fill="none">
      <!-- icon -->
    </svg>
  </div>
  <h3 class="feature-card__title">Mindful Breathing</h3>
  <p class="feature-card__text">Guided breathing exercises designed to reduce stress in under 5 minutes.</p>
</div>
```

```css
.feature-card {
  padding: var(--bp-space-8);
  border-radius: var(--bp-radius-lg);
  transition: all var(--bp-motion-duration-reveal) var(--bp-motion-ease-out);
}

.feature-card__icon {
  width: 48px; height: 48px;
  display: flex; align-items: center; justify-content: center;
  background: rgba(74, 158, 142, 0.08);
  border-radius: 12px;
  margin-bottom: 16px;
}
.feature-card__icon svg { width: 28px; height: 28px;
  color: var(--bp-color-brand-primary); }

.feature-card__title {
  font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h4);
  margin-bottom: 8px;
  color: var(--bp-color-text-primary);
}

.feature-card__text {
  font-size: var(--bp-font-size-body-sm);
  line-height: 1.6;
  color: var(--bp-color-text-secondary);
}

/* Solid variant (white card background) */
.feature-card--solid {
  background: var(--bp-color-surface-primary);
  box-shadow: var(--bp-shadow-sm);
}
.feature-card--solid:hover {
  transform: translateY(-2px);
  box-shadow: var(--bp-shadow-md);
}

/* Outline variant */
.feature-card--outline {
  border: 1px solid var(--bp-color-border-light);
}
.feature-card--outline:hover {
  border-color: var(--bp-color-brand-primary);
  background: rgba(74, 158, 142, 0.02);
}
```

---

## Feature Grid Layout

```css
.feature-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
  gap: var(--bp-grid-gutter);
}

/* 2-column feature grid (for highlight features) */
.feature-grid--2 {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--bp-grid-gutter);
}
@media (max-width: 767px) { .feature-grid--2 { grid-template-columns: 1fr; } }

/* 4-column feature grid (dense grid) */
.feature-grid--4 {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: var(--bp-grid-gutter);
}
```

---

## Usage Rules

- Feature cards are informational — they should not contain CTAs (that's what CTA cards/sections are for)
- Text should be 1-2 sentences max (40-80 characters)
- Icons must be 28px rendered size in a 48px container with rounded background
- Use consistent icon backgrounds (soft teal at 8% opacity)
- Feature grids collapse to single column on mobile
- If a feature card needs a CTA, it becomes a CTA card pattern (see CTAs)
