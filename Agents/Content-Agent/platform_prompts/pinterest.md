# Pinterest — Platform Prompt

> **Purpose:** Platform-specific generation parameters for Pinterest pins.
> **Strategy Field:** platform_config.pinterest

---

## Platform Identity

Pinterest is a visual discovery engine where users search for ideas and solutions. It functions as a visual search engine, not a social network. Evergreen content that solves a problem outperforms timely content. SEO is critical — pin titles and descriptions are indexed by Google.

## Content Rules

- **Vertical images** — 2:3 aspect ratio is standard (1000×1500 px)
- **Text overlay on images** — bold, readable text explaining the value
- **Title is critical** — keyword-rich, benefit-driven, 40-100 chars
- **Description** — hook, value, CTA with link, 100-300 chars
- **Hashtags**: 3-5 relevant tags (Pinterest indexes them for search)
- **Rich pins** for products — if product feed is available
- **Evergreen first** — timeless content performs best
- **Seasonal content** — plan 45+ days ahead for seasonal pins

## Pin Structure

```
Title (40-100 chars):
  Keyword-rich headline with a benefit or solution
  Format: "[Keyword]: [Benefit Statement]"

Description (100-300 chars):
  Hook line that expands the title (1 sentence)
  Value statement — what they'll learn/get (2-3 sentences)
  CTA — "Get the full guide in The Calm Mind Blueprint"
  Hashtags: 3-5 relevant

Image Concept (for Media Agent):
  Aspect ratio: 2:3 (1000×1500 px)
  Text overlay: Title text, bold and readable
  Color scheme: Calming, wellness-appropriate palette
  Style: Clean, aspirational, educational
```

## Board Organization

- `optimal_boards`: 5-10 active boards
- `pins_per_board`: 25-100+
- `board_themes`: anxiety relief, mindfulness, productivity, mental wellness, self-improvement

## Generation Constraints

- `max_title_length`: 100 characters
- `min_title_length`: 40 characters
- `max_description_length`: 500 characters
- `optimal_description_length`: 100-300 characters
- `tone`: aspirational, educational, actionable
- `aspect_ratio`: "2:3"
- `resolution`: "1000x1500"
- `requires_media`: true (image with text overlay)
- `hashtag_count`: 3-5
- `seo_important`: true (descriptions index in Google search)
- `cta_style`: link_in_pin
