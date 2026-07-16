# Product-Builder-Agent

> **Purpose:** Creates product assets — ebook updates, worksheets, toolkit additions — through systematic product creation, content development, and asset production.
> **Owner:** Digital-Products-Business

---

## Overview

The Product-Builder-Agent wraps the `ProductFactory` domain engine to create, revise, and archive digital product content. It parses opportunity briefs from the Product-Opportunity-Agent, generates full product content files (title, tagline, description, Gumroad listing, SEO keywords), and dispatches completed assets to downstream departments via the Decision-Executive DispatchEngine.

### Three Workflows

1. **Product Creation** — Takes an opportunity brief or CLI args, generates a complete product content file, optionally dispatches to downstream departments
2. **Asset Revision** — Updates an existing product (new version, description edit, price change) with revision tracking
3. **Version & Archive** — Manages product lifecycle: archive old versions, list product history, clean up stale assets

---

## Installation

```bash
# Navigate to agent directory
cd Agents/Product-Builder-Agent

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

### Workflow 1 — Create a product from an opportunity brief

```bash
python agent.py --brief path/to/brief.md
```

### Workflow 1 — Direct product creation

```bash
python agent.py --create \
    --product-type workbook \
    --title "My Product" \
    --topic "Anxiety Relief"
```

### Workflow 1 — Create and dispatch

```bash
python agent.py --brief path/to/brief.md --dispatch
python agent.py --create --product-type journal --title "My Journal" --dispatch
```

### Workflow 1 — Batch process all pending briefs

```bash
python agent.py --queue
```

### Workflow 2 — Revise an existing product

```bash
python agent.py --revision --product-id PROD-xxx --changes "Update description"
```

### Workflow 3 — Archive old products

```bash
python agent.py --archive
```

### Info commands

```bash
python agent.py --list-types       # Show all 16 supported product types
python agent.py --stats            # Factory statistics
python agent.py --list-products    # All products in the catalog
```

---

## Command Reference

| Flag | Type | Description |
|------|------|-------------|
| `--brief` | `str` | Path to opportunity brief markdown file |
| `--create` | `flag` | Create a new product (requires `--product-type`) |
| `--product-type` | `str` | Product type slug (e.g. `workbook`, `journal`, `template`) |
| `--title` | `str` | Product title for direct creation |
| `--topic` | `str` | Topic/keyword for content generation |
| `--queue` | `flag` | Batch process all pending briefs |
| `--revision` | `flag` | Revision mode (requires `--product-id`) |
| `--product-id` | `str` | Product ID for revision targeting |
| `--changes` | `str` | Description of changes for revision |
| `--archive` | `flag` | Archive management mode |
| `--dispatch` | `flag` | Dispatch completed product to downstream departments |
| `--list-types` | `flag` | List all available product types |
| `--stats` | `flag` | Show factory statistics |
| `--list-products` | `flag` | List all products in catalog |
| `--help` | `flag` | Show full help text |

---

## Architecture

```
Opportunity Brief → Product-Builder-Agent → ProductFactory → Product Content File
                                                      ↓
                                              DispatchEngine → Decision-Executive
```

The agent:
1. Reads an opportunity brief (or direct CLI args)
2. Passes parameters to `ProductFactory.generate()`
3. Writes the output content file to `output/product-content/`
4. Optionally dispatches via `DispatchEngine` to downstream departments

---

## Dependencies

- `python-dotenv` — Environment variable loading
- `product_factory.py` — Core product generation engine (repo-local)
- `dispatch_engine.py` — Cross-department dispatch (repo-local, optional)

See `requirements.txt` for the full list.

---

## Related Agents

| Agent | Relationship |
|-------|-------------|
| **Product-Opportunity-Agent** | Sends validated opportunity briefs as input |
| **Offer-Creation-Agent** | Receives completed product assets for offer packaging |
