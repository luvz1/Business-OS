# Brand Typography Guidelines

> **Purpose:** Authoritative typography specification for all Calm Mind Blueprint brand assets.
> **Source:** `Design/brand_style.json` → visual_identity → typography

---

## Typefaces

### Headings: Playfair Display

| Weight | Usage | Example Size |
|--------|-------|-------------|
| 700 (Bold) | Page titles, H1 | 32-52px |
| 700 (Bold) | Section headings, H2 | 26-36px |
| 700 (Bold) | Card titles, H3 | 17-20px |

**Fallback:** Georgia, serif

### Body: Inter

| Weight | Usage | Example Size |
|--------|-------|-------------|
| 400 (Regular) | Body copy, descriptions | 14-17px |
| 600 (Semi-Bold) | Statistics, key facts, pull quotes | 15-18px |
| 500 (Medium) | Buttons, navigation | 13-15px |

**Fallback:** -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif

### System Fallback Stack

```
font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen,
             Ubuntu, Cantarell, sans-serif;
```

## Type Scale

| Level | Size | Weight | Line Height | Letter Spacing |
|-------|------|--------|-------------|----------------|
| H1 | clamp(32px, 5vw, 52px) | 800 | 1.2 | -0.5px |
| H2 | clamp(26px, 3.5vw, 36px) | 700 | 1.3 | 0 |
| H3 | 20px | 700 | 1.4 | 0 |
| H4 | 17px | 600 | 1.4 | 0 |
| Body | 15-17px | 400 | 1.6 | 0 |
| Small | 13-14px | 400 | 1.5 | 0.3px |
| Caption | 11-12px | 400 | 1.4 | 0.5px |

## Usage Rules

- Headings use Playfair Display (or serif fallback) — never use sans-serif for headings
- Body copy uses Inter (or system sans-serif fallback)
- Never mix more than 2 type families in one layout
- Buttons use Semi-Bold 600 weight for readability
- Quotes and statistics use Semi-Bold 600 for emphasis
