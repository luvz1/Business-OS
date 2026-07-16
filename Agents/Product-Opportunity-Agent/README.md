# Product-Opportunity-Agent

> **Purpose:** Identifies market gaps from research intelligence, validates opportunities against a weighted scoring model, and produces actionable briefs for the Product-Builder-Agent.
> **Owner:** Digital-Products-Business

---

## Overview

The Product-Opportunity-Agent is the discovery engine of the Product Factory department. It consumes research intelligence from the Research Agent and Content Strategy pipeline, scores potential product opportunities against a weighted model (demand 40%, feasibility 30%, revenue 30%), and generates validated briefs that the Product-Builder-Agent turns into finished product content.

### Three Workflows

1. **Daily Opportunity Pipeline Review** — Fetches pending briefs from the intelligence pipeline, analyses them against the product catalog, scores each opportunity, and selects the top 1-3 for hand-off to Product-Builder-Agent
2. **Opportunity Validation** — Validates a single brief against the scoring model, either promoting it to a full product brief, flagging it for further research, or archiving it if it doesn't meet the threshold
3. **Weekly Recommendation Batch** — Aggregates all scored opportunities from the week, ranks them by composite score, generates a summary report, and hands off to the COO-Agent

---

## Installation

```bash
# Navigate to agent directory
cd Agents/Product-Opportunity-Agent

# Create virtual environment
python -m venv .venv

# Activate (Windows)
.venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
copy ..\..\.env.example .env
# Edit .env with your API keys
```

---

## Usage

### Workflow 1 — Daily pipeline review

```bash
python agent.py --daily
```

Fetches pending briefs from `Research/Intelligence/`, cross-references with the product catalog, scores each opportunity, and writes validated briefs to the daily queue.

### Workflow 2 — Validate a specific brief

```bash
python agent.py --validate path/to/brief.md
```

Scores the brief against demand, feasibility, and revenue criteria. Promotes to briefs directory if score > 7/10, flags for research if 4-7, archives if < 4.

### Workflow 2 — Batch validate all pending briefs

```bash
python agent.py --queue
```

### Workflow 3 — Weekly aggregation and report

```bash
python agent.py --weekly
```

Aggregates all scored opportunities, generates a ranked report, and dispatches it to the COO-Agent.

### Info commands

```bash
python agent.py --list-validated   # Show all validated briefs
python agent.py --list-briefs      # Show all pending briefs
python agent.py --stats            # Agent statistics
```

---

## Command Reference

| Flag | Type | Description |
|------|------|-------------|
| `--daily` | `flag` | Daily opportunity pipeline review |
| `--validate` | `str` | Path to a brief file for single validation |
| `--queue` | `flag` | Batch validate all pending briefs |
| `--weekly` | `flag` | Weekly aggregation and ranked report |
| `--list-validated` | `flag` | Show all validated opportunity briefs |
| `--list-briefs` | `flag` | Show all pending briefs |
| `--stats` | `flag` | Show agent statistics |
| `--help` | `flag` | Show full help text |

---

## Scoring Model

| Criterion | Weight | Description |
|-----------|--------|-------------|
| **Demand** | 40% | Search volume, trend trajectory, audience need signals |
| **Feasibility** | 30% | Production complexity, existing assets, time to market |
| **Revenue** | 30% | Price point, market willingness to pay, competitive landscape |

**Thresholds:**
- Score ≥ 7/10 → Promote to product brief (hand-off to Product-Builder-Agent)
- Score 4-7/10 → Flag for further research
- Score < 4/10 → Archive

---

## Architecture

```
Research Intelligence → Product-Opportunity-Agent → Score → Validated Brief
                              ↓                        ↓          ↓
                     Product Catalog           Threshold Check   Archive
                              ↓
                   Product-Builder-Agent
```

---

## Dependencies

- `python-dotenv` — Environment variable loading
- `provider.py` — LLM provider bridge for AI-powered scoring (repo-local, optional)

See `requirements.txt` for the full list.

---

## Related Agents

| Agent | Relationship |
|-------|-------------|
| **Product-Builder-Agent** | Receives validated opportunity briefs for product creation |
| **COO-Agent** | Receives weekly recommendation reports |
