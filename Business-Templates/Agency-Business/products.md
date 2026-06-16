# 🏢 Agency Business — Products

> **Service Lines & Delivery** — Connected to 🔬 Research · 🛠️ Product · ✍️ Content · 📣 Marketing · ⚙️ Operations · 🤖 Automation

---

## 1. Service Line Catalog

| Service Type | Examples | Delivery Model | Lead Agent |
|---|---|---|---|
| Strategy & Consulting | Marketing strategy, growth roadmap, tech audit | Consulting hours / Retainer | 🛠️ Product |
| Execution Services | Campaign management, content production, development | Project-based / Retainer | ⚙️ Operations |
| Managed Services | Ongoing SEO, social management, analytics reporting | Monthly retainer | 🤖 Automation |
| Training & Workshops | Team training, capability building | Per session | ✍️ Content |
| Audits & Assessments | Competitive audit, tech stack review, funnel analysis | Fixed scope | 🔬 Research |

---

## 2. Delivery Framework per Agent

| Phase | Agent | Deliverables | Workflow Reference |
|---|---|---|---|
| Discovery & Research | 🔬 Research | Research report, competitor analysis, opportunity map | `workflows.md` |
| Strategy & Planning | 🛠️ Product | Project plan, timeline, resource allocation | `workflows.md` |
| Content & Creative | ✍️ Content | Copy, designs, campaign assets | `task-queue.md` |
| Launch & Management | 📣 Marketing | Campaign execution, channel management | `task-queue.md` |
| Operations & QA | ⚙️ Operations | Deliverable review, milestone tracking | `task-queue.md` |
| Reporting & Automation | 🤖 Automation | Dashboard setup, automated reports | `automation-status.md` |

---

## 3. Quality Control Gates

| Gate | Review Type | Owner | Artifact |
|---|---|---|---|
| Strategy Review | Client-facing plan validation | 🛠️ Product | Strategy document |
| Creative Review | Visual and copy quality check | ✍️ Content | Creative assets |
| Compliance Review | Legal, brand, regulatory check | ⚙️ Operations | Compliance checklist |
| Client Approval | Final sign-off | 📣 Marketing | Approval form |
| Performance Review | Results vs. KPIs | 🤖 Automation | Performance report |

---

## 4. Client-Task Mapping

Each client engagement maps to tasks in the Business-OS task queue:

```
Client Onboarding Task → ⚙️ Operations
Weekly Status Task → 📣 Marketing (client communication)
Deliverable Production Tasks → 🛠️ Product / ✍️ Content
QA Review Tasks → ⚙️ Operations
Reporting Task → 🤖 Automation
Invoice Task → 🤖 Automation
```

---

## 5. Agent Ownership Matrix

| Service Line | Research | Product | Content | Marketing | Operations | Automation |
|---|---|---|---|---|---|---|
| Strategy Consulting | 🔬 Support | 🛠️ Lead | — | 📣 Support | ⚙️ Support | — |
| Creative Services | 🔬 Support | — | ✍️ Lead | 📣 Support | ⚙️ Lead | 🤖 Support |
| Marketing Services | 🔬 Support | 🛠️ Support | ✍️ Support | 📣 Lead | ⚙️ Lead | 🤖 Support |
| Managed Services | 🔬 Support | 🛠️ Support | ✍️ Support | 📣 Lead | ⚙️ Lead | 🤖 Lead |
| Training | 🔬 Support | 🛠️ Lead | ✍️ Support | 📣 Support | ⚙️ Support | 🤖 Support |

---

## 6. Reporting Structure

| Report Type | Cadence | Agent | Dashboard View |
|---|---|---|---|
| Weekly Status Report | Weekly | 🤖 Automates | `system-overview.md` |
| Monthly Performance | Monthly | 📣 Marketing | `memory-status.md` |
| Quarterly Business Review | Quarterly | 📣 Marketing | `active-agents.md` |
| Campaign Wrap Report | Per campaign | 🤖 Automation | `automation-status.md` |
| Client Health Score | Weekly | ⚙️ Operations | `task-queue.md` |

---

*Service lines managed via workflows.md and task-queue.md. Client knowledge stored in memory-status.md.*
