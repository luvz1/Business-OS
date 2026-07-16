# Buttons

> **Purpose:** Consistent button system for all interactive actions.
> **States:** default, hover, active, focus, disabled, loading

---

## Primary Button

Solid teal background, pill shape, white text. Used for primary actions.

| Property | Value |
|----------|-------|
| Background | `--bp-color-brand-primary` (#4A9E8E) |
| Text | `--bp-color-text-inverse` (#FFFFFF) |
| Font | `--bp-font-family-body` (Inter) |
| Font Size | `13px` / 600 weight |
| Padding | `8px 20px` |
| Border Radius | `50px` (pill) |
| Border | `none` |
| Letter Spacing | `0.02em` |
| Cursor | `pointer` |
| Transition | `all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out)` |

**States:**
- **Hover:** Background `#3D8A7C` (darken 10%), `--bp-shadow-sm`
- **Active:** Background `#357A6E`, transform `scale(0.98)`
- **Focus:** `box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.3)`
- **Disabled:** `opacity: var(--bp-opacity-disabled)`, cursor `not-allowed`
- **Loading:** Show spinner icon, disable interaction

**HTML:**
```html
<button class="btn btn-primary">Get Started Free</button>
<button class="btn btn-primary" disabled>Processing…</button>
```

**CSS:**
```css
.btn-primary {
  display: inline-flex; align-items: center; gap: 8px;
  background: var(--bp-color-brand-primary);
  color: var(--bp-color-text-inverse);
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-button);
  font-weight: var(--bp-font-weight-semibold);
  padding: var(--bp-space-4) var(--bp-space-7);
  border-radius: 50px; border: none;
  letter-spacing: 0.02em; cursor: pointer;
  transition: all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out);
}
.btn-primary:hover { background: #3D8A7C; box-shadow: var(--bp-shadow-sm); }
.btn-primary:active { background: #357A6E; transform: scale(0.98); }
.btn-primary:focus-visible { box-shadow: 0 0 0 3px rgba(74, 158, 142, 0.3); }
.btn-primary:disabled { opacity: var(--bp-opacity-disabled); cursor: not-allowed; }
```

---

## Secondary Button

Outlined style. Used for secondary actions alongside primary buttons.

| Property | Value |
|----------|-------|
| Background | `transparent` |
| Text | `--bp-color-brand-charcoal` |
| Border | `1.5px solid --bp-color-brand-charcoal` |
| Font Size | `13px` / 600 weight |
| Padding | `8px 20px` |
| Radius | `50px` (pill) |

**States:**
- **Hover:** Background `rgba(45, 42, 38, 0.04)`
- **Active:** Background `rgba(45, 42, 38, 0.08)`
- **Focus:** Same offset ring as primary
- **Disabled:** `opacity: var(--bp-opacity-disabled)`

---

## Ghost Button

Borderless minimal style. Used for subtle actions, cancel buttons, or within card contexts.

| Property | Value |
|----------|-------|
| Background | `transparent` |
| Text | `--bp-color-brand-charcoal` |
| Border | `none` |
| Font Size | `13px` / 600 weight |
| Padding | `8px 16px` |
| Radius | `6px` |

**States:**
- **Hover:** Background `rgba(45, 42, 38, 0.04)`
- **Active:** Background `rgba(45, 42, 38, 0.08)`
- **Focus:** Offset ring
- **Disabled:** `opacity: var(--bp-opacity-disabled)`

---

## CTA Button

Amber gradient, larger padding. Used only for primary conversion actions (call-to-action).

| Property | Value |
|----------|-------|
| Background | `--bp-gradient-cta` |
| Text | `--bp-color-text-inverse` (#FFFFFF) |
| Font Size | `15px` / 700 weight |
| Padding | `16px 48px` |
| Radius | `50px` (pill) |
| Shadow | `--bp-shadow-glow-accent` |

**States:**
- **Hover:** `brightness(1.05)`, `--bp-shadow-glow-accent` (intensified)
- **Active:** `brightness(0.98)`, transform `scale(0.98)`
- **Focus:** `box-shadow: 0 0 0 3px rgba(232, 168, 124, 0.3)`
- **Disabled:** `opacity: var(--bp-opacity-disabled)`

**CSS:**
```css
.btn-cta {
  display: inline-flex; align-items: center; justify-content: center;
  gap: 10px;
  background: var(--bp-gradient-cta);
  color: var(--bp-color-text-inverse);
  font-family: var(--bp-font-family-body);
  font-size: var(--bp-font-size-button-lg);
  font-weight: var(--bp-font-weight-bold);
  padding: var(--bp-space-6) var(--bp-space-11);
  border-radius: 50px; border: none;
  letter-spacing: var(--bp-font-tracking-wide);
  cursor: pointer; text-decoration: none;
  box-shadow: var(--bp-shadow-glow-accent);
  transition: all var(--bp-motion-duration-normal) var(--bp-motion-ease-in-out);
}
.btn-cta:hover { filter: brightness(1.05); box-shadow: 0 0 24px rgba(232,168,124,0.4); }
.btn-cta:active { filter: brightness(0.98); transform: scale(0.98); }
.btn-cta:focus-visible { box-shadow: 0 0 0 3px rgba(232, 168, 124, 0.3); }
.btn-cta:disabled { opacity: var(--bp-opacity-disabled); cursor: not-allowed; filter: none; }
```

---

## Button Sizes

| Size | Padding | Font Size | Usage |
|------|---------|-----------|-------|
| `btn-sm` | `4px 12px` | `11px` / 600 | Inline, table actions |
| `btn-md` (default) | `8px 20px` | `13px` / 600 | Standard buttons |
| `btn-lg` | `12px 32px` | `15px` / 600 | Featured actions, hero buttons |
| `btn-xl` (CTA) | `16px 48px` | `15px` / 700 | Primary conversion |

---

## Icon Buttons

Icon-only button actions (share, close, edit, delete).

| Property | Value |
|----------|-------|
| Size | `36px x 36px` (default) |
| Icon Size | `18px` |
| Radius | `8px` |
| Background | `transparent` |
| Color | `--bp-color-brand-charcoal` |

**States:** Same hover/active/focus as ghost button.

**Sizes:**
- `btn-icon-sm`: `28px x 28px`, icon `14px`
- `btn-icon-md`: `36px x 36px`, icon `18px`
- `btn-icon-lg`: `44px x 44px`, icon `22px`

---

## Button Groups

```html
<div class="btn-group">
  <button class="btn btn-primary">Save</button>
  <button class="btn btn-secondary">Cancel</button>
</div>
```

```css
.btn-group { display: flex; gap: 12px; align-items: center; }
.btn-group--full { display: flex; gap: 16px; }
.btn-group--full .btn { flex: 1; }
```

## Usage Rules

- Use **Primary** for main actions (one per view maximum)
- Use **Secondary** for alternative actions alongside primary
- Use **Ghost** for toolbar actions, card actions, cancel
- Use **CTA** for conversion points only — hero sections, pricing, end-of-page
- Don't put two CTA buttons next to each other
- Loading state must replace button text with a spinner + "Processing…"
- Maintain minimum touch target of `44px` height for mobile
