# Gumroad Manager V2

> **Purpose:** Full Gumroad API integration for product listing, updating, and analytics.
> **Owner:** Product Agent / Gumroad Intelligence
> **Status:** 🟢 Operational — API v2 client, product manager, analytics sync

---

## Architecture

```
Gumroad Manager V2
├── gumroad_client.py     — Core REST API client (auth, CRUD, pagination)
├── gumroad_manager.py    — High-level manager (products, analytics, dispatch)
├── reports/              — Generated reports and catalog snapshots
└── README.md             — This file
```

## API Credentials

- **API Key:** `GUMROAD_API_KEY` in root `.env`
- **Base URL:** `https://api.gumroad.com/v2`
- **Auth:** Bearer token

## Usage

### Quick Health Check

```bash
python Products/Gumroad/gumroad_client.py --mode health
```

### List Products

```bash
python Products/Gumroad/gumroad_client.py --mode products --json
```

### Fetch Sales

```bash
python Products/Gumroad/gumroad_client.py --mode sales
```

### Full Manager Sync

```bash
python Products/Gumroad/gumroad_manager.py --mode sync
```

### Generate Daily Report

```bash
python Products/Gumroad/gumroad_manager.py --mode report
```

### View Store Statistics

```bash
python Products/Gumroad/gumroad_manager.py --mode stats
```

## Python Usage

```python
from gumroad_client import GumroadClient
from gumroad_manager import GumroadManager

# Raw API access
client = GumroadClient()
products = client.list_products()

# High-level operations
manager = GumroadManager()
report = manager.generate_daily_report()
sync_result = manager.sync_all()
```

## Gumroad Store

| Field | Value |
|-------|-------|
| **Store URL** | https://blueprintstudios.gumroad.com |
| **Daily Revenue Target** | $71 |
| **Products** | 3 published, 1 draft/test |
| **Total Sales** | 0 |

### Products

| Product | Price | ID (abbreviated) |
|---------|-------|-------------------|
| The Calm Mind Blueprint | $25.00 | `bCmzbdWNTVTw...` |
| Calm Mind Blueprint Toolkit | $17.00 | `9yDsOJ2lqxjE...` |
| Wellness Report Canva Template | $10.00 | `pYr9LP63QE_C...` |
| pic (draft/test) | $15.00 | `8tzTkFso9gz_...` |

## Output Files

| Path | Content |
|------|---------|
| `Products/Gumroad/reports/catalog-YYYY-MM-DD.json` | Product catalog snapshot |
| `Products/Gumroad/reports/report-YYYY-MM-DD.json` | Daily analytics report |
| `Analytics/revenue/gumroad-YYYY-MM-DD.json` | Revenue report (shared) |
| `Products/Gumroad/operations.jsonl` | Operation audit log |

## Integration Points

- **Gumroad Intelligence Agent** — Receives report/sync data via file output
- **Design Pipeline** — Product briefs reference Gumroad publishing
- **Product Factory** — Generated products get Gumroad listing tasks
- **Dispatch Engine** — Processes Gumroad-related inbox directives
- **Revenue Tracking** — Reports feed into Analytics/revenue/
