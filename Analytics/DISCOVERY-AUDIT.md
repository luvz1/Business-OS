# Discovery Audit & Migration Plan

> **Purpose:** Complete Phase 2-4 audit of all repository assets, classifying ownership and producing an actionable migration plan for Digital Products Business.
> **Owner:** Repository Architecture
> **Status:** Awaiting approval — Phases 5-6 (execution + validation) pending user sign-off.

---

## Phase 1 Summary: Inventory Complete

Three parallel search sweeps across the entire repository, supplemented by manual verification of every root-level directory. All assets cataloged.

---

## Phase 2: Dependency Map — Asset Classification

Every asset classified as **Shared Infrastructure** (reusable by multiple businesses) or **Digital Products Business-specific** (Calm Mind Blueprint only).

### 2.1 Shared Infrastructure (STAYS at root)

| Asset | Path | Why Shared |
|-------|------|------------|
| **Content Agent** | `Agents/Content-Agent/` | Template/LLM content generation framework — reusable |
| **Media Agent** | `Agents/Media-Agent/` | Media generation orchestration — reusable |
| **Publishing Agent** | `Agents/Publishing-Agent/` | Publishing framework — reusable |
| **Research Agent** | `Agents/Research-Agent/` | Research workflows — reusable |
| **All Other Agents** | `Agents/{Finance,Sales,Marketing,Operations,Product,Launch,Video,Automation}/` | Domain agents — each reusable |
| **Shared Env** | `Agents/Shared/env.py` | Env loading utility — all agents use it |
| **Agent Frameworks** | `Agent-Frameworks/` | Framework experiment sandboxes — reusable |
| **Automations** | `Automations/` | Trigger maps, definitions, integration docs — reusable |
| **Engine** | `engine.py` | Root-level orchestration engine — business-agnostic |
| **Systems** | `Systems/Execution-Engine/` | Daemon, orchestrator, phases — shared runtime |
| **Templates** | `Templates/` | Reusable document templates |
| **Stack** | `Stack/` | Technology registry — shared |
| **Infrastructure** | `Infrastructure/` | Technical docs, APIs, deployments — shared |
| **Knowledge Base** | `Knowledge-Base/` | Reference knowledge — shared |
| **Dashboard** | `Dashboard/` | System health — shared |
| **MCP** | `MCP/` | MCP configuration — shared |
| **Skills** | `Skills/` | Skill inventory — shared |
| **Docs** | `docs/` | Governance — shared |
| **Memory** | `Memory/` | Persistent context — shared |
| **Research Script** | `Scripts/research.py` | Research tool — parameterizable (Calm Mind refs are defaults) |
| **Automation Loop** | `Scripts/automation_loop.py` | Automation runner — shared |
| **Marketing Engine** | `Marketing/pde.py` | PDE engine — shared infrastructure |
| **Marketing Divisions** | `Marketing/divisions/` | Platform division agents (Reddit) — shared |
| **Brand Assets** | `Assets/Branding/` | Brand_style.json — duplicates business-specific copy |
| **Asset Directories** | `Assets/{Creatives,Hooks,Lead-Magnets,Offers,Scripts}/` | README-only — content lives in business dirs |

### 2.2 Digital Products Business-Specific Assets (MOVE INTO Business Directory)

#### Group A: Owned by infrastructure code (high touch — path updates required)

| # | Current Path | Target Path | Dependency Type |
|---|-------------|-------------|-----------------|
| A1 | `Research/` (entire directory) | `Businesses/Digital-Products-Business/Research/` | Imported by `content_pipeline/research_brief_builder.py`, `engine.py`, `Scripts/research.py` |
| A2 | `Queue/` (entire directory) | `Businesses/Digital-Products-Business/Queue/` | Referenced by `engine.py`, `Systems/Execution-Engine/orchestrator.py`, `phase4_distribution.py`, `daily_poster.py`, `publishing_orchestrator.py` |
| A3 | `Scripts/posting/` | `Businesses/Digital-Products-Business/Scripts/posting/` | Standalone — but publishing_orchestrator.py references Queue/ |
| A4 | `Marketing/PDE/` | `Businesses/Digital-Products-Business/Marketing/PDE/` | PDE engine reads from here |
| A5 | `Marketing/platform_configs/` | `Businesses/Digital-Products-Business/Marketing/platform_configs/` | Calm Mind platform configs |
| A6 | `Marketing/schemas/` | `Businesses/Digital-Products-Business/Marketing/schemas/` | PDE/output schemas |

#### Group B: Content/data assets (no code imports — safe move)

| # | Current Path | Target Path | Dependency Type |
|---|-------------|-------------|-----------------|
| B1 | `Products/Calm-Mind-Blueprint/` | `Businesses/Digital-Products-Business/Products/Calm-Mind-Blueprint/` | No imports from shared infra |
| B2 | `Products/Lead-Magnets/` | `Businesses/Digital-Products-Business/Products/Lead-Magnets/` | No imports from shared infra |
| B3 | `Products/Planned/` | `Businesses/Digital-Products-Business/Products/Planned/` | No imports from shared infra |
| B4 | `Offer/` | `Businesses/Digital-Products-Business/Offer/` | No imports from shared infra |
| B5 | `Email/` | `Businesses/Digital-Products-Business/Email/` | No imports from shared infra |
| B6 | `LEADS/` | `Businesses/Digital-Products-Business/Leads/` | No imports from shared infra |
| B7 | `Content/generated/` | `Businesses/Digital-Products-Business/Content/generated/` | Generated output — references in Content-Agent agent.py |
| B8 | `Buyer-Research/` | `Businesses/Digital-Products-Business/Research/Buyer-Research/` | Referenced via research_brief_builder (through Research/) |
| B9 | `Analytics/` | `Businesses/Digital-Products-Business/Analytics/` | Possible dashboard references |
| B10 | `Scripts/analytics/` | `Businesses/Digital-Products-Business/Scripts/analytics/` | Standalone analytics scripts |

#### Group C: Already inside Business Directory (NO MOVE NEEDED)

| Asset | Path | Status |
|-------|------|--------|
| Content Pipeline | `Businesses/Digital-Products-Business/content_pipeline/` | ✅ Already business-scoped |
| Content Package | `Businesses/Digital-Products-Business/content_package/` | ✅ Already business-scoped |
| Brand Style | `Businesses/Digital-Products-Business/brand_style.json` | ✅ Canonical copy |
| Content Pool | `Businesses/Digital-Products-Business/content_pool/` | ✅ Already business-scoped |
| Business Research | `Businesses/Digital-Products-Business/Research/` | ✅ Already business-scoped |
| Business Overview | `Businesses/Digital-Products-Business/overview.md` | ✅ Already business-scoped |
| Content Engine | `Businesses/Digital-Products-Business/content-engine.md` | ✅ Already business-scoped |
| Department Research | `Businesses/Digital-Products-Business/department-research.md` | ✅ Already business-scoped |

---

## Phase 3: Migration Table — Exact Move Operations

### 3.1 Moves requiring shared-infrastructure PATH UPDATES

```
A1: Research/ → Businesses/Digital-Products-Business/Research/
    └── Updates required in:
        ├── Businesses/Digital-Products-Business/content_pipeline/research_brief_builder.py (line 32: Path to Research/)
        ├── engine.py (root engine — references Research/)
        └── Scripts/research.py (ROOT / "Research" path)

A2: Queue/ → Businesses/Digital-Products-Business/Queue/
    └── Updates required in:
        ├── engine.py (line 1218: ROOT.glob("Queue/DAY-*"))
        ├── Systems/Execution-Engine/orchestrator.py (line 41: QUEUE_DIR = ROOT / "Queue")
        ├── Systems/Execution-Engine/phases/phase4_distribution.py (line 23: QUEUE_DIR = ROOT / "Queue")
        ├── Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py (references Queue/)
        └── Businesses/Digital-Products-Business/Scripts/posting/publishing_orchestrator.py (references Queue/)

A3: Scripts/posting/ → Businesses/Digital-Products-Business/Scripts/posting/
    └── Updates required in:
        ├── publishing_orchestrator.py imports daily_poster.py — need to update parent path
        └── No shared-infra imports to these scripts
```

### 3.2 Moves requiring NO path updates (content/data only)

```
B1:  Products/Calm-Mind-Blueprint/*                → Businesses/Digital-Products-Business/Products/Calm-Mind-Blueprint/
B2:  Products/Lead-Magnets/*                       → Businesses/Digital-Products-Business/Products/Lead-Magnets/
B3:  Products/Planned/*                            → Businesses/Digital-Products-Business/Products/Planned/
B4:  Offer/*                                       → Businesses/Digital-Products-Business/Offer/
B5:  Email/*                                       → Businesses/Digital-Products-Business/Email/
B6:  LEADS/*                                       → Businesses/Digital-Products-Business/Leads/
B7:  Content/generated/*                           → Businesses/Digital-Products-Business/Content/generated/
B8:  Buyer-Research/*                              → Businesses/Digital-Products-Business/Research/Buyer-Research/
B9:  Analytics/*                                   → Businesses/Digital-Products-Business/Analytics/
B10: Scripts/analytics/*                            → Businesses/Digital-Products-Business/Scripts/analytics/
```

### 3.3 Marketing Partial Migration

```
A4: Marketing/PDE/output/*                         → Businesses/Digital-Products-Business/Marketing/PDE/output/
    └── PDE outputs are business-specific
    └── PDE engine (Marketing/pde.py) stays at root (shared infrastructure)

A5: Marketing/platform_configs/*                   → Businesses/Digital-Products-Business/Marketing/platform_configs/
    └── Platform configs are Calm Mind-specific

A6: Marketing/schemas/*                            → Businesses/Digital-Products-Business/Marketing/schemas/
    └── Schema files (content-brief.json, master-content.json, platform-package.json)
```

### 3.4 Duplicate Resolution

| Asset | Duplicate Path | Action |
|-------|---------------|--------|
| `brand_style.json` | `Assets/Branding/brand_style.json` | Remove — `Businesses/Digital-Products-Business/brand_style.json` is canonical |

---

## Phase 4: Risk Analysis

### HIGH-RISK MOVES

#### Risk R1: Move `Research/` → into business dir

**Impact analysis:**
- `Businesses/Digital-Products-Business/content_pipeline/research_brief_builder.py` line 32:
  `RESEARCH_DIR = Path(__file__).resolve().parent.parent.parent.parent / "Research"`
  → After move: `Path(__file__).resolve().parent.parent / "Research"`
  → **Change:** Walk up 4 levels → 2 levels. Safe — Path is relative.

- `engine.py` — reads Research/ via `ROOT / "Research"`
  → After move: this breaks UNLESS engine.py is also moved, or we create a symlink/alias
  → **Risk:** engine.py is the root orchestration engine. It should stay at root. It either needs updated path or accept that Research/ is now inside the business.
  → **Mitigation:** If engine.py needs to read business research, it should be parameterized to accept a research path argument, OR keep a thin stub at root.

- `Scripts/research.py` — references `ROOT / Path(__file__).resolve().parent.parent` then reads from "Research/"
  → **Risk:** This script is a standalone research tool. If it's shared infrastructure, it loses access to business-specific research.
  → **Mitigation:** Parameterize with a `--research-dir` argument, defaulting to the business path.

#### Risk R2: Move `Queue/` → into business dir

**Impact analysis:**
- `engine.py` line 1218: `queue_dirs = sorted(ROOT.glob("Queue/DAY-*"))`
  → **Risk:** The root engine reads from Queue/ to know what content needs posting. After move, this returns nothing.
  → **Mitigation:** Either (a) make Queue path configurable in engine.py, (b) create a small symlink, or (c) move engine.py's queue-reading logic into the business.

- `Systems/Execution-Engine/orchestrator.py` line 41: `QUEUE_DIR = ROOT / "Queue"`
  → **Risk:** The execution engine's 9-phase cycle reads from Queue/ for content generation tasks. After move, all 9 phases break.
  → **Mitigation:** Make QUEUE_DIR configurable (env var `BUSINESS_QUEUE_DIR`), defaulting to `Businesses/Digital-Products-Business/Queue/`.

- `Systems/Execution-Engine/phases/phase4_distribution.py` line 23: `QUEUE_DIR = ROOT / "Queue"`
  → **Risk:** Phase 4 (distribution) posts content from Queue/ via WoopSocial. After move, nothing to post.
  → **Mitigation:** Update QUEUE_DIR path to business-scoped Queue/.

- `Businesses/Digital-Products-Business/Scripts/posting/daily_poster.py` and `Businesses/Digital-Products-Business/Scripts/posting/publishing_orchestrator.py` — iterate Queue/ day directories
  → **Risk:** Posting scripts find no content.
  → **Mitigation:** Update ROOT-based Queue references to business-specific path.

#### Risk R3: Move `Scripts/posting/` → into business dir

**Impact analysis:**
- These scripts have NO imports from shared infrastructure.
- They import from each other (daily_poster.py, publishing_orchestrator.py, woopsocial_post.py).
- Publishing_orchestrator.py registers Windows scheduled tasks → path would change.
- **Mitigation:** Update any task-registration paths. All cross-imports stay intact since they move together.

### MEDIUM-RISK MOVES

#### Risk R4: Move `Marketing/PDE/`, `platform_configs/`, `schemas/`

**Impact analysis:**
- `Marketing/pde.py` (shared infrastructure) generates PDE outputs. Currently writes to `Marketing/PDE/output/`.
  → After move: needs to write to `Businesses/Digital-Products-Business/Marketing/PDE/output/`.
  → **Mitigation:** Update pde.py's output path to the business-scoped directory.

- `Marketing/divisions/reddit/agent.py` references `Marketing/PDE/`
  → **Mitigation:** Update path in reddit agent.

- No other shared infrastructure imports Marketing subdirs.

### LOW-RISK MOVES

#### Risk B1-B8: Content/Product/Offer/Email/Leads

- **No code imports** from shared infrastructure to any of these directories.
- These are documentation, sales pages, offers, and data files.
- **Mitigation:** None needed beyond the move itself. Verify no scripts reference these paths with a grep post-move.

#### Risk B9: Analytics/

- `content-memory.json` is read by analytics scripts and possibly content agents.
- Daily KPI and report files are business-specific tracking.
- **Mitigation:** Check if any shared infrastructure references Analytics/. Dashboard may reference it.

#### Risk B10: Buyer-Research/

- `fetch_reddit_posts.py` is a standalone script — self-contained.
- `buyer-research-report.md` is documentation — no code imports.
- **Mitigation:** None needed.

### DUPLICATE RISK

#### Risk D1: brand_style.json duplicate

- Two copies exist at `Assets/Branding/brand_style.json` and `Businesses/Digital-Products-Business/brand_style.json`.
- The business-specific copy in `content_pipeline/content_agent.py` and `writer_agent.py` both point to `parent.parent / "brand_style.json"` (the business copy).
- **Risk:** Removing the Assets copy — verify no scripts reference it.
- **Mitigation:** Grep for any reference to `Assets/Branding/brand_style.json` before removal.

---

## Phase 5: Execution Plan (Pending Approval)

### Order of Operations

The migration MUST be executed in this specific order to avoid broken references:

```
STEP 1: Duplicate Resolution
    ├── Verify Assets/Branding/brand_style.json is not imported anywhere
    └── Remove Assets/Branding/brand_style.json (if safe)

STEP 2: Path-Free Data Moves (low risk)
    ├── Products/Calm-Mind-Blueprint/   → Businesses/Digital-Products-Business/Products/
    ├── Products/Lead-Magnets/          → Businesses/Digital-Products-Business/Products/
    ├── Products/Planned/               → Businesses/Digital-Products-Business/Products/
    ├── Offer/                          → Businesses/Digital-Products-Business/Offer/
    ├── Email/                          → Businesses/Digital-Products-Business/Email/
    ├── LEADS/                          → Businesses/Digital-Products-Business/Leads/
    ├── Content/generated/              → Businesses/Digital-Products-Business/Content/generated/
    ├── Buyer-Research/                 → Businesses/Digital-Products-Business/Research/Buyer-Research/
    └── Scripts/analytics/              → Businesses/Digital-Products-Business/Scripts/analytics/

STEP 3: Marketing Subdirectories (medium risk)
    ├── Marketing/PDE/output/           → Businesses/Digital-Products-Business/Marketing/PDE/output/
    ├── Marketing/platform_configs/     → Businesses/Digital-Products-Business/Marketing/platform_configs/
    └── Marketing/schemas/              → Businesses/Digital-Products-Business/Marketing/schemas/

STEP 4: Analytics (medium risk — check dashboard imports)
    └── Analytics/                      → Businesses/Digital-Products-Business/Analytics/

STEP 5: Scripts/posting/ (high risk — cross-imports within the group)
    └── Scripts/posting/                → Businesses/Digital-Products-Business/Scripts/posting/

STEP 6: Queue/ (high risk — update all shared infra references first)
    ├── UPDATE engine.py Queue path
    ├── UPDATE Systems/Execution-Engine/orchestrator.py QUEUE_DIR
    ├── UPDATE phase4_distribution.py QUEUE_DIR
    ├── UPDATE daily_poster.py Queue references
    ├── UPDATE publishing_orchestrator.py Queue references
    └── MOVE Queue/                     → Businesses/Digital-Products-Business/Queue/

STEP 7: Research/ (high risk — update all path references first)
    ├── UPDATE research_brief_builder.py RESEARCH_DIR path
    ├── UPDATE engine.py Research path (or add parameter)
    ├── UPDATE Scripts/research.py Research path
    └── MOVE Research/                  → Businesses/Digital-Products-Business/Research/

STEP 8: Validation
    ├── Run content_pipeline/orchestrator.py end-to-end
    ├── Run research_brief_builder.py standalone
    ├── Run writer_agent.py standalone
    ├── Run media_agent.py standalone
    ├── Run publisher.py end-to-end
    ├── Verify all imports resolve
    ├── Verify Queue/ generation still works
    ├── Verify Research/ data is loadable
    └── Commit
```

---

## Migration Workload Summary

| Category | Count | Risk Level | Files to Update |
|----------|-------|------------|-----------------|
| Simple data moves (no code impact) | ~45 files | 🟢 Low | 0 |
| Marketing subdirs | ~9 config files + outputs | 🟡 Medium | 2 (pde.py, reddit/agent.py) |
| Analytics | ~30 files | 🟡 Medium | 0-2 (check dashboard) |
| Scripts/posting | 3 Python files | 🟠 High | 2 (import paths, task registration) |
| Queue/ | ~80+ items | 🔴 High | 5 (engine.py, orchestrator.py x2, poster scripts) |
| Research/ | ~40+ files | 🔴 High | 3 (research_brief_builder.py, engine.py, research.py) |
| brand_style.json | 1 file duplicate | 🟢 Low | 0 |
| **TOTAL** | **~210+ files** | | **~12 code files to update** |

---

## Execution Approval

Ready for user review. Phases 5-6 (execution + validation) will begin once this plan is approved.
