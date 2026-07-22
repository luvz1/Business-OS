# Playwright Automation Rules (Phase 5b)

> **Purpose:** Governing rules for all Playwright-based publishing automation.
> **Owner:** Publishing Department
> **Version:** 1.0.0

## Core Rules

### 1. Session Management

| Rule | Implementation |
|------|---------------|
| Maintain authenticated sessions | Store cookies/state after login; reuse across runs to minimise re-auth |
| Safely login (never lose credentials) | Credentials from environment only (`REDDIT_USERNAME`, `QUORA_EMAIL`, etc.) — never hardcoded |
| Handle expired sessions gracefully | Detect auth failures (missing user menu, redirect to login) and re-login |
| Minimise login frequency | Cache session state in Playwright's `storage_state` between runs |

### 2. Rate Limiting & Cooldowns

| Rule | Implementation |
|------|---------------|
| Respect platform rate limits | Minimum 30s delay between actions, 120s between posts |
| No burst posting | Max 1 post per 5 minutes per platform (configurable per platform) |
| Randomised delays | Use `random.uniform(1000, 4000)` between actions — never fixed intervals |
| Platform-specific cooldowns | Reddit: 30s, Quora: 30s, Medium: 30s (per publishing_scheduler.py config) |

### 3. Content Rules (All Platforms)

| Rule | Enforcement |
|------|------------|
| Read community rules before posting | `read_subreddit_rules()` for Reddit, topic sidebar check for Quora |
| LLM reasoning before every post | `call_llm_json()` adapts content per community via `adapt_content()` |
| No duplicate posting | Dedup via `social_intelligence_history.json` — track titles per subreddit |
| No spam | Promotion level assessed via `_assess_promotion_allowed()` — skip communities with "none" |
| Soft promotions only | Default to `resource_link` CTA type; direct promotions only in `high`-permission communities |
| Authentic voice | LLM instructed to match community tone (supportive, scientific, conversational) |

### 4. Reddit-Specific Rules (reddit_automation.py)

| Rule | Implementation |
|------|---------------|
| Read subreddit rules, sidebar, pinned posts | `read_subreddit_rules()` fetches all three before content generation |
| Determine promotion allowances | `_assess_promotion_allowed()` scans sidebar/text for keywords: "no promotion", "self promotion" |
| Flair requirements | `read_subreddit_rules()` detects available flairs; `adapt_content()` selects appropriate flair |
| Karma & account age requirements | Registry in `SUBREDDIT_REGISTRY` with `min_karma` and `min_account_age_days` per subreddit |
| Karma building | `upvote_and_follow()` to engage before posting in new communities |
| Community match | `adapt_content()` uses LLM with subreddit rules context to match tone and style |

### 5. Quora-Specific Rules (quora_automation.py)

| Rule | Implementation |
|------|---------------|
| Follow relevant topics first | `follow_topics()` before discovering questions to build authority |
| Discover questions via LLM scoring | `_score_questions()` rates each question by alignment with our content |
| Answer naturally (no sales pitch) | LLM prompted with "Be genuine and helpful first" for every answer |
| Recommend products only when appropriate | Controlled by `promotion_threshold` per topic in `QUORA_TOPICS` |
| End with engagement | Every answer includes a question to encourage comments (from `ENGAGEMENT_QUESTIONS`) |
| Value before promotion | Product mentions only at end of answer, only when `promote=True` |

### 6. Medium-Specific Rules (via publishing_bridge.py)

| Rule | Implementation |
|------|---------------|
| Read publication requirements | Check Medium publication's submission guidelines before drafting |
| Format for Medium | `_build_medium_body()` produces markdown with headers, lists, --- separators |
| Feature image required | Every article must include a feature image (via Pollinations) |
| Tag selection | `_select_hashtags()` provides tags for Medium's tag system (up to 5) |
| No duplicate publishing | Track article URLs in output history |

### 7. Error Recovery

| Scenario | Action |
|----------|--------|
| Login failure | Log error, skip run, do NOT retry login more than 2 times per session |
| Post/answer creation failure | Save content as `pending-publishes/<platform>/pending/<timestamp>.json` for manual review |
| Captcha / bot detection | Immediate stop — no retry — flag for manual intervention |
| Unexpected DOM changes | Log the exception and current page URL; save page HTML snapshot if possible |
| Network timeout | Retry once after 30s; if still failing, skip and log |

### 8. Monitoring & Logging

| Requirement | Implementation |
|-------------|---------------|
| All actions logged | Python `logging` with module-level logger (`reddit_automation`, `quora_automation`) |
| Results persisted | Workflow results saved to `output/` directory as JSON |
| Engagement tracked | `check_post_engagement()` / `check_answer_engagement()` reads upvotes, comments |
| Failed attempts archived | `pending-publishes/<platform>/` for any content that couldn't be posted |

## Security Notes

- All credentials: environment variables only (`REDDIT_USERNAME`, `REDDIT_PASSWORD`, `QUORA_EMAIL`, `QUORA_PASSWORD`)
- Browser runs headless by default; `--visible` flag for debugging
- Dismiss any unexpected dialogs or popups gracefully
- Never store passwords or tokens in committed files
