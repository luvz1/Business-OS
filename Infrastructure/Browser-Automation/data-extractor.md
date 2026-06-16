# 🌐 Browser-Automation — Data Extractor

## Purpose

The **Data Extractor** extracts structured data from web pages — using CSS selectors, XPath, regex patterns, and page evaluation to transform unstructured web content into structured, usable data.

---

## Extraction Architecture

```
                    ┌─────────────────────────────────────┐
│            DATA EXTRACTOR              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Extraction Config         │   │
│  │  (schemas, selectors,       │   │
│  │   transforms)               │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │Selector │    │  Post-     │     │
│  │  Engine │    │  Processor │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Output Formatter        │    │
│  │  (JSON, CSV, structured)   │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Extraction Methods

| Method | Precision | Flexibility | Best For |
|---|---|---|---|
| **CSS Selectors** | High | Medium | Structured pages with class/id patterns |
| **XPath** | High | High | Complex DOM traversal |
| **Regex (on text)** | Medium | High | Unstructured text extraction |
| **Page Evaluate** | Very High | Very High | Dynamic content, JS-heavy pages |
| **Table Extraction** | High | Low | HTML tables |
| **Schema Detection** | Medium | High | Auto-discovery of data patterns |

---

## Extraction Configuration

```yaml
name: "extract-competitor-pricing"
selectors:
  pricing_card:
    selector: ".product-card"
    multiple: true
    fields:
      name:
        selector: ".product-name"
        type: text
      price:
        selector: ".price-value"
        type: text
        transform: "$remove($, '$'):trim()"
      features:
        selector: ".feature-list li"
        type: text_array
      rating:
        selector: ".star-rating"
        type: attribute
        attribute: "data-score"
        fallback: 0
      url:
        selector: "a.product-link"
        type: attribute
        attribute: "href"
page_evaluation:
  script: |
    () => ({
      totalProducts: document.querySelectorAll('.product-card').length,
      hasPagination: !!document.querySelector('.pagination'),
      pageTitle: document.title
    })
```

---

## Post-Processing Transforms

| Transform | Description | Example |
|---|---|---|
| **trim** | Strip whitespace | "  $49.99  " → "$49.99" |
| **lowercase** | Convert to lower | "Hello" → "hello" |
| **uppercase** | Convert to upper | "hello" → "HELLO" |
| **remove** | Remove substring | remove("$", "$49.99") → "49.99" |
| **parseInt** | Parse as integer | "1,234" → 1234 |
| **parseFloat** | Parse as float | "$49.99" → 49.99 |
| **dateParse** | Parse date string | "Jan 5, 2025" → ISO date |
| **join** | Join array with separator | ["a", "b"] → "a, b" |
| **regex** | Apply regex extraction | /price: (\d+)/ → match |

---

## Output Formats

| Format | Use Case | Example |
|---|---|---|
| **JSON** | Structured data storage | {"name": "Pro", "price": 49.99} |
| **CSV** | Spreadsheet import | name,price\nPro,49.99 |
| **Markdown** | Human-readable | | Pro | $49.99 | |
| **Structured Object** | Direct in-memory | Already structured for code use |

---

## Error Handling

| Error | Recovery | Data Quality Impact |
|---|---|---|
| **Element not found** | Try fallback selector | Missing field |
| **Selector ambiguous** | Return first match | Potential wrong data |
| **Page not loaded** | Retry with longer wait | Total extraction failure |
| **Dynamic content missing** | Wait and retry (up to 3x) | Missing data block |
| **Data type mismatch** | Coerce to expected type | Potential data quality issue |

---

## Data Quality Scoring

```
Quality Score = (Expected Fields - Missing Fields) / Expected Fields × 100

+ Completeness: All expected fields present?
+ Accuracy: Data matches expected types?
+ Freshness: Data is from current page state?
+ Consistency: No contradictory values?

Score < 80%: Flag for manual review
Score < 60%: Mark extraction as unreliable
```

---

## Governance

1. **Selector Robustness** — Every primary selector has a fallback. No single-selector dependency.
2. **Schema Validation** — Extracted data is validated against expected schema. Type enforcement required.
3. **Data Freshness** — Extracted data is timestamped. Stale data is flagged.
4. **Content Policy** — Extraction respects site terms. No extraction from prohibited pages.
5. **Volume Limits** — Per-site extraction volume limits prevent excessive load.
6. **Extraction Audit** — Every extraction is logged: URL, data size, quality score, duration.
7. **Selector Maintenance** — Selectors are tested weekly. Broken selectors are flagged for update.
8. **PII Detection** — Extracted data is scanned for PII. PII is automatically redacted unless explicitly needed.
