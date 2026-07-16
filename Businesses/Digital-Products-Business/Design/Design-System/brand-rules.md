# Brand Rules

> **Purpose:** Complete brand identity usage guidelines for all Blueprint Studios products — logo, iconography, imagery, AI image generation, social media, thumbnails, and content covers.
> **Owner:** Brand / Creative Director

---

## 1. Brand Identity

### 1.1 Brand Name
**Blueprint Studios** — The parent company. All digital products exist under this brand umbrella.

**Product brand:** The Calm Mind Blueprint (current product)

### 1.2 Logo
- **Primary:** The zen-circle enso with leaf shape + "BLUEPRINT STUDIOS" wordmark
- **Icon-only:** Enso/leaf mark (for favicon, app icons, social avatars)
- **Wordmark-only:** "BLUEPRINT STUDIOS" text treatment for smaller contexts
- **White variant:** For dark backgrounds (file: `blueprint-studios-logo-white.svg`)

### 1.3 Logo Usage Rules
- Always maintain clear space equal to the height of the logo on all sides
- Minimum size: 32px height (wordmark), 24px height (icon-only)
- Do not rotate, stretch, skew, or recolor the logo
- Do not place on backgrounds that cause contrast below 3:1
- On dark backgrounds: use white version of the logo
- On light backgrounds: use charcoal version of the logo
- Do not add drop shadows or effects to the logo

### 1.4 Logo File Inventory
| File | Format | Usage |
|------|--------|-------|
| `blueprint-studios-logo.svg` | SVG | Primary color logo — web, digital |
| `blueprint-studios-logo-white.svg` | SVG | White logo — dark backgrounds |
| `logo-512.svg` | SVG | Icon-only — small displays |
| `logo-512.png` | PNG 512x512 | App icon, social avatar |
| `logo-192.png` | PNG 192x192 | PWA icon |
| `logo-180.png` | PNG 180x180 | Apple touch icon |
| `logo-32.png` | PNG 32x32 | Favicon base |
| `logo-16.png` | PNG 16x16 | Favicon small |
| `favicon.ico` | ICO | Multi-resolution favicon |
| `blueprint-studios-logo-wordmark.png` | PNG | Wordmark only — social banners |

---

## 2. Color Palette

### 2.1 Brand Colors
| Token | Hex | Usage |
|-------|-----|-------|
| `--bp-color-brand-primary` | `#4A9E8E` (Calm Teal) | Primary actions, accents, links |
| `--bp-color-brand-secondary` | `#8CBEB2` (Soft Sage) | Secondary elements, subtle accents |
| `--bp-color-brand-accent` | `#E8A87C` (Warm Amber) | CTAs, highlights, urgency, special offers |
| `--bp-color-brand-coral` | `#D98A7A` (Gentle Coral) | Alternative accent, warning-adjacent, testimonials |
| `--bp-color-brand-charcoal` | `#2D2A26` (Deep Charcoal) | Text, dark backgrounds, high-contrast elements |
| `--bp-color-brand-warm-gray` | `#8C8A86` (Warm Gray) | Secondary text, captions, metadata |
| `--bp-color-brand-off-white` | `#F7F5F0` (Off White) | Page backgrounds, light surfaces |
| `--bp-color-brand-white` | `#FFFFFF` | Cards, elevated surfaces, modals |

### 2.2 Color Application Rules
| Element | Color | Rule |
|---------|-------|------|
| Headings | `--bp-color-text-primary` (#2D2A26) | Always |
| Body text | `--bp-color-text-primary` or `secondary` | Secondary on light backgrounds |
| Primary buttons | `--bp-color-brand-primary` (#4A9E8E) | White text, 4.5:1 contrast |
| CTA buttons | `--bp-color-brand-accent` (#E8A87C) | White text, amber gradient |
| Links | `--bp-color-brand-primary` (#4A9E8E) | Underline on hover only |
| Error states | `--bp-color-danger` (#C45A4A) | Never use for non-error UI |
| Success states | `--bp-color-success` (#2E7D6F) | Green for positive confirmation |

### 2.3 Critical Color Rule
**Never use Calm Teal (#4A9E8E) as text on white or light backgrounds.** It fails WCAG AA at 2.7:1 on white. Use it for backgrounds, button fills, borders, and accents — not for body or heading text.

---

## 3. Typography

| Role | Font | Weight | Size |
|------|------|--------|------|
| Display headlines | Playfair Display | 700-800 | clamp(42px, 6vw, 72px) |
| H1 | Playfair Display | 700 | clamp(32px, 4vw, 48px) |
| H2-H4 | Playfair Display | 600-700 | Scale down |
| Body | Inter | 400 | 16px (1rem) |
| Small/Caption | Inter | 400 | 13px |
| Code | JetBrains Mono | 400 | 14px |

**Rules:**
- Playfair Display is for headings only — never use it for body text
- Inter at 16px is the default body — never go below 14px for readable content
- Buttons use 600 weight with 0.02em letter spacing
- Maximum readable line length: 720px (container), 640px (ideal for long-form)

---

## 4. Voice & Tone

| Context | Tone | Example |
|---------|------|---------|
| Marketing | Warm, aspirational, calm | "Find your focus." |
| Product UI | Clear, direct, helpful | "You have 3 tasks remaining." |
| Error messages | Empathetic, actionable | "Something went wrong. Please try again." |
| Documentation | Professional, precise | "This API accepts GET requests." |
| Social media | Conversational, engaging | "Here's why we built this — and why it matters." |

### Brand Voice Principles
1. **Calm over chaotic** — Short sentences. White space. No shouting (all caps sparing).
2. **Warmth without fluff** — Friendly but not cute. Direct but not cold.
3. **Confidence without arrogance** — We know our craft but stay humble.
4. **Clarity first** — If it needs explaining twice, rewrite it.

---

## 5. Iconography

### 5.1 Style
- Line icons, 1.5px stroke weight
- Rounded caps and joins
- 24x24px default size
- Consistent padding: 2px internal

### 5.2 Color
- Default: `--bp-color-text-secondary`
- Interactive: `--bp-color-brand-primary`
- Disabled: `--bp-color-text-tertiary`

### 5.3 Usage Rules
- Icons support actions — never use icons purely as decoration
- Always include text labels alongside icons in navigation
- Use the icon set consistently across all products
- Never mix icon styles (line, filled, duotone) within the same product

---

## 6. Photography & Illustration

### 6.1 Photography Style
- Warm, natural lighting
- Muted earth tones (not oversaturated)
- Real people in natural settings (not stock-looking)
- Negative space for text overlays
- 16:9 for hero images, 4:3 for content images

### 6.2 Illustration Style
- Two-tone: Calm Teal + Brand Charcoal
- Minimal line art with selective color fills
- Organic shapes (not rigid geometric)
- Supportive role — never distracting from content

---

## 7. AI Image Generation Prompts

### 7.1 General Brand Prompt Architecture
All AI-generated images for Blueprint Studios follow this structure:

```
{Brand context} + {Style description} + {Color palette} + {Subject} + {Technical specs}
```

### 7.2 Hero / Landing Page Background Images
```
Warm ambient lighting, muted earth tones with teal (#4A9E8E) accents,
negative space on the [left/right/center/bottom] for text overlay,
natural setting with [description of scene], soft depth of field,
[photography/illustration/digital art] style, professional, calming,
1200x800 aspect ratio, no text or logos in the image
```

### 7.3 Product Cover Images (from generate_covers.py briefs)
Cover images follow structured JSON design briefs in `Design/output/briefs/COVER-*.json`.
The brief defines background, gradient, typography, layout, and color per product.

**General cover brief structure:**
```json
{
  "title": "Product Title",
  "subtitle": "Compelling subtitle or hook",
  "dimensions": { "width": 850, "height": 1100 },
  "colors": {
    "background": "#4A9E8E",
    "background_gradient": "linear-gradient(135deg, #4A9E8E 0%, #2D2A26 100%)",
    "accent": "#8CBEB2",
    "cta": "#E8A87C",
    "primary_text": "#2D2A26",
    "secondary_text": "#8C8A86"
  },
  "typography": {
    "headings": { "family": "Playfair Display", "weight": 700 },
    "body": { "family": "Inter", "weight": 400 }
  },
  "layout": {
    "heading_position": "center-upper-third",
    "subtitle_position": "center-middle",
    "cta_position": "center-lower-third",
    "accent_element": "bottom-decorative-bar"
  }
}
```

### 7.4 Social Media Graphics
```
Calm teal (#4A9E8E) background with clean white text,
minimal design, plenty of breathing room, professional,
brand-consistent, warm and inviting, [specific content mention],
no clutter, high contrast, social media format [1200x630 / 1080x1080 / etc.]
```

### 7.5 Blog Post Featured Images
```
Soft sage green (#8CBEB2) and off-white (#F7F5F0) background,
minimal composition, [concept visualization in abstract or subtle form],
warm lighting, muted earth tones, space for overlay text,
16:9 aspect ratio, professional, editorial style, calm atmosphere
```

### 7.6 Background Textures & Patterns
```
Subtle organic texture, warm earth tones with teal undertones,
[organic shapes / gentle waves / abstract flow], low opacity,
seamless pattern, no text, minimal, calm, professional,
transparent background preferred (PNG)
```

### 7.7 Illustration Generation (AI)
```
Two-tone teal (#4A9E8E) and charcoal (#2D2A26) illustration,
minimal line art with selective color fills, organic shapes,
supportive composition, [subject description], professional,
clean background, vector style, no text
```

---

## 8. Pollinations-Specific Prompt Templates

Pollinations generates images from text prompts. Use these templates for brand-consistent outputs.

### 8.1 Product Cover Backgrounds
```
breathtaking cinematic product background, teal and dark charcoal gradient,
warm amber accent glow, ethereal atmosphere, minimal composition,
negative space for text overlay, premium feel, 2:3 aspect ratio,
clean edges, no text, no logos, professional lighting
```

### 8.2 YouTube Thumbnail Backgrounds
```
bold high-contrast background, deep teal (#4A9E8E) and amber (#E8A87C) combo,
dramatic lighting, sharp focus, clean composition, space for large text on left side,
professional YouTube thumbnail style, 1280x720, branded color palette
```

### 8.3 Social Media Post Backgrounds
```
clean minimal social media background, brand teal tones,
warm neutral accents, soft lighting, modern professional,
plenty of negative space for text overlay, 1:1 or 16:9 format,
brand-consistent palette, no clutter
```

### 8.4 Illustration / Iconic Elements
```
minimal line art, teal and charcoal two-tone, organic shapes,
clean vector style, transparent background, brand-consistent,
[subject description], professional illustration
```

---

## 9. Social Media Brand Assets

### 9.1 Platform-Specific Dimensions
| Platform | Avatar | Header/Banner | Post Image | Story/Reel |
|----------|--------|---------------|------------|------------|
| YouTube | 800x800 | 2560x1440 (safe: 1546x423) | 1280x720 | — |
| Instagram | 320x320 | — | 1080x1080 (square) / 1080x1350 (portrait) | 1080x1920 |
| TikTok | 200x200 | — | — | 1080x1920 |
| X/Twitter | 400x400 | 1500x500 | 1600x900 | — |
| Facebook | 170x170 | 1640x624 (safe: 1200x674) | 1200x630 | 1080x1920 |
| LinkedIn | 400x400 | 1584x396 | 1200x627 | — |
| Pinterest | 200x200 | — | 1000x1500 (2:3) | — |
| Threads | 200x200 | — | 1080x1080 | — |

### 9.2 Avatar Guidelines
- Use the enso/leaf icon mark on a Calm Teal background
- Minimum 320x320px, export at 2x for retina
- Avatar should be recognizable at 48x48px (comment/reply size)
- No text on avatars

### 9.3 Header/Banner Guidelines
- Use the hero gradient (teal-to-charcoal, 135deg)
- Brand logo positioned per platform safe zones
- No text on headers (logo only) — text is unreliable at different display sizes
- Export as WebP or PNG, under 200KB

### 9.4 Post Image Guidelines
- Brand colors dominant (teal, sage, off-white) with amber accents
- Text overlay: Inter font, white, minimum 24px for readability
- Keep key content in the center 80% (platforms crop differently)
- Add a subtle teal border or accent bar for brand recognition
- Logo watermark: bottom-right, 10% opacity

### 9.5 Story/Reel Guidelines
- Full-screen vertical (9:16)
- Top 10% and bottom 15% are safe zones (avoid placing text there)
- Use Inter for text, Playfair Display only for headlines
- Brand gradient backgrounds preferred
- CTA: "Swipe up" or "Link in bio" in the bottom safe zone

---

## 10. Thumbnail & Cover Image Specifications

### 10.1 YouTube Thumbnails
| Property | Value |
|----------|-------|
| Resolution | 1280x720 (minimum) |
| Format | JPG or PNG |
| Max file size | 2MB |
| Aspect ratio | 16:9 |
| Brand colors | Teal + Charcoal background, Amber accent |
| Text | Max 4 words, Inter Bold, white with drop shadow |
| Safe zone | Center-safe (platform crops edges on some displays) |

**Template:**
```
Background: --bp-gradient-hero or --bp-gradient-charcoal
Headline: White, Playfair Display or Inter Bold, 3-4 words max
Accent: Amber (#E8A87C) underline or highlight on key word
Logo: Bottom-right corner, full logo + wordmark
```

### 10.2 Product Cover Images (Gumroad, product pages)
| Property | Value |
|----------|-------|
| Resolution | 850x1100 |
| Format | PNG |
| DPI | 300 |
| Aspect ratio | ~1:1.29 (standard book/ebook cover proportion) |
| Safe zone | 40px from all edges |

**Cover structure (top-to-bottom):**
```
Decorative gradient or solid brand background
    ├── 25% down: Title (Playfair Display, 36px, centered)
    ├── 35% down: Subtitle (Inter, 24px, centered, secondary color)
    ├── 72% down: CTA pill button ("Discover More" / "Get Started")
    └── 90% down: Brand mark ("THE CALM MIND BLUEPRINT" in small text)
    └── Bottom: Decorative accent bar (40% width, centered)
```

**Cover color variants:**
| Variant | Background | Text Color | Accent |
|---------|-----------|------------|--------|
| Standard | Calm Teal gradient | White | Soft Sage (#8CBEB2) |
| Dark | Deep Charcoal | Off-white (#F7F5F0) | Calm Teal (#4A9E8E) |
| Warm | Warm Amber gradient | White | Calm Teal (#4A9E8E) |
| Light | Off-white (#F7F5F0) | Deep Charcoal (#2D2A26) | Calm Teal (#4A9E8E) |
| Sage | Soft Sage gradient | Deep Charcoal (#2D2A26) | Warm Amber (#E8A87C) |

### 10.3 OG Image (Social Sharing)
| Property | Value |
|----------|-------|
| Resolution | 1200x630 |
| Format | PNG or WebP |
| Aspect ratio | 1.9:1 |
| File size | Under 200KB |

**Template:**
```
Background: --bp-gradient-hero (teal-to-charcoal, 135deg)
Large heading: Page title in Playfair Display, white, 48px
Small text: "Blueprint Studios" or "The Calm Mind Blueprint" in Inter, white, 60% opacity
Logo: Icon mark (enso/leaf) top-left or centered above text
URL: Bottom-right, Inter, white, 40% opacity
```

### 10.4 Blog Post Featured Images
| Property | Value |
|----------|-------|
| Resolution | 1200x675 |
| Aspect ratio | 16:9 |
| Style | Abstract or atmospheric (not product-focused) |
| Color wash | Calm Teal overlay at 15% opacity |

---

## 11. Video Content Guidelines

### 11.1 Video Style
- Intro: 2-3 second brand animation (logo reveal on teal gradient)
- Color grade: Warm tones, slight teal tint in shadows
- Lower thirds: Inter semibold, white, semi-transparent dark background
- Outro: Brand gradient with logo, CTA text, "Subscribe" button overlay
- Resolution: Minimum 1080p (1920x1080)

### 11.2 Video Brand Elements
| Element | Position | Duration | Design |
|---------|----------|----------|--------|
| Brand intro | Start | 2-3s | Logo scale-in on teal gradient |
| Lower third | Bottom 20% | As needed | Inter, white, dark bar bg |
| Progress bar | Throughout | Always visible | Teal fill, subtle |
| CTA overlay | End | 5-10s | Brand gradient, Playfair headline |
| Brand outro | End | 3-5s | Logo + social links + subscribe |

### 11.3 YouTube End Screen Elements
- Brand logo (bottom-left, 15% opacity)
- Subscribe button (standard YouTube element)
- 2-3 recommended video links
- Keep all elements within the 300px bottom band (end screen safe zone)

---

## 12. File Formats

| Asset | Format | Resolution |
|-------|--------|------------|
| Logo (print) | PNG/SVG | 300dpi minimum |
| Logo (web) | SVG | Vector |
| Logo (favicon) | ICO/PNG | 32x32, 16x16 |
| Social sharing (OG) | PNG | 1200x630 |
| App icon | PNG | 1024x1024 |
| Hero images | WebP/JPEG | 1920x1080, 200KB max |
| Screenshots | PNG | 2x device resolution |
| Illustrations | SVG | Vector |
| Product covers | PNG | 850x1100, 300dpi |
| YouTube thumbnails | JPG/PNG | 1280x720, 2MB max |
| Blog featured images | WebP/JPEG | 1200x675, 150KB max |

---

## 13. File Naming Convention for Assets

```
{brand/product}-{type}-{variant}-{size}.{ext}

Examples:
blueprint-studios-logo-primary-512.png
calm-mind-cover-meditation-basics-850x1100.png
blueprint-studios-thumbnail-meditation-1280x720.png
calm-mind-social-instagram-focus-1080x1080.png
```

---

## 14. Brand Compliance Checklist

Use this checklist for every new asset or design output:

- [ ] Logo positioned correctly (clear space maintained)
- [ ] Colors match approved palette (hex verified)
- [ ] Typography uses only Playfair Display + Inter
- [ ] Contrast ratios meet WCAG AA (4.5:1 text, 3:1 large text, 3:1 UI)
- [ ] Calm Teal not used as text on light background
- [ ] File format matches spec (SVG for vector, PNG for raster)
- [ ] File size within limits
- [ ] Dark mode variant exists (if applicable)
- [ ] Proper file naming convention followed
- [ ] ARIA labels present (if HTML)
- [ ] Touch targets 44x44px minimum (if interactive)
- [ ] Reduced motion respected (if animated)
