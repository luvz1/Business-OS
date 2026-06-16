# 🛠️ MCP — Tool Registry

## Purpose

The **Tool Registry** is the central catalog of every tool available through MCP — defining capabilities, input/output schemas, access policies, and runtime characteristics for all tools across the Business-OS.

---

## Architecture

```
                    ┌─────────────────────────────────────┐
                    │          TOOL REGISTRY               │
                    │                                      │
                    │  ┌──────────────────────────────┐   │
                    │  │       System Tools            │   │
                    │  │  Read, Write, Edit, Grep,    │   │
                    │  │  Glob, Bash, PowerShell       │   │
                    │  └────┬───────────────┬─────────┘   │
                    │       │               │             │
                    │  ┌────▼────┐    ┌─────▼──────┐     │
                    │  │  MCP    │    │  External   │     │
                    │  │  Tools  │    │  API Tools  │     │
                    │  └────┬─────┘   └──────┬──────┘     │
                    │       │                │            │
                    │  ┌────▼────────────────▼──────┐    │
                    │  │       Custom Tools          │    │
                    │  │  Skills, Automation, Agent  │    │
                    │  └─────────────────────────────┘    │
                    └─────────────────────────────────────┘
```

---

## Tool Categories

| Category | Tools | Access Level |
|---|---|---|
| **File System** | Read, Write, Edit, Glob, NotebookEdit | All agents |
| **Search** | Grep, SmartSearch, SmartOutline | All agents |
| **Execution** | Bash, PowerShell, Agent | Automation, Ops |
| **Web** | WebSearch, WebFetch | Research, Content, Marketing |
| **MCP** | TaskCreate, TaskUpdate, TaskList, CronCreate | Operations, Automation |
| **External APIs** | SendGrid, SES, HubSpot, Salesforce, etc. | Per-integration auth |
| **Custom Skills** | Research, Content, Campaign skills | Per-agent mapping |

---

## Tool Registration Schema

```
┌─────────────────────────────────────────────┐
│  name:        "web-search"                  │
│  category:    "web"                         │
│  version:     "1.0.0"                       │
│  description: "Search the web"              │
│  capabilities:                              │
│    - query                                   │
│    - filter_by_domain                        │
│  rate_limit:    60/min                      │
│  timeout:       30000ms                     │
│  auth_required: false                       │
│  access_roles:  [research, content, marketing]│
│  circuit_breaker:                           │
│    threshold:   0.1                         │
│    cooldown:    30000ms                     │
│  retry_policy:                              │
│    max_attempts: 3                          │
│    backoff:     exponential                 │
└─────────────────────────────────────────────┘
```

---

## Tool Access Matrix

| Tool | Research | Content | Marketing | Operations | Product | Automation |
|---|---|---|---|---|---|---|
| WebSearch | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ |
| WebFetch | ✅ | ✅ | ✅ | ❌ | ✅ | ❌ |
| Read | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Write | ❌ | ✅ | ❌ | ✅ | ❌ | ✅ |
| Edit | ❌ | ✅ | ❌ | ✅ | ❌ | ✅ |
| Grep | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Glob | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Bash | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ |
| PowerShell | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ |
| Agent | ❌ | ❌ | ❌ | ✅ | ❌ | ✅ |

---

## Governance

1. **Tool Registration Requirement** — Every tool must be registered before it can be invoked. No unregistered tool access.
2. **Schema Validation** — All tool inputs validated against registered schema before execution.
3. **Access Reviews** — Tool access matrix reviewed quarterly. Unused access revoked.
4. **Versioning** — Tools follow semantic versioning. Breaking changes require migration period.
5. **Deprecation** — Deprecated tools remain available for 90 days with warning, then are removed.
6. **Rate Limit Enforcement** — Per-tool rate limits enforced at the registry level. No tool exceeds its configured limit.
7. **Audit Trail** — Every tool invocation logged: tool name, caller identity, inputs, duration, result, error.
8. **Health Monitoring** — Every tool emits health metrics. Degraded tools are flagged and routed around.
