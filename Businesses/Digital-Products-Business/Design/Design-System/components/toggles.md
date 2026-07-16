# Toggles

> **Purpose:** Binary on/off controls for settings and preferences.
> **States:** off, on, hover, focus, disabled

---

## Toggle Switch

| Property | Off | On |
|----------|-----|----|
| Track | `--bp-color-surface-tertiary` (#EDEAE4) | `--bp-color-brand-primary` (#4A9E8E) |
| Thumb | `#FFFFFF` | `#FFFFFF` |
| Track size | `44px x 24px` |
| Thumb size | `20px x 20px` |
| Thumb offset | `2px` from edges |
| Radius | `9999px` |
| Cursor | `pointer` |
| Transition | `all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out)` |

---

## Custom Toggle (CSS-only)

```html
<label class="toggle-label">
  <input type="checkbox" class="toggle-input" role="switch" />
  <span class="toggle-visual"></span>
  <span class="toggle-text">Dark Mode</span>
</label>
```

```css
.toggle-label {
  display: inline-flex; align-items: center; gap: 12px;
  min-height: 44px; cursor: pointer;
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-primary);
}

.toggle-input { position: absolute; opacity: 0; width: 0; height: 0; }

.toggle-visual {
  flex-shrink: 0;
  width: 44px; height: 24px;
  background: var(--bp-color-surface-tertiary);
  border-radius: 9999px;
  position: relative;
  transition: all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out);
}

.toggle-visual::after {
  content: ''; position: absolute; top: 2px; left: 2px;
  width: 20px; height: 20px;
  background: white;
  border-radius: 50%;
  box-shadow: var(--bp-shadow-xs);
  transition: all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out);
}

.toggle-input:checked + .toggle-visual {
  background: var(--bp-color-brand-primary);
}
.toggle-input:checked + .toggle-visual::after {
  transform: translateX(20px);
}

.toggle-input:focus-visible + .toggle-visual {
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15);
}

.toggle-input:disabled ~ .toggle-text { opacity: var(--bp-opacity-disabled); }
.toggle-input:disabled + .toggle-visual { opacity: var(--bp-opacity-disabled); }
.toggle-label:has(.toggle-input:disabled) { cursor: not-allowed; }
```

---

## Usage Rules

- Use toggles for binary settings that take effect immediately (no "Save" needed)
- Use checkboxes for binary choices within a form that needs submission
- The `role="switch"` attribute is required for screen reader compatibility
- Label text must clearly describe what the toggle controls
- Provide a brief description for complex toggles
- Toggles must maintain 44px minimum touch target
- On mobile, the entire toggle row should be tappable (consider list-style toggle rows)
