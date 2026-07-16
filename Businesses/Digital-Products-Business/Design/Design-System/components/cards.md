# Cards

> **Purpose:** Reusable content container for grouping related information.
> **States:** default, hover (interactive), elevated, inset

---

## Standard Card

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Border Radius | `12px` |
| Padding | `28px 20px` |
| Shadow | `--bp-shadow-sm` |
| Border | `1px solid --bp-color-border-light` (optional, can be omitted) |

```html
<div class="card">
  <h3 class="card__title">Card Title</h3>
  <p class="card__text">Card body content goes here.</p>
</div>
```

```css
.card {
  background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg);
  padding: var(--bp-space-9) var(--bp-space-7);
  box-shadow: var(--bp-shadow-sm);
}
```

---

## Interactive Card

Hoverable, clickable card with lift effect.

| Property | Default | Hover |
|----------|---------|-------|
| Shadow | `--bp-shadow-sm` | `--bp-shadow-md` |
| Transform | `none` | `translateY(-2px)` |
| Transition | — | `300ms ease-out` |

```html
<a href="/product" class="card card--interactive">
  <h3 class="card__title">Product Name</h3>
  <p class="card__text">Product description here.</p>
</a>
```

```css
.card--interactive {
  display: block; text-decoration: none; color: inherit;
  cursor: pointer;
  transition: all var(--bp-motion-duration-reveal) var(--bp-motion-ease-out);
}
.card--interactive:hover {
  transform: translateY(-2px);
  box-shadow: var(--bp-shadow-md);
}
```

---

## Card Variations

### Card with Image
```
┌──────────────────┐
│    [Image]       │  aspect-ratio: 16/9, radius-top: 12px
├──────────────────┤
│  Title           │
│  Description     │  padding: 20px
│  [CTA link]      │
└──────────────────┘
```

```html
<div class="card card--image">
  <div class="card__image">
    <img src="..." alt="..." loading="lazy" />
  </div>
  <div class="card__body">
    <h3 class="card__title">Title</h3>
    <p class="card__text">Description</p>
    <a href="#" class="card__link">Learn more →</a>
  </div>
</div>
```

```css
.card--image { padding: 0; overflow: hidden; }
.card__image { aspect-ratio: 16 / 9; overflow: hidden; }
.card__image img { width: 100%; height: 100%; object-fit: cover;
  transition: transform var(--bp-motion-duration-slow) var(--bp-motion-ease-out); }
.card--interactive:hover .card__image img { transform: scale(1.05); }
.card__body { padding: var(--bp-space-7); }
.card__title { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h4); margin-bottom: 8px; }
.card__text { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary); line-height: 1.6; }
.card__link { display: inline-block; margin-top: 12px;
  font-weight: var(--bp-font-weight-semibold);
  color: var(--bp-color-brand-primary);
  text-decoration: none; }
.card__link:hover { text-decoration: underline; }
```

### Elevated Card
For featured content, modals, or emphasis panels:
```css
.card--elevated { box-shadow: var(--bp-shadow-lg); }
```

### Inset Card
For nested content within sections:
```css
.card--inset {
  background: var(--bp-color-surface-secondary);
  box-shadow: none;
}
```

### Horizontal Card
```html
<div class="card card--horizontal">
  <div class="card__image card__image--horizontal"><img src="..." alt="..." /></div>
  <div class="card__body card__body--horizontal">...</div>
</div>
```

```css
.card--horizontal { display: flex; flex-direction: row; padding: 0; overflow: hidden; }
.card__image--horizontal { aspect-ratio: auto; width: 240px; flex-shrink: 0; }
.card__image--horizontal img { width: 100%; height: 100%; object-fit: cover; }
.card__body--horizontal { flex: 1; padding: var(--bp-space-7); }

@media (max-width: 767px) {
  .card--horizontal { flex-direction: column; }
  .card__image--horizontal { width: 100%; aspect-ratio: 16 / 9; }
}
```

---

## Usage Rules

- Cards are containers — use them for grouping, not for layout
- Avoid stacking too much content in one card (max: 1 image, 1 title, 2 text lines, 1 link)
- Interactive cards need `cursor: pointer`, `text-decoration: none`, and proper semantic element (`<a>` or `<button>`)
- All cards in a grid should be the same height — use CSS grid or flexbox `align-items: stretch`
- Card hover motion is `300ms ease-out` (slower than button motion for pleasant-ness)
- Image zoom on hover: `150ms` delay before starting to prevent accidental triggers
