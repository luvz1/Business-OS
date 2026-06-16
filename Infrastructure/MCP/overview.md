# 🛠️ MCP — Model Context Protocol Infrastructure

## Mission

To provide a standardized, scalable protocol layer that connects every agent and system in the Business-OS to the tools, data, and execution capabilities they need — enabling autonomous, multi-tool orchestration with intelligent routing, failover, and memory injection.

The MCP layer is the universal bridge. Every agent communicates through MCP to access tools (WebSearch, WebFetch, Read, Write, Edit, Grep, Glob, Bash, PowerShell, etc.), exchange context, and chain operations into autonomous pipelines. It ensures that no agent directly depends on any tool's implementation — all tool access is abstracted through MCP.

---

## System Architecture

```
                    ┌─────────────────────────────────────┐
                    │           AGENT LAYER               │
                    │  Research  Content  Marketing  Ops   │
                    │  Product   Automation  Sales  LeadGen│
                    └───────────────┬─────────────────────┘
                                    │
                    ┌───────────────▼─────────────────────┐
                    │         MCP ORCHESTRATION LAYER      │
                    │                                      │
                    │  ┌─────────┐  ┌──────────┐          │
                    │  │ Request │  │ Response │          │
                    │  │  Router │  │  Handler │          │
                    │  └────┬────┘  └────┬─────┘          │
                    │       │            │                 │
                    │  ┌────▼────────────▼─────┐          │
                    │  │   Execution Pipeline   │          │
                    │  └────┬────────────┬─────┘          │
                    │       │            │                 │
                    │  ┌────▼────┐  ┌────▼────┐          │
                    │  │  Tool   │  │  Tool   │          │
                    │  │Registry │  │  Chain  │          │
                    │  └─────────┘  └─────────┘          │
                    └───────────────┬─────────────────────┘
                                    │
        ┌───────────────┬───────────┼───────────┬───────────────┐
        │               │           │           │               │
   ┌────▼────┐    ┌────▼────┐ ┌────▼────┐ ┌────▼────┐    ┌────▼────┐
   │  MCP    │    │  MCP    │ │  MCP    │ │  MCP    │    │  MCP    │
   │  Tools  │    │  Skills │ │Runtime  │ │  APIs   │    │ Memory  │
   └─────────┘    └─────────┘ └─────────┘ └─────────┘    └─────────┘
```

---

## Key Components

| Component | Purpose |
|---|---|
| **MCP Router** | Receives agent requests, determines target tool/skill, routes with priority and capacity awareness |
| **Tool Registry** | Central inventory of all available tools with schemas, capabilities, and access policies |
| **Execution Pipeline** | Orchestrates sequential/parallel tool chains, passes data between steps, handles failures |
| **Response Handler** | Normalizes tool outputs, injects context, handles errors, returns structured responses |
| **Memory Injector** | Injects relevant context from Knowledge/ into MCP requests for informed execution |
| **Failover Manager** | Routes around failed tools, activates fallbacks, manages circuit breakers |
| **Scaling Controller** | Monitors load, distributes requests across pools, activates additional capacity |

---

## Agent Integration

| Agent | MCP Usage | Key Tools Accessed |
|---|---|---|
| **Research-Agent** | Market intelligence, competitive data, trend analysis | WebSearch, WebFetch, Bash (API calls), Grep |
| **Content-Agent** | Content production, SEO research, publishing | WebSearch, WebFetch, Read, Write, Edit |
| **Marketing-Agent** | Campaign data, channel performance, budget ops | WebSearch, WebFetch, Bash |
| **Operations-Agent** | Task routing, health monitoring, reporting | TaskCreate, Bash, Grep, Glob |
| **Product-Agent** | Pricing data, competitive intel, validation | WebSearch, WebFetch, Bash |
| **Automation-Agent** | System execution, scheduling, monitoring | Bash, PowerShell, Write, Edit, Glob |

---

## Cross-System Integration

| System | MCP Integration Point |
|---|---|
| **Infrastructure/Skills/** | Skills are exposed through MCP as callable tool chains with defined inputs and outputs |
| **Infrastructure/Runtime/** | Runtime calls MCP for tool execution — every task ultimately resolves through MCP |
| **Infrastructure/APIs/** | External API connections are registered as MCP tools with auth, rate limiting, and retries |
| **Infrastructure/Knowledge/** | Memory injection pulls context from Knowledge/ into MCP requests automatically |
| **Infrastructure/Monitoring/** | MCP execution metrics feed into the monitoring stack for observability |
| **Dashboard/** | MCP health and execution volume visible in the system overview dashboard |

---

## Governance Rules

1. **Least Privilege** — Agents only access tools they are authorized for. Tool access is scoped by agent role.
2. **Idempotency** — Every MCP request carries an execution ID to prevent duplicate processing.
3. **Timeout Enforcement** — No tool execution exceeds its configured timeout. Hard kill at 2x timeout.
4. **Error Transparency** — All tool errors are returned to the caller with error type, message, and remediation hint.
5. **Rate Limiting** — Per-agent rate limits prevent any single agent from saturating tool capacity.
6. **Audit Trail** — Every MCP request is logged immutably: agent, tool, duration, result, error.
7. **Graceful Degradation** — If a tool is unavailable, the pipeline degrades to the best available alternative.
8. **Context Freshness** — Memory injection always returns the freshest available context within freshness TTL.
