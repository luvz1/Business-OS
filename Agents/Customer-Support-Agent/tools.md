# Customer-Support-Agent — Tools & Capabilities

> **Purpose:** Catalog all tools, MCP servers, APIs, and capabilities available to the Customer-Support-Agent.
> **Owner:** Operations

---

## 1. MCP Tools

| Tool | Purpose |
|------|---------|
| WebSearch | Research product issues, compatibility, troubleshooting |
| WoopSocial | Social media customer engagement and support responses |

## 2. File System Access

| Operation | Scope | Purpose |
|-----------|-------|---------|
| Read | `Businesses/Digital-Products-Business/` | Business context, product info, policies |
| Read | `Knowledge-Base/` | FAQ and support reference materials |
| Read/Write | `Agents/Customer-Support-Agent/skills/` | Skill files, resolution scripts, KB updates |
| Read | `Content/` | Product descriptions and documentation |

## 3. Skills

| Skill | Source | Purpose |
|-------|--------|---------|
| `ticket-handling` | Native | Process and resolve customer support tickets |
| `escalation-scripts` | Native | T3/T4 escalation paths and scripts |
| `chat-workflows` | Native | Automated chat conversation flows |
| `knowledge-base` | Native | KB maintenance and auto-resolution |
| `brand-voice` | ECC cross-reference | Consistent support tone and messaging |

## 4. Automations

| Trigger | Automation | Description |
|---------|------------|-------------|
| New ticket | Auto-classify | Determine issue type and priority |
| KB match | Auto-respond | Send FAQ if known issue |
| Refund requested | Process per policy | Calculate refund amount, process, notify |
| Escalation trigger | Handoff context | Package ticket context for next agent |

## 5. Limitations

- Cannot process refunds outside defined policy without Operations-Agent approval
- No direct payment or accounting system access
- Limited to digital product support — no physical goods
- Best-effort auto-resolution — complex issues require escalation
- No access to customer payment details or sensitive financial data
