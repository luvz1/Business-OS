# AI Design Rules

> **Purpose:** Rules of engagement for Claude, Claude Design, and all AI agents when using the Blueprint Studios Design System.
> **Owner:** Architecture

---

## Core Principle

Every AI agent generating code or designs for Blueprint Studios MUST follow this design system as the single source of truth. No agent may invent its own tokens, components, colors, or spacing values.

---

## Token Hierarchy

```
Always use CSS custom properties from the design system:
✓ --bp-color-brand-primary
✓ --bp-space-4
✓ --bp-font-size-body

Never use raw values:
✗ #4A9E8E (unless the token definition itself)
✗ 32px (when --bp-space-5 exists)
✗ #2D2A26 (when --bp-color-text-primary exists)
```

### Exception
Raw values may only appear in:
- Token definition files (tokens/*.md)
- CSS `@keyframes` animations
- `clamp()` functions for responsive typography
- `linear-gradient()` or `conic-gradient()` where tokens don't apply
- Media query values (breaakpoints)

---

## Color Rules

1. **Calm Teal (`#4A9E8E` / `--bp-color-brand-primary`) must NOT be used as text color on light backgrounds.** It fails WCAG AA at 2.7:1 on white. Use it for:
   - Backgrounds with white text ✓
   - Button backgrounds ✓
   - Accent elements (borders, focus rings, underlines) ✓
   - Interactive hover states ✓
   - **NOT for:** body text, headings, paragraph text on light backgrounds ✗

2. **Amber (`#E8A87C` / `--bp-color-brand-accent`) requires large text (18px+ bold / 24px+) with white text to pass AA (3.5:1).** Do not use amber text at small sizes.

3. **Danger (`#CF3636`) is the only red in the system.** Never invent alternate reds for error states.

4. **Success (`#3A8B5F`) is the only green.** Never invent alternate greens.

5. **Do not use color alone to convey state** — always pair with text labels or icons.

---

## Typography Rules

| Element | Font | Rule |
|---------|------|------|
| Display/Headlines | Playfair Display | 700-800 weight |
| Body text | Inter | 400 weight, 16px base |
| Small text | Inter | 13px minimum (never below 12px) |
| Code | JetBrains Mono | 14px, dark background |
| Buttons | Inter | 600 (semibold) |

1. Never use Playfair Display for body text — it lacks readability at small sizes.
2. Never use Inter for display headlines — the brand requires serif elegance for impact.
3. Line height for body text: minimum 1.5 (1.8 recommended for long-form).
4. Maximum line length: 80 characters (720px container).
5. Never use letter-spacing negative values (reduces readability).

---

## Spacing Rules

1. All spacing MUST use the token system: `--bp-space-0` through `--bp-space-15`.
2. Never hardcode px values for margins, padding, or gaps.
3. Common patterns:
   - Section padding: `--bp-space-13` (80px) on desktop, `--bp-space-9` (48px) on mobile
   - Card padding: `--bp-space-6` (24px)
   - Element gap: `--bp-space-4` (16px)
   - Tight spacing: `--bp-space-2` (8px)
4. Minimum gap between interactive elements: `--bp-space-2` (8px).

---

## Component Selection Guide

| You need... | Use... | Not... |
|------------|--------|--------|
| A way for users to go back | Button (secondary) | Navigation link |
| Show grouped navigation | Tabs | Accordion |
| Collapsible content | Accordion | Details/summary only |
| Important announcement | Alert (role="alert") | Toast |
| Non-urgent notification | Toast (role="status") | Alert |
| User confirmation | Modal | Toast |
| Progress indication | Progress bar | Loading spinner |
| Feature list | Feature cards | Custom list |
| Pricing display | Pricing cards | Table |
| User testimonial | Testimonials component | Blockquote only |

---

## Responsive Rules

1. **Mobile-first** — All components must work at the smallest breakpoint first.
2. **Breakpoints defined in tokens** — Use only: `xs: 0`, `sm: 480px`, `md: 768px`, `lg: 1024px`, `xl: 1200px`, `2xl: 1440px`, `3xl: 1920px`.
3. **Grid behavior** — Multi-column layouts collapse to single column at `md` (768px) unless otherwise specified.
4. **Touch targets** — All interactive elements minimum 44×44px.
5. **Font scaling** — Use `clamp()` for responsive typography as defined in the typography tokens.

---

## Accessibility Rules

1. **WCAG AA minimum for all components** — never generate a component that fails color contrast, keyboard navigation, or ARIA requirements.
2. **`prefers-reduced-motion`** — always include the reduced motion media query that disables all animations.
3. **Skip navigation link** — must be the first focusable element on every page.
4. **Form labels** — every input MUST have an associated label (visible, not placeholder-only).
5. **Focus indicators** — every interactive element MUST have a visible focus state.
6. **ARIA landmarks** — every page MUST have `main`, `header`, `footer`, and `nav` landmarks.

---

## Dark Mode Rules

1. All surfaces MUST have a dark mode equivalent using the defined token pairs.
2. Dark mode colors are NOT inverted light colors — use the specific dark mode tokens.
3. Dark mode must be toggleable (not automatic only) using a `data-theme="dark"` attribute.
4. Images should use `filter: brightness(0.8)` in dark mode to reduce luminance.
5. Shadows are removed or significantly reduced in dark mode — use elevation layers instead.

---

## Layout Selection Rules

| Page type | Layout Pattern |
|-----------|---------------|
| Marketing homepage | `landing-page.md` |
| Product/service sales | `sales-page.md` |
| Digital product detail | `product-page.md` |
| Blog/article | `blog-page.md` |
| User dashboard | `dashboard-page.md` |
| Settings/admin | `admin-page.md` |
| Documentation | `documentation.md` |
| Checkout/purchase | `funnel-page.md` |
| 404/error | `error-page.md` |

---

## Code Quality Rules

1. **No inline styles** — all styling must use CSS classes or CSS custom properties.
2. **No !important** — use specificity or token variables instead.
3. **Semantic HTML** — choose the correct HTML element for the purpose (`button` not `div[role=button]` where possible, `nav` not `div[role=navigation]`).
4. **Progressive enhancement** — core content and functionality must work without JavaScript.
5. **Minimal CSS** — prefer existing component styles over generating new ones.
6. **CSS Grid for layout, Flexbox for components** — Grid for page-level structure, Flexbox for component-internal alignment.
7. **No framework-specific code** — all generated code is vanilla HTML/CSS/JS unless the product explicitly uses a framework.

---

## When to Extend vs. When to Reuse

| Situation | Action |
|-----------|--------|
| New page type | Use an existing layout pattern |
| New feature | Build from existing components |
| Minor visual variation | Use the component's variant system |
| Major visual departure | Create a new component variant, document it |
| Missing token | Add token to tokens/, document usage |
| Broken spec | Fix the spec file, don't work around it |

---

---

## Multi-Product Awareness Rules

### How to Handle `[data-product]` Scoping

When generating code for a named product (e.g. "The Calm Mind Blueprint"):

1. **Check the product registry** in `future-proofing.md` for the product's `data-product` attribute value.
2. **Set the attribute** on the `<html>` element:
   ```html
   <html lang="en" data-product="calm-mind">
   ```
3. **Use base tokens by default** — all `--bp-*` tokens work without modification.
4. **Only override product-specific tokens** when the product's identity differs from the parent brand. Overrides go in a product-specific CSS file under `Products/<product-name>/assets/css/tokens.css`.
5. **Never duplicate component files per product** — components are shared across all products. Use token overrides for product differentiation.
6. **Brand non-negotiables must stay consistent** — semantic colors (success/danger/warning/info), z-index, breakpoints, motion timing, and font weights/line-heights must NOT be overridden per product (see `future-proofing.md` Section 3).

### Product Detection Flow
```
1. Is this for the parent brand (Blueprint Studios)?
   → Use :root tokens, NO data-product attribute
2. Is this for an existing product (Calm Mind)?
   → Add data-product="calm-mind", check for existing overrides
3. Is this for a NEW product not yet registered?
   → Propose token overrides (Tier 1 minimum), register in future-proofing.md
```

### Token Override Limits
| Tier | Overrides | Time | When |
|------|-----------|------|------|
| Tier 1 | 10 tokens max | ~5 min | Enough for most products |
| Tier 2 | +10 tokens | ~10 min | For more unique feel |
| Tier 3 | ~30 tokens max | ~15 min | Full custom experience |

Never exceed 30 token overrides. If more differentiation is needed, the design intent may conflict with the parent brand — escalate to the Creative Director.

---

## AI Image Generation Rules

### When to Generate Images vs. Reference Assets

| Situation | Action |
|-----------|--------|
| Agent needs a hero image | Generate using Pollinations with brand prompt template |
| Agent needs a product cover | Use `generate_covers.py` script — do NOT generate manually |
| Agent needs a social graphic | Generate using Pollinations with platform-specific template |
| Agent needs a logo variant | Reference existing SVG files in Assets/Branding/ |
| Agent needs an illustration | Generate using Pollinations with two-tone prompt template |
| Agent needs a favicon | Reference existing icon files — do not regenerate |

### Image Generation Constraints

1. **Use Pollinations for all generated images** — `https://image.pollinations.ai/prompt/{url-encoded-prompt}`.
2. **Always use brand prompt templates** from `brand-rules.md` Sections 7-8 — never invent new prompt structures.
3. **Never generate text in images** — Pollinations cannot render text reliably. Add text overlays in CSS/HTML after generation.
4. **Never generate logos** — always use the existing SVG/PNG logo files.
5. **Aspect ratio must match the usage** — hero images are 1200x800 (3:2), covers are 850x1100 (1:1.29), OG images are 1200x630 (1.9:1).
6. **File size budgets must be respected** — hero images under 200KB, blog features under 150KB, OG images under 200KB.
7. **No text or watermarks in generated images** — they will be overlaid in-product.
8. **Generate at highest available quality** — use `?width=1920&height=1080&quality=100` parameters when supported.

### Cover Generation Rules (for generate_covers.py)

When an AI agent needs to create product covers:

1. **Create a design brief** as `Design/output/briefs/COVER-<product-slug>-<variant>.json` following the schema in `brand-rules.md` Section 7.3.
2. **Verify the brief JSON** — validate against the required fields (title, subtitle, dimensions, colors, typography, layout).
3. **Run the generator** — `python Scripts/generate_covers.py --force` to generate all covers or target a specific brief.
4. **Verify output** — check `Products/Assets/` for the rendered PNG file.
5. **Color variant selection** — choose from the 5 variants in `brand-rules.md` Section 10.2 (Standard, Dark, Warm, Light, Sage).

### Pollinations Generation Parameters

| Parameter | Recommended Value | Notes |
|-----------|------------------|-------|
| Prompt | URL-encoded brand prompt | Use Section 8 templates |
| Width | 1920 (hero), 1280 (thumbnail), 850 (cover) | Match asset spec |
| Height | 1080 (hero), 720 (thumbnail), 1100 (cover) | Match asset spec |
| Quality | 100 | Maximum quality |
| Format | png (covers), webp (web images) | Match file format spec |

### Prompt Injection Safety

- **Never include user-generated content** (e.g., blog post titles, user names) directly in image generation prompts
- Sanitize all dynamic text that goes into a Pollinations prompt — strip special characters, limit to 50 chars
- When generating images with text concepts, describe the concept abstractly: `"meditation scene, peaceful"` not `"woman meditating named Sarah"`

---


## Prohibited Patterns

- ❌ Custom color values outside the token system
- ❌ Importing external font files without documentation
- ❌ Using images where CSS can achieve the same effect
- ❌ Hardcoded z-index values (use the elevation token)
- ❌ `position: absolute` for layout (use Grid/Flexbox)
- ❌ `float` for layout
- ❌ JavaScript for styling (use CSS classes)
- ❌ Framework-specific components without a vanilla fallback
- ❌ Generating image assets — reference the Assets/ directory instead
- ❌ Using raw Pollinations prompts without brand templates
- ❌ Including text in generated images (use HTML overlay instead)
- ❌ Generating logo files (use existing SVG/PNG assets only)
- ❌ Creating product-specific component files (use token overrides instead)
- ❌ Duplicating design system files into product directories
- ❌ Hardcoding product-specific values in shared component files
