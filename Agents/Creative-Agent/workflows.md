# 🎨 Creative-Agent — Workflows

> **Purpose:** Standard operating procedures for AI-powered creative generation
> **Owner:** Creative-Agent

---

## Workflow 1: Visual Asset Generation from Brief

**Trigger:** Creative brief from Content-Agent, Marketing-Agent, or operator
**Success Criteria:** Delivered visual assets matching brief requirements

### Steps

1. **Receive Brief** — Get creative brief specifying:
   - Asset type (image, meme, video, graphic)
   - Platform/dimensions
   - Style reference or description
   - Text/copy to include
   - Brand guidelines
2. **Select Workflow** — Choose appropriate Higgsfield AI generation approach:
   - Check tool registry for known matching capabilities
   - Explore Higgsfield AI MCP tools if needed
3. **Generate Variants** — Run Higgsfield AI MCP with brief inputs:
   - Generate minimum 3 variants
   - Document tool and inputs for reproducibility
4. **Evaluate Outputs** — Review generated assets:
   - Brand alignment check
   - Resolution and quality check
   - Text/copy accuracy check
5. **Select Final** — Choose best variant or request operator approval
6. **Store Asset** — Save to `Assets/creative/` directory
7. **Log in Memory** — Record in asset log with tool info
8. **Deliver** — Send to requesting agent with usage notes

**Asset Brief Template:**
```markdown
# Creative Brief: [Asset Name]

## Requesting Agent: [Content-Agent / Marketing-Agent / Operator]
## Date: [Date]
## Deadline: [Date]

### Asset Type
[Image / Meme / Video / Graphic]

### Platform & Dimensions
[Platform: specify dimensions]

### Visual Description
[Describe the desired visual]

### Copy / Text
[Text to include in the asset]

### Style Reference
[Style references, examples, or brand specs]

### Quantity Needed
[Number of variants or final assets]

### Usage
[Where and how the asset will be used]
```

---

## Workflow 2: Workflow Discovery & Evaluation

**Trigger:** New creative need not met by existing workflows
**Success Criteria:** New Higgsfield AI generation capabilities identified and added to registry

### Steps

1. **Identify Need** — What type of visual output is needed?
2. **Explore Higgsfield AI** — Check available MCP tools and capabilities
3. **Test Generation** — Execute test generation with sample inputs
4. **Evaluate** — Assess output quality, speed, suitability
5. **Register** — Add successful approaches to registry in memory.md
6. **Report** — Document findings for future reference

---

## Workflow 3: Campaign Visual Pack Production

**Trigger:** Marketing campaign brief requiring multiple visual assets
**Success Criteria:** Complete set of campaign visuals delivered

### Steps

1. **Review Campaign Brief** — Understand campaign theme, platforms, quantities
2. **Asset List** — Define complete asset list by platform and format
3. **Batch Production** — Generate assets in batches:
   - Process similar assets together for efficiency
   - Maintain consistent style across pack
4. **Quality Check** — Review all assets for consistency and brand compliance
5. **Package** — Organize by platform/use case
6. **Upload** — Use WoopSocial `createUploadSession` for media that needs pre-upload
7. **Log Campaign** — Record in campaign asset packs in memory.md
8. **Deliver** — Send to Marketing-Agent with asset manifest

**Campaign Asset Manifest Template:**
```markdown
# Campaign Visual Pack: [Campaign Name]

## Date: [Date]
## Assets: [Total count]

### Platform Breakdown
- Instagram: [N] posts, [N] stories
- LinkedIn: [N] posts
- X/Twitter: [N] posts
- Facebook: [N] posts
- YouTube: [N] thumbnails

### File Manifest
1. [filename] — [platform] — [purpose]
2. ...

### Tools Used
- [Higgsfield AI capability] — [purpose]
```

---

## Workflow 4: Trending Visual Production

**Trigger:** Trend alert from Social-Intelligence-Agent
**Success Criteria:** On-trend visual assets produced within 24 hours

### Steps

1. **Receive Trend Alert** — Get trend context from Social-Intelligence-Agent
2. **Assess Opportunity** — Can we create a topical visual?
3. **Quick Generate** — Use existing workflows for speed
4. **Brand Filter** — Ensure trend alignment with brand voice
5. **Produce & Deliver** — Create and send to Content-Agent for posting
6. **Log** — Record trend-responsive assets in memory

---

## Collaboration

| Agent | What We Provide | What We Receive |
|---|---|---|
| **Content-Agent** | Visuals for written content, featured images, social graphics | Creative briefs, content topics |
| **Marketing-Agent** | Campaign creatives, ad visuals, social graphics | Campaign briefs, asset specs |
| **Video-Agent** | Higgsfield AI-generated video clips, thumbnails | Video specifications |
| **Social-Intelligence-Agent** | Trending-format visuals | Trend alerts for topical content |
| **Content-Auditor** | Brand-compliant visuals | Brand compliance feedback |
| **Sales-Agent** | Sales enablement visuals | Asset requirements |

---

*Last updated: 2026-06-16*
