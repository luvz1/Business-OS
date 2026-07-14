# Brand Quality Gates

> **Purpose:** Automated brand compliance validators — pre-publish and scheduled checks
> **Owner:** Brand Guardian

---

## Gates

| # | Gate | File | What it checks |
|---|------|------|----------------|
| 1 | **Color Validator** | `color_validator.py` | RGB distance from brand palette (#4A9E8E, #8CBEB2, #E8A87C) in CSS/HTML/JSON/MD |
| 2 | **Brand Compliance** | `brand_compliance.py` | Logo files, CSS variables, fonts, OG tags, favicon, guidelines, gate self-check |

## Usage

```bash
# Color validator — full scan
python Brand/Quality-Gates/color_validator.py

# Color validator — single file
python Brand/Quality-Gates/color_validator.py --file index.html

# Color validator — JSON output
python Brand/Quality-Gates/color_validator.py --json

# Brand compliance — all checks
python Brand/Quality-Gates/brand_compliance.py

# Brand compliance — verbose
python Brand/Quality-Gates/brand_compliance.py --verbose

# Brand compliance — JSON
python Brand/Quality-Gates/brand_compliance.py --json

# Both gates (full pre-publish check)
python Brand/Quality-Gates/color_validator.py && python Brand/Quality-Gates/brand_compliance.py
```

## Integration

- Both gates run in the **Weekly Brand Audit** GitHub Action
- Run locally as a pre-publish hook
- Results are logged to `Analytics/reports/`

## Scoring

- **Color Validator:** 100 - (violations × 2). Each non-brand color = -2 points.
- **Brand Compliance:** 100 - (errors × 15 + warnings × 5). Weighted by severity.

Both must score 100% to pass the pre-publish gate.
