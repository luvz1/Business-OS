# Business-OS Governance

> **Purpose:** Define the governance rules, enforcement mechanisms, and review processes for the repository.
> **Owner:** Repository Architecture

---

## 1. Governance Scope

This document governs all content within the Business-OS repository, including:
- Directory structure and organization
- File naming and placement
- Documentation standards
- Development practices
- Change management
- Role and permission boundaries

---

## 2. Repository Ownership

| Domain | Owner | Decision Authority |
|--------|-------|--------------------|
| Repository architecture | Claude Code + User | Structural changes |
| Agent definitions | Architecture | Agent creation, modification |
| Business entities | Operations | Business data |
| Infrastructure | Engineering | Technical decisions |
| Research | Research | Research methodology |
| Creative assets | Creatives | Brand decisions |
| Governance | Repository Architecture | Standards enforcement |

---

## 3. Change Management

### 3.1 Types of Changes

| Type | Approval | Documentation |
|------|----------|---------------|
| Bug fix | None required | Commit message |
| New agent | Architecture review | Agent files + registries |
| New business | Operations review | Business files + registries |
| Structural change | Repository Architecture | CLAUDE.md update + governance docs |
| New MCP server | Engineering review | MCP config + registries |
| Standards change | Repository Architecture | docs/ update |

### 3.2 Change Process

1. Minor changes (typos, small fixes): Commit directly
2. Moderate changes (new files within existing structure): No structural review needed
3. Major changes (new directories, renamed directories): MUST update CLAUDE.md and governance docs

---

## 4. Enforcement

### 4.1 Automated Enforcement (Claude Code)

Claude Code MUST enforce during all sessions:
- No root-level files beyond the allowlist
- No naming convention violations
- All new agents/systems/businesses must follow templates
- MCP changes must update all registries

### 4.2 Review Triggers

A structural review MUST be triggered when:
- A new top-level directory is proposed
- An existing top-level directory is renamed
- Naming conventions are changed
- The CLAUDE.md operating document is modified

---

## 5. Violation Handling

If a violation is detected:

1. **Minor** (misplaced file, naming error): Move/correct immediately
2. **Moderate** (missing documentation): Create required docs
3. **Major** (structural inconsistency): Stop and present to user for resolution

---

## 6. Governance Audit

A full governance audit should be performed:
- After any structural change
- When adding a new business type
- Before major development phases
- On request

Audit checklist:
- [ ] All directories follow naming conventions
- [ ] No unauthorized files at root level
- [ ] All agents have required documentation
- [ ] All systems have required documentation
- [ ] All businesses have required documentation
- [ ] MCP registries are current
- [ ] Stack registries are current
- [ ] Memory is populated with active decisions
