---
name: seo-optimization
description: Provides comprehensive search engine optimization — keyword research, on-page optimization, technical SEO audits, content gap analysis, CTR optimization, and cannibalization detection using Google Search Console data.
---

# SEO Optimization

This skill handles full-spectrum SEO: from keyword research and on-page optimization to technical audits and performance analysis.

## When to Use This Skill

- Optimizing content for search engine ranking
- Conducting keyword research and clustering
- Performing technical SEO audits
- Analyzing Google Search Console performance data
- Identifying content gaps and quick wins
- Detecting keyword cannibalization issues
- Optimizing titles and meta descriptions for CTR
- Submitting sitemaps and URLs for indexing

## What This Skill Does

1. **Keyword Research**: Identifies high-value keywords with search volume and competition data
2. **Keyword Clustering**: Groups keywords by search intent and topic relevance
3. **On-Page Optimization**: Analyzes content structure, headings, keywords, and readability
4. **Technical Audits**: Checks indexation, sitemaps, mobile usability, and site health
5. **Content Gap Analysis**: Finds queries your site gets impressions for but doesn't rank
6. **Quick Win Prioritization**: Identifies keywords near page one that can be pushed
7. **Cannibalization Detection**: Finds multiple pages competing for the same keywords
8. **CTR Optimization**: Flags high-impression pages with below-expected CTR
9. **Traffic Drop Diagnosis**: Identifies pages that lost traffic and why

## How to Use

### Keyword Research

```
Research keywords for [topic/industry]. Find high-volume, low-competition opportunities.
```

### On-Page Optimization

```
Optimize this content for SEO. Target keywords: [keywords]
```

### Technical Audit

```
Run a technical SEO audit on my site at [domain]
```

### Content Gap Analysis

```
Find content gaps — topics my site should rank for but doesn't.
```

## Instructions

When a user requests SEO assistance:

1. **Keyword Research**
   
   Research and present keywords with:
   - Search volume estimates
   - Keyword difficulty/competition
   - Search intent (informational, navigational, commercial, transactional)
   - Related keyword opportunities
   - Question-based keywords (people also ask)
   
   ```markdown
   ## Keyword Cluster: [Topic]
   
   | Keyword | Volume | Difficulty | Intent | Opportunity |
   |---------|--------|------------|--------|-------------|
   | [kw] | 5K/mo | Medium | Commercial | [notes] |
   | [kw] | 2K/mo | Low | Informational | [notes] |
   
   ### Quick Wins (Low difficulty, good volume)
   - [keyword] - [notes on why it's winnable]
   
   ### Long Tail Opportunities
   - [keyword] - [notes]
   
   ### Content Ideas
   - [content idea based on keyword intent]
   ```

2. **On-Page Optimization**
   
   Analyze and optimize content elements:
   
   ```markdown
   ## On-Page SEO Audit
   
   ### Title Tag
   - Current: [title]
   - Recommended: [optimized title]
   - Length: [current] chars (ideal: 50-60)
   - Primary keyword: [present/absent] ✓/✗
   
   ### Meta Description
   - Current: [description]
   - Recommended: [optimized description]
   - Length: [current] chars (ideal: 150-160)
   - Call to action: [present/absent] ✓/✗
   
   ### Headings Structure
   - H1: [value] ✓/✗
   - H2 count: [count]
   - Keyword in headings: [present/absent] ✓/✗
   
   ### Content
   - Word count: [count] (ideal: 1500+)
   - Keyword density: [%]
   - LSI keywords used: [list]
   - Readability score: [score]
   
   ### Internal Linking
   - Internal links: [count]
   - Suggested additions: [pages to link to]
   
   ### Image Optimization
   - Alt text present: [count] of [total]
   - Compressed: [yes/no]
   ```
   
   ### SEO Scorecard
   
   | Element | Weight | Score | Notes |
   |---------|--------|-------|-------|
   | Title & Meta | 20% | /100 | |
   | Headings Structure | 15% | /100 | |
   | Keyword Usage | 20% | /100 | |
   | Content Quality | 20% | /100 | |
   | Internal Linking | 10% | /100 | |
   | Technical Elements | 15% | /100 | |
   | **Total** | **100%** | **/100** | |

3. **Technical SEO Audit**
   
   Check technical health:
   
   ```markdown
   ## Technical SEO Audit
   
   ### Indexation
   - Pages indexed: [count] of [total]
   - Issues found: [count]
   - Blocked by robots.txt: [count]
   - Noindex pages: [count]
   
   ### Sitemap
   - Submitted: [yes/no]
   - Errors: [count]
   - Last updated: [date]
   
   ### Core Web Vitals
   - LCP: [value] ✓/✗
   - FID/INP: [value] ✓/✗
   - CLS: [value] ✓/✗
   
   ### Mobile
   - Mobile friendly: [yes/no]
   - Viewport configured: [yes/no]
   - Touch elements spacing: [adequate/inadequate]
   
   ### Issues by Severity
   
   **Critical** (fix immediately):
   - [issue]
   
   **High** (fix this week):
   - [issue]
   
   **Medium** (fix this month):
   - [issue]
   
   **Low** (monitor):
   - [issue]
   ```

4. **Content Gap Analysis**
   
   Find ranking opportunities:
   
   ```markdown
   ## Content Gap Analysis
   
   | Query | Impressions | Current Position | Opportunity |
   |-------|-------------|-----------------|-------------|
   | [query] | 1.2K/mo | #22 | Create dedicated page |
   | [query] | 800/mo | #35 | Add section to existing page |
   
   ### Quick Wins (Positions 4-15 with high impressions)
   1. [query] - Move from #12 → top 3 with content refresh
   2. [query] - Move from #9 → #1 with better title/meta
   
   ### New Content Opportunities
   1. [topic] - Create comprehensive guide
   2. [topic] - Q&A style page targeting featured snippet
   ```

5. **Cannibalization Detection**
   
   Find and fix cannibalization:
   
   ```markdown
   ## Cannibalization Check
   
   | Keyword | Pages Competing | Best Page | Action |
   |---------|----------------|-----------|--------|
   | [kw] | [page1], [page2] | [page1] | Merge or canonicalize |
   
   ### Fixes
   - Merge: Combine competing pages into one comprehensive resource
   - Canonical: Add rel=canonical to non-primary pages
   - Redirect: 301 redirect weaker page to stronger
   - Differentiate: Target different keyword variants per page
   ```

6. **CTR Optimization**
   
   Improve click-through rates:
   
   ```markdown
   ## CTR Analysis
   
   | Page | Impressions | CTR | Expected CTR | Gap | Action |
   |------|-------------|-----|--------------|-----|--------|
   | [url] | 50K | 1.2% | 3.5% | -2.3% | Rewrite title/meta |
   
   ### Optimized Titles & Meta
   
   **Page**: [URL]
   - Current title: [title]
   - New title: [optimized - add numbers, power words, brackets]
   - Current meta: [meta]
   - New meta: [optimized - include call to action, value prop]
   ```

## SEO Pro Tips

1. **Match Search Intent**: Creating content that doesn't match intent is the #1 ranking killer
2. **Content Depth**: Comprehensive content outperforms shallow content consistently
3. **Internal Links**: Link to relevant content with descriptive anchor text
4. **Title Tag First**: This is your single most important on-page SEO element
5. **Freshness Matters**: Update dated content to maintain rankings
6. **Mobile Is Default**: Google uses mobile-first indexing
7. **E-E-A-T Signals**: Demonstrate Experience, Expertise, Authoritativeness, Trustworthiness
