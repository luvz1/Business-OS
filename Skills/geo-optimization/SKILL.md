---
name: geo-optimization
description: Optimizes content for generative AI search engines — Google AI Overviews, Perplexity, ChatGPT Search, Gemini, and Claude. Focuses on entity clarity, citation density, Q&A formatting, structured data, and factual authority for AI answer visibility.
---

# GEO Optimization

This skill optimizes content to be discovered, cited, and attributed by AI-powered search engines. Unlike traditional SEO (ranking URLs), GEO focuses on becoming a trusted source that LLMs reference in their generated answers.

## When to Use This Skill

- Preparing content for AI search engine discovery
- Optimizing content structure for LLM parsing
- Building entity authority across content clusters
- Formatting citations for AI attribution
- Creating Q&A content targeting AI answer snippets
- Applying structured data for AI comprehension
- Ensuring factual accuracy for AI citation trust

## What This Skill Does

1. **Entity Optimization**: Defines key entities clearly for AI knowledge graphs
2. **Citation Formatting**: Structures citations for cross-engine compatibility
3. **Q&A Structure**: Formats content as answers AI engines can quote directly
4. **Schema Markup**: Suggests JSON-LD structured data for AI parsing
5. **Authority Signals**: Builds content that AI engines consider authoritative
6. **Freshness Management**: Ensures content recency signals (AI prefers recent sources)
7. **Gap Analysis**: Identifies questions AI answers that lack Business-OS content

## How to Use

### Optimize Content for AI

```
Run GEO optimization on this content draft for [target query/topic]
```

### Analyze AI Search Results

```
Search for [query] and analyze which sources AI engines cite
```

### Identify GEO Opportunities

```
Find high-value questions for [topic] where AI engines are citing sources
```

## Instructions

When a user requests GEO optimization:

1. **Content Structure Analysis**
   
   Analyze and optimize content structure for AI parsing:
   
   ```markdown
   ## GEO Structure Audit
   
   ### Entity Clarity
   - Primary entity defined in first 200 words? ✓/✗
   - Entity relationships explicit? ✓/✗
   - Consistent entity naming throughout? ✓/✗
   
   ### Content Hierarchy
   - Clear H1/H2/H3 structure? ✓/✗
   - Scannable sections with topic sentences? ✓/✗
   - Bullet points and lists for AI parsing? ✓/✗
   
   ### Q&A Coverage
   - Direct answers to common questions? ✓/✗
   - Questions phrased as H2/H3 headings? ✓/✗
   - Concise answers (< 150 words per Q&A)? ✓/✗
   
   ### Citation Density
   - Credible sources cited? ✓/✗
   - Minimum 3 citations per 500 words? ✓/✗
   - Citations from diverse authoritative domains? ✓/✗
   ```

2. **Entity Optimization**
   
   Ensure entities are well-defined for AI knowledge graphs:
   
   ```markdown
   ## Entity Audit: [Entity Name]
   
   ### Definition Quality
   - First mention: Clear definition with context ✓/✗
   - Consistent naming: [primary name used throughout] ✓/✗
   - Relationships: Connected to related entities ✓/✗
   
   ### Suggested Entity Box (add early in content)
   
   **What is [Entity]?**
   > [One-paragraph definition that answers "what is this"]
   > - Type: [person/company/concept/product]
   > - Key attributes: [attr1, attr2, attr3]
   > - Related to: [entity1, entity2]
   
   ### Schema Markup (JSON-LD snippet)
   ```json
   {
     "@context": "https://schema.org",
     "@type": "[Organization/Product/Person/Thing]",
     "name": "[Entity Name]",
     "description": "[Brief description]",
     "sameAs": ["https://...", "https://..."]
   }
   ```
   ```

3. **Citation Optimization**
   
   Format citations for AI engine compatibility:
   
   ```markdown
   ## Citation Audit
   
   | Claim | Source | Format | AI-Compatible |
   |-------|--------|--------|---------------|
   | [claim] | [source URL] | inline | ✓ |
   
   ### Preferred Citation Formats by Engine
   
   | AI Engine | Format | Example |
   |-----------|--------|---------|
   | Google AI Overviews | Named source + link | According to [Source], ... |
   | Perplexity | Inline [N] | Claim [1] |
   | ChatGPT Search | In-text attribution | [Source] reports that... |
   | Gemini | Entity + link | [Entity] states... |
   | Claude | Named reference | As detailed in [Source]... |
   
   ### Best Practices
   - Use full source names, not just URLs
   - Include publication dates when possible
   - Prefer established domains (.edu, .gov, recognized .com)
   - Avoid orphan citations (every citation should connect to a claim)
   - Mix source types (studies, reports, news, expert quotes)
   ```
   
   ### Citation Density Targets
   | Content Length | Minimum Citations | Optimal |
   |---------------|-------------------|---------|
   | < 500 words | 2 | 3 |
   | 500-1000 words | 5 | 7 |
   | 1000-2000 words | 8 | 12 |
   | 2000+ words | 12 | 18 |

4. **Q&A Structure for AI Answers**
   
   Format content for AI answer extraction:
   
   ```markdown
   ## Q&A Optimization
   
   ### Structure Template
   
   ## [Question that users ask]
   
   **Short answer (1-2 sentences):** Direct answer that AI can quote.
   
   Supporting details with citations [1]. Additional context and
   explanation of the answer with authoritative sources [2].
   
   ### Scoring Q&A Candidates
   - Search volume for question: [high/medium/low]
   - Currently AI answers this? [yes/no - which engines?]
   - Can Business-OS provide best answer? [yes/no]
   - Competition (other cited sources): [list]
   - Priority: [High/Medium/Low]
   ```

5. **Structured Data Recommendations**
   
   Suggest schema markup for AI comprehension:
   
   ```markdown
   ## Schema Audit
   
   | Page Type | Recommended Schema | Applied? |
   |-----------|-------------------|----------|
   | Article | Article / NewsArticle | ✓/✗ |
   | FAQ | FAQPage | ✓/✗ |
   | How-to | HowTo | ✓/✗ |
   | Product | Product | ✓/✗ |
   | Organization | Organization | ✓/✗ |
   | Person | Person | ✓/✗ |
   
   ### Priority Schema Types for AI Visibility
   1. **FAQPage** — Most likely to appear in AI answers
   2. **HowTo** — Step-by-step answers preferred by AI
   3. **Article** — Standard for news/blog content
   4. **Organization** — Entity building
   5. **BreadcrumbList** — Helps AI understand site structure
   ```

6. **Freshness Management**
   
   Ensure content recency signals:
   
   ```markdown
   ## Freshness Check
   
   - Last updated: [date]
   - Days since update: [count]
   - Published date visible on page: ✓/✗
   - Updated date visible on page: ✓/✗
   - Outdated statistics/claims: [yes/no - list]
   
   ### AI Recency Preferences
   | Engine | Freshness Preference |
   |--------|---------------------|
   | Google AI Overviews | < 90 days |
   | Perplexity | < 180 days |
   | ChatGPT Search | < 365 days |
   | Gemini | < 180 days |
   
   ## Recommendations
   - [ ] Update statistics and data
   - [ ] Add recent citations
   - [ ] Refresh outdated examples
   - [ ] Update published date
   ```

7. **GEO Scorecard**
   
   Final GEO assessment:
   
   ```markdown
   ## GEO Optimization Scorecard
   
   | Element | Weight | Score | Notes |
   |---------|--------|-------|-------|
   | Entity clarity | 20% | /100 | |
   | Citation density | 20% | /100 | |
   | Q&A coverage | 20% | /100 | |
   | Structured data | 15% | /100 | |
   | Factual accuracy | 15% | /100 | |
   | Content freshness | 10% | /100 | |
   | **Total** | **100%** | **/100** | |
   
   ### AI Citation Potential
   - Likelihood of being cited: [High/Medium/Low]
   - Target engines: [list]
   - Competing sources: [list]
   
   ### Action Items
   - [Priority action item 1]
   - [Priority action item 2]
   - [Priority action item 3]
   ```

## GEO vs SEO Comparison

| Aspect | SEO | GEO |
|--------|-----|-----|
| Goal | Rank URL in search results | Get cited in AI answers |
| Focus | Keywords, backlinks, technical | Entity clarity, citations, Q&A |
| Format | Optimized for snippet display | Optimized for LLM parsing |
| Key Metric | Click-through rate | Citation appearance rate |
| User Intent | Link clicking | Question answering |
| Data Source | Google Search Console | AI answer analysis |

## Pro Tips

1. **Define Entities Early**: AI engines scan opening paragraphs for entity definitions — put them in the first 200 words
2. **Cite Credibly**: AI engines verify source authority. Use .edu, .gov, recognized industry sources
3. **Format for Extraction**: Use short paragraphs, bullet points, and clear headings — LLMs parse structured content best
4. **Answer Questions Directly**: Lead Q&A sections with the answer, then add context
5. **Stay Current**: AI engines downgrade stale content. Update within 90 days for best results
6. **Be Factually Consistent**: AI engines cross-reference claims — contradictions across content pieces reduce citation likelihood
7. **Use JSON-LD**: Structured data helps AI engines understand entity relationships and content types
