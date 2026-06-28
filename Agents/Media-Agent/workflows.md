# Media Agent — Workflows

> **Purpose:** Standard operating procedures for the Media Agent.
> **Owner:** Content Infrastructure

## Workflow 1: Full Media Pipeline

**Trigger:** Content Agent completes MasterContent generation for a day.

**Steps:**

1. **PLAN** — `agent.py --action plan --master-content <path> --output <path>`
   - Read PlatformPackages from Content Agent output
   - Extract `media_requirements` and `media_prompt` from each bundle
   - Group by platform and asset type
   - Check media cache for existing assets
   - Write `media-plan.json`

2. **GENERATE** — `agent.py --action generate --media-plan <path> --output-dir <path>`
   - For each item in media plan:
     a. Check cache → if hit, skip generation
     b. Dispatch to primary AI model (Flux/Kling/Veo3)
     c. If primary fails → dispatch to fallback model
     d. If fallback fails → try templated design
     e. If template fails → use generic fallback
     f. Cache the result (or record skip)
   - Write `media-assets.json`

3. **UPLOAD** — `agent.py --action upload --media-dir <path> --output <path>`
   - For each generated asset:
     a. Create WoopSocial media upload session
     b. Upload file parts
     c. Complete upload session
     d. Record media ID
   - Write `media-ids.json`

## Workflow 2: Verify and Regenerate

**Trigger:** Manual — an operator detects a platform bundle was skipped.

**Steps:**
1. Check `fallback_manager` logs for the skip reason
2. If AI model was down: retry with `--model-override`
3. If prompt was bad: adjust and regenerate specific asset
4. Upload replacement asset
5. Update `media-ids.json`

## Workflow 3: Cache Cleanup

**Trigger:** Manual — cache exceeds threshold.

**Steps:**
1. Scan `Content/.media-cache/`
2. Identify stale entries (assets no longer referenced)
3. Remove stale cache entries
4. Report cleanup count
