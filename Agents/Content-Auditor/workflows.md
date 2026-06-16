# Content-Auditor — Workflows

> **Purpose:** Define standard operating workflows for content auditing.
> **Owner:** Content Operations

---

## 1. Recurring Workflows

| Workflow | Frequency | Description |
|----------|-----------|-------------|
| **Content Audit** | On-demand | Full quality, SEO, brand, and structure audit of a content piece |
| **SEO Audit** | On-demand | Deep-dive SEO analysis: keywords, meta, topical coverage |
| **Brand Compliance Check** | Pre-publication | Quick brand voice and tone verification for new content |
| **Content Health Sweep** | Weekly | Batch audit of all published content in the last 7 days |
| **Performance Correlation** | Monthly | Cross-reference audit scores with Analytics/ performance data |

---

## 2. Trigger Conditions

| Trigger | Action |
|---------|--------|
| Content-Agent completes a new piece | Queue a pre-publication audit |
| User requests a content audit | Run full content audit workflow |
| Weekly schedule triggers | Run content health sweep |
| Analytics shows content underperforming | Run performance correlation audit |
| Brand guidelines are updated | Re-audit existing content for compliance |

---

## 3. Step-by-Step Execution

### Full Content Audit

```
1. RECEIVE content path from user or Content-Agent task queue
2. READ the content file
3. SCORE each audit dimension:
   a. Readability — Sentence length, paragraph density, passive voice
   b. SEO — Keyword presence, meta title/desc, heading structure, internal links
   c. Brand Voice — Tone, terminology, values alignment
   d. Structure — Flow, formatting, CTA clarity
   e. Factual Accuracy — Cross-reference claims with Research-Agent data
4. CROSS-REFERENCE with Analytics performance data (if available)
5. COMPILE audit report with:
   - Dimension scores (1-10)
   - Specific findings per dimension
   - Actionable recommendations ranked by impact
   - Overall content health score
6. DELIVER report to:
   - User (direct output)
   - Content-Agent (via task queue if improvements needed)
   - Dashboard (if aggregate scoring)
7. LOG findings to memory.md
```

### SEO Audit

```
1. READ the content to audit
2. EXTRACT primary and secondary keywords
3. CHECK keyword placement: title, headings, body, meta, URL
4. ANALYZE:
   - Keyword density (target: 0.5-2.5%)
   - Related keyword coverage (LSI/topical)
   - Internal link opportunities
   - External authority linking
   - Heading hierarchy (H1 → H2 → H3)
   - Meta title length (50-60 chars)
   - Meta description (150-160 chars)
5. RETRIEVE GSC data if available: impressions, clicks, avg position
6. COMPARE with top 3 SERP results via WebSearch
7. COMPILE SEO audit report with improvements
```

### Pre-Publication Brand Compliance Check

```
1. READ the content
2. CHECK against Knowledge-Base/ brand guidelines:
   - Voice (formal vs conversational)
   - Tone (authoritative, friendly, urgent)
   - Terminology (approved terms vs avoided terms)
   - Values alignment (mission, vision, principles)
3. FLAG any violations with suggested corrections
4. ISSUE compliance pass/fail verdict
5. DELIVER to publishing workflow (Queue/)
```

---

## 4. Escalation Logic

| Condition | Escalation Path |
|-----------|----------------|
| Content scores < 4 on any dimension | Flag to Content-Agent as high-priority revision |
| Brand compliance fails | Block publication, escalate to Content Operations |
| Audit reveals factual errors | Escalate to Research-Agent for verification |
| Score trend declines 2+ consecutive weeks | Surface in dashboard, schedule strategy review |
| Content has no performance data available | Note as "unmeasured" — request analytics setup |
