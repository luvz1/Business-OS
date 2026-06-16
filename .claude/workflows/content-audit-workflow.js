// Content Audit Workflow — Executable Claude Code Workflow
// Performs a multi-dimension content audit: quality, SEO, brand voice, structure, accuracy

export const meta = {
  name: 'content-audit-workflow',
  description: 'Audit a content piece across readability, SEO, brand voice, structure, and accuracy dimensions',
  phases: [
    { title: 'Review', detail: 'Read and analyze the content' },
    { title: 'Score', detail: 'Score each audit dimension' },
    { title: 'Report', detail: 'Compile and deliver audit report' },
  ],
}

// Schema for structured findings output
const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    overallScore: { type: 'number', minimum: 1, maximum: 10 },
    dimensions: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          name: { type: 'string' },
          score: { type: 'number', minimum: 1, maximum: 10 },
          weight: { type: 'number' },
          findings: { type: 'array', items: { type: 'string' } },
          verdict: { type: 'string', enum: ['pass', 'needs-work', 'fail'] },
        },
        required: ['name', 'score', 'weight', 'findings', 'verdict'],
      },
    },
    improvements: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          priority: { type: 'string', enum: ['high', 'medium', 'low'] },
          finding: { type: 'string' },
          suggestion: { type: 'string' },
        },
        required: ['priority', 'finding', 'suggestion'],
      },
    },
    verdict: { type: 'string', enum: ['publish', 'revise', 'blocked'] },
    summary: { type: 'string' },
  },
  required: ['overallScore', 'dimensions', 'improvements', 'verdict', 'summary'],
}

phase('Review')

const contentPath = args?.path
if (!contentPath) {
  log('ERROR: No content path provided. Pass --path <filename> as args.')
  throw new Error('Content path required')
}
log(`Content path: ${contentPath}`)

// Read the content file
const content = await agent(
  `Read and analyze the content at ${contentPath}. Extract: title, word count, reading level, heading structure, keyword usage, tone, and CTA presence.`,
  { label: 'content-reader', phase: 'Review' }
)
if (!content) throw new Error('Failed to read content')

phase('Score')

// Run 3 parallel scoring agents
const [qualityResult, seoResult, brandResult] = await parallel([
  () =>
    agent(
      `You are a content quality auditor. Score this content on readability (Flesch-Kincaid level, sentence complexity), structure (headings, flow, formatting), and factual accuracy (claims, data). Use the content: ${content}. Return structured findings.`,
      { label: 'quality-scorer', phase: 'Score', schema: FINDINGS_SCHEMA }
    ),
  () =>
    agent(
      `You are an SEO content auditor. Score this content on keyword targeting, meta data quality, heading hierarchy, internal linking, and topical coverage. Use the content: ${content}. Return structured findings.`,
      { label: 'seo-scorer', phase: 'Score', schema: FINDINGS_SCHEMA }
    ),
  () =>
    agent(
      `You are a brand voice auditor. Score this content on brand voice consistency, tone alignment, terminology usage, and values alignment against Knowledge-Base guidelines. Use the content: ${content}. Return structured findings.`,
      { label: 'brand-scorer', phase: 'Score', schema: FINDINGS_SCHEMA }
    ),
])

// Filter out any null results (errors)
const scores = [qualityResult, seoResult, brandResult].filter(Boolean)
if (scores.length === 0) throw new Error('All scoring agents failed')

// Calculate weighted overall score
const WEIGHTS = { quality: 0.30, seo: 0.35, brand: 0.35 }
const overallScore = scores.reduce((acc, s, i) => {
  const weight = i < 3 ? Object.values(WEIGHTS)[i] || 0.33 : 0.33
  return acc + (s.overallScore * weight)
}, 0) / scores.reduce((acc, _, i) => {
  return acc + (i < 3 ? Object.values(WEIGHTS)[i] || 0.33 : 0.33)
}, 0)

phase('Report')

log(`Overall content score: ${overallScore.toFixed(1)}/10`)

// Determine verdict
const verdict = overallScore >= 7 ? 'publish' : overallScore >= 5 ? 'revise' : 'blocked'
log(`Verdict: ${verdict}`)

// Compile the report through a synthesis agent
const report = await agent(
  `Synthesize the following audit findings into a structured audit report markdown:
  Content: ${contentPath}
  Overall Score: ${overallScore.toFixed(1)}/10
  Verdict: ${verdict}

  Quality Findings: ${JSON.stringify(qualityResult)}
  SEO Findings: ${JSON.stringify(seoResult)}
  Brand Findings: ${JSON.stringify(brandResult)}

  Format as a clear, actionable audit report with sections for each dimension, key findings, and prioritized recommendations.`,
  { label: 'report-compiler', phase: 'Report' }
)

if (report) {
  log('Audit report compiled successfully')
}

return {
  contentPath,
  overallScore: Math.round(overallScore * 10) / 10,
  verdict,
  dimensions: scores.flatMap((s) => s.dimensions || []),
  improvements: scores.flatMap((s) => s.improvements || []),
  report,
}
