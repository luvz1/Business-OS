# Reddit Division — Workflows

> **Purpose:** Document standard operating workflows for the Reddit Division.
> **Owner:** Marketing Architecture

---

## Workflow 1: Full Pipeline (Research → Brief)

**When:** PDE decision not yet available. Research and product brief are the starting point.

**Trigger:** CLI invocation with `--research` and `--product-brief` flags.

**Sequence:**

```
1. Load research_package.json              # load_research(research_path)
2. Load product_brief.json                 # load_product_brief(product_brief_path)
3. Run PDE make_decision()                 # produces PlatformDecision dict
4. Validate PlatformDecision               # validate_decision() — warns on errors, continues
5. Write PlatformDecision to disk          # platform_decision_reddit_<id>.json
6. Enrich with Reddit strategy             # build_reddit_content_brief(decision)
7. Write reddit_content_brief.json         # reddit_content_brief_<id>.json
8. Write production_requirements.json      # production_requirements_reddit_<id>.json
9. Run constraint validation               # check_constraints() from platform_rules
10. Report results (pass/fail)             # stdout summary
```

**Output files:**
- `{output_dir}/platform_decision_reddit_<id>.json`
- `{output_dir}/reddit_content_brief_<id>.json`
- `{output_dir}/production_requirements_reddit_<id>.json`

**Exit codes:** 0 = success, 1 = failure

---

## Workflow 2: Enrich Existing Decision (Brief Only)

**When:** PlatformDecision already exists and needs Reddit enrichment.

**Trigger:** CLI invocation with `--platform-decision` flag (optionally with `--output-dir`).

**Sequence:**

```
1. Load PlatformDecision from JSON        # json.load(platform_decision_path)
2. Enrich with Reddit strategy             # build_reddit_content_brief(decision)
3. Write reddit_content_brief.json         # reddit_content_brief_<id>.json
4. Write production_requirements.json      # via PDE build_production_requirements()
5. Run constraint validation               # check_constraints() from platform_rules
6. Report results                          # stdout summary
```

**Note:** This workflow skips PDE decision-making entirely. The PlatformDecision must already be valid.

---

## Workflow 3: Programmatic Integration (Python API)

**When:** Called from another Python module (e.g., Content-Agent, orchestration script).

```python
from Marketing.divisions.reddit.agent import build_reddit_content_brief

# Already have a PlatformDecision dict
brief = build_reddit_content_brief(
    decision=platform_decision,
    output_brief=True,
    output_dir="Businesses/Digital-Products-Business/Marketing/PDE/output/",
)
# brief["reddit_strategy"] contains all Reddit-specific data
```

---

## Workflow 4: Constraint Validation Standalone

**When:** Need to validate a Reddit content idea against platform constraints.

```python
from Scripts.platform_rules import check_constraints

results = check_constraints("Your content text here", "reddit", "reddit_post")
for r in results:
    if not r["valid"]:
        print(f"FAIL: {r['check']} — {r['detail']}")
```

---

## Error Handling

| Failure Point | Error Output | Recovery |
|---------------|-------------|----------|
| PDE not importable | `[Reddit-Division] ERROR: Marketing.pde not importable.` | Use `--platform-decision` flag |
| platform_rules not importable | `[Reddit-Division] WARNING: Scripts.platform_rules not importable.` | Constraint checks skipped — pipeline continues |
| Invalid JSON input | `[Reddit-Division] ERROR: Failed to load PlatformDecision: {error}` | Fix input file, retry |
| Missing input files | `[Reddit-Division] ERROR: PlatformDecision file not found: {path}` | Provide correct path |
| No inputs provided | `[Reddit-Division] ERROR: No research, product brief, or platform decision provided.` | Provide required inputs |
| PDE decision fails | `[Reddit-Division] ERROR: PDE failed to produce a decision.` | Check PDE inputs |
| Brief build fails | `[Reddit-Division] ERROR: No PlatformDecision provided.` | Ensure decision dict is non-empty |

## Pipeline Routing

```
Research-Agent ──→ Reddit Division ──→ Content-Agent ──→ Social-Copy-Writer
      ↑                 ↓                    ↓
  research_pkg   reddit_content_brief    content_brief.json
                 production_requirements
```

The Reddit Division sits between Research/PDE and Content-Agent:
1. **Input**: PlatformDecision (from PDE) + optional research/product brief
2. **Process**: Enrich with Reddit-specific strategy
3. **Output**: `reddit_content_brief.json` + `production_requirements.json`
4. **Consumer**: Content-Agent (routes to Social-Copy-Writer for Reddit posts)
