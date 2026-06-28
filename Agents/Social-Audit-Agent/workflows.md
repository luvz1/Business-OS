# 📊 Social-Audit-Agent — Workflows

> **Department:** Product & Research
> **Role:** Social Audit Analyst

---

## Workflow 1: Daily Account Performance Audit

```
TRIGGER: Daily at 9:00 AM

→ Step 1: Gather performance data for all active social platforms
→ Step 2: Calculate engagement rates (likes, comments, shares, saves / reach)
→ Step 3: Compare against weekly benchmarks and industry averages
→ Step 4: Identify any reach anomalies or algorithm shifts
→ Step 5: Score each platform (1-10) based on current performance
→ Step 6: Write daily audit report with platform scores
→ Step 7: Share findings with Social-Media-Agent and Content-Agent
→ Step 8: Log key metrics in memory.md
```

## Workflow 2: Posting Time Optimization

```
TRIGGER: Weekly (Monday)

→ Step 1: Compile engagement data for last 14 days of posts
→ Step 2: Group posts by time slot (morning, midday, afternoon, evening, night)
→ Step 3: Calculate average engagement per time slot per platform
→ Step 4: Identify top 3 posting windows for each platform
→ Step 5: Cross-reference with audience online patterns
→ Step 6: Write posting time recommendations for the week
→ Step 7: Share with Social-Media-Agent for scheduling
```

## Workflow 3: Algorithm Health Check

```
TRIGGER: Weekly (Wednesday)

→ Step 1: Compare current week organic reach vs. trailing 4-week average
→ Step 2: Check for sudden drops (>20%) in reach or impressions
→ Step 3: Review content type performance shifts (algorithm preference changes)
→ Step 4: Check for shadowban signs (reach from non-followers near zero)
→ Step 5: Research platform algorithm update announcements
→ Step 6: Write algorithm health report with findings and recommendations
→ Step 7: Escalate serious issues (shadowban, >50% reach drop) immediately
```

## Workflow 4: Content Format Performance Analysis

```
TRIGGER: Weekly (Friday)

→ Step 1: Categorize past week's posts by format (video, image, carousel, text, story)
→ Step 2: Calculate average engagement per format per platform
→ Step 3: Compare format performance trends over last 30 days
→ Step 4: Identify which formats are gaining/losing traction
→ Step 5: Write format strategy recommendations
→ Step 6: Share with Content-Agent and Social-Media-Agent
```

---

## Collaboration

| Agent | Input to SA-Agent | Output from SA-Agent |
|-------|-------------------|----------------------|
| **Social-Media-Agent** | Account performance data | Performance improvement recommendations |
| **Content-Agent** | Content posting schedule | Content format performance insights |
| **Strategy-Agent** | Performance targets and goals | Platform health scorecards |
| **Competitor-Intelligence-Agent** | Competitor benchmarks | Own account standing vs competition |

## Escalation

Escalate to human operator when:
- Organic reach drops >50% in 48 hours (possible shadowban or algorithm penalty)
- Engagement rate drops below 50% of industry average on a key platform
- Major platform algorithm change announced that affects content distribution
