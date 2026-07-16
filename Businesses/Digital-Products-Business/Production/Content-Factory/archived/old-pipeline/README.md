# Old Pipeline — Archived

> **Purpose:** Archived copy of the old content pipeline (engine.py) for reference.
> **Owner:** Business-OS
> **Archived:** 2026-07-15
> **Status:** ❌ Replaced by `Products/Factory/` Product Creation Pipeline

## Why Archived

The old engine.py pipeline had a 56.5% hallucination rate, used template-string generation, and never published anything reliably. It has been replaced by the 25-step Product Creation Pipeline in `Products/Factory/generation_pipeline.py`.

## Contents

| File | Size | Purpose |
|------|------|---------|
| `engine.py` | 59KB | Main old orchestrator — 9 phases, template generation |
| `legacy_engine.py` | 58KB | Legacy version of the engine |
| `daily_automation.py` | 26KB | Daily Playwright-based automation |
| `automation-content-publisher.py` | 52KB | Content publishing automation |
| `automation-playwright.py` | 23KB | Playwright browser automation |
| `daily_content.py` | 18KB | Daily content generation |
| `activate_sequences.py` | 8KB | Sequence activation |
| `daily-report.py` | 9KB | Daily reporting script |
| `launch-chrome.bat` | 383B | Chrome launch helper |
| `make_quote_image.py` | 1KB | Quote image generator |

## Replaced By

- **Product Creation (25-step):** `Products/Factory/product_factory.py` + `generation_pipeline.py`
- **Content Marketing (video):** `Production/Content-Factory/pipeline.py` + `Publishing-Execution-Manager/`
- **Design:** `Design/design_pipeline.py` + `Design/Product-Factory/`
- **Publishing:** `Production/Publishing-Execution-Manager/` + WoopSocial MCP
