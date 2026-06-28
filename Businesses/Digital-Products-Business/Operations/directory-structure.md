# Digital Products Business — Complete Target Directory Structure

> **Purpose:** Reference document showing the full directory tree of the Digital Products Business.
> **Owner:** Orchestrator-Agent
> **Status:** 🟢 Complete

## Legend

| Icon | Meaning |
|------|---------|
| 📁 | Directory |
| 📄 | File |
| ⚡ | Created during restructuring (Phase 1-11) |
| 🔷 | Pre-existing (not created during restructuring) |

## Target Directory Tree

```
Businesses/Digital-Products-Business/
│
├── 📁 Analytics/                           ⚡ Phase 8
│   ├── 📄 overview.md                      ⚡ Analytics systems map, 4 systems, all broken
│   ├── 📄 ownership-matrix.md              ⚡ Agent-to-analytics mapping, blockers
│   ├── 📁 GSC/
│   │   └── 📄 integration.md               ⚡ 401 error, property not linked
│   ├── 📁 Gumroad/
│   │   └── 📄 integration.md               ⚡ API key not provisioned
│   └── 📁 Social/
│       └── 📄 integration.md               ⚡ OAuth not completed
│
├── 📁 Content/                             ⚡ Phase 6
│   ├── 📄 overview.md                      ⚡ Pipeline broken (engine.py disabled)
│   ├── 📁 Pipeline/
│   │   ├── 📄 pipeline-config.md           ⚡ Replacement MCP-based architecture
│   │   └── 📁 Scripts/
│   │       └── 📄 generate-content.py      ⚡ Python scaffold
│   ├── 📁 Queue/
│   │   └── 📄 queue-overview.md            ⚡ 4-stage queue, JSON schema
│   └── 📁 Templates/
│       ├── 📄 carousel-slide.md            ⚡ 5-10 slide structure
│       ├── 📄 long-form-article.md         ⚡ 1500-3000 word article
│       ├── 📄 short-form-tips.md           ⚡ Short-form content template
│       ├── 📄 story-content.md             ⚡ 3-story daily mix
│       └── 📄 video-script.md              ⚡ 15-60s reel script
│
├── 📁 Finance/                             ⚡ Phase 1
│   └── 📄 overview.md                      ⚡ Unit economics, $17.10 net per sale
│
├── 📁 Intelligence/                        ⚡ Phase 1
│   └── 📄 overview.md                      ⚡ Market intel hub, daily workflow
│
├── 📁 Marketing/                           ⚡ Phase 2 (Platform Isolation)
│   ├── 📄 overview.md                      ⚡ 7-platform channel map
│   ├── 📁 Bluesky/
│   │   └── 📄 strategy.md                  ⚡ 3-5 posts/day, threads
│   ├── 📁 Instagram/
│   │   └── 📄 strategy.md                  ⚡ 4 types, visual style guide
│   ├── 📁 Medium/
│   │   └── 📄 strategy.md                  ⚡ 2 articles/week, 1500-3000 words
│   ├── 📁 Pinterest/
│   │   └── 📄 strategy.md                  ⚡ 4 boards, 3-5 pins/day
│   ├── 📁 Quora/
│   │   └── 📄 strategy.md                  ⚡ 2-3 answers/week
│   ├── 📁 Reddit/
│   │   └── 📄 strategy.md                  ⚡ 5 subreddits, 90/10 value ratio
│   └── 📁 TikTok/
│       └── 📄 strategy.md                  ⚡ 4 pillars, 4 posts/day
│
├── 📁 Memory/                              ⚡ Phase 1
│   ├── 📄 overview.md                      ⚡ Memory structure
│   ├── 📄 state.md                         ⚡ 8-domain state, 8 blockers
│   └── 📄 decisions.md                     ⚡ 3 ADRs
│
├── 📁 Operations/                          ⚡ Phase 1 + 10
│   ├── 📄 overview.md                      ⚡ 6 operational domains
│   ├── 📄 drill-down.md                    ⚡ Quick-reference operations detail
│   ├── 📄 directory-structure.md           ⚡ This file
│   └── 📄 orchestration-config.md          ⚡ Master orchestrator config
│
├── 📁 Products/                            ⚡ Phase 1
│   ├── 📄 overview.md                      ⚡ Product inventory
│   └── 📄 calm-mind-blueprint.md           ⚡ Launch config: $19, Gumroad
│
├── 📁 Publishing/                          ⚡ Phase 7
│   ├── 📄 overview.md                      ⚡ Pipeline definition
│   ├── 📄 ownership-matrix.md              ⚡ Agent-to-platform mapping
│   ├── 📄 publishing-workflow.md           ⚡ Pre-flight, publish, verify
│   ├── 📁 Logs/
│   │   └── 📄 publishing-log.md            ⚡ Empty log
│   ├── 📁 Playwright/
│   │   └── 📄 scripts-index.md             ⚡ 5 untested scripts
│   ├── 📁 Schedule/
│   │   └── 📄 daily-post-schedule.md       ⚡ 10-slot daily schedule
│   └── 📁 WoopSocial/
│       ├── 📄 accounts.md                  ⚡ 3-account registry
│       └── 📄 post-template.md             ⚡ JSON template
│
├── 📁 Reports/                             🔷 Renamed to PascalCase
│   ├── 📄 overview.md                      🔷 Reports overview
│   ├── 📄 email-report-*.html              🔷 Daily email reports
│   └── 📄 report-*.md                      🔷 Historical reports
│
├── 📁 Research/                            ⚡ Phase 5, renamed to PascalCase
│   ├── 📄 overview.md                      ⚡ Research hub, 5 sub-areas
│   ├── 📄 platform-rules.md                🔷 Platform compliance rules
│   ├── 📁 Buyer-Personas/
│   │   └── 📄 overview.md                  ⚡ 2 personas: Stressed Professional, Seeker
│   ├── 📁 Competitors/
│   │   └── 📄 overview.md                  ⚡ 5 competitor files
│   ├── 📁 Evidence-Store/
│   │   └── 📄 overview.md                  ⚡ 5 evidence types, JSON DB
│   ├── 📁 Keywords/
│   │   └── 📄 overview.md                  ⚡ 6 tracked keywords
│   └── 📁 Trends/
│       └── 📄 overview.md                  ⚡ 5 trend categories
│
├── 📁 Revenue/                             ⚡ Phase 9
│   ├── 📄 overview.md                      ⚡ $0 state, $3K target
│   ├── 📁 Attribution/
│   │   ├── 📄 attribution-model.md         ⚡ Last-click model, 10 metrics
│   │   └── 📄 gumroad-integration-plan.md  ⚡ 4-step plan, 3 blockers
│   ├── 📁 Forecasts/
│   │   └── 📄 forecast-scenarios.md        ⚡ 3 scenarios with trigger points
│   └── 📁 Reports/
│       └── 📄 forecast-compare.json        ⚡ Structured projections
│
├── 📁 Sales/                               ⚡ Phase 1
│   └── 📄 overview.md                      ⚡ $0 revenue, 3 channels
│
├── 📁 Skills/                              ⚡ Phase 1
│   └── 📄 overview.md                      ⚡ 13 skills, 3 gaps
│
├── 📁 SOPs/                                ⚡ Phase 1
│   └── 📄 overview.md                      ⚡ 5 SOP placeholders
│
├── 📁 Support/                             ⚡ Phase 1
│   └── 📄 overview.md                      ⚡ 3 channels, SLA targets
│
├── 📄 overview.md                          🔷 Business model summary
├── 📄 business-model.md                    🔷 Revenue model
├── 📄 acquisition.md                       🔷 Customer acquisition
├── 📄 monetization.md                      🔷 Revenue generation
├── 📄 content-engine.md                    🔷 Content strategy
├── 📄 metrics.md                           🔷 Business KPIs
├── 📄 infrastructure.md                    🔷 Tools and platforms
├── 📄 automations.md                       🔷 Automated processes
├── 📄 workflows.md                         🔷 Standard procedures
├── 📄 scaling.md                           🔷 Growth plan
├── 📄 architecture-ownership-audit.md      🔷 Pre-existing audit
├── 📄 production-readiness-audit.md        🔷 Pre-existing audit
├── 📄 performance-review.json              🔷 Pre-existing review
├── 📄 revenue-system-verification.md       🔷 Pre-existing verification
├── 📄 *pre-existing automation scripts*    🔷 3 untested Python scripts
└── 📁 sessions/                            🔷 Playwright browser profiles
```

## Directory Count Summary

| Category | Count |
|----------|-------|
| Top-level business directories (restructured) | 17 |
| Marketing subdirectories | 7 |
| Research subdirectories | 5 |
| Content subdirectories | 3 |
| Revenue subdirectories | 3 |
| Analytics subdirectories | 3 |
| Publishing subdirectories | 4 |
| Total structured directories | 42 |
| Total markdown/JSON/Python files created during restructuring | 57 |
