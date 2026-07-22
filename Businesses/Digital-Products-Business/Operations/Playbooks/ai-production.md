# AI Production — Department Playbook

> **Purpose:** Operating playbook for AI Production.
> **Owner:** AI Production System
> **Version:** 1.0.0

## 1. Mission
Render all video content for the business — MagicHour cinematic videos and MoneyPrinter educational videos — with automated API pool management, credit tracking, and rotation.

## 2. Responsibilities
- Render MagicHour videos (Instagram 6s, TikTok 6s, YouTube 10s)
- Render MoneyPrinter Turbo videos (YouTube 20s educational)
- Manage 3 API pools (Instagram, TikTok, YouTube) with auto-rotation
- Track API credits, failures, latency per pool account
- Upscale renders from 410p to 720p
- Enforce video specifications per platform
- Log all rotations and rendering failures

## 3. Inputs
- Orchestrator dispatch (schedule trigger)
- Video production requests with scripts from Content Factory
- MagicHour API credentials and pool configuration
- MoneyPrinter Turbo configuration
- Rendering queue priorities

## 4. Outputs
- Rendered video files (MP4)
- Upscaled videos (410p→720p)
- Credit usage reports
- Rotation history logs
- Rendering failure reports
- Videos ready for Publishing

## 5. Internal Workflows
1. **MagicHour Render** → receive script → select pool account → check credits → render → upscale → deliver
2. **MoneyPrinter Render** → receive script → configure → render (720p) → deliver
3. **API Pool Management** → check credits → if exhausted → rotate to next account → log rotation
4. **Credit Tracking** → log credits used → track remaining → predict exhaustion → pre-rotate

## 6. External Workflows
- Receives video scripts from Content Factory
- Passes rendered videos to Publishing (for distribution)
- Reports production metrics to Analytics
- Feeds rendering performance to Continuous Learning

## 7. KPIs
- Videos rendered per day (target: 4 — 1 per platform + 1 educational)
- Render success rate (target: >95%)
- Credit utilization efficiency
- Upscale success rate (target: >98%)
- API rotation responsiveness (target: <30s to detect exhaustion)
- Average render time

## 8. Agents
- MagicHour Production Manager
- MoneyPrinter Turbo Engine
- API Pool Manager
- Credit Tracker

## 9. Skills
- Video rendering with MagicHour API
- Educational video production with MoneyPrinter
- API pool management and rotation
- Video upscaling
- Credit monitoring

## 10. Tools
- MagicHour API (3 pools: Instagram, TikTok, YouTube)
- MoneyPrinter Turbo API
- Video upscaling pipeline
- Credit monitoring system

## 11. Memory
- `Production/MagicHour-Production-Manager/` — pool states, rotation logs, credit history
- Account registry per pool
- Render queue
- Video output archive

## 12. Learning
- Track which render parameters produce highest-engagement videos
- Identify optimal posting times per platform
- Monitor API reliability per account
- Improve render retry strategies
- Report video production insights to Continuous Learning

## 13. Reports
- Daily Video Production Report
- API Pool Health Report (daily)
- Credit Usage Report (weekly)
- Rotation History Report (on rotation event)

## 14. Automation Rules
- MagicHour videos rendered at 07:00, 12:00, 17:00, 20:00
- MoneyPrinter video rendered at 18:00
- Stay on assigned pool account until credits exhausted
- Auto-rotate when credits reach zero — never stop production
- Retry failed renders on same account (2 tries) before rotating
- Log every rotation with reason

## 15. Escalation Rules
- All accounts in pool exhausted → halt video production for that platform → alert
- Render consistently failing → switch to alternative render approach → notify
- Credit tracking mismatch → audit and reconcile → alert

## 16. Recovery Rules
- Render failure → retry 2x on same account → rotate to next account
- API timeout → retry with longer timeout → fallback to shorter video
- Upscale failure → deliver at original 410p → log quality degradation
- Pool exhaustion → mark pool depleted → resume on credit refresh

## 17. Success Criteria
- 4 videos rendered daily (Instagram, TikTok, YouTube cinematic, YouTube educational)
- Render success rate >95%
- Zero production stops due to API exhaustion
- All rotations logged with reasons
- Videos published on schedule
