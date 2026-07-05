# Deliverable 19 — Risk Assessment

> **Purpose:** Comprehensive risk assessment of the migration, with mitigation strategies.
> **Deliverable:** 19 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Risk Summary

| Risk ID | Category | Risk | Severity | Likelihood | RPN | Phase |
|---------|----------|------|----------|------------|-----|-------|
| R01 | Security | Hardcoded API key exposed | Critical | Medium | 16 | P0 |
| R02 | Revenue | Gumroad API integration fails | High | Medium | 12 | P2 |
| R03 | Operations | Pipeline breakage during consolidation | High | Low | 6 | P2 |
| R04 | Operations | Script path references break | Medium | Medium | 9 | P1 |
| R05 | Data | Content pool merge produces duplicates | Medium | Medium | 6 | P2 |
| R06 | Data | Queue rename loses task history | Low | Low | 2 | P2 |
| R07 | Security | Fabricated social proof on landing page | Medium | High | 12 | P0 |
| R08 | Architecture | Phantom docs cause developer confusion | Low | High | 6 | P0 |
| R09 | Integration | WoopSocial publishing breaks | High | Low | 6 | P2 |
| R10 | People | Migration scope exceeds capacity | Medium | Medium | 9 | All |

**RPN = Severity × Likelihood (1-4 scale)**

---

## R01: Hardcoded API Key Exposed

| Field | Value |
|-------|-------|
| **Severity** | Critical (4) |
| **Likelihood** | Medium (3) |
| **RPN** | 16 |
| **Risk** | Resend API key `re_CiLNADJu_4UJNS8UG2hBnLxJrWVFcLCxP` is hardcoded in `Deploy/capture-email.js` (deployed to public Netlify function) |
| **Impact** | Anyone can use the key to send emails via Resend, potentially: spam campaigns, phishing, reputational damage, account suspension, billing charges |
| **Mitigation** | Immediate: Move key to environment variable. Rotate the key in Resend dashboard. Verify no unauthorized usage. Long-term: Enforce no-hardcoded-keys policy with automated scanning |
| **Trigger** | Key exposed in public GitHub repo AND deployed to public URL |
| **Contingency** | If key is abused: Revoke immediately in Resend dashboard. Audit sent logs for abuse. Contact Resend support |

---

## R02: Gumroad API Integration Failure

| Field | Value |
|-------|-------|
| **Severity** | High (3) |
| **Likelihood** | Medium (3) |
| **RPN** | 12 |
| **Risk** | Gumroad API integration may fail due to: API changes, authentication issues, rate limiting, or business logic errors |
| **Impact** | Sales pipeline blocked. No automated revenue tracking. Manual sales processing |
| **Mitigation** | Start with read-only API calls (list products, get sales). Implement comprehensive error handling. Add retry logic. Test in sandbox first. Have manual fallback process |
| **Trigger** | API returns auth error or unexpected response format |
| **Contingency** | Manual sales processing via Gumroad dashboard until API issues resolved. Log all API failures for debugging |

---

## R03: Pipeline Breakage During Consolidation

| Field | Value |
|-------|-------|
| **Severity** | High (3) |
| **Likelihood** | Low (2) |
| **RPN** | 6 |
| **Risk** | Merging content_package/ and content_pipeline/ into Content-Factory could break imports or pipeline execution |
| **Impact** | Content production stops. Quality gate fails. Publishing pipeline disrupted |
| **Mitigation** | Each consolidation step: 1. Run pipeline end-to-end test BEFORE changes 2. Move code 3. Update imports 4. Run pipeline test again 5. Only then commit. Use git branches for consolidation work |
| **Trigger** | Import error after code move |
| **Contingency** | `git revert` consolidation commit. Pipeline is verified — protect its integrity above all else |

---

## R04: Script Path References Break

| Field | Value |
|-------|-------|
| **Severity** | Medium (2) |
| **Likelihood** | Medium (3) |
| **RPN** | 9 |
| **Risk** | Moving root-level scripts to Operations/Scripts/ will break any hardcoded path references in crons, automation scripts, or other imports |
| **Impact** | Daily automations fail silently or with errors |
| **Mitigation** | Before move: `grep -r` for all script references. After move: update all references. Test each automation after move |
| **Trigger** | Cron job fails with "file not found" |
| **Contingency** | `git mv` back to root. Fix references. Re-move |

---

## R05: Content Pool Merge Produces Duplicates

| Field | Value |
|-------|-------|
| **Severity** | Medium (2) |
| **Likelihood** | Medium (3) |
| **RPN** | 6 |
| **Risk** | Merging two content pools may produce duplicate content items if IDs are not unique |
| **Impact** | Duplicate posts on social platforms, wasted rendering, confused scheduling |
| **Mitigation** | Deduplicate by content hash before merge. Keep newest version of each unique item. Log all duplicates found during merge |
| **Trigger** | Same content appears in both pools with different IDs |
| **Contingency** | Run dedup script on merged pool. Delete older duplicates. Both source pools exist in git history for recovery |

---

## R06: Queue Rename Loses Task History

| Field | Value |
|-------|-------|
| **Severity** | Low (1) |
| **Likelihood** | Low (2) |
| **RPN** | 2 |
| **Risk** | Renaming queue directories could lose task history if references are not updated |
| **Impact** | Lost historical tracking of past content production |
| **Mitigation** | `git mv` preserves file history. Rename one directory at a time. Keep a mapping of old→new names |
| **Trigger** | Automation references old queue name |
| **Contingency** | Symbolic link from old name to new name (temporary). Update automation scripts |

---

## R07: Fabricated Social Proof on Landing Page

| Field | Value |
|-------|-------|
| **Severity** | Medium (3) |
| **Likelihood** | High (4) |
| **RPN** | 12 |
| **Risk** | Landing page at `blueprintstudios.site` claims "1,200+ guides downloaded this month" — zero actual downloads |
| **Impact** | Legal: False advertising. Reputation: If discovered, destroys trust. Customer: Sets false expectations |
| **Mitigation** | Remove fabricated number. Replace with: "Join the first 100 readers" or remove social proof entirely until there is real proof |
| **Trigger** | First real customer downloads guide and discovers the lie |
| **Contingency** | Immediate: Edit index.html to remove false claims. Long-term: Add real testimonial system after first 10 sales |

---

## R08: Phantom Docs Cause Developer Confusion

| Field | Value |
|-------|-------|
| **Severity** | Low (2) |
| **Likelihood** | High (4) |
| **RPN** | 8 |
| **Risk** | Creative/README.md and ARCHITECTURE.md reference pipeline.py and bridge.py that don't exist |
| **Impact** | Time wasted looking for files that don't exist. Assumption that pipeline is broken |
| **Mitigation** | Remove phantom file references from docs (P0 in migration plan) |
| **Trigger** | New developer reads Creative docs and tries to import Creative.pipeline |
| **Contingency** | Clear, commented-out section in docs noting the files were intentionally not implemented |

---

## R09: WoopSocial Publishing Breaks

| Field | Value |
|-------|-------|
| **Severity** | High (3) |
| **Likelihood** | Low (2) |
| **RPN** | 6 |
| **Risk** | MCP server changes or API updates could break WoopSocial publishing |
| **Impact** | Publishing pipeline blocked. Content queued but not posted |
| **Mitigation** | Monitor MCP health checks. Have Playwright as fallback for critical platforms. Log all publishing attempts |
| **Trigger** | WoopSocial API returns errors during publishing |
| **Contingency** | Switch to Playwright-based publishing for critical posts. Report WoopSocial issue. Use manual posting as last resort |

---

## R10: Migration Scope Exceeds Capacity

| Field | Value |
|-------|-------|
| **Severity** | Medium (3) |
| **Likelihood** | Medium (3) |
| **RPN** | 9 |
| **Risk** | The full migration plan is extensive (all 20 deliverables + actual file moves + code consolidation). Attempting too much at once increases error risk |
| **Impact** | Half-done migration, broken references, frustrated operator |
| **Mitigation** | Follow the phased approach strictly. Don't start Phase 2 until Phase 0 is verified complete. Each phase has a clear stop/go decision |
| **Trigger** | Multiple phases in progress simultaneously |
| **Contingency** | If migration stalls: Revert to last stable state. Document what was completed. Resume from that point |

---

## Risk Mitigation Priority

| Priority | Risk ID | Risk | Action | Owner |
|----------|---------|------|--------|-------|
| P0 | R01 | Hardcoded API key | Rotate key + move to env var | Operations |
| P0 | R07 | Fabricated social proof | Remove false claims | Marketing |
| P0 | R08 | Phantom docs | Remove misleading refs | Creative |
| P1 | R04 | Script path breakage | Audit references before move | Operations |
| P1 | R10 | Migration scope | Follow phased plan strictly | Architecture |
| P1 | R02 | Gumroad API failure | Read-only first, error handling | Sales |
| P2 | R03 | Pipeline breakage | Test before/after each change | Production |
| P2 | R05 | Pool duplicates | Dedup by hash before merge | Production |
| P3 | R06 | Queue history lost | `git mv` preserves history | Operations |
| P3 | R09 | WoopSocial breaks | Health monitoring + Playwright fallback | Publishing |
