# Z-Index Tokens

> **Purpose:** Explicit z-index stacking order for all layered elements. Prevents z-index chaos.
> **Token Pattern:** `--bp-z-{layer}`

---

## Z-Index Scale

| Token | Value | Layer | Elements |
|-------|-------|-------|----------|
| `--bp-z-base` | `1` | Default content | Page content, sections |
| `--bp-z-sticky` | `100` | Sticky elements | Sticky nav bars, sticky headers |
| `--bp-z-dropdown` | `200` | Floating menus | Dropdown menus, select options |
| `--bp-z-header` | `300` | Fixed headers | Fixed nav bar, mobile header |
| `--bp-z-backdrop` | `400` | Overlay backdrops | Modal/drawer dimming overlays |
| `--bp-z-drawer` | `500` | Side drawers | Slide-in panels, mobile nav |
| `--bp-z-modal` | `600` | Modal dialogs | Popups, confirmation dialogs |
| `--bp-z-toast` | `700` | Toast notifications | Toast, snackbar messages |
| `--bp-z-tooltip` | `800` | Tooltips | Tooltips, popovers |

## Usage Rules

- Never use raw z-index values — always reference the token
- Leave gaps between layers (100, 200, 300...) to allow future insertion
- Backdrop overlays (`--bp-z-backdrop`) must stack below their paired modal/drawer
- Sticky nav bar uses `--bp-z-sticky` — it should not float above modals or drawers
- Tooltips always have the highest stack level
- If a new component needs z-index layering, pick the appropriate layer from this scale — do not create new z-index values

## Full Stacking Context Example

```
┌─ Tooltips ─────────────────────────────────┐  800
├─ Toasts ───────────────────────────────────┤  700
├─ Modals ───────────────────────────────────┤  600
├─ Drawers ──────────────────────────────────┤  500
├─ Backdrop (dim) ───────────────────────────┤  400
├─ Fixed Header ─────────────────────────────┤  300
├─ Dropdowns ────────────────────────────────┤  200
├─ Sticky Nav ───────────────────────────────┤  100
├─ Page Content ─────────────────────────────┤  1
└────────────────────────────────────────────┘
```
