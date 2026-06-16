# 🔄 Dropshipping Business — Workflows

## Workflow Architecture

```
┌─────────────────────────────────────────────────────┐
│                  Workflow Engine                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │ Scheduler │→│ Pipeline │→│ Executor Pool    │   │
│  └──────────┘  └──────────┘  └──────────────────┘   │
│                                                      │
│  MCP Runtime → Agent Coordination → System Actions   │
└──────────────────────────────────────────────────────┘
         │                │                │
         ▼                ▼                ▼
  ┌──────────┐    ┌──────────────┐  ┌──────────────┐
  │ Fulfill  │    │   Creative   │  │  Customer    │
  │ Workflows│    │  Workflows   │  │  Service     │
  └──────────┘    └──────────────┘  └──────────────┘
```

## Core Business Workflows

### W1: Daily Order Fulfillment Pipeline

**Trigger:** When new order status = "paid" (webhook) OR daily batch at 10:00 AM

| Step | Action | Agent | Duration | Output |
|------|--------|-------|----------|--------|
| 1 | Capture new order from store (Shopify/WooCommerce API) | Automation-Agent | 2 min | Order captured |
| 2 | Verify order details (product, address, payment) | Automation-Agent | 3 min | Verified order |
| 3 | Identify supplier for each product | Automation-Agent | 2 min | Supplier list |
| 4 | Check supplier inventory (API scrape) | Automation-Agent | 5 min | Stock confirmed |
| 5 | Place order with supplier | Automation-Agent | 5 min | Order placed |
| 6 | Capture tracking number from supplier | Automation-Agent | 10 min | Tracking number |
| 7 | Update store order with tracking info | Automation-Agent | 3 min | Store updated |
| 8 | Send shipping confirmation to customer | Automation-Agent | 2 min | Email sent |
| 9 | Log fulfillment metrics (time, cost, supplier) | Automation-Agent | 2 min | Metrics logged |

**SLA:** 60 min from order capture to tracking number
**Escalation:** If step 6 takes > 30 min → manual supplier check

### W2: Supplier Performance Monitoring

**Trigger:** Weekly (Monday 8:00 AM) OR when fulfillment error rate > 5%

| Step | Action | Agent | Duration |
|------|--------|-------|----------|
| 1 | Pull fulfillment data (last 7 days) for all suppliers | Automation-Agent | 5 min |
| 2 | Calculate KPIs: ship time, accuracy rate, cancellation % | Analytics-Agent | 5 min |
| 3 | Flag suppliers below thresholds (> 48hr ship, > 2% errors) | Analytics-Agent | 3 min |
| 4 | Generate supplier scorecard | Analytics-Agent | 5 min |
| 5 | Add penalty surcharge or route around failing suppliers | Operations-Agent | 10 min |
| 6 | Notify of top-performing suppliers for inventory increase | Operations-Agent | 5 min |
| 7 | Archive results to supplier database | Automation-Agent | 3 min |
| 8 | Update product routing rules based on performance | Automation-Agent | 5 min |

**Total:** ~41 min

### W3: Ad Creative Testing Pipeline

**Trigger:** When new product added OR weekly creative refresh cycle

| Step | Action | Agent | Duration |
|------|--------|-------|----------|
| 1 | Pull product details and USP from catalog | Content-Agent | 5 min |
| 2 | Research competitor ads for same product | Research-Agent | 15 min |
| 3 | Generate 3-5 hook variants | Content-Agent | 15 min |
| 4 | Generate ad copy + visual concept | Content-Agent | 20 min |
| 5 | Produce 3 creative variants | Content-Agent | 30 min |
| 6 | Set up A/B test in ad platform | Marketing-Agent | 10 min |
| 7 | Run test ($10-15 budget, 24-48 hr) | — | 24-48 hours |
| 8 | Analyze results, declare winner | Analytics-Agent | 10 min |
| 9 | Scale winner budget +30-50%/day | Marketing-Agent | 5 min |
| 10 | Kill losers, document learnings | Automation-Agent | 5 min |

**Total:** ~115 min + test duration

### W4: Customer Query Resolution

**Trigger:** When customer email received (Zendesk/Gorgias webhook) OR support ticket created

| Step | Action | Agent | Duration |
|------|--------|-------|----------|
| 1 | Auto-categorize ticket (shipping, product, return, refund) | Automation-Agent | 1 min |
| 2 | Search knowledge base for matching solution | Automation-Agent | 2 min |
| 3 | If match found: auto-respond with resolution | Automation-Agent | 2 min |
| 4 | If no match: route to Operations-Agent | Operations-Agent | 2 min |
| 5 | For shipping issues: check tracking, provide ETA | Automation-Agent | 3 min |
| 6 | For returns/refunds: process according to policy | Operations-Agent | 5 min |
| 7 | Update customer on resolution | Automation-Agent | 2 min |
| 8 | Log ticket resolution to analytics | Automation-Agent | 2 min |

**Total:** ~19 min (auto) or ~19 min + Operations-Agent time

### W5: Inventory & Pricing Sync

**Trigger:** Every 2 hours OR when supplier price changes detected

| Step | Action | Agent | Duration |
|------|--------|-------|----------|
| 1 | Check supplier inventory levels via API/scrape | Automation-Agent | 10 min |
| 2 | Compare current store inventory vs supplier availability | Automation-Agent | 5 min |
| 3 | Mark out-of-stock products as "sold out" on store | Automation-Agent | 3 min |
| 4 | Check supplier price changes | Automation-Agent | 5 min |
| 5 | Calculate new margin at current store price | Automation-Agent | 2 min |
| 6 | Adjust store price if margin below threshold (< 20%) | Operations-Agent | 10 min |
| 7 | Re-price winning ad products for optimal ROAS | Marketing-Agent | 5 min |
| 8 | Log all changes to audit trail | Automation-Agent | 3 min |

**Total:** ~43 min

## Cross-System Coordination

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ Order Mgmt  │───▶│ Fulfillment │───▶│  Analytics  │
│             │    │             │    │             │
└─────────────┘    └─────────────┘    └─────────────┘
       │                  │                   │
       ▼                  ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ Supplier DB │◀──▶│ MCP Runtime │───▶│ Dashboard   │
└─────────────┘    └─────────────┘    └─────────────┘
```

## SLA & Escalation Matrix

| Priority | Response Time | Resolution Time | Escalation Path |
|----------|--------------|----------------|-----------------|
| P0 — Store down/checkout broken | 5 min | 15 min | On-call engineer |
| P1 — Order fulfillment failure | 10 min | 60 min | Operations-Agent lead |
| P2 — Customer complaint (shipping) | 30 min | 4 hours | Customer service lead |
| P3 — Supplier inventory issue | 1 hour | 24 hours | Supplier manager |
| P4 — Creative optimization | 1 day | 7 days | Sprint planning |

## Governance Rules

1. **Order Priority** — Fulfillment workflows have highest priority. Supplier selection optimized for speed + margin.
2. **Supplier Redundancy** — Every product has at least 2 suppliers configured. Automatic failover if primary fails.
3. **Pricing Discipline** — Auto-pricing never goes below 20% margin. Floor price enforced before any price update.
4. **Customer Communication** — All fulfillment updates trigger customer notification. No silent status changes.
5. **Creative Freshness** — Every product's ad creative refreshed every 14 days. Performance data determines go/no-go.
6. **Approval Gates** — Pricing changes > 10% require human review. Supplier switches require Operations-Agent confirmation.
7. **Traceability** — Every order traceable from purchase through delivery. Supplier lot tracking where available.
8. **Data Hygiene** — Old supplier data archived after 30 days. Product catalog cleaned of discontinued items weekly.
