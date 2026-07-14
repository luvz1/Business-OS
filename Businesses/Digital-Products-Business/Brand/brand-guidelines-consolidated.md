# Blueprint Studios — Consolidated Brand Guidelines

> **Purpose:** Single authoritative source of truth for the Blueprint Studios brand identity. Supersedes individual guideline files when conflicts arise.
> **Version:** 1.0.0 | **Last Updated:** 2026-07-13
> **Owner:** Brand Guardian Agent
> **Sources:** brand_style.json, Design-System/tokens/, Brand/guidelines/*.md, _variables.css

---

## 1. Brand Architecture

| Level | Entity | Role |
|-------|--------|------|
| **Parent Brand** | Blueprint Studios | Holding entity — operates multiple digital product brands |
| **Product Brand** | The Calm Mind Blueprint | First product — anxiety relief, science-backed |
| **Short Name** | Calm Mind | Used in social handles, hashtags |
| **Founder** | Tyler Nduk — @dcalmmind | Personal brand, content creator |

### Core URLs

| Property | URL |
|----------|-----|
| Product | `https://blueprintstudios.gumroad.com/l/the-calm-mind-blueprint` |
| Website | `https://blueprintstudios.site` |
| Instagram | `https://instagram.com/dcalmmind` |
| Pinterest | `https://pinterest.com/thecalmmindz` |
| TikTok | `https://tiktok.com/@thecalmmindz` |
| Bluesky | `https://bsky.app/profile/calmmindz.bsky.social` |
| Reddit | `https://reddit.com/user/thecalmmindz` |
| Quora | `https://quora.com/profile/Calmmind` |

### Tagline
> Science-backed anxiety relief, made practical.

### Mission
> Make evidence-based anxiety management accessible to everyone through practical, actionable tools.

---

## 2. Visual Identity — Color System

### 2.1 Brand Palette

| Name | Hex | RGB | CSS Variable | Usage |
|------|-----|-----|-------------|-------|
| **Calm Teal** | `#4A9E8E` | rgb(74,158,142) | `--brand-teal` | Primary brand color — backgrounds, headers, key UI |
| **Soft Sage** | `#8CBEB2` | rgb(140,190,178) | `--brand-sage` | Secondary — supporting elements, borders, subtle backgrounds |

### 2.2 Accent Palette

| Name | Hex | RGB | CSS Variable | Usage |
|------|-----|-----|-------------|-------|
| **Warm Amber** | `#E8A87C` | rgb(232,168,124) | `--brand-amber` | Primary CTA, highlights, emphasis. Max 10-15% of layout |
| **Gentle Coral** | `#D98A7A` | rgb(217,138,122) | — | Secondary accent, alerts, price highlights |

### 2.3 Neutral Palette

| Name | Hex | RGB | CSS Variable | Usage |
|------|-----|-----|-------------|-------|
| **Off White** | `#F7F5F0` | rgb(247,245,240) | `--brand-cream` | Page backgrounds, card backgrounds |
| **Warm Gray** | `#8C8A86` | rgb(140,138,134) | `--color-text-muted` | Secondary text, captions, placeholder |
| **Deep Charcoal** | `#2D2A26` | rgb(45,42,38) | `--brand-charcoal` | Primary text, headings, dark mode backgrounds |

### 2.4 Functional Palette

| Name | Hex | CSS Variable | Usage |
|------|-----|-------------|-------|
| Success Green | `#5CB87A` | — | Success messages, checkmarks |
| Info Blue | `#6B9FD2` | — | Information banners, links |
| Warning Amber | `#E8A87C` | `--brand-amber` | Warnings, notices (shared with accent) |
| Error Red | `#C96B6B` | — | Errors, refunds, negative metrics |

### 2.5 Gradients

| Gradient Name | Colors | CSS Variable | Usage |
|---------------|--------|-------------|-------|
| Hero | `#2D2A26 → #3D3834 → #4A3F38` | `--gradient-hero` | Landing page hero, section headers |
| CTA | `#E8A87C → #D4946A` | `--gradient-cta` | CTA buttons, emphasis highlights |
| Accent | `#4A9E8E → #8CBEB2` | `--gradient-accent` | Brand accents, decorative elements |
| Dark | `#2D2A26 → #3D3834` | `--gradient-dark` | Dark section backgrounds |

### 2.6 Color Rules

- **Primary text** MUST be Deep Charcoal `#2D2A26` on light backgrounds
- **Body text** on dark backgrounds MUST be Off White `#F7F5F0`
- **CTA buttons**: Calm Teal `#4A9E8E` default, Warm Amber `#E8A87C` for high-emphasis
- **Links**: Calm Teal `#4A9E8E` or Info Blue `#6B9FD2`
- **Never** use pure black `#000` or pure white `#FFF`
- **Never** use legacy blue gradient theme (`#1a1a2e`, `#4facfe`, `#00f2fe`)

---

## 3. Visual Identity — Typography

### 3.1 Typefaces

| Role | Font | Weight | Fallback |
|------|------|--------|----------|
| **Headings** | Playfair Display | 700 (Bold) | Georgia, 'Times New Roman', serif |
| **Body** | Inter | 400 (Regular) | -apple-system, BlinkMacSystemFont, sans-serif |
| **Accent** | Inter | 600 (Semi-Bold) | system sans-serif |

### 3.2 Type Scale

| Level | Size | Weight | Line Height | Letter Spacing |
|-------|------|--------|-------------|----------------|
| H1 | clamp(32px, 5vw, 52px) | 700 | 1.2 | -0.5px |
| H2 | clamp(26px, 3.5vw, 36px) | 700 | 1.3 | 0 |
| H3 | 17-20px | 700 | 1.4 | 0 |
| H4 | 17px | 600 | 1.4 | 0 |
| Body | 15-17px | 400 | 1.6 | 0 |
| Small | 13-14px | 400 | 1.5 | 0.3px |
| Caption | 11-12px | 400 | 1.4 | 0.5px |

### 3.3 Typography Rules

- **Never** use sans-serif for headings (must be Playfair Display or serif fallback)
- **Never** mix more than 2 type families in one layout
- Buttons use Semi-Bold 600 weight
- Quotes and statistics use Semi-Bold 600 for emphasis
- Google Fonts: Playfair Display + Inter loaded in all web properties

---

## 4. Visual Identity — Logo

### 4.1 Logo Components

| Element | Description |
|---------|-------------|
| **Symbol** | Zen-circle (enso) with inner calm leaf shape — represents wholeness, calm, balance |
| **Wordmark** | "BLUEPRINT" in Playfair Display 700, "STUDIOS" in Inter 400 with wide letter-spacing |
| **Combined** | Symbol left + wordmark right |
| **Icon-only** | Zen-circle symbol used for small sizes (favicon, app icons) |

### 4.2 Logo Files

| Format | File | Location |
|--------|------|----------|
| SVG (color) | `blueprint-studios-logo.svg` | Brand/assets/Logo/ |
| SVG (white) | `blueprint-studios-logo-white.svg` | Brand/assets/Logo/ |
| SVG (icon) | `logo-512.svg` | Brand/assets/Logo/ |
| SVG (favicon) | `favicon-multi.svg` | Brand/assets/Logo/ |
| PNG (512x512) | `logo-512.png` | Brand/assets/Logo/ |
| PNG (192x192) | `logo-192.png` | Brand/assets/Logo/ |
| PNG (180x180) | `logo-180.png` | Brand/assets/Logo/ |
| ICO (multi-res) | `favicon.ico` | Brand/assets/Logo/ |

### 4.3 Logo Placement

| Context | Position | Size |
|---------|----------|------|
| Social images (IG, Pinterest) | Bottom-right corner | 80-120px |
| Video end cards | Centered bottom | — |
| Landing page hero | Top-left or centered | 120-180px |
| Email templates | Header, centered | 100-140px |
| Favicon / tab | — | 32x32px |

### 4.4 Logo Rules

- **Never** stretch or distort
- **Never** change colors outside approved palette
- **Never** place on busy backgrounds without sufficient contrast
- **Never** add effects (drop shadows, glows) unless specified
- **Never** rearrange wordmark and symbol
- Use white variant on dark/colored backgrounds

---

## 5. Voice & Tone

### 5.1 Brand Personality

> Warm, science-literate, direct — like a friend who's a neuroscientist.

### 5.2 Five Voice Qualities

| Quality | Application |
|---------|-------------|
| Empathetic but not pitying | Acknowledge struggle, don't define people by it |
| Authoritative but not academic | Cite science, don't lecture |
| Practical but not reductive | Give tools, not platitudes |
| Direct but not harsh | Be clear, not blunt |
| Hopeful but not toxic-positive | Offer real hope, not "just think happy thoughts" |

### 5.3 Five Core Values

1. **Evidence over anecdote** — cite the science when possible
2. **Action over theory** — every post has a takeaway
3. **Accessibility over jargon** — explain, don't impress
4. **Consistency over intensity** — small daily practices win
5. **Progress over perfection** — recovery isn't linear

### 5.4 Do ✅

- Use second-person ("you") to create connection
- Name the feeling first — anxiety, overthinking, sleeplessness
- Lead with the problem, then offer the solution
- Keep sentences short and scannable
- Use concrete numbers ("10 seconds", "21 techniques")
- End with a specific, actionable takeaway
- Cite credible sources when making scientific claims

### 5.5 Don't ❌

- Use clinical jargon without explanation
- Promise cures or guaranteed results
- Shame or guilt the reader for their anxiety
- Use toxic positivity ("just think happy thoughts")
- Make unsupported medical claims
- Use overly complex sentence structures
- Minimize the reader's experience

### 5.6 Tone Matrix

| Context | Tone | Example |
|---------|------|---------|
| Educational | Instructive but warm | "Here's what's happening in your brain when anxiety hits — and exactly what to do about it." |
| Empathy | Gentle and validating | "If you're exhausted from fighting your own mind today, I see you. You're not broken." |
| Authority | Confident and evidence-based | "Stanford researchers found this 10-second breathing pattern is the fastest known nervous system reset." |
| Urgent | Direct and action-oriented | "Stop what you're doing. Try this right now: double inhale, slow exhale. Repeat 3x." |
| Conversational | Casual and relatable | "Your brain at 3am is like a toddler who's had too much sugar. Here's how to get it to sleep." |

---

## 6. Content Style

### 6.1 Hook Templates

1. "Your relationship with {topic} matters more than you think."
2. "What nobody tells you about {topic}."
3. "The simple truth about {topic} most people miss."
4. "If {topic} is affecting your daily life, try this instead."
5. "Stop trying to ignore {topic}. Here's what actually works."
6. "I spent years researching {topic}. Here's what I found."
7. "The #1 mistake people make with {topic}."

### 6.2 CTA Patterns by Funnel Stage

| Stage | CTA |
|-------|-----|
| Top of Funnel | "Save this for later. Follow for more science-backed anxiety tips." |
| Middle of Funnel | "Link in bio for the free guide with all 21 techniques." |
| Bottom of Funnel | "Ready to break the anxiety cycle? The full blueprint is at the link in bio." |
| Engagement | "Tag someone who needs to hear this. Which technique works for you?" |
| Pinterest | "Save this pin for your anxiety toolkit." |

### 6.3 Hashtag Clusters

| Cluster | Hashtags |
|---------|----------|
| Awareness | #AnxietyRelief #MentalHealthMatters #CalmMind #AnxietySupport |
| Education | #Neuroscience #CBTTherapy #NervousSystemRegulation #BrainHealth |
| Technique | #BreathingExercise #GroundingTechnique #MindfulnessPractice #SelfRegulation |
| Community | #Overthinking #PanicRelief #SleepAnxiety #MorningAnxiety |

### 6.4 Word Bank

| Preferred | Avoid |
|-----------|-------|
| nervous system, rewire, regulation, practice, technique, resilience, grounding, pattern, habit, science-backed | cure, fix, broken, disorder, symptoms (clinical context only), should, "just relax", "calm down" |

---

## 7. Platform Adaptations

### 7.1 Format & Tone by Platform

| Platform | Format | Tone | Hook Time |
|----------|--------|------|-----------|
| **TikTok** | 9:16 vertical, 15-60s, video-first | Direct, urgent, action-oriented | First 2s |
| **YouTube Shorts** | 9:16 vertical, 15-60s | Educational, high energy | First 2s |
| **YouTube Longform** | 16:9 horizontal, 5-15 min | In-depth, authoritative, narrative | First 15s |
| **Instagram** | Carousel (5-10 slides) or Reel | Warm, educational, community | First slide |
| **Pinterest** | 2:3 vertical pin, text overlay | Aspirational, problem-solution | Pin title |
| **Facebook** | Text post or 1.91:1 image | Community, conversational | First line |
| **Reddit** | Text post, 300-800 words | Genuine, value-first | First paragraph |
| **Quora** | Answer, 200-600 words | Personal + evidence | First sentence |
| **Medium** | Article, 500-1500 words | Narrative educational | First paragraph |
| **Bluesky** | Short post, 100-300 chars | Direct, quotable | First line |

### 7.2 Aspect Ratios

| Use | Ratio | Dimensions |
|-----|-------|------------|
| Instagram Square | 1:1 | 1080×1080 |
| Instagram Portrait | 4:5 | 1080×1350 |
| Pinterest Pin | 2:3 | 1000×1500 |
| TikTok / Reels | 9:16 | 1080×1920 |
| YouTube Thumbnail | 16:9 | 1280×720 |
| Facebook Post | 1.91:1 | 1200×630 |
| YouTube Longform | 16:9 | 1920×1080 |

---

## 8. Design System Reference

### 8.1 Token Convention

All design tokens follow the pattern: `--bp-{type}-{category}-{role}`

| Token Type | Examples | Location |
|------------|----------|----------|
| Color | `--bp-color-brand-teal`, `--bp-color-surface-page` | Design-System/tokens/colors.md |
| Typography | `--bp-font-heading-primary`, `--bp-font-body-primary` | Design-System/tokens/typography.md |
| Spacing | `--bp-spacing-scale-4` (4px grid) | Design-System/tokens/spacing.md |
| Shadow | `--bp-shadow-card`, `--bp-shadow-elevated` | Design-System/tokens/shadows.md |
| Radius | `--bp-radius-sm`, `--bp-radius-md`, `--bp-radius-lg` | Design-System/tokens/border-radius.md |
| Animation | `--bp-transition-fast`, `--bp-transition-base` | Design-System/tokens/animations.md |

### 8.2 CSS Variables (Production)

Defined in `Operations/Deploy/sections/_variables.css` — mirrors brand tokens for the landing page.

| Category | Variables |
|----------|-----------|
| Brand colors | `--brand-teal`, `--brand-charcoal`, `--brand-amber`, `--brand-sage`, `--brand-cream` |
| Semantic colors | `--color-bg`, `--color-text`, `--color-accent`, 12+ variables |
| Gradients | `--gradient-hero`, `--gradient-cta`, `--gradient-accent`, `--gradient-dark` |
| Typography | `--font-heading`, `--font-body` |
| Spacing | `--section-padding`, `--container-max`, `--card-radius*` |
| Shadows | `--shadow-sm` through `--shadow-cta` |
| Animation | `--transition-fast`, `--transition-base`, `--transition-slow` |

### 8.3 Component Specs

Full component documentation in `Design/Design-System/components/`:
- Buttons (201 lines — 6 states, 5 variants, 4 sizes)
- Cards (155 lines — 4 variants)
- Forms, Navigation, Modals, and 20+ additional components

---

## 9. Image & Media Guidelines

### 9.1 Style Keywords (for AI prompts)

```
warm lighting, calm atmosphere, soft teal tones, clean minimal layout,
not clinical, warm neutrals background
```

### 9.2 Avoid in Prompts

```
aggressive, dark, scary, clinical white, stock photography look, cartoonish
```

### 9.3 Photography Style

Warm, natural lighting. Calm environments — nature, cozy interiors, soft focus.

### 9.4 Illustration Style

Minimalist line art or soft watercolor style. Avoid cartoonish or childish.

### 9.5 Video Style

- Talking head with text overlays, or screen-recorded animations on colored backgrounds
- Text animation: typewriter or fade-in for key numbers, slide-up for bullet points
- Background music: ambient, lo-fi, or soft piano. No aggressive beats or high-energy EDM
- Short form: 15-30 seconds (TikTok/Shorts). Long form: 5-15 minutes (YouTube)

---

## 10. Spacing & Layout

| Token | Value | Usage |
|-------|-------|-------|
| Grid base | 8px | All spacing derives from 8px grid |
| Section padding | 64px 0 | Standard section vertical spacing |
| Container max | 1100px | Max content width |
| Container padding | 0 24px | Responsive page edges |
| Card radius | 12px | Default card border radius |
| Card radius (small) | 10px | Compact cards |
| Border radius (small) | 8px | Buttons, inputs |
| Border radius (pill) | 999px | Pill buttons, tags |

---

## 11. Quality Gates (Automated Checks)

The following automated checks exist — run before any brand asset publication:

1. **Color compliance** — All hex values fall within approved palette range
2. **Typography check** — Only Playfair Display + Inter used
3. **Logo usage** — Correct logo file, placement, and sizing
4. **Voice check** — No banned words, appropriate tone for platform

> ⚠️ Quality gates are currently documented standards only. Automated enforcement scripts are pending implementation (see CRIT-005).

---

## 12. File Locations Reference

| Asset | Canonical Path |
|-------|----------------|
| Brand guidelines (consolidated) | Brand/brand-guidelines-consolidated.md |
| Brand style JSON | Design/brand_style.json |
| Color guidelines | Brand/guidelines/colors.md |
| Typography guidelines | Brand/guidelines/typography.md |
| Voice & tone guidelines | Brand/guidelines/voice.md |
| Logo guidelines | Brand/guidelines/logo.md |
| Design System overview | Design/Design-System/overview.md |
| Design tokens | Design/Design-System/tokens/ |
| Component specs | Design/Design-System/components/ |
| CSS variables (prod) | Operations/Deploy/sections/_variables.css |
| Logo SVGs | Brand/assets/Logo/ |
| Logo PNGs (generated) | Brand/assets/Logo/ |
| Deploy rasters | Operations/Deploy/ |
| Design pipeline briefs | Design/output/briefs/ |
| Creative specs (JSON) | Assets/Creatives/ |
| Product covers | Products/Assets/ |

---

## 13. Change History

| Date | Version | Author | Changes |
|------|---------|--------|---------|
| 2026-07-13 | 1.0.0 | Brand Guardian | Consolidated from brand_style.json, Design-System, Brand/guidelines/, _variables.css |

---

*This document is the authoritative single source of truth. When conflicts arise between this document and individual guideline files, this document takes precedence.*
