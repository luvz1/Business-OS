# Color Tokens

> **Purpose:** Complete color system for Blueprint Studios — brand palette, semantic colors, surface colors, and light/dark mode definitions.
> **Token Pattern:** `--bp-color-{category}-{role}`

---

## Brand Palette (Light Mode)

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-color-brand-primary` | `#4A9E8E` (Calm Teal) | Primary actions, links, accents, brand identity |
| `--bp-color-brand-secondary` | `#8CBEB2` (Soft Sage) | Secondary elements, backgrounds, subtle accents |
| `--bp-color-brand-accent` | `#E8A87C` (Warm Amber) | CTAs, highlights, urgency, special offers |
| `--bp-color-brand-accent-hover` | `#D4946A` (Warm Amber Dark) | CTA hover state |
| `--bp-color-brand-coral` | `#D98A7A` (Soft Coral) | Alternative accent, warning-adjacent, testimonials |
| `--bp-color-brand-charcoal` | `#2D2A26` | Text, dark backgrounds, high-contrast elements |
| `--bp-color-brand-warm-gray` | `#8C8A86` | Secondary text, captions, metadata |
| `--bp-color-brand-off-white` | `#F7F5F0` | Page background, light surfaces |
| `--bp-color-brand-white` | `#FFFFFF` | Cards, elevated surfaces, modals |

## Semantic Colors

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-color-success` | `#2E7D6F` | Success messages, confirmations, positive metrics |
| `--bp-color-success-bg` | `#E8F5F1` | Success alert background |
| `--bp-color-warning` | `#D4946A` | Warning messages, expiring items |
| `--bp-color-warning-bg` | `#FFF4EC` | Warning alert background |
| `--bp-color-danger` | `#C45A4A` | Errors, destructive actions, deletions |
| `--bp-color-danger-bg` | `#FDEEEC` | Error alert background |
| `--bp-color-info` | `#5A9EB2` | Informational messages, tips |
| `--bp-color-info-bg` | `#EEF6F9` | Info alert background |

## Neutral / Surface Colors

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-color-surface-primary` | `#FFFFFF` | Primary surface (cards, modals, drawers) |
| `--bp-color-surface-secondary` | `#F7F5F0` | Secondary surface (sections, alt backgrounds) |
| `--bp-color-surface-tertiary` | `#EDEAE4` | Tertiary surface (hover states, disabled surfaces) |
| `--bp-color-surface-dark` | `#2D2A26` | Dark surface (dark sections, nav bars, footers) |
| `--bp-color-surface-dark-alt` | `#3A3632` | Dark section alternating rows |
| `--bp-color-border` | `#E0DDD8` | Default border color |
| `--bp-color-border-light` | `#EDEAE4` | Subtle borders, dividers |
| `--bp-color-border-dark` | `#8C8A86` | High-contrast borders |

## Text Colors

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-color-text-primary` | `#2D2A26` | Primary body text |
| `--bp-color-text-secondary` | `#8C8A86` | Secondary text, captions, labels |
| `--bp-color-text-tertiary` | `#B5B3AD` | Placeholder text, disabled text |
| `--bp-color-text-inverse` | `#FFFFFF` | Text on dark surfaces |
| `--bp-color-text-inverse-secondary` | `#E8E4DF` | Secondary text on dark surfaces |
| `--bp-color-text-link` | `#4A9E8E` | Link text |
| `--bp-color-text-link-hover` | `#3D8A7C` | Link hover |
| `--bp-color-text-accent` | `#E8A87C` | Accent text, highlighted text |

## Dark Mode

Convert using these mapped values when `prefers-color-scheme: dark` or a manual dark mode toggle is active.

| Light Token | Dark Token | Dark Value |
|-------------|------------|------------|
| --bp-color-surface-primary | --bp-color-surface-primary-dark | `#1A1A18` |
| --bp-color-surface-secondary | --bp-color-surface-secondary-dark | `#242220` |
| --bp-color-surface-tertiary | --bp-color-surface-tertiary-dark | `#2D2A26` |
| --bp-color-text-primary | --bp-color-text-primary-dark | `#E8E4DF` |
| --bp-color-text-secondary | --bp-color-text-secondary-dark | `#B5B3AD` |
| --bp-color-text-inverse | --bp-color-text-inverse-dark | `#2D2A26` |
| --bp-color-text-inverse-secondary | --bp-color-text-inverse-secondary-dark | `#8C8A86` |
| --bp-color-border | --bp-color-border-dark | `#3A3632` |
| --bp-color-border-light | --bp-color-border-light-dark | `#2D2A26` |
| --bp-color-brand-off-white | --bp-color-surface-primary-dark | `#1A1A18` |
| --bp-color-brand-charcoal | --bp-color-text-primary-dark | `#E8E4DF` |

**Brand colors stay the same in dark mode** — `#4A9E8E`, `#8CBEB2`, `#E8A87C` remain unchanged. Only surfaces, text, and borders invert.

## Gradient Definitions

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-gradient-hero` | `linear-gradient(135deg, #4A9E8E, #2D2A26)` | Hero section backgrounds |
| `--bp-gradient-cta` | `linear-gradient(135deg, #E8A87C, #D4946A)` | CTA buttons, accent sections |
| `--bp-gradient-accent` | `linear-gradient(135deg, #E8A87C, #4A9E8E)` | Gradient text, decorative accents |
| `--bp-gradient-teal` | `linear-gradient(135deg, #4A9E8E, #8CBEB2)` | Teal-toned backgrounds |
| `--bp-gradient-charcoal` | `linear-gradient(135deg, #2D2A26, #3A3632)` | Dark section backgrounds |

## Contrast Ratios (WCAG AA)

| Pair | Ratio | Passes AA? |
|------|-------|------------|
| Calm Teal (#4A9E8E) on White (#FFFFFF) | 2.8:1 | ❌ (use as accent, not text on white) |
| Calm Teal on Charcoal (#2D2A26) | 5.4:1 | ✅ AA |
| Charcoal (#2D2A26) on White (#FFFFFF) | 14.1:1 | ✅ AAA |
| Charcoal (#2D2A26) on Off-White (#F7F5F0) | 12.6:1 | ✅ AAA |
| Warm Gray (#8C8A86) on White (#FFFFFF) | 4.1:1 | ✅ AA |
| White (#FFFFFF) on Charcoal (#2D2A26) | 14.1:1 | ✅ AAA |
| Warm Amber (#E8A87C) on Charcoal (#2D2A26) | 5.8:1 | ✅ AA |

**Rule:** Never use Calm Teal as text on light backgrounds — always pair it with dark backgrounds or use it as a UI accent color only.
