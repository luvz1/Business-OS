# Experiment Department — Tools & Capabilities

> **Purpose:** Experiment design tools, data sources, analysis methods, and outputs.
> **Owner:** Experiment Department

---

## Experiment Types

| Type | Description | Typical Variables |
|------|-------------|-------------------|
| **A/B Test** | Compare two versions of the same thing | Headlines, CTAs, images, layouts, prices |
| **Price Test** | Test different price points | Price, discount, bundling |
| **Content Test** | Test content variations | Topics, formats, hooks, lengths |
| **Publishing Test** | Test publishing variables | Times, days, platforms, frequency |
| **Product Test** | Test product variations | Features, formats, positioning |

## Experiment Design Components

| Component | Purpose |
|-----------|---------|
| **Hypothesis Statement** | "If [change] then [expected outcome] because [reason]" |
| **Success Criteria** | Measurable metrics that determine pass/fail |
| **Statistical Significance** | Minimum p-value or confidence level (95% default) |
| **Sample Size** | Minimum participants/impressions needed |
| **Duration** | How long the experiment runs |
| **Control vs Variant** | What stays the same vs what changes |

## Data Inputs

| Source | Purpose |
|--------|---------|
| Business Intelligence | Baseline metrics, comparison data |
| Gumroad Intelligence | Sales data for pricing/product experiments |
| Landing Page Intelligence | Traffic data for page experiments |
| Content analytics | Content performance for content experiments |
| Social analytics | Engagement data for publishing experiments |

## Outputs

| Output | Format | Recipient |
|--------|--------|-----------|
| Experiment Proposal | JSON | Executive Decision (for authorization) |
| Experiment Results | JSON | Requesting Department + Executive Decision |
| Go/No-Go Recommendation | Decision | Requesting Department |
| Learning Summary | JSON | Knowledge-Base |

## Schema References

| Schema | Location |
|--------|----------|
| Experiment Proposal | `schemas/experiment-proposal.json` |
| Experiment Results | `schemas/experiment-results.json` |
