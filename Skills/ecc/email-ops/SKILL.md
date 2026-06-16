---
name: email-ops
origin: ECC
source: https://github.com/affaan-m/ecc/tree/main/skills/email-ops
description: Evidence-first mailbox triage, drafting, send verification, and sent-mail-safe follow-up workflow
mapped_to: Marketing-Agent
priority: high
---

# Email Ops

> **ECC Skill Reference File** — Points to the canonical ECC email-ops skill.

## Purpose

Operator workflow around the actual mail surface — triage inbox, draft/reply, verify sends, confirm sent status. Not a generic writing skill; focused on the operational layer.

## When to Use

- Triaging inbox
- Drafting, replying, or sending mail
- Checking if a message was sent
- Needing proof of account/thread/Sent entry

## Workflow

1. **Resolve the exact surface** — mailbox account, thread/recipient, task type, draft vs. live-send
2. **Read the thread before composing** — review context, last touch, commitments
3. **Draft, then verify** — produce copy, verify for live-send, confirm Sent folder
4. **Report exact state** — one of: drafted, approval-pending, sent, blocked, awaiting-verification

## Dependencies

- `brand-voice` — before drafting anything user-facing

## Guardrails

- Draft first unless live-send is explicitly requested
- Never claim a sent message without real Sent-folder confirmation
- Don't delete uncertain business mail

## Canonical Source

Full content: https://github.com/affaan-m/ecc/blob/main/skills/email-ops/SKILL.md
