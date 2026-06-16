# Business-OS Memory

> **Purpose:** Persistent context store for Claude Code sessions.
> **Owner:** Repository Architecture

This directory provides continuity across Claude Code sessions. Contents here survive conversation restarts.

---

## Memory Structure

```
Memory/
├── MEMORY.md          # This file — memory management rules
├── state/             # Long-lived state (decisions, projects, config)
│   ├── active-projects.md
│   ├── decisions.md
│   └── config.md
└── sessions/          # Per-session artifacts (auto-managed)
    └── .gitkeep
```

## Rules

1. **Claude Code writes to Memory/ when discovering persistent facts**
   - Architectural decisions
   - Configuration choices
   - Business rules
   - Key insights from research

2. **Never write ephemeral chat state to Memory/**
   - Conversation history belongs in the chat
   - Temporary variables belong in session context
   - One-off explorations do not belong in Memory/

3. **Memory is authoritative**
   - Before making architectural decisions, consult `Memory/state/decisions.md`
   - Before changing project direction, check `Memory/state/active-projects.md`
   - Before configuring tools, check `Memory/state/config.md`

4. **Memory is append-mostly**
   - Add new entries to the end of files
   - Never delete entries — mark them as superseded
   - Preserve decision history (ADR pattern)
