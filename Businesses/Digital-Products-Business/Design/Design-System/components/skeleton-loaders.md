# Skeleton Loaders

> **Purpose:** Placeholder content previews while data is loading (preferred over spinners for content).
> **States:** loading, loaded

---

## Skeleton Loader

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-secondary` |
| Radius | `4px` |
| Animation | `shimmer` |
| Duration | `1.5s` ease-in-out infinite |

```css
.skeleton {
  background: var(--bp-color-surface-secondary);
  border-radius: var(--bp-radius-sm);
  position: relative;
  overflow: hidden;
}
.skeleton::after {
  content: '';
  position: absolute; inset: 0;
  background: linear-gradient(90deg,
    transparent,
    rgba(255, 255, 255, 0.5),
    transparent
  );
  animation: bp-shimmer 1.5s ease-in-out infinite;
}

@keyframes bp-shimmer {
  0%   { transform: translateX(-100%); }
  100% { transform: translateX(100%); }
}
```

---

## Skeleton Patterns

### Text Block
```html
<div class="skeleton-text" aria-busy="true" aria-label="Loading content">
  <div class="skeleton skeleton--heading"></div>
  <div class="skeleton skeleton--line"></div>
  <div class="skeleton skeleton--line"></div>
  <div class="skeleton skeleton--line skeleton--line--short"></div>
</div>
```

```css
.skeleton--heading { height: 28px; width: 60%; margin-bottom: 16px; }
.skeleton--line { height: 14px; width: 100%; margin-bottom: 10px; }
.skeleton--line--short { width: 70%; }
.skeleton--line:last-child { margin-bottom: 0; }
```

### Card Skeleton
```css
.skeleton--card {
  height: 200px; border-radius: var(--bp-radius-lg);
}
```

### Avatar Skeleton
```css
.skeleton--avatar {
  width: 44px; height: 44px; border-radius: 50%;
}
```

### Image Skeleton
```css
.skeleton--image {
  width: 100%; aspect-ratio: 16 / 9;
  border-radius: var(--bp-radius-md);
}
```

### Table Row Skeleton
```css
.skeleton--table-row {
  display: grid; grid-template-columns: 2fr 1fr 1fr 80px; gap: 12px;
  padding: 12px 16px;
}
.skeleton--table-cell { height: 16px; }
```

---

## Page Layout Skeleton

```html
<div class="page-skeleton" aria-busy="true" aria-label="Loading page">
  <div class="skeleton skeleton--heading" style="width: 40%;"></div>
  <div class="skeleton skeleton--line"></div>
  <div class="skeleton skeleton--line"></div>
  <div class="skeleton skeleton--line skeleton--line--short"></div>
  <div class="skeleton skeleton--image" style="margin: 24px 0;"></div>
  <div class="skeleton skeleton--line"></div>
  <div class="skeleton skeleton--line"></div>
</div>
```

---

## Usage Rules

- Use skeleton loaders for page content, card grids, tables, and any content that takes > 3s to load
- Use spinners (loading-states.md) for button/submission states (< 3s)
- Skeleton shapes should mirror the actual content layout — not random block shapes
- Always use `aria-busy="true"` on the skeleton container
- Match skeleton border-radius to the actual component's radius
- Skeleton width ratios: headings (60%), body lines (100%), short lines (70%)
- 1.5s shimmer duration — fast enough to feel responsive, slow enough to not strobe
- Remove skeleton elements (not just hide) when content loads to avoid layout artifacts
