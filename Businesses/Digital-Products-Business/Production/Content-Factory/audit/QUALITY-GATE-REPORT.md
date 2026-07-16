# Quality Gate — Audit Report

> **Purpose:** Detailed analysis of the Product Factory quality gate architecture, scoring, and issues
> **Owner:** Product Factory Department
> **Audit Date:** 2026-07-12

---

## Architecture

### Three Quality Gates

| Location | Type | Purpose | Status |
|----------|------|---------|--------|
| Content-Factory/quality_gate.py | LLM + heuristic, 9 dimensions | Primary gate for content pipeline | 🟢 VERIFIED |
| Products/Factory/product_factory.py internal `_quality_check()` | 12-point binary checklist | Internal product validation | 🟢 VERIFIED |
| Products/Factory/generation_pipeline.py Stage 3 | Reads factory output | Pipeline integration point | 🟢 VERIFIED |

### Quality Gate Dimensions (9)

| # | Dimension | Weight | Description | Role |
|---|-----------|--------|-------------|------|
| 1 | hook_strength | 0.20 | Scroll-stopping power of the hook | Highest weight — determines initial engagement |
| 2 | curiosity | 0.10 | Information gap creation | Drives watch time |
| 3 | retention | 0.15 | Pacing and value density | Keeps viewer through the video |
| 4 | emotional_impact | 0.10 | Emotional resonance | Share trigger |
| 5 | shareability | 0.10 | Share and identity value | Viral potential |
| 6 | purchase_intent | 0.10 | CTA effectiveness | Revenue driver |
| 7 | authority | 0.10 | Credibility and expertise | Trust building |
| 8 | product_relevance | 0.05 | Topic-to-offer fit | Conversion relevance |
| 9 | conversion_potential | 0.10 | Actual conversion likelihood | Bottom-line impact |

**TOTAL: 1.00** ✅ All verified as correctly summing to 1.00

---

## Scoring Logic

### LLM Scoring (Primary)
```python
# quality_gate.py — score_with_llm()
prompt includes:
- Full script text
- 9-dimension weighted rubric (values match DIMENSION_WEIGHTS after fix)
- Scoring range: 0-10 for each dimension
- Weighted average calculation
- Returns: weighted_score (float), dimension_scores (dict)
```

### Heuristic Fallback (Secondary)
```python
# quality_gate.py — score_heuristic()
Checks:
- Script length (min 100 chars)
- Has CTA
- Has hook
- Has emotional trigger
- Uses persuasive language
- Has clear value proposition
```

### Pass/Fail Logic
```python
if weighted_score >= 8.0:
    status = "PASS"
else:
    status = "FAIL"
    if retry_count < 3:
        regenerate()  # Rewrite loop with specific feedback
```

---

## Pipeline Performance

### All 7 Runs

```
Run ID           Score    Status   Topic
────────────────────────────────────────────────────
c118acd3a28c     8.80     PASS     (not labeled)
1c00a067dbe4     8.70     PASS     The physiological sigh for anxiety relief
2f5e9f56ea04     8.55     PASS     The 30-Second Breathing Trick to Calm Anxiety
376fbe674817     8.45     PASS     Nervous System Regulation for Beginners
7ccc794fa91b     8.40     PASS     Nervous System Regulation
32812bd29f06     7.75     FAIL     (not labeled)
1e8ab91885b0     7.75     FAIL     (not labeled)
────────────────────────────────────────────────────
Average:         8.38     PASS     71% pass rate
```

### Score Distribution

```
Score  Count
8.80     1  ⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛
8.70     1  ⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛
8.55     1  ⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛
8.45     1  ⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛
8.40     1  ⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛
7.75     2  ⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛⬛
```

---

## Issues Found and Fixed

| Issue | Location | Before | After | Severity |
|-------|----------|--------|-------|----------|
| hook_strength weight | quality_gate.py:62 | 0.25 | 0.20 | 🟡 MEDIUM |
| curiosity weight | quality_gate.py:69 | 0.15 | 0.10 | 🟡 MEDIUM |
| retention weight | quality_gate.py:76 | 0.20 | 0.15 | 🟡 MEDIUM |
| emotional_impact weight | quality_gate.py:83 | 0.15 | 0.10 | 🟡 MEDIUM |
| shareability weight | quality_gate.py:90 | 0.15 | 0.10 | 🟡 MEDIUM |
| purchase_intent weight | quality_gate.py:97 | (already correct) | — | 🟢 LOW |
| Hardcoded weights display | pipeline.py:382 | Hardcoded list | Dynamic from config | 🟢 LOW |
| Windows encoding | quality_gate.py | Missing | Added reconfigure() | 🟢 LOW |

### Rubric Weight Mismatch Root Cause

The `DIMENSION_WEIGHTS` dict at the module level contained the correct values (summing to 1.00). However, the `score_with_llm()` function narrative prompt — which instructs the LLM on weighting — had different values for 6 of 9 dimensions. This meant:

- **Before fix:** The LLM was told to weight dimensions differently than the code used for the final calculation. This created a systematic scoring offset where the LLM's scoring rubric didn't match the actual weighted score.
- **After fix:** Narrative weights in the LLM prompt now exactly match the `DIMENSION_WEIGHTS` dict. The LLM scores against the same rubric the code uses.

---

## Recommendations

### Short-term
1. ✅ Rubric weights corrected — monitor next 10 pipeline runs for score stability
2. ✅ Windows encoding fixed — no further action needed
3. ✅ Pipeline weight display dynamic — no further action needed

### Medium-term
1. Add separate scoring for short-form vs long-form content
2. Implement dimension-level trend tracking (is hook_strength improving over time?)
3. Add domain-specific scoring (health content vs business content may need different rubrics)

### Long-term
1. Add A/B scoring — score same content against different audience personas
2. Implement adaptive thresholds (8.0 may be too strict for some topics, too lenient for others)
