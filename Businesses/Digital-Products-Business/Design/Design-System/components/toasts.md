# Toasts

> **Purpose:** Transient notifications that appear temporarily and auto-dismiss.
> **States:** enter, visible, exit

---

## Toast

| Property | Value |
|----------|-------|
| Background | `--bp-color-text-primary` (#2D2A26) |
| Text color | `#FFFFFF` |
| Radius | `8px` |
| Padding | `12px 16px` |
| Shadow | `--bp-shadow-lg` |
| Z-Index | `--bp-z-toast` (700) |
| Position | Fixed, top-right (desktop), top-center (mobile) |
| Animation | Slide in `250ms ease-out`, fade out `200ms ease-in` |
| Auto-dismiss | `4000ms` (configurable) |

```html
<div class="toast" role="status" aria-live="polite">
  <div class="toast__content">
    <svg class="toast__icon" width="18" height="18" viewBox="0 0 18 18"><!-- check --></svg>
    <span class="toast__text">Changes saved successfully</span>
  </div>
  <button class="toast__dismiss" aria-label="Dismiss">&times;</button>
</div>
```

```css
.toast {
  display: flex; align-items: center; gap: 12px;
  padding: 12px 16px;
  background: var(--bp-color-text-primary);
  color: white;
  border-radius: var(--bp-radius-md);
  box-shadow: var(--bp-shadow-lg);
  min-width: 280px; max-width: 420px;
  animation: bp-toast-in 250ms ease-out;
}

@keyframes bp-toast-in {
  from { opacity: 0; transform: translateX(100%); }
  to   { opacity: 1; transform: translateX(0); }
}
@keyframes bp-toast-out {
  from { opacity: 1; transform: translateX(0); }
  to   { opacity: 0; transform: translateX(100%); }
}

.toast--removing { animation: bp-toast-out 200ms ease-in forwards; }

.toast--success .toast__icon { color: rgb(46, 160, 67); }
.toast--error .toast__icon { color: rgb(207, 54, 54); }
.toast--warning .toast__icon { color: rgb(242, 180, 68); }
.toast--info .toast__icon { color: var(--bp-color-brand-primary); }

.toast__content { display: flex; align-items: center; gap: 8px; flex: 1; }
.toast__icon { flex-shrink: 0; }
.toast__text { font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-medium); }

.toast__dismiss {
  flex-shrink: 0; background: none; border: none; cursor: pointer;
  color: rgba(255,255,255,0.6); font-size: 18px; padding: 0; line-height: 1;
}
.toast__dismiss:hover { color: white; }

/* Toast container */
.toast-container {
  position: fixed; top: 80px; right: 20px;
  display: flex; flex-direction: column; gap: 8px;
  z-index: var(--bp-z-toast);
}
@media (max-width: 767px) {
  .toast-container { top: 72px; left: 16px; right: 16px; }
  .toast { min-width: 0; max-width: 100%; }
  @keyframes bp-toast-in {
    from { opacity: 0; transform: translateY(-20px); }
    to   { opacity: 1; transform: translateY(0); }
  }
}
```

---

## Toast Types

| Type | Icon Color | Usage |
|------|-----------|-------|
| `toast--success` | Green `#2EA043` | Operation completed |
| `toast--error` | Red `#CF3636` | Operation failed |
| `toast--warning` | Amber `#F2B444` | Warning / caution |
| `toast--info` | Teal `#4A9E8E` | General information |

---

## JavaScript Behavior

```javascript
function showToast(message, type = 'info', duration = 4000) {
  const container = document.querySelector('.toast-container');
  const toast = document.createElement('div');
  toast.className = `toast toast--${type}`;
  toast.setAttribute('role', 'status');
  toast.setAttribute('aria-live', 'polite');
  toast.innerHTML = `
    <div class="toast__content">
      <span class="toast__text">${message}</span>
    </div>
    <button class="toast__dismiss" aria-label="Dismiss">&times;</button>
  `;
  container.appendChild(toast);

  const dismiss = toast.querySelector('.toast__dismiss');
  dismiss.addEventListener('click', () => removeToast(toast));

  setTimeout(() => removeToast(toast), duration);
}

function removeToast(toast) {
  toast.classList.add('toast--removing');
  setTimeout(() => toast.remove(), 200);
}
```

## Usage Rules

- Use `role="status"` and `aria-live="polite"` for accessibility
- Toasts are for transient feedback only — not for critical errors or persistent messages
- Auto-dismiss after 4000ms (configurable per toast)
- Max 3 visible toasts at once; queue additional toasts
- Always include a manual dismiss button
- Stack vertically in the toast container (newest at top)
- On mobile, toasts appear centered at the top with slide-down animation
- Do not use for forms — use inline validation or alerts instead
- Undo actions in toasts ("Item deleted — Undo") are optional but powerful
