# Selects

> **Purpose:** Single and multi-select dropdown menus for form inputs.
> **States:** default, hover, focus, error, disabled

---

## Single Select

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Text | `--bp-color-text-primary` |
| Border | `1.5px solid --bp-color-border` |
| Font | `16px` Inter, 400 weight |
| Padding | `10px 16px` |
| Height | `44px` (minimum touch target) |
| Radius | `8px` |
| Arrow | Custom SVG chevron (not native arrow) |
| Cursor | `pointer` |

**States:** Same hover/focus/error/disabled as text inputs.

---

## Native Select (Default)

```html
<div class="form-field">
  <label class="form-label" for="plan">Select Plan</label>
  <div class="select-wrapper">
    <select id="plan" class="select">
      <option value="" disabled selected>Choose a plan</option>
      <option value="basic">Basic</option>
      <option value="pro">Pro</option>
      <option value="enterprise">Enterprise</option>
    </select>
  </div>
</div>
```

---

## CSS Implementation

```css
.select-wrapper { position: relative; width: 100%; }
.select-wrapper::after {
  content: ''; position: absolute; right: 14px; top: 50%;
  transform: translateY(-50%);
  width: 10px; height: 6px;
  background: var(--bp-color-text-secondary);
  clip-path: polygon(0 0, 100% 0, 50% 100%);
  pointer-events: none;
}

.select {
  appearance: none; -webkit-appearance: none;
  display: block; width: 100%;
  height: 44px;
  padding: var(--bp-space-5) var(--bp-space-10) var(--bp-space-5) var(--bp-space-6);
  background: var(--bp-color-surface-primary);
  border: 1.5px solid var(--bp-color-border);
  border-radius: var(--bp-radius-md);
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-primary);
  cursor: pointer;
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.select:hover { border-color: var(--bp-color-border-dark); }
.select:focus { border-color: var(--bp-color-brand-primary); outline: none;
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15); }
.select--error { border-color: var(--bp-color-danger); }
.select:disabled { background: var(--bp-color-surface-tertiary);
  opacity: var(--bp-opacity-disabled); cursor: not-allowed; }

/* Styling for <option> — limited, but sufficient */
.select option { padding: 12px; }
```

---

## Multi-Select

For multi-select, use a checkbox dropdown component instead of the native `<select multiple>`:

```html
<div class="dropdown-multiselect">
  <button class="dropdown-multiselect__trigger" aria-haspopup="listbox" aria-expanded="false">
    <span>Select categories (2)</span>
    <svg class="chevron" width="12" height="12"><!-- chevron icon --></svg>
  </button>
  <ul class="dropdown-multiselect__menu" role="listbox" aria-multiselectable="true" hidden>
    <li role="option" aria-selected="true" class="checkbox-option">
      <span class="checkbox checkbox--sm checkbox--checked"></span> Anxiety
    </li>
    <li role="option" aria-selected="false" class="checkbox-option">
      <span class="checkbox checkbox--sm"></span> Sleep
    </li>
  </ul>
</div>
```

This is built with JavaScript — the pattern is: trigger button → dropdown list with checkboxes.

---

## Usage Rules

- Use native `<select>` for single-select with up to 15 options
- Use custom checkbox dropdown for multi-select (never `<select multiple>`)
- Placeholder option (`disabled selected`) required as first option
- Group related options with `<optgroup>` when applicable
- Sort options logically (alphabetical, hierarchical, or by popularity)
- Disable options that are unavailable (show reason via tooltip if possible)
