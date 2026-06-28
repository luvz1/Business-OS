# ⚙️ Remotion-Agent — Workflows

> **Purpose:** Standard operating workflows
> **Owner:** Operations

---

## Workflow 1: Create Video from Template

```
TRIGGER: Content-Agent requests animated video for campaign
→ Step 1: Identify target platform and video specs (aspect ratio, duration)
→ Step 2: Select appropriate template (social, product, explainer)
→ Step 3: Gather assets from KIE-Agent or asset library
→ Step 4: Customize template with:
   - Text content (headlines, CTAs)
   - Visual assets (images, backgrounds)
   - Audio track (music, voiceover)
→ Step 5: Render composition to MP4
→ Step 6: Quality review
→ Step 7: Deliver to content pipeline
```

## Workflow 2: Document Query

```
TRIGGER: Question about Remotion API or best practices
→ Step 1: Query Remotion MCP for relevant documentation
→ Step 2: Extract code examples and implementation patterns
→ Step 3: Apply to current composition task
→ Step 4: Document solution in memory.md if novel
```

## Workflow 3: Template Design

```
TRIGGER: Need for reusable video format (e.g., weekly tip video)
→ Step 1: Define template requirements (duration, elements, brand constraints)
→ Step 2: Design composition structure in TypeScript/React
→ Step 3: Create parameterized props for content injection
→ Step 4: Test with sample data
→ Step 5: Render proof-of-concept
→ Step 6: Document usage instructions
```
