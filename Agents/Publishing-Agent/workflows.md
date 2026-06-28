# 🔄 Publishing Agent — Workflows

> **Purpose:** Standard operating workflows for the Publishing Agent.
> **Owner:** Infrastructure-Agent

---

## Workflow 1: Execute Publishing Cycle

**Trigger:** `--action cycle --cycle <N> --day <N>` via CLI or Orchestrator pipeline step.

**Steps:**
1. Load cycle configuration from `modules/cycle_manager.py`
2. Resolve day directory: `Queue/DAY-<N>-<date>/`
3. For each platform in the cycle:
   a. Check if bundle exists: `bundles/platform-bundle-<platform>.json`
   b. If missing → log "skipped" (bundle not found)
   c. Check dedup: `is_already_posted(day, bundle_file, platform)`
   d. If duplicate → log "skipped_dedup"
   e. Check circuit breaker for platform
   f. If open → log "skipped" (circuit breaker open)
   g. Load bundle from disk
   h. Load media IDs for this platform from `media-ids.json`
   i. If media required but missing → log "skipped_no_media"
   j. Check if publisher is implemented
   k. If not → log "not_implemented"
   l. Dispatch to correct publisher
   m. Record success/failure in circuit breaker
   n. Log publish result to `state/publish-log.jsonl`
4. Write cycle completion to `state/cycles.jsonl`
5. Return list of publish results

## Workflow 2: Publish Single Bundle

**Trigger:** `--action publish --bundle <path> --media-ids <path>`

**Steps:**
1. Load bundle from specified path
2. Load media IDs from specified path
3. Determine platform from bundle
4. Check dedup
5. Check circuit breaker
6. Check media requirements
7. Dispatch to correct publisher
8. Log result
9. Return publish result

## Workflow 3: Check Publishing Status

**Trigger:** `--action status --day <N>`

**Steps:**
1. Load cycle completions from `state/cycles.jsonl`
2. Load publish results from `state/publish-log.jsonl`
3. Aggregate per-platform status
4. Display: cycles completed, posts published, posts failed, posts skipped
5. Display: circuit breaker states

## Workflow 4: Migrate from Legacy Scripts

**Trigger:** Manual migration task

**Steps:**
1. Identify all platforms using temp-script pattern in `Businesses/Digital-Products-Business/Scripts/posting/`
2. For each platform:
   a. Extract posting logic
   b. Implement as a standalone publisher module
   c. Test with dry-run
   d. Register in dispatcher
3. Run publishing entirely through Publishing Agent for 7 days
4. Archive `Businesses/Digital-Products-Business/Scripts/posting/` scripts

## Workflow 5: Browser Auth Refresh

**Trigger:** Browser publisher returns auth error consistently

**Steps:**
1. Identify failing platform
2. Clear `state/browser_state/<platform>_auth.json`
3. Launch interactive browser for re-authentication
4. Save new auth state
5. Test with dry-run publish
6. Log auth refresh in memory
