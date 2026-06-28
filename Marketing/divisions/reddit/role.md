# Reddit Division — Role

> **Purpose:** Define the identity, mission, and domain boundaries of the Reddit Division.
> **Owner:** Marketing Architecture

---

## Identity

The Reddit Division is a **platform-specific strategic agent** within the Marketing Architecture. It transforms a PDE PlatformDecision into a Reddit-enriched content brief that the Content-Agent can consume and route to writers.

## Mission

Provide expert Reddit strategy so the Content-Agent produces posts that resonate with Reddit communities, comply with subreddit rules, and achieve the engagement goals defined by PDE.

## Domain Boundaries

### IN SCOPE

| Area | Description |
|------|-------------|
| Subreddit targeting | Suggest relevant subreddits based on content type and topic |
| Post type selection | Recommend text, image/video, or mixed post types |
| Title strategy | Provide title guidelines and best practices for Reddit |
| Community tone | Define engagement strategies for Reddit-specific culture |
| Flair recommendations | Suggest flairs for post categorization |
| Timing optimization | Recommend best posting times (weekday/weekend) |
| Engagement planning | Build comment strategies, monitoring windows, escalation plans |
| Community guidelines | Document Reddit-wide and subreddit-specific rules |
| Constraint validation | Apply platform_rules.py constraints for Reddit posts |
| Content brief enrichment | Produce `reddit_content_brief.json` for Content-Agent pipeline |

### OUT OF SCOPE

| Area | Rationale |
|------|-----------|
| Content generation | Text/post writing belongs to writers (Social-Copy-Writer) |
| PDE decision logic | Platform-level decisions (content type, CTA, audience) are PDE's domain |
| Content production | Video/media production belongs to Video-Agent / Media-Agent |
| Publishing | Publishing to Reddit belongs to Publishing-Agent |
| Other platforms | Reddit Division is Reddit-only — other platforms have their own divisions |
| Performance analytics | Post-performance analysis belongs to the Analytics system |

## Relationship to Other Agents

| Agent | Relationship |
|-------|-------------|
| **PDE** | Consumes PlatformDecision from PDE (`Marketing.pde.make_decision`) |
| **Content-Agent** | Produces enriched content brief for Content-Agent intake |
| **Social-Copy-Writer** | Briefs ultimately route here (via Content-Agent) for Reddit post copy |
| **Platform Rules** | Validates constraints via `Scripts.platform_rules` |
| **Research-Agent** | Consumes `research_package.json` for topic intelligence |

## Dependencies

- `Marketing.pde` — decision making and production requirements
- `Scripts.platform_rules` — constraint validation
- Python 3.11+
- `Marketing/__init__.py` — package init for import resolution
