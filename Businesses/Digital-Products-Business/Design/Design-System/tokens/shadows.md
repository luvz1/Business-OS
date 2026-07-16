# Shadow Tokens

> **Purpose:** Consistent box shadow scale for surface elevation.
> **Token Pattern:** `--bp-shadow-{level}`

---

## Shadow Scale

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-shadow-none` | `none` | No elevation |
| `--bp-shadow-xs` | `0 1px 3px rgba(45, 42, 38, 0.06)` | Subtle separation, hover states |
| `--bp-shadow-sm` | `0 2px 8px rgba(45, 42, 38, 0.06)` | Card default state |
| `--bp-shadow-md` | `0 4px 12px rgba(45, 42, 38, 0.08)` | Elevated cards, dropdowns |
| `--bp-shadow-lg` | `0 8px 24px rgba(45, 42, 38, 0.1)` | Modals, drawers, floating elements |
| `--bp-shadow-xl` | `0 12px 36px rgba(45, 42, 38, 0.12)` | Large modals, toast notifications |
| `--bp-shadow-2xl` | `0 20px 60px rgba(45, 42, 38, 0.15)` | Hero overlays, full-screen elements |
| `--bp-shadow-glow` | `0 0 20px rgba(74, 158, 142, 0.2)` | Brand glow effect (teal) |
| `--bp-shadow-glow-accent` | `0 0 20px rgba(232, 168, 124, 0.3)` | CTA glow effect (amber) |

## Component Assignments

| Component | Default Shadow | Elevated / Hover |
|-----------|---------------|------------------|
| Cards | `--bp-shadow-sm` | `--bp-shadow-md` |
| Dropdown menus | `--bp-shadow-md` | — |
| Modals | `--bp-shadow-lg` | — |
| Drawers | `--bp-shadow-lg` | — |
| Toast notifications | `--bp-shadow-xl` | — |
| Tooltips | `--bp-shadow-sm` | — |
| Sticky nav bar | `--bp-shadow-sm` | — |
| Floating CTA | `--bp-shadow-md` | `--bp-shadow-lg` |
| Hero CTA button | `--bp-shadow-glow-accent` | — |
