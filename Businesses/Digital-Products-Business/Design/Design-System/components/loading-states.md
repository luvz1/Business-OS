# Loading States

> **Purpose:** Visual feedback during content loading, form submission, and async operations.
> **States:** idle, loading, loaded, error

---

## Loading Spinner

| Property | Value |
|----------|-------|
| Size | `20px` (inline), `40px` (standalone) |
| Color | `--bp-color-brand-primary` |
| Border width | `2px` (inline), `3px` (standalone) |
| Animation | `spin 600ms linear infinite` |

```css
.spinner {
  display: inline-block;
  width: 20px; height: 20px;
  border: 2px solid var(--bp-color-border-light);
  border-top-color: var(--bp-color-brand-primary);
  border-radius: 50%;
  animation: bp-spin 600ms linear infinite;
}
.spinner--lg { width: 40px; height: 40px; border-width: 3px; }
.spinner--sm { width: 14px; height: 14px; border-width: 2px; }
.spinner--white { border-color: rgba(255,255,255,0.2);
  border-top-color: white; }

@keyframes bp-spin {
  to { transform: rotate(360deg); }
}
```

---

## Button Loading State

```css
.btn--loading {
  position: relative;
  pointer-events: none;
  color: transparent !important;
}
.btn--loading::after {
  content: '';
  position: absolute; top: 50%; left: 50%;
  width: 18px; height: 18px;
  margin: -9px 0 0 -9px;
  border: 2px solid rgba(255,255,255,0.3);
  border-top-color: white;
  border-radius: 50%;
  animation: bp-spin 600ms linear infinite;
}
```

---

## Full-Page Loader

```css
.page-loader {
  position: fixed; inset: 0;
  display: flex; align-items: center; justify-content: center;
  background: var(--bp-color-surface-primary);
  z-index: var(--bp-z-modal);
}
.page-loader__spinner {
  width: 48px; height: 48px;
  border: 3px solid var(--bp-color-border-light);
  border-top-color: var(--bp-color-brand-primary);
  border-radius: 50%;
  animation: bp-spin 600ms linear infinite;
}
```

---

## Inline Loading Text

```css
.loading-text::after {
  content: '';
  animation: bp-loading-dots 1.5s steps(4, end) infinite;
}
@keyframes bp-loading-dots {
  0%   { content: ''; }
  25%  { content: '.'; }
  50%  { content: '..'; }
  75%  { content: '...'; }
  100% { content: ''; }
}
```

---

## Content Area Loading

```css
.content-loading {
  display: flex; flex-direction: column; align-items: center;
  justify-content: center; padding: 60px 24px; gap: 16px;
  color: var(--bp-color-text-secondary);
}
.content-loading__text { font-size: var(--bp-font-size-body-sm); }
```

---

## Usage Rules

- Use spinners for button loading states and inline operations (< 3s expected)
- Use skeleton loaders (see skeleton-loaders.md) for page/content loading (> 3s expected)
- Full-page loaders are for initial app boot only — never for navigation
- Button loading state replaces button text with a white spinner
- Color: teal spinner on light backgrounds, white spinner on branded backgrounds
- Multiple spinners on the same page is a sign of poor UX — consolidate
- Always add `aria-busy="true"` to the loading container and `aria-label="Loading"` to spinners
