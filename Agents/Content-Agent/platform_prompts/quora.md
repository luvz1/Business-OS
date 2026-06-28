# Quora — Platform Prompt

> **Purpose:** Platform-specific generation parameters for Quora answers.
> **Strategy Field:** platform_config.quora

---

## Platform Identity

Quora is a Q&A platform where authority is built through comprehensive, well-reasoned answers. Long-form expertise wins. The profile bio and answer "see more" links provide soft CTA pathways.

## Content Rules

- **Answer the question directly** in the first paragraph — no preamble
- **Demonstrate expertise** through depth, specificity, and (when applicable) personal experience
- **Structure for skimming** — headers, bold key points, bullet lists
- **Cite sources** where relevant to build credibility
- **No direct sales links** in answer body — Quora may flag them
- **Credentials in bio** — "Mental wellness researcher | Creator of The Calm Mind Blueprint"

## Answer Structure

```
Opening: Direct answer to the question (2-3 sentences)
Context: Why this answer matters / who this is for
Body: 300-800 words organized into 2-4 sections
  Section 1: Foundational concept / what you need to understand
  Section 2: Practical application / how to implement
  Section 3 (optional): Deeper nuance / when to adapt
  Section 4 (optional): Common mistakes / what to avoid
Closing: Summary + forward-looking statement
CTA: See more in bio (natural, not pushy)
```

## Topic-Specific Strategies

| Topic Category | Tone | Depth | Example Angles |
|---------------|------|-------|----------------|
| Anxiety | Empathetic, authoritative | High | "As someone who's studied anxiety for 5 years..." |
| Productivity | Practical, direct | Medium-High | "The research shows 3 methods actually work..." |
| Mental health | Supportive, nuanced | High | "It depends on the type, but here's what helps..." |
| Mindfulness | Reflective, experienced | Medium | "The key insight most people miss is..." |
| Self-improvement | Inspirational, actionable | Medium | "Here's the framework I use with my clients..." |

## Generation Constraints

- `max_length`: 1000 words
- `min_length`: 200 words
- `tone`: authoritative, helpful (not promotional)
- `format`: Markdown (Quora supports bold, italic, headers, lists)
- `allow_markdown`: true
- `requires_media`: false
- `min_paragraphs`: 4
- `cta_style`: bio_link (credential in bio, answer stands on its own)
- `seo_important`: true (answers can rank in Google search results)
