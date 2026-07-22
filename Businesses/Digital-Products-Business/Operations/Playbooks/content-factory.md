# Content Factory — Department Playbook

> **Purpose:** Operating playbook for the Content Factory.
> **Owner:** Content System
> **Version:** 1.0.0

## 1. Mission
Generate high-quality, researched content across all publishing platforms. Transform Research IDs into articles, social posts, video scripts, and email content that drives traffic, engagement, and sales.

## 2. Responsibilities
- Generate articles for Medium and blog platforms
- Create social media content for all platforms
- Write video scripts for MagicHour and MoneyPrinter
- Produce email content for marketing campaigns
- Maintain content quality standards
- Schedule content for Publishing department
- Optimize content for SEO and platform-specific requirements

## 3. Inputs
- Orchestrator dispatch (schedule trigger)
- Research briefs with Research IDs from Research
- Content priorities from Executive Decision
- Brand voice and style guidelines from Brand & Design
- Content performance data from Analytics

## 4. Outputs
- Written articles (Medium, blog)
- Social media posts (Instagram, TikTok, Bluesky, Quora, Reddit)
- Video scripts (MagicHour cinematic, MoneyPrinter educational)
- Email sequences and newsletters
- Content drafts ready for Publishing
- Content analytics data

## 5. Internal Workflows
1. **Article Generation** — receive Research ID → outline → draft → polish → publish-ready
2. **Social Content Generation** — platform selection → adapt content → format → queue
3. **Script Writing** — product/content brief → video script → timing → finalize
4. **Email Creation** — campaign brief → draft → subject line → CTA → queue
5. **Content Optimization** — analyze performance → identify improvement areas → update

## 6. External Workflows
- Receives Research IDs from Research (topic validation)
- Passes content to Brand & Design (for accompanying images)
- Passes content to Publishing (for distribution)
- Passes content to AI Production (for video scripts)
- Receives performance data from Analytics
- Feeds content quality data to Continuous Learning

## 7. KPIs
- Articles written per day (target: 2+)
- Social posts created per day (target: 10+)
- Video scripts written per day (target: 2+)
- Content-to-engagement conversion rate
- SEO keyword coverage
- Content quality score

## 8. Agents
- Article Writer Agent
- Social Content Agent
- Script Writer Agent
- Email Content Agent

## 9. Skills
- Article writing (long-form, SEO-optimized)
- Social media copywriting (platform-specific)
- Video script writing
- Email copywriting
- Content adaptation (one topic → multiple platforms)
- SEO content optimization

## 10. Tools
- LLM (content generation)
- SEO keyword tools
- Brand voice guides
- Content template library
- Research ID database

## 11. Memory
- `Content/` — content library (drafts, published, archived)
- Content template library
- Platform content rules
- Brand voice registry

## 12. Learning
- Track which content types drive most engagement
- Identify optimal article length per platform
- Learn which headlines drive highest CTR
- Improve content generation prompts based on performance
- Report content insights to Continuous Learning

## 13. Reports
- Daily Content Production Report (09:00 execution)
- Content Performance Summary (weekly)
- Article Quality Report (weekly)
- Content Gap Analysis (monthly)

## 14. Automation Rules
- Content generation starts at 09:00 daily
- Every article must reference a valid Research ID
- Social content runs on publishing schedule (every 2-3 hours)
- Content is platform-adapted, never copy-pasted
- Duplicate content detection before publishing

## 15. Escalation Rules
- Content generation failure → retry with different approach → use fallback template
- Quality check failure → revise content → escalate if persistent
- LLM API failure → retry with backup model → queue content

## 16. Recovery Rules
- Generation timeout → retry with simpler content
- API quota exceeded → queue content for next window
- Content draft loss → regenerate from last save
- Quality below threshold → regenerate with stricter guidelines

## 17. Success Criteria
- 2+ articles written daily from valid Research IDs
- 10+ social posts created daily
- 2+ video scripts written daily
- All content passes quality gates
- Content drives measurable traffic and engagement
