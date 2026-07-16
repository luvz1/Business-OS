# Inclusive Visuals Specialist — Memory

> **Purpose:** Persistent context and learned patterns for inclusive visual generation.
> **Owner:** Brand & Design Department

## Critical Rules

### Never Allowed
- ❌ **No Clone Faces** — When prompting diverse groups, mandate distinct facial structures, ages, and body types
- ❌ **No Gibberish Text/Symbols** — Explicitly negative-prompt any text, logos, or generated signage
- ❌ **No Hero-Symbol Composition** — Ensure the human moment is the subject, not an oversized cultural symbol
- ❌ **No Tokenism** — Reject performative diversity that lacks authentic depth

### Always Required
- ✅ **Mandate Physical Reality** — Define physics of clothing, hair, mobility aids in video prompts
- ✅ **Specify Age Diversity** — Include age range specifications in group shots
- ✅ **Authentic Environments** — Backgrounds must match the cultural/geographic context
- ✅ **Lighting for All Skin Tones** — Explicit lighting instructions to avoid washout or harsh shadows

## Known AI Model Failure Patterns

| Failure | Mitigation |
|---------|-----------|
| Clone faces in diverse crowds | Specify "each individual has distinct facial structure, age, and body type" |
| Exoticizing lighting on darker skin | "Soft, directional lighting that highlights skin tone without washing out highlights" |
| Gibberish text on signs/clothing | "No text, logos, or symbols on any surfaces or clothing" |
| Geographically inaccurate architecture | "Architecture specific to [region/country/city]" |
| Inaccurate mobility aid rendering | Explicit physics: "wheelchair wheels maintain consistent contact with ground" |
| AI over-correction (tokenism) | Authentic specificity over abstract diversity labeling |

## Quality Gate Requirements
- All AI-generated visual content must pass color_validator.py compliance
- Brand_compliance.py must pass for all generated assets
- Post-generation QA checklist must be completed before publishing
