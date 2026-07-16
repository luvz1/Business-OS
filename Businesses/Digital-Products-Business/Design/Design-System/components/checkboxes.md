# Checkboxes

> **Purpose:** Binary choice controls for selecting one or more options.
> **States:** unchecked, checked, indeterminate, hover, focus, disabled

---

## Checkbox

| Property | Value |
|----------|-------|
| Box size | `20px x 20px` |
| Border | `1.5px solid --bp-color-border-dark` |
| Radius | `4px` |
| Background (unchecked) | `--bp-color-surface-primary` |
| Background (checked) | `--bp-color-brand-primary` |
| Checkmark | White SVG checkmark |
| Label gap | `10px` |
| Min height | `44px` (touch target with label) |

**States:**
- **Hover:** Border `--bp-color-brand-primary`
- **Focus:** `box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15)`
- **Checked:** Teal background, white checkmark
- **Indeterminate:** Teal background, white dash
- **Disabled:** `opacity: var(--bp-opacity-disabled)`, cursor `not-allowed`

---

## Custom Checkbox (CSS-only)

```html
<label class="checkbox-label">
  <input type="checkbox" class="checkbox-input" />
  <span class="checkbox-visual"></span>
  <span class="checkbox-text">I agree to the terms</span>
</label>
```

```css
.checkbox-label {
  display: inline-flex; align-items: center; gap: 10px;
  min-height: 44px; cursor: pointer;
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-primary);
}

.checkbox-input {
  position: absolute; opacity: 0; width: 0; height: 0;
}

.checkbox-visual {
  flex-shrink: 0;
  width: 20px; height: 20px;
  border: 1.5px solid var(--bp-color-border-dark);
  border-radius: var(--bp-radius-sm);
  background: var(--bp-color-surface-primary);
  position: relative;
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}

/* Checked state */
.checkbox-input:checked + .checkbox-visual {
  background: var(--bp-color-brand-primary);
  border-color: var(--bp-color-brand-primary);
}
.checkbox-input:checked + .checkbox-visual::after {
  content: ''; position: absolute; left: 5px; top: 2px;
  width: 6px; height: 10px;
  border: solid white; border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}

/* Indeterminate state */
.checkbox-input:indeterminate + .checkbox-visual {
  background: var(--bp-color-brand-primary);
  border-color: var(--bp-color-brand-primary);
}
.checkbox-input:indeterminate + .checkbox-visual::after {
  content: ''; position: absolute; left: 4px; top: 8px;
  width: 10px; height: 2px; background: white;
}

/* Hover & Focus */
.checkbox-input:hover + .checkbox-visual { border-color: var(--bp-color-brand-primary); }
.checkbox-input:focus-visible + .checkbox-visual {
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15);
}

/* Disabled */
.checkbox-input:disabled ~ .checkbox-text { opacity: var(--bp-opacity-disabled); }
.checkbox-input:disabled + .checkbox-visual { opacity: var(--bp-opacity-disabled); }
.checkbox-label:has(.checkbox-input:disabled) { cursor: not-allowed; }
```

---

## Usage Rules

- Always wrap label text inside the `<label>` element
- Use native `<input type="checkbox">` and hide it visually — never use divs as checkboxes
- Maintain 44px minimum touch target (checkbox + label height)
- Indeterminate state must be set via JS (`checkbox.indeterminate = true`)
- Group related checkboxes in a `<fieldset>` with `<legend>`
- Error state: apply `--bp-color-danger` to the border of affected checkboxes and show error message below the group
