# Product Factory Pipeline

> **Purpose:** End-to-end pipeline for digital product creation, lifecycle management, and optimization.
> **Owner:** Product Agent / Product Factory
> **Status:** 🟢 Automated — Product Factory v1.0 operational

---

## Pipeline Stages

```
Research → Decision → Production → Design → Quality → Publishing → Reporting → Optimization
```

### Stage 1: Research
*Trigger: New product idea or market signal*

**Actions:**
- Search Gumroad, Etsy, Creative Market for similar products
- Analyze TikTok, Pinterest, Reddit for demand signals
- Check Google Trends for search volume
- Document findings in `Products/Research/`
- Output: Research report with demand evidence

**Evidence Required:**
- Minimum 3 comparable products exist (validation there's a market)
- At least one platform shows growing interest
- Target audience is reachable via existing social channels

### Stage 2: Decision
*Trigger: Research complete*

**Actions:**
- Run through Decision Engine (see `Products/Decisions/engine.md`)
- Choose one action: CREATE | IMPROVE | BUNDLE | DISCONTINUE | UPDATE | WAIT
- Document decision rationale
- Output: Decision record with evidence

**Rules:**
- "CREATE" requires minimum 3 comparable products AND growing demand signal
- "WAIT" is a valid decision — not everything must be built
- All decisions logged in `Products/Decisions/`

### Stage 3: Production
*Trigger: Decision = CREATE or IMPROVE or BUNDLE*

**Actions:**
- Outline product structure (table of contents, sections)
- Generate content (written, templates, worksheets)
- Apply brand voice from `Brand/guidelines/voice.md`
- Output: Draft product files

### Stage 4: Design
*Trigger: Production complete*

**Actions:**
- Create cover art using brand colors (`calm_teal`, `warm_amber`)
- Format interior with approved typography (Playfair Display + Inter)
- Apply brand logo and color scheme
- Export to final format (PDF, Canva, etc.)
- Output: Final design files

### Stage 5: Quality Gate
*Trigger: Design complete*

**Checks:**
| Check | Standard | Pass/Fail |
|-------|----------|-----------|
| Brand colors match approved palette | Within 2% hex tolerance | — |
| Typography matches brand spec | Playfair/Inter only | — |
| Cover meets marketplace standards | Correct aspect ratio, no distortion | — |
| Content has no errors | Spell-checked, fact-checked | — |
| Voice matches brand tone | Checked against `voice.md` | — |
| File size reasonable | PDF < 10MB, templates < 5MB | — |

**Output:** Quality gate report

### Stage 6: Publishing
*Trigger: Quality gate passed*

**Actions:**
- Upload to Gumroad (or appropriate marketplace)
- Set pricing per product strategy
- Write SEO-optimized description
- Add relevant tags
- Set up UTM tracking
- Output: Published product URL

### Stage 7: Reporting
*Trigger: Product published + 7 days*

**Report Contents:**
- Sales performance
- Conversion rate
- Customer feedback
- Competitor pricing changes
- Optimization recommendations

**Output:** Product performance report in `Products/Reports/`

### Stage 8: Optimization
*Trigger: Report available (continuous loop)*

**Actions:**
- A/B test pricing if applicable
- Update description/tags based on search performance
- Create bundles with complementary products
- Iterate based on customer feedback
- Loop back to Decision Engine for major changes

---

## Product Types

| Type | Description | Example | Est. Production Time |
|------|-------------|---------|---------------------|
| **Workbook** | Printable exercise book | Toolkit | 2-3 days |
| **Planner** | Daily/weekly planning template | — | 1-2 days |
| **Checklist** | Actionable step-by-step checklist | — | 4-8 hours |
| **Journal** | Guided journal with prompts | — | 2-4 days |
| **Prompt Pack** | Curated AI/reflection prompts | — | 1 day |
| **Printable** | Single-purpose printable | Worksheets | 2-4 hours |
| **Canva Template** | Editable Canva design | Wellness Report | 1-2 days |
| **Notion Template** | Notion workspace | — | 2-3 days |
| **Business Template** | Business document layout | — | 1-2 days |
| **Tracker** | Habit/mood/symptom tracker | — | 4-8 hours |
| **Cheat Sheet** | Quick-reference guide | — | 2-4 hours |
| **Mini Guide** | Short focused guide | — | 1-2 days |
| **Digital Toolkit** | Multi-resource toolkit | Calm Mind Toolkit | 3-5 days |
| **Swipe File** | Copy/paste templates | — | 4-8 hours |
| **Lead Magnet** | Free opt-in incentive | 7-Day Guide | 1-2 days |
| **Course Outline** | Structured course curriculum | — | 2-3 days |
