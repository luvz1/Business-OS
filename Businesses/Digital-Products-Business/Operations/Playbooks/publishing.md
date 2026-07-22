# Publishing — Department Playbook

> **Purpose:** Operating playbook for the Publishing Department.
> **Owner:** Publishing System
> **Version:** 1.0.0

## 1. Mission
Distribute all content and videos to the correct platforms at the correct times. Route through WoopSocial, Buffer, and Playwright according to the publishing schedule.

## 2. Responsibilities
- Publish content to 8+ platforms on schedule
- Route content to correct publishing tool (WoopSocial/Buffer/Playwright)
- Manage authenticated sessions for all platforms
- Respect platform rate limits and content rules
- Monitor publishing success and failures
- Handle Gumroad integration for product links
- Maintain publishing calendar and content queue

## 3. Inputs
- Orchestrator dispatch (schedule trigger)
- Content ready-queue from Content Factory
- Videos from AI Production
- Images from Brand & Design
- Publishing calendar with scheduled slots
- Product links from Product Factory

## 4. Outputs
- Published content on all platforms
- Publishing reports (success/failure per platform)
- Distribution metrics for Analytics
- Engagement data for Continuous Learning
- Publishing queue status

## 5. Internal Workflows
1. **WoopSocial Publishing** → receive content → route to Instagram/TikTok/Pinterest → authenticate → publish → confirm
2. **Buffer Publishing** → receive content → route to YouTube/Bluesky → authenticate → schedule → confirm
3. **Playwright Publishing** → receive content → route to Medium/Quora/Reddit → login → verify → read community rules → adapt content → publish
4. **Publishing Calendar Management** → load schedule → check content readiness → assign slots → execute

## 6. External Workflows
- Receives content from Content Factory
- Receives videos from AI Production
- Receives images from Brand & Design
- Reports publishing status to Analytics
- Feeds engagement data to Continuous Learning

## 7. KPIs
- Posts published per day (target: 20+ across all platforms)
- Publishing success rate (target: >95%)
- Platform session uptime (target: 100%)
- On-schedule publishing rate (target: >90%)
- Playwright session reliability

## 8. Agents
- WoopSocial Publisher
- Buffer Publisher
- Playwright Publisher (Reddit, Quora, Medium)
- Publishing Calendar Manager

## 9. Skills
- Social media publishing (8+ platforms)
- Platform-specific content formatting
- Multi-account session management
- Rate limit compliance
- Community rule compliance (subreddits, Quora Spaces)
- LLM-powered content adaptation per community

## 10. Tools
- WoopSocial API (Instagram, TikTok, Pinterest)
- Buffer API (YouTube, Bluesky)
- Playwright (Medium, Quora, Reddit)
- LLM for content adaptation (Reddit/Quora)
- Publishing scheduler (`publishing_scheduler.py`)

## 11. Memory
- Platform session credentials (encrypted)
- Publishing calendar
- Post history (prevent duplicates)
- Platform account registry
- Content adaptation rules per community

## 12. Learning
- Track which posting times drive most engagement per platform
- Identify which content types perform best per platform
- Learn subreddit-specific content rules and preferences
- Monitor platform algorithm changes
- Report publishing insights to Continuous Learning

## 13. Reports
- Publishing Success Report (per batch)
- Daily Publishing Summary
- Platform Health Report (weekly)
- Engagement Performance Report (weekly)

## 14. Automation Rules
- Social batches at: 06:30, 11:00, 14:00, 16:00, 19:00, 22:00
- Video batches at: 07:00, 12:00, 17:00, 20:00
- YouTube videos at: 09:00, 18:00
- NO publishing during heavy AI window (00:00-04:00)
- Playwright must maintain authenticated sessions
- Read community rules before every Reddit/Quora post
- No duplicate posting
- Rate limits must be respected — never spam

## 15. Escalation Rules
- WoopSocial API failure → retry with backoff (5s, 15s, 30s) → skip batch → alert
- Buffer API failure → retry with backoff → skip → alert
- Playwright session lost → re-login → retry → skip batch
- Platform authentication failure → rotate account → retry → alert

## 16. Recovery Rules
- Failed publish → retry at next available slot
- Session timeout → re-authenticate and resume
- Rate limit hit → backoff and retry at next batch
- Content rejected by platform → log reason → adapt → retry

## 17. Success Criteria
- 20+ posts published daily across all platforms
- >95% publishing success rate
- All scheduled slots filled
- Playwright sessions maintained without credential loss
- Platform rules respected (no bans, no flags)
- Duplicate posting never occurs
