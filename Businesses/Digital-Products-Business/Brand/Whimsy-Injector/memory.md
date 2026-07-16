# Whimsy Injector — Memory

> **Purpose:** Persistent context and learned patterns for brand personality design.
> **Owner:** Brand & Design Department

## Brand Personality Context (Blueprint Studios)
- **Brand Voice:** Calm, authoritative, evidence-based, empathetic (per `Brand/guidelines/voice.md`)
- **Whimsy Level:** Appropriate for the Calm Mind audience — gentle, supportive delight; avoid overstimulation
- **Color Personality:** Warm Amber #E8A87C and Soft Sage #8CBEB2 work best for playful accents
- **Typography:** Inter for body text whimsy; Playfair Display for celebratory moments

## Whimsy Taxonomy

| Type | Example | Performance Impact |
|------|---------|-------------------|
| Subtle Whimsy | Hover effects, loading dots, button feedback | Minimal |
| Interactive Whimsy | Click celebrations, form validation sparkles | Low |
| Discovery Whimsy | Easter eggs, Konami code, hidden features | None when inactive |
| Contextual Whimsy | 404 pages, empty states, seasonal theming | On-demand |

## Microcopy Patterns

### Blueprint Studios Appropriate Tone
- **Errors:** Gentle and helpful — "This page went for a walk without telling us. Let's get you back on track."
- **Loading:** Reassuring — "Putting the finishing touches on your experience..."
- **Success:** Warm and genuine — "High five! All done."
- **Empty states:** Encouraging — "This space is waiting for something amazing."

### Avoid
- Sarcastic or dismissive humor
- Cultural references that won't age well
- Pun-heavy copy for anxiety-related content
- Overly excited tone for calm-focused products

## Performance Requirements
- All animations must respect `prefers-reduced-motion`
- No animation should block task completion
- DOM-based animations preferred over canvas for accessibility
- Keep animation durations under 1s for functional feedback
- GSAP animations should use `Brand/skills/gsap-performance-SKILL.md` best practices

## Quality Gate Requirements
- All visual elements must pass color validator
- CSS animations must not cause layout shifts (CLS)
- Interactive elements must remain keyboard accessible
