# Border Radius Tokens

> **Purpose:** Consistent corner rounding across all components.
> **Token Pattern:** `--bp-radius-{size}`

---

## Radius Scale

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-radius-none` | `0` | Sharp edges, tables, inputs in forms |
| `--bp-radius-sm` | `6px` | Buttons, badges, small elements |
| `--bp-radius-md` | `8px` | Inputs, selects, form elements |
| `--bp-radius-lg` | `12px` | Cards, modals, containers |
| `--bp-radius-xl` | `16px` | Large cards, hero containers |
| `--bp-radius-full` | `9999px` | Pill buttons, avatars, badges |

## Component Assignments

| Component | Radius |
|-----------|--------|
| Buttons (default) | `50px` (pill) |
| Buttons (secondary/ghost) | `6px` |
| Inputs, textareas | `8px` |
| Cards | `12px` |
| Modals, Drawers | `12px` |
| Badges | `6px` |
| Toggles | `9999px` |
| Avatar | `9999px` |
| Tooltips | `6px` |
| Alert containers | `8px` |
| Accordion panels | `8px` |
| Tables | `0` (sharp) |
| Hero container overlay | `12px` |
| Image containers | `12px` |
| CTA buttons | `50px` (pill) |
