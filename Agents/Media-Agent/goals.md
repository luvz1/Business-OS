# Media Agent — Goals

> **Purpose:** Measurable objectives that define success for the Media Agent.
> **Owner:** Content Infrastructure

## Objectives

| # | Goal | Metric | Target |
|---|------|--------|--------|
| 1 | Generate media for every PlatformPackage that requires it | Coverage rate | 100% of packages with `media_required=true` |
| 2 | Correct dimensions per platform | Dimensions match spec | 100% — verified against size_specs.py |
| 3 | AI generation success rate | Generations succeed / total attempts | ≥ 90% |
| 4 | Fallback efficiency | Full AI → template → generic → skip chain exhausted before skip | 0 skips without log |
| 5 | Upload success rate | Successful WoopSocial uploads / total attempts | ≥ 95% |
| 6 | Cache hit rate | Cache hits / total media requests | ≥ 30% (improves with usage) |
| 7 | Pipeline latency | Time from plan → upload complete per day | ≤ 10 minutes |

## Key Results

- **KR-1:** Every PlatformBundle with `media_required=true` has an asset uploaded or a clear, documented reason for skipping.
- **KR-2:** Zero hard failures — the fallback chain absorbs all errors without crashing the pipeline.
- **KR-3:** Media dimensions are verified against the platform spec table before upload (width, height, aspect ratio, format).
- **KR-4:** Cached media is reused when the same content hash is encountered across days or platforms.
