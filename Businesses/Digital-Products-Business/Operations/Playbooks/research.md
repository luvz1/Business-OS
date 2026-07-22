# Research — Department Playbook

> **Purpose:** Operating playbook for the Research Department.
> **Owner:** Research System
> **Version:** 1.0.0

## 1. Mission
The Research Department is the Single Source of Truth for all business ideas. It discovers, scores, and prioritizes market opportunities across ALL niches. Nothing is created without a Research ID.

## 2. Responsibilities
- Discover market opportunities across 15+ niches
- Score and prioritize opportunities by revenue potential
- Generate Research IDs (RECH-YYYYMMDD-NNN) for every opportunity
- Monitor competitors and market trends
- Identify keyword gaps, SEO opportunities, and content gaps
- Feed opportunity reports to Executive Decision engine
- Maintain research pipeline and opportunity database

## 3. Inputs
- Orchestrator dispatch (schedule trigger)
- Research topics and priorities from Executive Decision
- Google trends, Reddit, Quora, YouTube, TikTok, Pinterest data
- Competitor intelligence feeds
- SEO keyword data
- Customer pain points from Customer Service

## 4. Outputs
- Research opportunity reports with scored opportunities
- Competitor alerts
- Market intelligence summaries
- Trend reports
- Research IDs for validated opportunities
- Opportunity pipeline status

## 5. Internal Workflows
1. **Daily Research Sweep** — scan all sources → identify opportunities → score → prioritize
2. **Competitor Monitoring** — track competitor products, content, ads, launches
3. **Trend Detection** — identify rising topics, keywords, and market shifts
4. **Opportunity Validation** — validate demand before creating Research ID

## 6. External Workflows
- Reports to Executive Decision (opportunities for selection)
- Passes Research IDs to Product Factory (for product creation)
- Passes Research IDs to Content Factory (for article topics)
- Supports Publishing with topic intelligence
- Feeds trend data to Continuous Learning

## 7. KPIs
- Opportunities discovered per day (target: 10+)
- Opportunity-to-product conversion rate (target: >20%)
- Research IDs generated (target: 5+ daily)
- Competitor alerts triggered (target: 3+ weekly)
- Trend detection accuracy

## 8. Agents
- Research Scheduler (orchestrates daily research cron)
- Agent pipeline (28 research agents)
- Competitive analysis agents
- Opportunity scoring agents

## 9. Skills
- Market research
- Competitor analysis
- Trend detection
- SEO keyword discovery
- Opportunity scoring
- Demand validation

## 10. Tools
- Google Trends
- Reddit API
- Quora API
- YouTube API
- TikTok API
- Pinterest API
- Amazon product data
- Gumroad market data
- Firecrawl (web scraping)
- Playwright (browser automation)

## 11. Memory
- `Research/` — research findings and evidence stores
- Opportunity database (scored opportunity records)
- Research ID registry

## 12. Learning
- Track which opportunity scores predicted successful products
- Improve scoring algorithm based on conversion data
- Identify research source quality (which sources produce best opportunities)
- Report patterns to Continuous Learning

## 13. Reports
- Daily Research Report (06:15 execution summary)
- Weekly Opportunity Pipeline Report
- Competitor Intelligence Report (weekly)
- Trend Detection Report (daily)
- Research Source Quality Report (monthly)

## 14. Automation Rules
- Research runs daily at 06:15
- Heavy AI research runs 00:00-04:00 (deeper analysis)
- Every opportunity must be scored before Research ID is issued
- No duplicate opportunities (check existing pipeline before creating)
- Competitor alerts are real-time (EventEngine triggers)

## 15. Escalation Rules
- Research source API failure → retry with backoff → skip source → log
- Scoring engine failure → manual score assignment → alert Orchestrator
- Pipeline queue overflow → oldest opportunities archived → alert

## 16. Recovery Rules
- API rate limits → backoff and retry at next available window
- Failed research sweep → retry entire sweep
- Data corruption → restore from last valid research state

## 17. Success Criteria
- 10+ new opportunities discovered daily
- Every opportunity has a valid Research ID
- Competitor alerts fire within 24 hours of competitor activity
- Research IDs are referenced by Product Factory and Content Factory
- Opportunity pipeline is never empty
