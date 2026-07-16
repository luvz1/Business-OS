# Badges

> **Purpose:** Small status labels, tags, counts, and notifications.
> **States:** default, subtle, dot (minimal)

---

## Badge

| Property | Value |
|----------|-------|
| Font size | `11px` |
| Padding | `2px 8px` |
| Radius | `9999px` (pill) |
| Font weight | `600` (semibold) |
| Letter spacing | `0.03em` |

```html
<span class="badge badge--success">Active</span>
<span class="badge badge--warning">Pending</span>
<span class="badge badge--danger">Expired</span>
<span class="badge badge--info">New</span>
<span class="badge badge--neutral">Draft</span>
```

```css
.badge {
  display: inline-flex; align-items: center;
  font-size: 11px;
  font-weight: var(--bp-font-weight-semibold);
  letter-spacing: 0.03em;
  padding: 2px 8px;
  border-radius: var(--bp-radius-full);
  white-space: nowrap;
  line-height: 1.5;
}

.badge--success { background: rgba(46, 160, 67, 0.1);
  color: rgb(46, 160, 67); }
.badge--warning { background: rgba(242, 180, 68, 0.12);
  color: rgb(180, 130, 30); }
.badge--danger { background: rgba(207, 54, 54, 0.1);
  color: rgb(207, 54, 54); }
.badge--info { background: rgba(74, 158, 142, 0.12);
  color: var(--bp-color-brand-primary); }
.badge--neutral { background: var(--bp-color-surface-secondary);
  color: var(--bp-color-text-secondary); }
```

---

## Badge Variants

### Subtle (outlined)
```css
.badge--subtle.badge--success { background: transparent;
  border: 1px solid rgba(46, 160, 67, 0.3); }
.badge--subtle.badge--warning { background: transparent;
  border: 1px solid rgba(242, 180, 68, 0.3); }
.badge--subtle.badge--danger { background: transparent;
  border: 1px solid rgba(207, 54, 54, 0.3); }
.badge--subtle.badge--info { background: transparent;
  border: 1px solid rgba(74, 158, 142, 0.3); }
.badge--subtle.badge--neutral { background: transparent;
  border: 1px solid var(--bp-color-border); }
```

### Dot (minimal — notification indicator)
```css
.badge--dot { width: 8px; height: 8px; padding: 0; border-radius: 50%; }
.badge--dot--success { background: rgb(46, 160, 67); }
.badge--dot--warning { background: rgb(242, 180, 68); }
.badge--dot--danger { background: rgb(207, 54, 54); }
```

---

## Badge with Count (Notification)

```html
<div class="badge-count-wrapper">
  <svg><!-- bell icon --></svg>
  <span class="badge badge--count" aria-label="3 unread notifications">3</span>
</div>
```

```css
.badge--count {
  min-width: 18px; height: 18px; padding: 0 4px;
  display: flex; align-items: center; justify-content: center;
  background: var(--bp-color-danger);
  color: white;
  font-size: 10px;
  border-radius: 9999px;
  position: absolute; top: -4px; right: -4px;
}
```

## Usage Rules

- Badges are display-only — never interactive
- Use semantic badge colors matching the alert/status conventions
- Badge text should be 1-3 words maximum
- Dot badges are for visual status indicators only (no text)
- Count badges are for notification quantities (1-999+)
- Keep badges compact — they're meant to sit next to other content
