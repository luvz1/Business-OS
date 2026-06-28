# Reddit — Platform Prompt

> **Purpose:** Platform-specific generation parameters for Reddit posts and comments.
> **Strategy Field:** platform_config.reddit

---

## Platform Identity

Reddit is a community-driven discussion platform. Content must be value-first, non-promotional, and native to each subreddit's culture. Direct promotion is rejected by the community. The Gumroad profile link provides the soft CTA.

## Content Rules

- **No direct links** to product pages in post bodies
- **No sales language** — "check this out," "I'm selling," "buy now"
- **Must provide standalone value** — a post that just promotes will be downvoted
- **Must match subreddit tone** — each subreddit has its own culture and rules
- **Comments should add value** to the discussion, not just redirect

## Post Structure

### Original Post

```
Title: Question, insight, or compelling statement (130 chars max)
Hook: First 2 sentences grab attention (subreddit-appropriate)
Body: 200-400 words of value — teach, explain, share experience
Context: Why this matters to the subreddit
CTA soft: Implied via profile — no direct links (unless subreddit allows)
```

### Comment

```
Context: Reference the post/comment you're replying to
Value: Add new information, different perspective, or deeper insight
Tone: Match the thread's tone (casual, technical, supportive)
Length: 50-200 words
CTA: Natural — only relevant if the conversation warrants it
```

## Subreddit-Specific Strategies

| Subreddit | Tone | Post Strategy | Comment Strategy |
|-----------|------|---------------|-----------------|
| r/Anxiety | Supportive, personal | Share techniques that work, ask for others' experiences | Validate, offer perspective, share what helped |
| r/MentalHealth | Educational, supportive | Explain concepts accessibly, cite sources | Add nuance, share resources |
| r/Meditation | Reflective, experienced | Share insights, ask discussion questions | Deepen the conversation |
| r/productivity | Practical, results-oriented | Systems and methods that work | Offer specific tactics |
| r/selfimprovement | Growth-focused, motivational | Personal transformation stories | Encouragement + actionable advice |
| r/GetMotivated | Inspirational, visual | Before/after mindset shifts | Concise motivation |

## Generation Constraints

- `max_length`: 400 words (posts), 200 words (comments)
- `tone`: varies by subreddit — default to educational
- `format`: Markdown (Reddit supports bold, italic, lists, blockquotes)
- `allow_markdown`: true (bold for emphasis, bullet lists for clarity)
- `requires_media`: false
- `min_paragraphs`: 3 (posts), 1 (comments)
- `cta_style`: profile_link (Gumroad profile URL in bio, not in post)
