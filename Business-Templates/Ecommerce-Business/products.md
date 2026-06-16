# 🛒 Ecommerce Business — Products

> **Product Catalog & Development** — Connected to 🔬 Research · 🛠️ Product · ✍️ Content · 📣 Marketing · ⚙️ Operations · 🤖 Automation

---

## 1. Product Catalog Structure

| Category | Examples | SKU Count | Margin Target | Owner |
|---|---|---|---|---|
| Hero Products | Bestsellers, signature items | 3-10 | ≥60% | 🛠️ Product |
| Core Line | Standard catalog items | 10-100 | ≥50% | 🛠️ Product |
| Entry / Loss Leaders | Low-cost acquisition items | 3-5 | ≥20% | 📣 Marketing |
| Bundles | Curated product combinations | 5-20 | ≥55% | 🛠️ Product |
| Seasonal | Time-limited offerings | 5-15 | ≥50% | 📣 Marketing |

---

## 2. Sourcing & Development by Agent

| Stage | Agent | Activities | Dashboard Reference |
|---|---|---|---|
| Product Research | 🔬 Research | Demand analysis, competitor pricing, trend identification | `active-agents.md` |
| Sourcing & Sampling | 🛠️ Product | Supplier qualification, sample review, cost negotiation | `workflows.md` |
| Content & Listing | ✍️ Content | Product copy, photography brief, SEO optimization | `task-queue.md` |
| Listing Optimization | 📣 Marketing | Category placement, keyword strategy, A+ content | `task-queue.md` |
| Inventory Setup | ⚙️ Operations | Stock levels, warehouse allocation, reorder points | `task-queue.md` |
| Fulfillment Automation | 🤖 Automation | Order routing, label generation, tracking sync | `automation-status.md` |

---

## 3. Inventory Management

| Function | Frequency | Agent | Automation |
|---|---|---|---|
| Stock Level Sync | Real-time | 🤖 Automation | ✅ Automated |
| Low Stock Alerts | Daily | 🤖 Automation | ✅ Automated |
| Cycle Counts | Monthly | ⚙️ Operations | ⚡ Partially automated |
| Dead Stock Review | Quarterly | 🛠️ Product | 🟡 Manual |
| Reorder Generation | Threshold-based | 🤖 Automation | ✅ Automated |

---

## 4. Listing Optimization Standards

| Element | Requirement | Owner |
|---|---|---|
| Title | ≤70 chars, keyword-rich, brand name included | ✍️ Content |
| Description | ≥300 words, benefits-focused, bullet points | ✍️ Content |
| Images | White background + 3 lifestyle minimum | 🛠️ Product |
| Video | 15-60 sec product showcase | 🛠️ Product |
| A+ Content | Enhanced brand story + comparison chart | ✍️ Content |
| Reviews | ≥10 reviews for social proof | ⚙️ Operations |

---

## 5. Performance Analysis

| Metric | Target | Tracked By | Dashboard View |
|---|---|---|---|
| Sales Velocity | ≥X units/month | ⚙️ Operations | `system-overview.md` |
| Profit Margin per SKU | ≥50% | 🛠️ Product | `task-queue.md` |
| Return Rate | ≤15% | ⚙️ Operations | `automation-status.md` |
| Best Seller Rank | Top 1% in category | 📣 Marketing | `memory-status.md` |
| Inventory Turnover | ≥4×/year | ⚙️ Operations | `active-agents.md` |

---

## 6. Agent Ownership Matrix

| Product Type | Research | Product | Content | Marketing | Operations | Automation |
|---|---|---|---|---|---|---|
| Hero Products | 🔬 Support | 🛠️ Lead | ✍️ Support | 📣 Lead | ⚙️ Support | 🤖 Support |
| Core Line | 🔬 Support | 🛠️ Lead | ✍️ Lead | 📣 Support | ⚙️ Support | 🤖 Support |
| Bundles | 🔬 Support | 🛠️ Lead | ✍️ Support | 📣 Support | ⚙️ Support | 🤖 Support |
| Seasonal | 🔬 Support | 🛠️ Support | ✍️ Support | 📣 Lead | ⚙️ Lead | 🤖 Support |

---

## 7. Product Lifecycle

```
Research → Sourcing → Listing → Launch → Optimize → Mature → Retire
```

Each stage tracked in `task-queue.md`. Product decisions stored in `memory-status.md`.

---

*Product management tracked via workflows.md and task-queue.md. Product data stored in memory-status.md.*
