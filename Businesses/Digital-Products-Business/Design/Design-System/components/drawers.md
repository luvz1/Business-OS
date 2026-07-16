# Drawers

> **Purpose:** Slide-in panels for secondary content, mobile navigation, and side forms.
> **States:** closed, open, closing

---

## Drawer Panel

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Width | `360px` (desktop), `100vw` (mobile) |
| Side | `right` (default), `left` |
| Shadow | `--bp-shadow-xl` |
| Z-Index | `--bp-z-drawer` (500) |
| Overlay | `rgba(45, 42, 38, 0.5)` |
| Animation | Slide in `250ms ease-out` |
| Padding | `24px` |

```html
<div class="drawer-overlay" id="drawer-overlay" hidden></div>
<aside class="drawer" id="drawer" role="dialog" aria-modal="true" aria-labelledby="drawer-title" hidden>
  <div class="drawer__header">
    <h2 class="drawer__title" id="drawer-title">Settings</h2>
    <button class="btn btn-icon btn-ghost drawer__close" aria-label="Close drawer">
      <svg width="18" height="18" viewBox="0 0 18 18"><path d="M4 4l10 10M14 4L4 14" stroke="currentColor" stroke-width="2"/></svg>
    </button>
  </div>
  <div class="drawer__body">
    <!-- Drawer content -->
  </div>
</aside>
```

```css
.drawer-overlay {
  position: fixed; inset: 0;
  background: rgba(45, 42, 38, 0.5);
  z-index: var(--bp-z-backdrop);
  animation: bp-fade-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
.drawer-overlay[hidden] { display: none; }

.drawer {
  position: fixed; top: 0; right: 0; bottom: 0;
  width: 360px; max-width: 100vw;
  background: var(--bp-color-surface-primary);
  box-shadow: var(--bp-shadow-xl);
  z-index: var(--bp-z-drawer);
  display: flex; flex-direction: column;
  transform: translateX(100%);
  transition: transform var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
.drawer--open { transform: translateX(0); }
.drawer[hidden] { display: none; }

/* Drawer from left */
.drawer--left { right: auto; left: 0; transform: translateX(-100%); }
.drawer--left.drawer--open { transform: translateX(0); }

.drawer__header {
  display: flex; justify-content: space-between; align-items: center;
  padding: 20px 24px;
  border-bottom: 1px solid var(--bp-color-border-light);
}
.drawer__title { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h4); margin: 0; }
.drawer__body { flex: 1; overflow-y: auto; padding: 24px; }
```

---

## Drawer Sizes

```css
.drawer--sm { width: 300px; }
.drawer--lg { width: 480px; }
.drawer--xl { width: 640px; }
@media (max-width: 767px) {
  .drawer, .drawer--sm, .drawer--lg, .drawer--xl { width: 100vw; }
}
```

---

## Usage Rules

- Drawers are for supplementary content that doesn't require a full page navigation
- Use `role="dialog"` and `aria-modal="true"` for accessibility
- `aria-labelledby` must reference the drawer title
- Close button in header is required
- Escape key closes drawer
- Clicking overlay closes drawer
- Prevent background scroll when open (`overflow: hidden` on `<body>`)
- Drawer body should scroll independently of the page
- Slide animation is `250ms ease-out` — faster than modals to feel responsive
- On mobile, drawers go full-width (`100vw`)
- Left-side drawers are typically for navigation; right-side for forms/settings
