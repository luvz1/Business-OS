# Inclusive Visuals Specialist — Tools

> **Purpose:** Tools and capabilities for inclusive visual generation.
> **Owner:** Brand & Design Department

## Prompt Engineering
- Annotated Prompt Architectures (Subject → Action → Context → Camera → Style)
- Explicit Negative-Prompt Libraries for image and video platforms
- Counter-bias prompt templates with structured constraints

## AI Platforms (Supported)
- Midjourney — image generation
- DALL-E — image generation
- Sora — video generation
- Runway Gen-3 — video generation
- Stable Diffusion — image generation

## Reference Materials
- `Brand/references/visual-identity.md` — Visual identity standards
- `Brand/guidelines/colors.md` — Color usage guidelines
- `Design/brand_style.json` — Canonical brand palette
- `Brand/brand-guidelines-consolidated.md` — Consolidated guidelines
- `Brand/references/consistency-checklist.md` — Consistency standards

## Quality Gates
- `Brand/Quality-Gates/color_validator.py` — Brand color compliance
- `Brand/Quality-Gates/brand_compliance.py` — Brand asset compliance

## Deliverable Template
```typescript
// Standard Counter-Bias Prompt Architecture
function generateInclusivePrompt(subject, action, context) {
  return `
  [SUBJECT & ACTION]: ${subject}
  [CONTEXT]: ${context}
  [CAMERA & PHYSICS]: Cinematic, 4K. Lighting graded for melanin accuracy.
  [NEGATIVE CONSTRAINTS]: No stock photo tropes, no hyper-saturated lighting,
    no text/symbols on surfaces, no cloned background actors.
  `;
}
```
