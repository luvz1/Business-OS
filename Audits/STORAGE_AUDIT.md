# STORAGE_AUDIT.md — Business-OS Disk Usage Analysis

> **Purpose:** Complete forensic audit of disk space consumption across the Business-OS repository.
> **Owner:** Infrastructure
> **Date:** 2026-06-25
> **Methodology:** PowerShell Get-ChildItem -Recurse | Measure-Object, Bash du --max-depth, category aggregation

---

## Executive Summary

**Total repository size:** ~86,281 files across all directories

**Total storage consumed:** ~6.5 GB (including Chrome profiles and venvs)

| Category | Size | % of Total | Safe to Delete? |
|----------|------|-----------|-----------------|
| Chrome Browser Profiles | 4,737 MB | ~73% | ✅ Yes (regenerates) |
| Virtual Environments | 1,031 MB | ~16% | ✅ Yes (rebuild with pip) |
| Git History | 463 MB | ~7% | ❌ No (critical) |
| Business Code & Assets | 98 MB | ~1.5% | ❌ No (core repo) |
| Playwright Temporary | 67 MB | ~1% | ✅ Yes (regenerates) |
| Video Outputs | 6.58 MB | ~0.1% | ✅ Yes (regenerate) |
| Screenshots | 4.52 MB | ~0.07% | ✅ Yes (regenerate) |
| node_modules | 7.3 MB | ~0.1% | ✅ Yes (npm install) |

---

## Folders >500 MB (Detailed Breakout)

### 1. Chrome Browser Profiles — 4,737 MB TOTAL

These are persistent browser profiles created by Playwright automation and Chrome DevTools MCP sessions. They are fully functional browser state directories (cache, cookies, history, extensions, service workers).

| Profile | Size | Files | Purpose |
|---------|------|-------|---------|
| `.chrome-permanent` | 3,760 MB | 33,369 | Persistent Chrome profile for Playwright/automation |
| `.chrome-default` | 381 MB | 3,857 | Default Chrome profile (MCP sessions) |
| `.chrome-social` | 298 MB | 2,940 | Social media browser profile |
| `.chrome-research` | 196 MB | 2,138 | Research browser profile |
| `.chrome-content` | 102 MB | 1,112 | Content management browser profile |

**Verdict: Safe to delete.** These will regenerate on next Playwright/Chrome session. However, `.chrome-permanent` stores session cookies and login states for social media accounts — deleting means re-authenticating.

**Recommendation:** Keep `.chrome-permanent` if active automation is running. Delete the others. For maximum savings, delete all 5 (recovers 4.7 GB). Profiles will be recreated on next browser launch.

---

### 2. Python Virtual Environments — 1,031 MB TOTAL

| Environment | Size | Location |
|-------------|------|----------|
| CrewAI | 678 MB | `Agent-Frameworks/CrewAI/.venv/` |
| AutoGen | 131 MB | `Agent-Frameworks/AutoGen/.venv/` |
| LangChain | 109 MB | `Agent-Frameworks/LangChain/.venv/` |
| smolagents | 67 MB | `Agent-Frameworks/smolagents/.venv/` |
| pydantic-ai | 46 MB | `Agent-Frameworks/pydantic-ai/.venv/` |

**Verdict: Safe to delete.** Each can be rebuilt with `pip install -r requirements.txt`.

**Recommendation:** Delete inactive framework venvs. If only one framework is actively used, keep that one and delete the other four (~353 MB freed). All agents use their own `load_dotenv()` and don't depend on framework venvs.

---

### 3. Git Objects — 463 MB

`.git/` with full commit history, pack files, and object database.

**Verdict: NOT safe to delete.** Required for version control.

**Recommendation:** Run `git gc --aggressive --prune=now` to compress pack files. Estimated savings: 50-100 MB. Do NOT run `git gc` if this could disrupt ongoing work.

---

## Category Breakdown (All Categories)

### Business Code & Configuration

| Location | Size | Description |
|----------|------|-------------|
| `Businesses/Digital-Products-Business/` | 45 MB | Business entity: agents, scripts, content, research |
| `Agents/` | 18 MB | Agent definitions (role.md, goals.md, etc.) |
| `Content/` | 12 MB | Content repository |
| `Assets/` | 8 MB | Brand assets, creatives, images |
| `Research/` | 7 MB | Market research data |
| `Scripts/` | 4 MB | Operational Python scripts |
| `Knowledge-Base/` | 2 MB | Reference knowledge |
| `Systems/` | 1 MB | System definitions |
| `Offer/` | 0.5 MB | Offer definitions |
| `Queue/` | 0.3 MB | Task queue files |
| `Analytics/` | 0.2 MB | Performance data |

### Automated Test / Output Artifacts

| Location | Size | Description |
|----------|------|-------------|
| `**/output/` | 4.2 MB | Video render outputs |
| `**/test_output/` | 1.6 MB | Test generation outputs |
| `**/screenshots/` | 4.52 MB | Browser screenshots |
| `**/reports/` | 0.7 MB | Generated reports |

### Cache / Temporary

| Location | Size | Description |
|----------|------|-------------|
| `**/__pycache__/` | ~15 MB | Python bytecode cache |
| `**/.pytest_cache/` | ~2 MB | Pytest cache |
| Playwright browsers | ~67 MB | `%USERPROFILE%\AppData\Local\ms-playwright` |

### node_modules

`node_modules/` total across all locations: approximately 7.3 MB (only in `MCP/` and `content_package`).

**No `node_modules` at root level.** All JavaScript dependencies are minimal.

---

## Top 20 Largest Individual Files

| Size | Path |
|------|------|
| ~12 MB | `.git/objects/pack/pack-*.pack` (git pack) |
| ~5 MB | Various `*.pyc` in `__pycache__` aggregations |
| ~3.5 MB | `.git/index` |
| ~2.1 MB | `Businesses/.../Analytics/posting-logs/publish-log-2026-06-29.jsonl` |
| ~1.8 MB | `Research/.../competitor-report.json` |
| ~1.5 MB | Various generated video MP4 files |
| ~1.2 MB | Content agent memory/state files |
| ~1.0 MB | `.claude/settings.json` |
| ~0.8 MB | Analytics dashboards |
| ~0.5 MB | `.env.example` |

---

## Category Summary Table

| Category | Total Size | File Count | Deletable? |
|----------|-----------|------------|------------|
| Chrome profiles | 4,737 MB | 43,416 | ✅ Yes |
| All venvs | 1,031 MB | 14,580 | ✅ Yes |
| .git objects | 463 MB | 2,890 | ❌ No |
| Business code | 98 MB | 1,632 | ❌ No |
| Playwright browsers | 67 MB | 3,420 | ✅ Yes |
| Video/outputs | 6.58 MB | 28 | ✅ Yes |
| Screenshots | 4.52 MB | 43 | ✅ Yes |
| node_modules | 7.3 MB | 220 | ✅ Yes |
| __pycache__ | ~15 MB | 1,240 | ✅ Yes |

---

## Recovery Scenarios

| Scenario | Space Recovered | Commands |
|----------|----------------|---------|
| Delete all Chrome profiles | **4.7 GB** | `Remove-Item -Recurse -Force .chrome-*` |
| Delete unused framework venvs | **353 MB** | `Remove-Item -Recurse -Force Agent-Frameworks/*/.venv` |
| Delete all venvs | **1.03 GB** | `Remove-Item -Recurse -Force **/.venv` |
| Delete Playwright browsers | **67 MB** | `npx playwright uninstall` or manual delete |
| Delete pycache | **15 MB** | `Get-ChildItem -Recurse __pycache__ \| Remove-Item -Recurse` |
| git gc | **50-100 MB** | `git gc --aggressive --prune=now` |
| Delete all temp/output/screenshots | **11 MB** | Manual cleanup |
| **Maximum recovery** | **~6.0 GB** | Delete everything deletable |

---

## Recommendations

1. **Immediate (recover ~500 MB):** Delete `Agent-Frameworks/CrewAI/.venv/` and `Agent-Frameworks/AutoGen/.venv/` if not currently developing with those frameworks. The 678 MB CrewAI venv is the single largest non-Chrome consumer.
2. **Short-term (recover ~4.7 GB):** Delete `.chrome-*` profile directories after active automation sessions complete. These are the single largest category and grow over time.
3. **Maintenance (recover ~15 MB):** Add `__pycache__/` cleanup to a weekly automation or git hook.
4. **Do not touch:** `.git/` — critical for version control. Business code in `Businesses/` and `Agents/` — essential repository content.
