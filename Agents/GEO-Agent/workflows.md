# GEO-Agent — Workflows

> **Purpose:** Standard operating workflows for generative engine optimization.

## Workflow 1: GEO Content Optimization

```
1. RECEIVE content draft from Content-Writing-Agent
2. ANALYZE target queries for AI answer potential
3. OPTIMIZE content structure:
   - Clear entity definitions in opening paragraphs
   - Q&A subsections for common questions
   - Citation-rich sections with credible sources
   - Structured data suggestions (FAQ, HowTo, Article)
4. VERIFY factual accuracy of all claims
5. CHECK for citation format compatibility across AI engines
6. OPTIMIZE meta-data for AI parsing (clear descriptions)
7. SEND GEO recommendations to Content-Writing-Agent
8. LOG content in GEO registry for tracking
```

### GEO Optimization Scorecard
| Element | Weight | Target |
|---------|--------|--------|
| Entity clarity | 20% | Entity defined in first 200 words |
| Citation density | 20% | ≥ 3 cites per 500 words |
| Q&A coverage | 20% | 2+ Q&A pairs per piece |
| Structured data | 15% | JSON-LD schema applied |
| Factual accuracy | 15% | 100% verified |
| Content freshness | 10% | Updated within 90 days |

## Workflow 2: AI Search Monitoring

```
1. SEARCH for target queries using firecrawl / WebFetch
2. ANALYZE which sources AI engines cite
3. IDENTIFY content gaps (questions without Business-OS answers)
4. TRACK competitor citations in AI results
5. COMPILE AI citation landscape report
6. UPDATE GEO strategy based on findings
```

### AI Engines to Monitor
- Google AI Overviews
- Perplexity
- ChatGPT Search
- Gemini
- Bing Copilot

## Workflow 3: Entity Authority Building

```
1. IDENTIFY key entities (brand, products, people, concepts)
2. ENSURE consistent entity representation across all content
3. VERIFY entity relationships are explicitly documented
4. CHECK for entity mentions in external authoritative sources
5. BUILD internal linking between entity-related content
6. LOG entity coverage gaps for content creation
```

## Collaboration

- **Content-Writing-Agent:** Provides content for GEO optimization
- **SEO-Agent:** Coordinates traditional + generative optimization
- **Research-Agent:** Supplies authoritative citation sources
- **Content-Auditor:** Verifies factual accuracy of GEO-optimized content
