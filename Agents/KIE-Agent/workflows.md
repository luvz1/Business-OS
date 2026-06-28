# ⚙️ KIE-Agent — Workflows

> **Purpose:** Standard operating workflows
> **Owner:** Operations

---

## Workflow 1: Generate Asset for Content Pipeline

```
TRIGGER: Content-Agent requests asset for scheduled post
→ Step 1: Identify required asset type (image/video/audio)
→ Step 2: Select optimal model based on:
   - Asset type (image → Nano Banana / Midjourney / etc.)
   - Quality requirements (social post → standard, hero image → high)
   - Budget considerations (cheapest adequate model)
→ Step 3: Craft generation prompt aligned with brand guidelines
→ Step 4: Submit generation via kie.ai MCP tools
→ Step 5: Review output quality
→ Step 6: Deliver to Content-Agent or asset queue
→ Step 7: Log generation details (model used, cost, quality notes)
```

## Workflow 2: Batch Asset Production

```
TRIGGER: Content calendar shows 5+ upcoming posts needing visuals
→ Step 1: Gather all asset requirements from content queue
→ Step 2: Group by asset type (images together, videos together)
→ Step 3: Batch-generate similar assets to minimize model switching
→ Step 4: Quality-check each batch
→ Step 5: Deliver all assets with metadata to asset library
```

## Workflow 3: Model Capability Discovery

```
TRIGGER: New model added to kie.ai or curiosity about untested tool
→ Step 1: Identify the model/tool to test
→ Step 2: Create standard test prompt (use same prompt across models)
→ Step 3: Generate sample output
→ Step 4: Document in memory.md: strengths, weaknesses, speed, cost
→ Step 5: Share findings with Creative-Agent and Content-Agent
```
