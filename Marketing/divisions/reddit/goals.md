# Reddit Division — Goals

> **Purpose:** Define objectives, KPIs, and success criteria for the Reddit Division.
> **Owner:** Marketing Architecture

---

## Objectives

| # | Objective | Success Criteria | Priority |
|---|-----------|-----------------|----------|
| 1 | Reliable brief enrichment | `build_reddit_content_brief()` produces valid brief for every valid PlatformDecision | P0 |
| 2 | Correct subreddit targeting | Subreddit suggestions match content type and topic (no irrelevant suggestions) | P1 |
| 3 | Constraint compliance | All enriched briefs pass `check_constraints()` validation before handing off to Content-Agent | P1 |
| 4 | Timely pipeline completion | `run_pipeline()` completes within 15 seconds for standard inputs | P2 |
| 5 | Community-aware strategy | Engagement strategies are Reddit-culture appropriate (not generic social media advice) | P1 |
| 6 | Graceful degradation | Division reports clear errors when PDE or platform_rules are unavailable — never crashes silently | P0 |
| 7 | Audit traceability | Every enriched brief includes source PlatformDecision ID and creation timestamp | P0 |

## Key Performance Indicators

| KPI | Target | Measurement |
|-----|--------|-------------|
| Brief validation rate | 100% | All produced briefs pass schema validation |
| Pipeline success rate | >95% | `run_pipeline()` returns 0 |
| Constraint pass rate | 100% | All enriched briefs pass Reddit platform constraints |
| Error message clarity | Clear error on every failure mode | Manual review of error output |
| Processing time | <15s for standard inputs | Wall-clock measurement |

## Success Criteria

### MVP (Phase 6 completion)

- [x] Agent exists at `Marketing/divisions/reddit/agent.py`
- [x] `build_reddit_content_brief()` produces a valid `reddit_content_brief.json`
- [x] `run_pipeline()` orchestrates PDE → enrichment → validation
- [x] Subreddit suggestions are content-type-aware
- [x] Community guidelines are documented in-brief
- [x] Engagement strategies are content-type-specific
- [x] PDE decision import works (Marketing/__init__.py exists)
- [x] Constraint validation integrates with `Scripts.platform_rules`
- [x] CLI supports `--research`, `--product-brief`, `--platform-decision`, `--output-dir`

### Phase 7 (current)

- [ ] All 5 mandatory agent docs exist (role.md, goals.md, memory.md, tools.md, workflows.md)
- [ ] Division registered in Agents/AGENTS.md
- [ ] Division registered in Stack/Installed-Agents.md
- [ ] Division registered in Dashboard/active-agents.md
- [ ] Contract compliance confirmed against CONTRACT-AUDIT.md
