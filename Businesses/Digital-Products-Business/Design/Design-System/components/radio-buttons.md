# Radio Buttons

> **Purpose:** Single-select choice controls from a set of options.
> **States:** unchecked, checked, hover, focus, disabled

---

## Radio Button

| Property | Value |
|----------|-------|
| Outer circle | `20px x 20px` |
| Border | `1.5px solid --bp-color-border-dark` |
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Inner dot (checked) | `8px` circle, `--bp-color-brand-primary` |
| Label gap | `10px` |
| Min height | `44px` (touch target with label) |

**States:**
- **Hover:** Border `--bp-color-brand-primary`
- **Focus:** `box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15)`
- **Checked:** Teal border, teal inner dot
- **Disabled:** `opacity: var(--bp-opacity-disabled)`

---

## Custom Radio (CSS-only)

```html
<label class="radio-label">
  <input type="radio" name="option" class="radio-input" value="yes" />
  <span class="radio-visual"></span>
  <span class="radio-text">Yes, upgrade my plan</span>
</label>

<label class="radio-label">
  <input type="radio" name="option" class="radio-input" value="no" />
  <span class="radio-visual"></span>
  <span class="radio-text">No, keep my current plan</span>
</label>
```

```css
.radio-label {
  display: inline-flex; align-items: center; gap: 10px;
  min-height: 44px; cursor: pointer;
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-primary);
}

.radio-input {
  position: absolute; opacity: 0; width: 0; height: 0;
}

.radio-visual {
  flex-shrink: 0;
  width: 20px; height: 20px;
  border: 1.5px solid var(--bp-color-border-dark);
  border-radius: 50%;
  background: var(--bp-color-surface-primary);
  position: relative;
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}

/* Inner dot */
.radio-input:checked + .radio-visual::after {
  content: ''; position: absolute; top: 4px; left: 4px;
  width: 10px; height: 10px;
  border-radius: 50%;
  background: var(--bp-color-brand-primary);
}

/* Hover & Focus */
.radio-input:hover + .radio-visual { border-color: var(--bp-color-brand-primary); }
.radio-input:focus-visible + .radio-visual {
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15);
}

/* Disabled */
.radio-input:disabled ~ .radio-text { opacity: var(--bp-opacity-disabled); }
.radio-input:disabled + .radio-visual { opacity: var(--bp-opacity-disabled); }
.radio-label:has(.radio-input:disabled) { cursor: not-allowed; }
```

## Radio Group

```html
<fieldset class="radio-group">
  <legend class="form-label">Billing Frequency</legend>
  <label class="radio-label"><input type="radio" name="billing" class="radio-input" checked /> Monthly</label>
  <label class="radio-label"><input type="radio" name="billing" class="radio-input" /> Annual (Save 20%)</label>
</fieldset>
```

```css
.radio-group { border: none; padding: 0; display: flex; flex-direction: column; gap: 8px; }
.radio-group legend { margin-bottom: 6px; }
```

## Usage Rules

- Always wrap radio in a `<fieldset>` with `<legend>` for accessibility
- One radio must be selected by default (preselect the safest option)
- Radio buttons are for mutually exclusive choices — use checkboxes for multi-select
- Maintain 44px minimum touch target (radio + label height)
- Keep options short (3-7 items); use selects for more options
