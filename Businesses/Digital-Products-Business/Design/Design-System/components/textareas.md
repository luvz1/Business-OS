# Textareas

> **Purpose:** Multi-line text input for forms, comments, and long-form content.
> **States:** default, hover, focus, filled, error, disabled

---

## Textarea

| Property | Value |
|----------|-------|
| Background | `--bp-color-surface-primary` (#FFFFFF) |
| Text | `--bp-color-text-primary` |
| Placeholder | `--bp-color-text-tertiary` (#B5B3AD) |
| Border | `1.5px solid --bp-color-border` |
| Font | `16px` Inter, 400 weight |
| Padding | `12px 16px` |
| Min Height | `120px` (3 lines) |
| Max Height | `320px` (8 lines, optional scroll) |
| Radius | `8px` |
| Resize | `vertical` (desktop), `none` (mobile) |
| Transition | `all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out)` |

**States:** Same hover/focus/error/disabled behavior as text inputs.

---

## Character Counter

For textareas with a character limit:

```html
<div class="form-field">
  <label class="form-label" for="bio">Biography</label>
  <textarea id="bio" class="textarea" maxlength="500" rows="4"></textarea>
  <div class="textarea-footer">
    <span class="form-hint">Tell us about yourself</span>
    <span class="char-count"><span id="char-used">0</span>/500</span>
  </div>
</div>
```

```css
.textarea-footer { display: flex; justify-content: space-between;
  align-items: center; margin-top: 4px; }
.char-count { font-size: var(--bp-font-size-body-sm);
  color: var(--bp-color-text-secondary); }
.char-count--warn { color: var(--bp-color-warning); }
.char-count--danger { color: var(--bp-color-danger); }
```

---

## CSS Implementation

```css
.textarea {
  display: block; width: 100%;
  min-height: 120px; max-height: 320px;
  padding: var(--bp-space-5) var(--bp-space-6);
  background: var(--bp-color-surface-primary);
  border: 1.5px solid var(--bp-color-border);
  border-radius: var(--bp-radius-md);
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-body);
  color: var(--bp-color-text-primary);
  line-height: var(--bp-font-lineheight-body);
  resize: vertical;
  transition: all var(--bp-motion-duration-fast) var(--bp-motion-ease-in-out);
}
.textarea::placeholder { color: var(--bp-color-text-tertiary); }
.textarea:hover { border-color: var(--bp-color-border-dark); }
.textarea:focus { border-color: var(--bp-color-brand-primary); outline: none;
  box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.15); }
.textarea--error { border-color: var(--bp-color-danger); }
.textarea--error:focus { box-shadow: 0 0 0 3px rgba(196, 90, 74, 0.15); }
.textarea:disabled { background: var(--bp-color-surface-tertiary);
  opacity: var(--bp-opacity-disabled); cursor: not-allowed; }

@media (max-width: 767px) {
  .textarea { resize: none; }
}
```

## Usage Rules

- Use `rows` attribute to set initial visible height (default: 4 rows)
- Always show character count when `maxlength` is set
- Resize only on desktop (disable on mobile to prevent accidental resize)
- Auto-grow textareas using JavaScript only — never CSS `field-sizing`
