# Elevation Tokens

> **Purpose:** Surface layering system — pairs z-index with shadow for consistent elevation perception.
> **Token Pattern:** `--bp-elevation-{level}`

---

## Elevation Scale

| Token | Z-Index | Shadow | Usage |
|-------|---------|--------|-------|
| `--bp-elevation-base` | `1` | `--bp-shadow-none` | Page surface (default) |
| `--bp-elevation-raised` | `10` | `--bp-shadow-sm` | Cards, raised surfaces |
| `--bp-elevation-overlay` | `100` | `--bp-shadow-md` | Dropdowns, popovers |
| `--bp-elevation-sticky` | `100` | `--bp-shadow-sm` | Sticky nav bars |
| `--bp-elevation-drawer` | `200` | `--bp-shadow-lg` | Side drawers |
| `--bp-elevation-modal` | `300` | `--bp-shadow-lg` | Modal dialogs |
| `--bp-elevation-toast` | `400` | `--bp-shadow-xl` | Toast notifications |
| `--bp-elevation-tooltip` | `500` | `--bp-shadow-sm` | Tooltips |
| `--bp-elevation-backdrop` | `250` | — | Modal/drawer backdrop overlay |

## Usage Rules

- Never use z-index values outside this scale
- Backdrop overlays always sit between the content and the modal (`elevation-backdrop: 250`, `elevation-modal: 300`)
- Sticky elements use `elevation-sticky` — they should not cover modals or drawers
- Tooltips have the highest elevation — they must always be visible
