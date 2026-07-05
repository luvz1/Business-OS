# Deliverable 20 — Phase 2 Implementation Plan

> **Purpose:** Prioritized implementation plan for post-restructure build, organized by department.
> **Deliverable:** 20 of 20 — Phase 1 Restructure
> **Date:** 2026-07-04

---

## Phase 2 Principles

1. **Revenue-first** — Sales and Publishing produce revenue, build them first
2. **Pipeline integrity** — Content-Factory pipeline is the engine, protect it
3. **JSON handoffs** — Every department MUST produce structured JSON outputs
4. **CEO gate** — Every major decision requires approved_strategy.json
5. **No new empty scaffolds** — Create directories only when you have content for them

---

## Phase 2 Sprint Plan

### Sprint 1: Revenue Pipeline (Week 1-2)

**Goal:** First revenue. Get Gumroad API working, process first sale, track revenue.

| Task | Department | Estimated Effort | Dependencies |
|------|-----------|-----------------|-------------|
| Implement Gumroad API integration | Sales | 2 days | Gumroad API key |
| Create sales_report.json output | Sales | 1 day | Gumroad API working |
| Create publish_result.json output | Publishing | 1 day | WoopSocial integration |
| Connect Publishing → Sales handoff | Cross | 1 day | Both JSON outputs |
| Fix Resend API key (env var) | Operations | 4 hours | Netlify deploy access |
| Remove fabricated social proof | Marketing | 1 hour | Edit index.html |

**Sprint 1 success criteria:**
- ✅ Gumroad API can read products and sales
- ✅ sales_report.json generates on demand
- ✅ First potential sale can be tracked
- ✅ Resend API key no longer hardcoded
- ✅ Landing page has honest copy

---

### Sprint 2: Architecture Migration (Week 3-4)

**Goal:** Execute the file relocation plan. Move files to correct departments.

| Task | Department | Estimated Effort | Risk |
|------|-----------|-----------------|------|
| Delete nested duplicate + screenshots | Maintenance | 1 hour | None |
| Move root scripts → Operations | Operations | 1 day | Path references (R04) |
| Move Revenue/ → Sales/ | Sales | 2 hours | Cross-reference updates |
| Move Offer/ → Sales/ | Sales | 2 hours | Cross-reference updates |
| Move Queue/ → Operations/ | Operations | 2 hours | Automation references |
| Move Intelligence/ → Research/ | Research | 1 hour | None |
| Move Deploy/ → Operations/ | Operations | 4 hours | Netlify paths |
| Create Strategy/ directory | Strategy | 1 hour | None — new dept |
| Create Design/ directory | Design | 1 hour | None — new dept |
| Create Customer/ directory | Customer | 1 hour | None — new dept |
| Create Maintenance/ directory | Maintenance | 1 hour | None — new dept |
| Move brand_style.json → Design/ | Design | 30 min | None |
| Fix phantom refs in Creative docs | Creative | 30 min | None |

**Sprint 2 success criteria:**
- ✅ All 114+ files moved to correct departments
- ✅ All 4 missing department directories created
- ✅ All cross-references updated
- ✅ No broken paths in automation scripts
- ✅ Phantom file references removed from Creative docs

---

### Sprint 3: Codebase Consolidation (Week 5-6)

**Goal:** Merge 3 content codebases into 1. Unified Content-Factory.

| Task | Department | Estimated Effort | Risk |
|------|-----------|-----------------|------|
| Archive content_pipeline/ | Production | 4 hours | Pipeline import refs |
| Merge content_package/generators/ | Production | 2 days | Generator import paths |
| Merge content_package/publisher.py | Production | 4 hours | Publisher integration |
| Merge content_package/renderer.py | Production | 1 day | Render pipeline |
| Merge content pools (deduplicate) | Production | 1 day | Data integrity |
| Standardize queue naming | Operations | 1 day | Automation scripts |
| Consolidate schemas | Production | 4 hours | Type unification |
| Run end-to-end pipeline test | Production | 2 hours | All the above |

**Sprint 3 success criteria:**
- ✅ content_pipeline/ archived (schema.py merged)
- ✅ content_package/ merged into Content-Factory
- ✅ Single unified content pool in Production/Content-Factory/pool/
- ✅ Queue naming standardized to `day-NNN-YYYY-MM-DD`
- ✅ Pipeline quality gate still passes (≥8.0)
- ✅ End-to-end test passes

---

### Sprint 4: Department Agents (Week 7-8)

**Goal:** Populate missing agents. Implement agent code for empty/partial agents.

| Task | Department | Estimated Effort | Priority |
|------|-----------|-----------------|----------|
| Populate CEO-Agent (approval workflow) | CEO | 2 days | High |
| Create Design Agent | Design | 2 days | High |
| Populate Sales-Agent (Gumroad integration code) | Sales | 2 days | Critical |
| Populate Analytics-Agent | Analytics | 2 days | Medium |
| Populate Research-Agent (sub-agent orchestrator) | Research | 3 days | Medium |
| Populate Support-Agent | Customer | 2 days | Low |
| Create Maintenance Agent | Maintenance | 1 day | Low |
| Enhance 12 partial agents (memory.md → full) | All | 6 days (0.5d each) | Medium |

**Sprint 4 success criteria:**
- ✅ CEO-Agent has approval workflow
- ✅ Design Agent exists with brand awareness
- ✅ Sales-Agent connects to Gumroad API
- ✅ Analytics-Agent generates KPI dashboards
- ✅ All 12 partial agents have complete configs

---

### Sprint 5: JSON Reports (Week 9-10)

**Goal:** Implement structured JSON handoffs between departments.

| Task | From → To | Estimated Effort |
|------|-----------|-----------------|
| research_package.json | Research → Strategy | 2 days |
| strategy_decision.json | Strategy → CEO | 1 day |
| approved_strategy.json | CEO → All | 1 day |
| campaign_brief.json | Marketing → Creative | 1 day |
| creative_assets.json | Creative → Production | 1 day |
| production_output.json | Production → Publishing | 2 days |
| publish_result.json | Publishing → Sales | 1 day |
| sales_report.json | Sales → Customer | 1 day |
| feedback.json | Customer → Analytics | 1 day |
| analytics_report.json | Analytics → Reporting | 2 days |
| executive_report.json | Reporting → CEO | 1 day |
| execution_log.json | Operations → All | 1 day |
| queue_status.json | Operations → All | 1 day |
| maintenance_report.json | Maintenance → Operations | 1 day |

**Sprint 5 success criteria:**
- ✅ 14 JSON schemas implemented (all except those already existing)
- ✅ Each department produces its JSON output on demand
- ✅ JSON handoffs validated on both send and receive sides
- ✅ Schema versioning enforced

---

### Sprint 6: Reports & Dashboards (Week 11-12)

**Goal:** Performance measurement infrastructure.

| Task | Department | Estimated Effort |
|------|-----------|-----------------|
| Fix GSC authentication | Analytics | 1 day |
| Build KPI dashboard | Analytics | 2 days |
| Implement analytics_report.json pipeline | Analytics | 2 days |
| Build executive dashboard | Reporting | 2 days |
| Configure automated report generation | Reporting | 1 day |
| Set up performance alerts | Analytics | 1 day |
| Standardize report format | Reporting | 1 day |

**Sprint 6 success criteria:**
- ✅ GSC working (no 401 error)
- ✅ Active KPI dashboard with real data
- ✅ Automated daily report generation
- ✅ Performance alerts configured for revenue drops

---

### Sprint 7: Customer & Retention (Week 13-14)

**Goal:** Customer-facing infrastructure for post-sale experience.

| Task | Department | Estimated Effort |
|------|-----------|-----------------|
| Activate email nurture sequences | Customer | 1 day |
| Create customer onboarding flow | Customer | 2 days |
| Implement feedback.json collection | Customer | 1 day |
| Build support ticket system | Customer | 2 days |
| Set up community management | Customer | 1 day |

**Sprint 7 success criteria:**
- ✅ First customer receives automated onboarding email
- ✅ Support workflow documented and ready
- ✅ feedback.json output configured

---

## Phase 2 Complete Definition

**Phase 2 is COMPLETE when:**

| Criterion | Verification Method |
|-----------|-------------------|
| ✓ Gumroad API integrated and producing sales data | API test |
| ✓ Sales live (first real customer purchase) | Gumroad dashboard |
| ✓ All 114+ files moved to correct departments | `git status` clean |
| ✓ content_package + content_pipeline merged into Content-Factory | Pipeline test passes |
| ✓ 14 JSON handoff schemas implemented | Schema validation test |
| ✓ CEO-Agent has functioning approval workflow | End-to-end test |
| ✓ 2 missing agent directories created (Design, Maintenance) | Directory exists |
| ✓ Analytics dashboards populated with real data | Dashboard visible |
| ✓ GSC authentication fixed | GSC test query works |
| ✓ Resend API key not hardcoded | Code review |
| ✓ Landing page has honest marketing copy | Content review |
| ✓ Queue naming standardized | All dirs follow pattern |
| ✓ Phantom Creative docs fixed | Documentation review |

---

## Phase 2 Resource Estimates

| Sprint | Focus | Estimated Hours | Total Days |
|--------|-------|-----------------|------------|
| Sprint 1 | Revenue Pipeline | 24 | 3 |
| Sprint 2 | Architecture Migration | 16 | 2 |
| Sprint 3 | Codebase Consolidation | 40 | 5 |
| Sprint 4 | Department Agents | 80 | 10 |
| Sprint 5 | JSON Reports | 80 | 10 |
| Sprint 6 | Reports & Dashboards | 40 | 5 |
| Sprint 7 | Customer & Retention | 40 | 5 |
| **Total** | **Phase 2** | **320** | **40** |

---

## Dependencies and Blockers

| Task | Blocked By | Estimated Unblock |
|------|-----------|-------------------|
| Gumroad API integration | Gumroad API key from user | Immediate |
| GSC fix | OAuth re-authentication | Requires Google account access |
| Resend key env var | Netlify deploy access | Immediate (if user provides) |
| Nested duplicate deletion | User confirmation | Immediate |
| Screenshot deletion | User review of files | Immediate |
| Remove social proof | User approval of new copy | Immediate |

---

## Phase 2 Go/No-Go Decision

**Phase 1 is COMPLETE. Proceed to Phase 2?**

| Phase 1 Completion Verification | Status |
|--------------------------------|--------|
| 20 architecture deliverables written | ✅ All 20 complete |
| Every department defined | ✅ 15/15 |
| Every agent mapped | ✅ 27/27 |
| Every pipeline documented | ✅ 3 pipelines + unified target |
| Every communication path defined | ✅ 8 JSON schemas |
| Every missing piece identified | ✅ Agents, depts, reports, queues, APIs, docs |
| Migration plan exists | ✅ Phased, with rollback |
| Risk assessment exists | ✅ 10 risks assessed |

**Ready for Phase 2 start.** User approval required to begin Sprint 1.
