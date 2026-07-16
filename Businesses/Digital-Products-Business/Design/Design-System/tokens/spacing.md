# Spacing Tokens

> **Purpose:** Consistent spacing scale for layout rhythm, component padding, and element gaps.
> **Token Pattern:** `--bp-space-{size}`

---

## Spacing Scale

Uses a 4px/8px hybrid system: multiples of 4px for fine-grained control, 8px steps for layout rhythm.

| Token | Pixels | Rem | Usage |
|-------|--------|-----|-------|
| `--bp-space-0` | 0 | 0 | No margin/padding |
| `--bp-space-1` | 2px | 0.125rem | Micro spacing, icon gaps |
| `--bp-space-2` | 4px | 0.25rem | Tight spacing, multi-select items |
| `--bp-space-3` | 6px | 0.375rem | Button icon gaps, badge padding |
| `--bp-space-4` | 8px | 0.5rem | Compact spacing, form element gaps |
| `--bp-space-5` | 12px | 0.75rem | Comfortable button padding |
| `--bp-space-6` | 16px | 1rem | Standard padding, card padding |
| `--bp-space-7` | 20px | 1.25rem | Input padding, nav link gaps |
| `--bp-space-8` | 24px | 1.5rem | Section padding, container padding |
| `--bp-space-9` | 32px | 2rem | Large card padding, modal padding |
| `--bp-space-10` | 40px | 2.5rem | Section top/bottom padding |
| `--bp-space-11` | 48px | 3rem | Large section padding |
| `--bp-space-12` | 64px | 4rem | Hero padding, major sections |
| `--bp-space-13` | 80px | 5rem | Extra-large section padding |
| `--bp-space-14` | 96px | 6rem | Page section dividers |
| `--bp-space-15` | 120px | 7.5rem | Hero sections, top padding |

## Common Spacing Patterns

| Pattern | Value | Usage |
|---------|-------|-------|
| Nav bar padding | `16px 24px` | Fixed nav bar inner padding |
| Card padding | `28px 20px` | Standard card inner spacing |
| Section padding | `80px 24px` | Standard section vertical + horizontal |
| Container padding | `48px 40px` | White card/container inner padding |
| Button padding | `8px 20px` | Small/default buttons |
| CTA button padding | `16px 48px` | Large CTA buttons |
| Hero padding | `120px 24px 80px` | Hero section (top, sides, bottom) |
| Form element gap | `16px` | Gap between stacked form elements |
| Grid gap | `24px` | Standard grid gutter |
| List item gap | `12px` | Gap between list items |
| Icon-text gap | `8px` | Gap between icon and adjacent text |

## Responsive Spacing

| Pattern | Desktop | Tablet | Mobile |
|---------|---------|--------|--------|
| Section padding | `80px 24px` | `60px 24px` | `40px 20px` |
| Container padding | `48px 40px` | `32px 24px` | `20px 16px` |
| Hero padding | `120px 24px 80px` | `100px 20px 60px` | `80px 16px 40px` |
| Grid gap | `24px` | `20px` | `16px` |
| Card padding | `28px 20px` | `24px 20px` | `20px 16px` |
