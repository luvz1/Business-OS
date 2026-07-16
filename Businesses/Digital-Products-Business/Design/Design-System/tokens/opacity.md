# Opacity Tokens

> **Purpose:** Consistent opacity values for overlays, disabled states, and surface treatments.
> **Token Pattern:** `--bp-opacity-{role}`

---

## Opacity Scale

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-opacity-invisible` | `0` | Hidden elements |
| `--bp-opacity-subtle` | `0.3` | Subtle overlays, decorative elements |
| `--bp-opacity-overlay` | `0.5` | Modal/drawer backdrop |
| `--bp-opacity-muted` | `0.6` | Muted text, secondary UI |
| `--bp-opacity-disabled` | `0.4` | Disabled buttons, disabled inputs |
| `--bp-opacity-heavy` | `0.8` | Heavy overlays, dark sections |
| `--bp-opacity-visible` | `1` | Fully opaque |

## Nav Bar Treatment

The nav bar uses: `background: rgba(45, 42, 38, 0.95)` combined with `backdrop-filter: blur(8px)`. This is equivalent to `--bp-opacity-heavy` with a frosted glass effect.

Do not use raw opacity for the nav bar — always use the `rgba()` + `backdrop-filter` combination.

## Usage Rules

- Disabled state: apply `opacity: 0.4` to the entire component (button, input, etc.) — not just the text
- Backdrop: use `--bp-opacity-overlay` (`0.5`) with `--bp-color-brand-charcoal` as the overlay color
- Hover state: do not change opacity on interactive elements — use color change instead
- Subtle brand decorations (secondary logos, background patterns): use `--bp-opacity-subtle`
