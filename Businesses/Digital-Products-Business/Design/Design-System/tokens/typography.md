# Typography Tokens

> **Purpose:** Complete type system for Blueprint Studios — font families, type scale, line heights, font weights, and responsive adjustments.
> **Token Pattern:** `--bp-font-{family|size|weight|lineheight}-{role}`

---

## Font Families

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-font-family-heading` | `'Playfair Display', Georgia, 'Times New Roman', serif` | All headings (h1-h6), display text |
| `--bp-font-family-body` | `'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif` | All body text, UI labels, buttons |
| `--bp-font-family-mono` | `'JetBrains Mono', 'Fira Code', 'Consolas', monospace` | Code blocks, technical content |

## Type Scale (Desktop)

| Token | Size | Line Height | Weight | Usage |
|-------|------|-------------|--------|-------|
| `--bp-font-size-display` | `clamp(42px, 6vw, 72px)` | 1.1 | 800 | Hero headlines, major displays |
| `--bp-font-size-h1` | `clamp(34px, 5vw, 52px)` | 1.2 | 800 | Page titles, hero headings |
| `--bp-font-size-h2` | `clamp(28px, 4vw, 38px)` | 1.2 | 700 | Section headings |
| `--bp-font-size-h3` | `clamp(22px, 3vw, 28px)` | 1.3 | 700 | Subsection headings |
| `--bp-font-size-h4` | `clamp(18px, 2.5vw, 22px)` | 1.3 | 700 | Card titles, minor headings |
| `--bp-font-size-h5` | `16px` | 1.4 | 600 | Small section headings |
| `--bp-font-size-h6` | `14px` | 1.4 | 600 | Minor headings, label headings |
| `--bp-font-size-body-lg` | `18px` | 1.7 | 400 | Large body, hero paragraph |
| `--bp-font-size-body` | `16px` | 1.7 | 400 | Standard body text |
| `--bp-font-size-body-sm` | `14px` | 1.6 | 400 | Small body, captions |
| `--bp-font-size-body-xs` | `13px` | 1.5 | 400 | Fine print, footnotes |
| `--bp-font-size-button` | `13px` | 1.0 | 600 | Button text |
| `--bp-font-size-button-lg` | `15px` | 1.0 | 700 | Large CTA buttons |
| `--bp-font-size-label` | `13px` | 1.0 | 600 | Form labels |
| `--bp-font-size-caption` | `12px` | 1.5 | 500 | Image captions, timestamps |
| `--bp-font-size-overline` | `11px` | 1.0 | 600 | Overline text, eyebrow headings |
| `--bp-font-size-tiny` | `10px` | 1.4 | 500 | Legal, copyright |

## Font Weights

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-font-weight-light` | `300` | Limited decorative use |
| `--bp-font-weight-regular` | `400` | Body text |
| `--bp-font-weight-medium` | `500` | Navigation, captions |
| `--bp-font-weight-semibold` | `600` | Buttons, labels, small headings |
| `--bp-font-weight-bold` | `700` | H2-H4 headings |
| `--bp-font-weight-extrabold` | `800` | H1, display, hero headings |

## Letter Spacing

| Token | Value | Usage |
|-------|-------|-------|
| `--bp-font-tracking-tight` | `-0.02em` | Display, h1 |
| `--bp-font-tracking-normal` | `0` | Body, most headings |
| `--bp-font-tracking-wide` | `0.02em` | Buttons, nav links |
| `--bp-font-tracking-wider` | `0.05em` | Overline, uppercase labels |
| `--bp-font-tracking-widest` | `0.1em` | Logos, brand wordmark |

## Responsive Adjustments

### Tablet (768px - 1199px)
- Body text remains `16px`
- H1: `clamp(30px, 4.5vw, 42px)` (slightly smaller)
- H2: `clamp(24px, 3.5vw, 32px)`
- Container padding: `24px`
- Section padding: `60px 24px`

### Mobile (< 768px)
- Body text remains `16px`
- H1: `clamp(28px, 7vw, 34px)`
- H2: `clamp(24px, 6vw, 28px)`
- Container padding: `20px`
- Section padding: `40px 20px`
- Navigation links (except CTA): hidden behind hamburger

## CSS Variable Implementation

```css
:root {
  --bp-font-family-heading: 'Playfair Display', Georgia, 'Times New Roman', serif;
  --bp-font-family-body: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;

  --bp-font-size-h1: clamp(34px, 5vw, 52px);
  --bp-font-size-h2: clamp(28px, 4vw, 38px);
  --bp-font-size-body: 16px;
  --bp-font-size-body-sm: 14px;
  --bp-font-size-button: 13px;

  --bp-font-weight-regular: 400;
  --bp-font-weight-semibold: 600;
  --bp-font-weight-bold: 700;
  --bp-font-weight-extrabold: 800;

  --bp-font-lineheight-body: 1.7;
  --bp-font-lineheight-heading: 1.3;

  --bp-font-tracking-wide: 0.02em;
}
```

## Usage Rules

- Playfair Display is for **headings only** — never use it for body text
- Inter at `16px` is the default body size — never go below `14px` for readable content
- Buttons use 600 weight with `0.02em` letter spacing — uppercase is acceptable for `overline` size only
- Heading weights decrease slightly as size decreases: h1=800, h2=700, h3=700, h4=700, h5=600, h6=600
- Maximum readable line length: 720px (container), 640px (ideal for long-form reading)
