# Progress Bars

> **Purpose:** Visual progress indicators for multi-step processes, file uploads, and loading operations.
> **States:** empty, indeterminate, determinate (0-100%), complete

---

## Progress Bar

| Property | Value |
|----------|-------|
| Track height | `6px` |
| Track background | `--bp-color-surface-secondary` |
| Fill background | `--bp-color-brand-primary` |
| Fill transition | `width 300ms ease-out` |
| Radius | `9999px` |
| Label | Percentage or description (optional) |

```html
<div class="progress" role="progressbar" aria-valuenow="60" aria-valuemin="0" aria-valuemax="100">
  <div class="progress__fill" style="width: 60%;"></div>
</div>
```

```css
.progress {
  width: 100%; height: 6px;
  background: var(--bp-color-surface-secondary);
  border-radius: var(--bp-radius-full);
  overflow: hidden;
}

.progress__fill {
  height: 100%;
  background: var(--bp-color-brand-primary);
  border-radius: var(--bp-radius-full);
  transition: width var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
```

---

## Progress Bar Variants

### With Label
```html
<div class="progress-wrapper">
  <div class="progress__label">
    <span>Uploading...</span>
    <span>60%</span>
  </div>
  <div class="progress" role="progressbar" aria-valuenow="60" aria-valuemin="0" aria-valuemax="100">
    <div class="progress__fill" style="width: 60%;"></div>
  </div>
</div>
```

```css
.progress-wrapper { display: flex; flex-direction: column; gap: 6px; }
.progress__label { display: flex; justify-content: space-between;
  font-size: var(--bp-font-size-caption);
  color: var(--bp-color-text-secondary); }
```

### Indeterminate (for unknown duration operations)
```css
.progress--indeterminate .progress__fill {
  width: 30% !important;
  animation: bp-progress-indeterminate 1.5s ease-in-out infinite;
}
@keyframes bp-progress-indeterminate {
  0%   { transform: translateX(-100%); }
  100% { transform: translateX(400%); }
}
```

### Success/Failure States
```css
.progress__fill--success { background: rgb(46, 160, 67); }
.progress__fill--warning { background: rgb(242, 180, 68); }
.progress__fill--danger { background: rgb(207, 54, 54); }
```

---

## Small Progress Bar

For inline use (e.g., storage usage indicators):

```css
.progress--sm { height: 4px; }
```

---

## Usage Rules

- Always use `role="progressbar"` with `aria-valuenow`, `aria-valuemin`, and `aria-valuemax`
- Indeterminate progress bars don't need `aria-valuenow` — use `aria-busy="true"` instead
- Progress label should include both the current action description and percentage
- 300ms transition for fill width changes — not instant
- 6px height for primary progress bars, 4px for inline/minimal
- Success color (green) only when the operation is fully complete (100%)
- For multi-step forms, combine progress bar with step indicator text ("Step 2 of 4")
