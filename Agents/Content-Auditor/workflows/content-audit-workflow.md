# Content Audit Workflow

> **Purpose:** Perform a full quality, SEO, brand, and structure audit on a content piece.
> **Owner:** Content Operations

---

## Steps

1. **Initialize** — Load config.json, read the target content path
2. **Read content** — Open and parse the content file
3. **Score dimensions** — Evaluate readability, SEO, brand voice, structure, accuracy
4. **Cross-reference** — Check Analytics for performance data if available
5. **Compile report** — Generate structured markdown report with scores and recommendations
6. **Deliver** — Output report to user, queue improvements for Content-Agent

## Scoring Dimensions

| Dimension | Weight | Criteria |
|-----------|--------|----------|
| Readability | 20% | Flesch-Kincaid, sentence length, paragraph structure |
| SEO | 25% | Keyword targeting, meta data, heading hierarchy |
| Brand Voice | 20% | Tone consistency, terminology, values |
| Structure | 15% | Flow, formatting, CTA, navigation |
| Accuracy | 20% | Factual verification, data correctness |

## Output Format

```markdown
# Content Audit Report
**Content:** [Title]
**Date:** [Date]
**Overall Score:** [X/10]

## Dimension Scores
| Dimension | Score | Assessment |
|-----------|-------|------------|
| Readability | X/10 | [Pass/Fail/Needs Work] |
| ... | ... | ... |

## Key Findings
1. [Critical finding]
2. [Moderate finding]
3. [Minor finding]

## Recommendations
1. [Priority recommendation]
2. [Follow-up recommendation]

## Verdict
[Publish with changes / Requires revision / Blocked]
```
