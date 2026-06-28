# Reddit Division — Tools

> **Purpose:** Document the tools, APIs, and MCP servers available to the Reddit Division.
> **Owner:** Marketing Architecture

---

## Python Dependencies

The Reddit Division is a pure Python module with stdlib-only dependencies for core operations.

| Module | Purpose | Required | Fallback Behavior |
|--------|---------|----------|-------------------|
| `json` | Serialization/deserialization of briefs and decisions | Yes | N/A |
| `os` | File path manipulation, directory creation | Yes | N/A |
| `sys` | Path insertion for project root imports | Yes | N/A |
| `argparse` | CLI argument parsing | Yes (CLI only) | N/A |
| `datetime` | Timestamp generation for briefs | Yes | N/A |
| `typing` | Type hints | Yes | N/A |
| `pathlib` | Path resolution for project root | Yes | N/A |

## Internal Modules

| Module | Import Path | Purpose | Fallback |
|--------|-------------|---------|----------|
| PDE | `Marketing.pde` | Decision making, production requirements, validation | Graceful degradation — all PDE functions have try/except wrappers |
| Platform Rules | `Scripts.platform_rules` | Constraint validation, formatting guidelines | Graceful degradation — constraint checks skip if unavailable |

## Strategic Data Tables (Hardcoded)

All Reddit strategy is driven by internal lookup tables — no external APIs or LLM calls:

| Table | Type | Purpose |
|-------|------|---------|
| `_CONTENT_TYPE_SUBREDDITS` | dict[str, list[str]] | Maps content types to subreddit name templates |
| `_CONTENT_TYPE_POST_TYPES` | dict[str, dict] | Maps content types to post type recommendations |
| `_BEST_POSTING_TIMES` | dict[str, list[str]] | Optimal posting times by day type |
| `_FLAIR_RECOMMENDATIONS` | dict[str, list[str]] | Flair suggestions per content type |
| `_COMMUNITY_RULES` | list[str] | Reddit-wide community guidelines |

## Functions

| Function | Returns | Purpose |
|----------|---------|---------|
| `suggest_subreddits(content_type, topic, product_name)` | `list[str]` | Generate subreddit suggestions with placeholder resolution |
| `suggest_post_type(content_type)` | `dict` | Post type recommendation (text, image_video, mixed) |
| `suggest_best_timing()` | `dict` | Best posting times (weekday/weekend) |
| `suggest_flairs(content_type)` | `list[str]` | Recommended flair tags |
| `get_title_guidelines()` | `list[str]` | Reddit title best practices |
| `get_community_guidelines()` | `list[str]` | Community rules for content strategy |
| `build_engagement_strategy(content_type, post_type)` | `dict` | Engagement plan (comment strategy, monitoring, escalation) |
| `build_reddit_content_brief(decision, ...)` | `dict` | Core function — builds enriched content brief from PlatformDecision |
| `run_pipeline(...)` | `int` | Full orchestration: PDE → enrichment → validation |

## MCP Servers

The Reddit Division does not directly use any MCP servers. It operates as a deterministic data transformation layer.

| MCP Server | Used By | Why Not Direct |
|------------|---------|----------------|
| `resend` | N/A | Email is not part of the Reddit pipeline |
| `woopsocial` | Publishing-Agent | Publishing happens downstream |
| `firecrawl` | Research-Agent | Research happens upstream |
| `notebooklm` | Research-Agent | Research happens upstream |

## CLI Interface

```bash
python -m Marketing.divisions.reddit.agent \
    --research path/to/research_package.json \
    --product-brief path/to/product_brief.json \
    [--platform-decision path/to/platform_decision.json] \
    [--output-dir Businesses/Digital-Products-Business/Marketing/PDE/output/]
```

### Flags

| Flag | Required | Description |
|------|----------|-------------|
| `--research` | Yes* | Path to research_package.json |
| `--product-brief` | Yes* | Path to product_brief.json |
| `--platform-decision` | No | Path to existing PlatformDecision.json |
| `--output-dir` | No | Output directory (default: Businesses/Digital-Products-Business/Marketing/PDE/output) |

* `--platform-decision` can substitute for `--research` + `--product-brief` when a decision already exists.
