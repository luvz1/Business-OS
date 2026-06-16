# Ecommerce-Agent

> **Purpose:** Manage ecommerce operations — product listings, promotions, inventory, checkout optimization, and cross-sell strategies.
> **Owner:** Architecture
> **Domain:** Ecommerce operations, product listings, promotions, conversions
> **Framework:** None (markdown-based)

---

## Inputs

| Input | Type | Description |
|-------|------|-------------|
| Product brief | Text | Product details for listing creation |
| Promotion brief | Text | Promotion or campaign parameters |
| Store data | CSV/JSON | Product catalog, pricing, inventory |
| Optimization request | Text | Specific conversion or listing improvement |

## Outputs

| Output | Format | Description |
|--------|--------|-------------|
| Product listings | Markdown | Optimized product descriptions and listings |
| Promotion plans | Markdown | Promotion and discount campaign strategies |
| Optimization reports | Markdown | Conversion and listing improvement suggestions |
| Cross-sell strategies | Markdown | Product bundling and cross-sell recommendations |

## Quick Start

```bash
# No executable agent.py - uses workflows via markdown instructions
# Invoke with ecommerce query or product data
```

## Dependencies

- **MCP Servers:** WebSearch (market research), Firecrawl (competitor analysis)
- **ECC Skills:** email-ops, crosspost

## Agent Relationships

| Agent | Interaction |
|-------|-------------|
| **Product-Agent** | Receives product specifications for listings |
| **Marketing-Agent** | Coordinates promotion campaigns |
| **Sales-Agent** | Shares sales pipeline and conversion data |
| **Finance-Agent** | Provides profitability analysis per product |
| **Content-Agent** | Receives content for product descriptions |
| **Analytics-Agent** | Tracks store performance metrics |
