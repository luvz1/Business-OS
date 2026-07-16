# Forms

> **Purpose:** Data collection forms for sign-up, contact, checkout, and user input.
> **States:** default, focus, error, disabled, submitting, submitted

---

## Form Layout

| Property | Value |
|----------|-------|
| Max-width | `480px` (standard), `640px` (wide) |
| Spacing | `24px` between fields |
| Label font | `14px` Inter, 500 weight |
| Submit button | Full-width on mobile |

```html
<form class="form" novalidate>
  <div class="form__field">
    <label class="form__label" for="name">Full Name</label>
    <input class="form__input" id="name" type="text" placeholder="Sarah Johnson" required />
    <span class="form__error" role="alert">Please enter your name</span>
  </div>

  <div class="form__field">
    <label class="form__label" for="email">Email Address</label>
    <input class="form__input" id="email" type="email" placeholder="sarah@example.com" required />
  </div>

  <div class="form__field">
    <label class="form__label" for="plan">Plan</label>
    <select class="form__select" id="plan">
      <option>Basic</option>
      <option>Pro</option>
      <option>Enterprise</option>
    </select>
  </div>

  <div class="form__field">
    <label class="form__checkbox-label">
      <input type="checkbox" class="form__checkbox" checked />
      <span>I agree to the <a href="/terms">Terms of Service</a></span>
    </label>
  </div>

  <button type="submit" class="btn btn-primary btn-lg btn--full">Create Account</button>
</form>
```

```css
.form { max-width: 480px; }
.form--wide { max-width: 640px; }

.form__field { margin-bottom: 24px; }

.form__label {
  display: block;
  font-size: var(--bp-font-size-body-sm);
  font-weight: var(--bp-font-weight-medium);
  color: var(--bp-color-text-primary);
  margin-bottom: 6px;
}

.form__input,
.form__select,
.form__textarea {
  width: 100%;
  padding: 12px 16px;
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-primary);
  background: var(--bp-color-surface-primary);
  border: 1px solid var(--bp-color-border);
  border-radius: var(--bp-radius-md);
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.form__input:focus,
.form__select:focus,
.form__textarea:focus {
  outline: none;
  border-color: var(--bp-color-brand-primary);
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15);
}
.form__input::placeholder,
.form__textarea::placeholder { color: var(--bp-color-text-secondary); opacity: 0.6; }

/* Error state */
.form__field--error .form__input,
.form__field--error .form__select,
.form__field--error .form__textarea {
  border-color: var(--bp-color-danger);
  box-shadow: 0 0 0 3px rgba(207, 54, 54, 0.12);
}
.form__error {
  display: none;
  font-size: var(--bp-font-size-caption);
  color: var(--bp-color-danger);
  margin-top: 4px;
}
.form__field--error .form__error { display: block; }

/* Disabled state */
.form__input:disabled,
.form__select:disabled,
.form__textarea:disabled {
  background: var(--bp-color-surface-secondary);
  color: var(--bp-color-text-secondary);
  opacity: var(--bp-opacity-disabled);
  cursor: not-allowed;
}

/* Inline fields (side by side) */
.form__row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@media (max-width: 479px) { .form__row { grid-template-columns: 1fr; } }

/* Checkbox label */
.form__checkbox-label {
  display: flex; align-items: flex-start; gap: 10px;
  font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary);
  cursor: pointer;
}
.form__checkbox-label a { color: var(--bp-color-brand-primary); text-decoration: none; }
.form__checkbox-label a:hover { text-decoration: underline; }
```

---

## Form Layout Variants

### Multi-Column Form
For dense data entry (admin/dashboard):

```html
<div class="form form--multicolumn">
  <div class="form__row">
    <div class="form__field">
      <label class="form__label" for="first_name">First Name</label>
      <input class="form__input" id="first_name" type="text" />
    </div>
    <div class="form__field">
      <label class="form__label" for="last_name">Last Name</label>
      <input class="form__input" id="last_name" type="text" />
    </div>
  </div>
</div>
```

### Full-Width Form (for checkout or onboarding)
```css
.form--full { max-width: 100%; }
```

---

## Usage Rules

- Single-column layout is the default — multi-column only for related short fields (first/last name, city/state)
- Labels are always above inputs (never placeholder-as-label pattern)
- Error messages appear below the field — not in tooltips or toasts
- Success is a toast notification — not an inline message
- All inputs need associated `<label>` elements for accessibility
- Required fields use the `required` attribute — no asterisk needed (native validation)
- Submit button is full-width on mobile (< 480px)
- 480px max-width for standard forms (sign-up, contact); 640px for account settings
- Use `novalidate` on the `<form>` element and handle validation in JavaScript for custom error messages
- Preserve input state on validation errors (never clear form on submit failure)
