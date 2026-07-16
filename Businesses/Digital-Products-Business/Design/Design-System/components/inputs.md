# Inputs

> **Purpose:** Standard text input for forms, search, and data entry.
> **States:** default, hover, focus, filled, error, disabled, read-only

---

## Text Input

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Text | `--bp-color-text-primary` |
| Placeholder | `--bp-color-text-tertiary` (#B5B3AD) |
| Border | `1.5px solid --bp-color-border` |
| Font | `16px` Inter, 400 weight |
| Padding | `10px 16px` |
| Height | `44px` (minimum touch target) |
| Radius | `8px` |
| Transition | `all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out)` |

**States:**
- **Hover:** Border `--bp-color-border-dark`
- **Focus:** Border `--bp-color-brand-primary`, `box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15)`, outline `none`
- **Filled:** Default border, normal text color
- **Error:** Border `--bp-color-danger`, `box-shadow: 0 0 0 3px rgba(196, 90, 74, 0.15)`
- **Disabled:** Background `--bp-color-surface-tertiary`, `opacity: var(--bp-opacity-disabled)`, cursor `not-allowed`
- **Read-only:** Border `none`, background `transparent`
- **Password:** Show eye toggle for password visibility

---

## Input Variations

### With Label
```html
<div class="form-field">
  <label class="form-label" for="email">Email Address</label>
  <input type="email" id="email" class="input" placeholder="you@example.com" />
  <span class="form-hint">We'll never share your email.</span>
</div>
```

### With Icon
```html
<div class="input-group">
  <svg class="input-icon" viewBox="0 0 24 24" width="18" height="18"><!-- search icon --></svg>
  <input type="search" class="input input--icon" placeholder="Search articles..." />
</div>
```

### With Error
```html
<div class="form-field form-field--error">
  <label class="form-label" for="email">Email Address</label>
  <input type="email" id="email" class="input input--error" value="not-an-email" />
  <span class="form-error">Please enter a valid email address.</span>
</div>
```

---

## CSS Implementation

```css
.input {
  display: block; width: 100%;
  height: 44px;
  padding: var(--bp-space-5) var(--bp-space-6);
  background: var(--bp-color-surface-primary);
  border: 1.5px solid var(--bp-color-border);
  border-radius: var(--bp-radius-md);
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-primary);
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.input::placeholder { color: var(--bp-color-text-tertiary); }
.input:hover { border-color: var(--bp-color-border-dark); }
.input:focus { border-color: var(--bp-color-brand-primary); outline: none;
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15); }
.input--error { border-color: var(--bp-color-danger); }
.input--error:focus { box-shadow: 0 0 0 3px rgba(196, 90, 74, 0.15); }
.input:disabled { background: var(--bp-color-surface-tertiary);
  opacity: var(--bp-opacity-disabled); cursor: not-allowed; }
.input:read-only { border: none; background: transparent; padding-left: 0; }

.input--icon { padding-left: 40px; }
.input-group { position: relative; }
.input-icon { position: absolute; left: 12px; top: 50%; transform: translateY(-50%);
  color: var(--bp-color-text-tertiary); pointer-events: none; }

.form-field { display: flex; flex-direction: column; gap: 6px; }
.form-label { font-size: var(--bp-font-size-label);
  font-weight: var(--bp-font-weight-semibold);
  color: var(--bp-color-text-primary); }
.form-hint { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary); }
.form-error { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-danger); }
```

---

## Search Input

Extended variant with search icon, clear button, and optional filter dropdown.

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-secondary` |
| Border | `none` |
| Icon | Left-aligned search icon |
| Clear button | Right-aligned X when filled |
| Width | `100%` (flexible) |
| Max-width | `480px` |

```css
.input-search {
  background: var(--bp-color-surface-secondary);
  border: none; border-radius: var(--bp-radius-full);
  padding-left: 44px;  /* room for icon */
}
```

---

## Usage Rules

- All inputs must have associated labels (aria-label or visible `<label>`)
- Error messages must be descriptive — not just "Invalid input"
- Placeholder text must not replace labels — labels are always visible
- Minimum touch target: 44px height on all interactive form elements
- Password inputs must include a show/hide toggle
- Autofill styles should be handled with `:-webkit-autofill`
- Search inputs use rounded (pill) style; form inputs use standard (8px) style
