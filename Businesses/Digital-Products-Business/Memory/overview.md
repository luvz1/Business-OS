# Memory

> **Purpose:** Persistent context store for the Digital-Products-Business — session memory, decisions, and state that survives conversation restarts.
> **Owner:** Claude Code (self-managed)
> **Status:** 🟡 Initialized

---

## Structure

| File | Purpose |
|------|---------|
| `decisions.md` | Architectural and strategic decisions (ADR format) |
| `state.md` | Current business state snapshot |
| `sessions/` | Per-session artifacts (auto-managed) |

## Rules

- Write to Memory when discovering persistent business facts
- Do NOT write ephemeral chat state here
- Session artifacts go in `sessions/` only
- Long-lived business facts belong in the relevant functional directory, not here
