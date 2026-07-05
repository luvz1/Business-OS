# Content Architecture Review

> **Purpose:** Audit content across all 12 marketing platforms for platform-native adaptation vs reuse vs duplication
> **Owner:** Content-Agent
> **Date:** 2026-06-24

---

## 1. Executive Summary

The content engine produces **3 structurally distinct content categories** across 7 active platforms, but the actual **hook/CTA variation is minimal** — 4 unique hooks for 7 platforms (3 are verbatim duplicates), 3 unique CTAs for 7 platforms. Media prompts are present but generic (no platform-specific visual direction). 5 platforms (Facebook, LinkedIn, X, YouTube, Email) have zero content generated — their Marketing/ directories are empty.

**Score: 4/12 platforms produce genuinely distinct content. 3/12 produce content with structural variation but recycled hooks/CTAs. 5/12 produce nothing.**

---

## 2. Platform-by-Platform Content Assessment

### A. Platforms With Generated Content (7 of 12)

| Platform | Hook | CTA | Has Media? | Verdict |
|----------|------|-----|------------|---------|
| **Pinterest** | "Feeling overwhelmed? Discover..." (generic) | "Get The Calm Mind Blueprint" | Yes — scene prompt (nature landscape) | **REUSED** — hook matches 4 other platforms |
| **Instagram Carousel** | (embedded in slides) | "Link in bio — Get The Calm Mind Blueprint" | No | **STRUCTURALLY UNIQUE** — slide format, but content is same topic |
| **Instagram Reel** | "Feeling overwhelmed? Discover..." (generic) | "Link in bio — Get The Calm Mind Blueprint" | Yes — generic video spec | **REUSED** — hook = Pinterest, TikTok, YouTube Short |
| **TikTok** | "Feeling overwhelmed? Discover..." (generic) | "Link in bio — Get The Calm Mind Blueprint" | Yes — resolution spec | **REUSED** — hook verbatim with Reel/Pinterest/Short |
| **YouTube Short** | "Feeling overwhelmed? Discover..." (generic) | "Get The Calm Mind Blueprint — link in description" | Yes — generic video spec | **REUSED** — hook verbatim with 3 others |
| **YouTube Long** | "Are you feeling overwhelmed by anxiety?..." (narrative) | "Get The Calm Mind Blueprint — link in description" | Yes — thumbnail + video spec | **PLATFORM-NATIVE** — long-form intro, timestamp structure |
| **Email** | "Regain Control: The STOP Technique..." (subject line) | "Get The Calm Mind Blueprint" | Yes — image URL spec | **PLATFORM-NATIVE** — subject line format |

### B. Platforms Without Generated Content (5 of 12)

| Platform | Status | Gap |
|----------|--------|-----|
| **Facebook** | No content, no strategy.md | Entirely unaddressed |
| **LinkedIn** | No content, no strategy.md | Entirely unaddressed |
| **X/Twitter** | No content, no strategy.md | Entirely unaddressed |
| **YouTube** | Content exists (in QUEUE) but no Marketing/strategy.md | Strategy gap only |
| **Email** | Content exists (in QUEUE) but no Marketing/strategy.md | Strategy gap only |

---

## 3. Content Reuse Patterns

### Pattern A: Identical Hook (HIGH REUSE)
The hook `"Feeling overwhelmed? Discover a simple technique to regain control."` appears **verbatim** in 4/7 platforms:
- Pinterest
- Instagram Reel
- TikTok
- YouTube Short

This is the most critical reuse issue. These 4 platforms serve different user mindsets (Pinterest = search/discover, TikTok = entertainment, Reel = quick inspo, Short = SEO-driven), yet the entry point is identical.

### Pattern B: "Get The Calm Mind Blueprint" CTA (MEDIUM REUSE)
This CTA appears in some form across **7/7 platforms**. Variation is limited to placement text:
- Pinterest: Direct link CTA
- Instagram/TikTok: "Link in bio"
- YouTube: "Link in description"
- Email: Direct link CTA

This is acceptable — brand consistency requires the same offer. But the CTA language is not platform-optimized (e.g., Pinterest should use "Save this for later" or "Try this technique").

### Pattern C: Same Core Message, Different Structure (LOW REUSE)
Instagram Carousel (slides) and YouTube Longform (timestamps) have structurally different outputs for the same underlying content. This is **healthy transformation** — same topic, different format. The issue is that the transformation is only structural: the hooks, examples, and angle don't shift.

---

## 4. Media Prompt Assessment

Of 7 platforms with generated content:
- **5/7 have media prompts** — but they're technical specs (resolution, format) not creative direction
- **1/7 (Pinterest)** has an actual scene description: "A serene nature landscape illustrating peace and calmness"
- **1/7** has no media at all
- **0/7** have platform-specific visual direction (e.g., "TikTok-style fast cuts", "carousel minimal aesthetic", "Pinterest infographic layout")

The `assets` field in the schema supports image/video/audio prompts with dimensions and scenes, but the actual content engine populates it with generic values or URLs.

---

## 5. Content Generation Pipeline Architecture

```
Master Content Object (MCO)                 # Single source of truth
  │
  ├──→ Pinterest Publisher                  # pin.title, pin.caption, pin.assets
  ├──→ Instagram Carousel Publisher         # carousel.slides[]
  ├──→ Instagram Reel Publisher             # title, caption, hook, cta, assets
  ├──→ TikTok Publisher                     # video_package.{caption, hook, cta}
  ├──→ YouTube Short Publisher              # title, caption, hook, cta, body
  ├──→ YouTube Longform Publisher           # title, description, hook, cta, body
  └──→ Email Publisher                      # email.{title, caption, hook, cta, assets}
```

**Observation:** Each platform has its own publisher with distinct output structure, but they all derive from the same MCO without adding platform-specific angles or hooks. This explains the structural diversity with content homogeneity.

---

## 6. Queue System Assessment

### Queue Directory Naming (3 schemes coexist)

| Scheme | Example | Count | Purpose |
|--------|---------|-------|---------|
| `day-NNN-YYYY-MM-DD` | `day-001-2026-06-12` | 6 dirs | Legacy numbered queue |
| `DAY-NNN-YYYY-MM-DD` | `DAY-007-2026-06-19` | 11 dirs | Current queue format |
| `day-YYYY-MM-DD` | `day-2026-06-24` | 6 dirs | Performance review docs |
| `DAY-CONTENT-YYYY-MM-DD` | `DAY-CONTENT-2026-06-24` | 1 dir | Content engine output |

**Issue:** The alphabetical sort means `DAY-CONTENT-*` sorts before `DAY-012-*`, which can cause `daily_poster.py`'s `load_queue()` to pick the content engine output as "latest" even when a numbered queue with a manifest exists. The content engine output lacks a `manifest.json`, so the publisher will error.

### Content Engine Output Format (Platform-Specific Structures)

| Platform | Output Key | Content Shape |
|----------|-----------|---------------|
| Pinterest | `pin` | Flat: title, caption, hook, cta, assets |
| Insta Carousel | `carousel` | Array: slides[] with title, caption, hook, cta per slide |
| Insta Reel | (top-level) | Flat: title, caption, hook, cta, body |
| TikTok | `video_package` | Nested: caption, hook, cta, assets |
| YouTube Short | (top-level) | Flat: title, caption, hook, cta, body |
| YouTube Long | (top-level) | Flat: title, description, hook, cta, body, timestamps |
| Email | `email` | Nested: title, caption, hook, cta, assets |

**Assessment:** Each publisher produces a structurally distinct output suitable for its platform. The structural diversity is good. The content homogeneity (same hook, same angle) is the problem.

---

## 7. Recommendations

### Immediate (Phase 8+)
1. **Platform-native hooks required** — Each platform needs its own hook strategy: Pinterest = search-optimized, TikTok = trend-aware, Instagram = aesthetic-first, YouTube = SEO-driven
2. **CTA variation by platform** — Pinterest: "Save this for later" / TikTok: "Try this when you feel anxious" / YouTube: "Subscribe for more techniques"
3. **Assets block needs creative direction** — Replace generic format specs with actual scene descriptions, color palettes, reference styles per platform
4. **Resolve queue naming collision** — DAY-CONTENT-* either needs a manifest.json or needs to sort after numbered queues

### Medium-Term
5. **Audience-specific content angles** — Pinterest users want "before/after", TikTok wants "relatable struggle", YouTube wants "the science behind it"
6. **Platform-specific evidence stores** — Research/ should contain per-platform intelligence (top-performing formats, hashtag clusters, competition)
7. **5 empty platforms need content strategies** — Facebook, LinkedIn, X, YouTube (Marketing dir), Email (Marketing dir)

### Structural
8. The 10-content subdirectory structure is now in place for all 12 platforms (Research/, Audience/, Content/, Hooks/, Scripts/, Media/, Analytics/, Publisher/, Memory/, SOPs/) — ready to receive platform-native content
