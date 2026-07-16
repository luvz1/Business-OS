# Modals

> **Purpose:** Overlay dialog prompts for confirmations, forms, and focused tasks.
> **States:** closed, opening, open, closing

---

## Modal Dialog

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Width (default) | `480px` |
| Width (small) | `400px` |
| Width (large) | `640px` |
| Radius | `12px` |
| Padding | `32px` |
| Shadow | `--bp-shadow-lg` |
| Overlay | `rgba(45, 42, 38, 0.5)` |
| Z-Index (overlay) | `--bp-z-backdrop` (400) |
| Z-Index (modal) | `--bp-z-modal` (600) |
| Animation | `fade-in 200ms, scale-in 200ms` |

```html
<div class="modal-overlay" id="modal-overlay" role="presentation" hidden></div>
<div class="modal" id="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title" hidden>
  <div class="modal__header">
    <h2 class="modal__title" id="modal-title">Confirm Deletion</h2>
    <button class="btn btn-icon btn-ghost modal__close" aria-label="Close">
      <svg width="18" height="18" viewBox="0 0 18 18"><path d="M4 4l10 10M14 4L4 14" stroke="currentColor" stroke-width="2"/></svg>
    </button>
  </div>
  <div class="modal__body">
    <p>Are you sure you want to delete this item? This action cannot be undone.</p>
  </div>
  <div class="modal__footer">
    <button class="btn btn-secondary" data-action="close">Cancel</button>
    <button class="btn btn-primary" style="background: var(--bp-color-danger);">Delete</button>
  </div>
</div>
```

```css
.modal-overlay {
  position: fixed; inset: 0;
  background: rgba(45, 42, 38, var(--bp-opacity-overlay));
  z-index: var(--bp-z-backdrop);
  animation: bp-fade-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
.modal-overlay[hidden] { display: none; }

.modal {
  position: fixed; top: 50%; left: 50%; transform: translate(-50%, -50%);
  width: 480px; max-width: calc(100vw - 32px); max-height: calc(100vh - 64px);
  background: var(--bp-color-surface-primary);
  border-radius: var(--bp-radius-lg);
  padding: var(--bp-space-9);
  box-shadow: var(--bp-shadow-lg);
  z-index: var(--bp-z-modal);
  overflow-y: auto;
  animation: bp-modal-in var(--bp-motion-duration-slow) var(--bp-motion-ease-out);
}
.modal[hidden] { display: none; }

@keyframes bp-modal-in {
  from { opacity: 0; transform: translate(-50%, -50%) scale(0.95); }
  to   { opacity: 1; transform: translate(-50%, -50%) scale(1); }
}

.modal__header { display: flex; justify-content: space-between;
  align-items: flex-start; margin-bottom: 16px; }
.modal__title { font-family: var(--bp-font-family-heading);
  font-size: var(--bp-font-size-h3); margin: 0; }
.modal__close { flex-shrink: 0; }

.modal__body { margin-bottom: 24px; }
.modal__body p { font-size: var(--bp-font-size-body);
  line-height: 1.7; color: var(--bp-color-text-secondary); margin: 0; }

.modal__footer { display: flex; justify-content: flex-end; gap: 12px; }
```

---

## Modal Sizes

```css
.modal--sm { width: 400px; }
.modal--lg { width: 640px; }
.modal--xl { width: 800px; }
.modal--full {
  width: calc(100vw - 32px); height: calc(100vh - 32px);
  max-width: 1200px;
}
```

---

## Trap Focus

Modals must trap keyboard focus:

```javascript
// On open: focus the first focusable element
// On Tab: cycle focus within the modal
// On Escape: close the modal
// On close: return focus to the trigger element
```

## Usage Rules

- Always use `role="dialog"` and `aria-modal="true"`
- `aria-labelledby` must reference the modal title element `id`
- Close button (X) in header is required
- Escape key closes modal
- Clicking overlay closes modal (for non-critical modals)
- Focus trap: Tab cycles within modal, Shift+Tab reverses
- On close, return focus to the element that triggered the modal
- Prevent background scroll when modal is open (`overflow: hidden` on `<body>`)
- Scrolling content: max-height `calc(100vh - 64px)` with `overflow-y: auto`
- Animations: fade + scale (200ms ease-out) — not slide
- Full-screen modals for complex forms or content on mobile
