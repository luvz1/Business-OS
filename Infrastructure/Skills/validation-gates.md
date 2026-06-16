# 🧠 Skills — Validation Gates

## Purpose

**Validation Gates** enforce quality standards on skill outputs — checking correctness, completeness, consistency, and compliance before results are returned to the calling agent or system.

---

## Validation Architecture

```
SKILL OUTPUT
       │
       ▼
┌──────────────────────┐
│  1. Schema Validation │  Check output matches registered
│                       │  output schema (types, required fields)
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  2. Quality Checks    │  Content quality assessment
│                       │  (completeness, coherence, accuracy)
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  3. Consistency Check │  Internal consistency, no contradictions
│                       │  Cross-reference with known facts
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  4. Compliance Check  │  Policy compliance, no prohibited
│                       │  content, privacy safeguards
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│  5. Confidence Score  │  Assign overall confidence score
│                       │  based on all validation results
└──────┬───────────────┘
       │
    PASS/FAIL
```

---

## Validation Dimensions

| Dimension | What It Checks | Threshold | Action on Failure |
|---|---|---|---|
| **Schema** | Type correctness, required fields | 100% compliance | Return validation error |
| **Completeness** | All required content present | > 90% coverage | Flag missing sections |
| **Coherence** | Logical flow, no contradictions | > 80% score | Request regeneration |
| **Accuracy** | Factual correctness | > 85% confidence | Flag uncertain claims |
| **Consistency** | Internal agreement | 100% (no contradictions) | Flag contradictions |
| **Freshness** | Data is recent enough | Within freshness TTL | Note staleness |
| **Compliance** | Policy adherence | 100% pass | Block output |

---

## Confidence Scoring

| Score | Meaning | Action |
|---|---|---|
| **0.95 - 1.00** | Very high confidence | Deliver without review |
| **0.80 - 0.94** | High confidence | Deliver with minor caveats |
| **0.60 - 0.79** | Moderate confidence | Deliver with confidence notes |
| **0.40 - 0.59** | Low confidence | Flag for human review |
| **< 0.40** | Unreliable | Reject, return error |

---

## Quality Check SOP

```
Step 1: Schema Check
  ├─ Validate types match schema
  ├─ Check all required fields present
  └─ Check no unexpected fields

Step 2: Content Review
  ├─ Assess completeness (all topics addressed?)
  ├─ Assess coherence (logical flow?)
  └─ Check for hallucinations (unsupported claims?)

Step 3: Consistency
  ├─ Internal: no section contradicts another
  ├─ External: no contradiction with known facts
  └─ Temporal: time-based claims are accurate

Step 4: Compliance
  ├─ No prohibited content
  ├─ No privacy violations
  └─ No policy violations

Step 5: Score
  ├─ Calculate dimension scores
  ├─ Compute weighted overall score
  └─ Return pass/fail with details
```

---

## Governance

1. **No Gate Bypass** — Every skill output passes through validation gates. No bypass for any skill.
2. **Fail-Fast** — Schema validation runs first. If schema fails, no further gates are evaluated.
3. **Gate Configuration** — Validation gates are configurable per skill. Critical skills have stricter gates.
4. **Validation Audit** — Every validation result is logged: gate, score, issues found, action taken.
5. **Gate Accuracy** — Validation gate accuracy measured against human review. Inaccurate gates retuned.
6. **False Positive Monitoring** — Overly strict gates are identified and relaxed. No unnecessary rejects.
7. **Continuous Tuning** — Thresholds are reviewed and tuned monthly based on quality metrics.
8. **Override Path** — Operations-Agent can override validation rejections with documented justification.
