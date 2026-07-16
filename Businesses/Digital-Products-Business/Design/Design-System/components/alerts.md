# Alerts

> **Purpose:** Page-level feedback messages for success, warning, error, and info states.
> **States:** visible, dismissible (optional), with icon, with action

---

## Alert

| Property | Value |
|----------|-------|
| Padding | `16px` |
| Radius | `8px` |
| Font size | `14px` |
| Icon | 20px left-aligned (optional) |
| Dismiss | X button (optional) |
| Border | `left` (4px colored bar) |
| Transition | `all var(--bp-motion-duration-slow) var(--bp-motion-ease-out)` |

```html
<div class="alert alert--info" role="alert">
  <svg class="alert__icon" width="20" height="20" viewBox="0 0 20 20">
    <circle cx="10" cy="10" r="8" stroke="currentColor" stroke-width="1.5" fill="none"/>
    <path d="M10 6v5M10 13.5v.5" stroke="currentColor" stroke-width="1.5"/>
  </svg>
  <div class="alert__content">
    <p class="alert__text">Your changes have been saved.</p>
  </div>
  <button class="alert__dismiss" aria-label="Dismiss">&times;</button>
</div>
```

```css
.alert {
  display: flex; align-items: flex-start; gap: 12px;
  padding: var(--bp-space-6);
  border-radius: var(--bp-radius-md);
  font-size: var(--bp-font-size-body-sm);
  border-left: 4px solid transparent;
}

.alert--info { background: rgba(74, 158, 142, 0.08);
  border-left-color: var(--bp-color-brand-primary); }
.alert--info .alert__icon { color: var(--bp-color-brand-primary); }

.alert--success { background: rgba(46, 160, 67, 0.08);
  border-left-color: rgb(46, 160, 67); }
.alert--success .alert__icon { color: rgb(46, 160, 67); }

.alert--warning { background: rgba(242, 180, 68, 0.08);
  border-left-color: rgb(242, 180, 68); }
.alert--warning .alert__icon { color: rgb(242, 180, 68); }

.alert--danger { background: rgba(207, 54, 54, 0.08);
  border-left-color: rgb(207, 54, 54); }
.alert--danger .alert__icon { color: rgb(207, 54, 54); }

.alert__content { flex: 1; }
.alert__text { margin: 0; color: var(--bp-color-text-primary); }
.alert__text + .alert__text { margin-top: 4px; }

.alert__icon { flex-shrink: 0; margin-top: 1px; }

.alert__dismiss {
  flex-shrink: 0; background: none; border: none; cursor: pointer;
  color: var(--bp-color-text-secondary); font-size: 18px; padding: 0; line-height: 1;
}
.alert__dismiss:hover { color: var(--bp-color-text-primary); }
.alert__dismiss:focus-visible { outline: 2px solid var(--bp-color-brand-primary);
  border-radius: 2px; }

/* With action button */
.alert__action { margin-left: auto; flex-shrink: 0; }
```

---

## Alert with Title

```html
<div class="alert alert--danger" role="alert">
  <div class="alert__content">
    <strong class="alert__title">Connection failed</strong>
    <p class="alert__text">Unable to connect to the server. Please try again.</p>
  </div>
</div>
```

```css
.alert__title {
  display: block;
  font-size: var(--bp-font-size-body);
  font-weight: var(--bp-font-weight-semibold);
  margin-bottom: 2px;
  color: var(--bp-color-text-primary);
}
```

## Usage Rules

- Use `role="alert"` for accessibility (screen readers announce automatically)
- Alerts are for page-level feedback — not for toast/notification-style messages
- Icon is strongly recommended but not required (context-dependent)
- Dismiss button is optional — include when the alert is persistent but dismissible
- Success: green-tinted background with green left border
- Warning: amber-tinted background with amber left border
- Danger: red-tinted background with red left border
- Info: teal-tinted background with teal left border
- Alerts should contain 1-2 lines of text max — avoid long paragraphs
- For dismissible alerts, store dismissal in sessionStorage to prevent re-show on page reload
