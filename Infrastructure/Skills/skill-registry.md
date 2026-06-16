# 🧠 Skills — Skill Registry

## Purpose

The **Skill Registry** is the central catalog of all executable skills — defining each skill's trigger conditions, input/output schemas, execution patterns, agent assignments, and dependencies.

---

## Registry Architecture

```
                    ┌─────────────────────────────────────┐
                    │          SKILL REGISTRY              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Skill Catalog             │   │
│  │  (all registered skills)    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Agent  │    │  Execution │     │
│  │  Mapping│    │  Patterns  │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Version Manager         │    │
│  │  (versioning, deprecation) │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Skill Registration Schema

```json
{
  "name": "deep-research",
  "version": "2.1.0",
  "category": "research",
  "description": "Multi-source deep research on any topic",
  "triggers": ["research_request", "intelligence_gathering"],
  "agents": ["Research-Agent"],
  "inputs": {
    "topic": "string (required)",
    "depth": "enum (quick|standard|deep)",
    "sources": "array[string] (optional)"
  },
  "outputs": {
    "summary": "string",
    "sources": "array[object]",
    "key_findings": "array[string]"
  },
  "execution_pattern": "research-pipeline",
  "memory_augmented": true,
  "dependencies": ["WebSearch", "WebFetch", "Knowledge/retrieval"],
  "estimated_tokens": 25000,
  "fallback_skill": "quick-research"
}
```

---

## Registered Skills by Agent

| Agent | Primary Skills | Fallback Skills |
|---|---|---|
| **Research-Agent** | deep-research, competitive-analysis, trend-scanning | quick-research, competitive-overview |
| **Content-Agent** | content-production, seo-optimization, content-repurposing | content-draft, basic-seo |
| **Marketing-Agent** | campaign-analysis, funnel-audit, channel-optimization | campaign-overview, simple-funnel |
| **Operations-Agent** | task-routing, report-generation, compliance-audit | basic-routing, simple-report |
| **Product-Agent** | pricing-analysis, roadmap-planning, signal-review | quick-pricing, basic-roadmap |
| **Automation-Agent** | workflow-execution, system-health, error-recovery | basic-execution |

---

## Skill Version Lifecycle

```
REGISTERED → ACTIVE → DEPRECATED → REMOVED
    │           │          │           │
  Initial    Available    Warning    No longer
  version    for use     for 90d    available
```

| Phase | Duration | Behavior |
|---|---|---|
| **Registered** | Development | Only available in dev environment |
| **Active** | Until deprecated | Available to all authorized agents |
| **Deprecated** | 90 days | Warning on every invocation, still works |
| **Removed** | Permanent | Returns "skill unavailable" error |

---

## Governance

1. **Schema Validation** — Every skill must have a defined input and output schema. No schema-less skills.
2. **Test Before Register** — Skills must pass automated validation tests before registration.
3. **Version Pinning** — Agents pin to skill versions. Auto-upgrade only for patch versions.
4. **Dependency Declaration** — All tool and knowledge dependencies must be explicitly declared.
5. **Deprecation Notice** — Deprecated skills surface warnings to calling agents. No silent deprecation.
6. **Unused Skills** — Skills unused for 90 days are flagged for review and potential removal.
7. **Skill Duplication** — Registry prevents registering two skills with the same name + version.
8. **Access Control** — Skills are scoped to authorized agents. Cross-agent skill use requires explicit permission.
