# 🤖 Agent Frameworks — Installation & Status Report

**Date:** 2026-06-11  
**Auditor:** Claude Code  
**Python Runtime:** 3.12.13 (uv-managed, isolated per-framework)  

---

## Executive Summary

| Framework | Version | Installed | Verified | Recommended |
|-----------|---------|-----------|----------|-------------|
| CrewAI | 1.14.7 | ✅ | ✅ | 🟡 Secondary |
| LangGraph | 1.2.4 | ✅ | ✅ | 🟡 Specialized |
| PydanticAI | 1.107.0 | ✅ | ✅ | 🟢 **Primary** |
| OpenAI Agents SDK | 0.17.5 | ✅ | ✅ | 🟢 Primary |
| AutoGen | 0.7.5 | ✅ | ✅ | 🟡 Specialized |

**Python Compatibility Note:** Python 3.14.3 (system default) is **incompatible** with CrewAI (`requires <3.14`). All frameworks installed under uv-managed **Python 3.12.13** in isolated virtual environments.

---

## 1. CrewAI

| Field | Value |
|-------|-------|
| **Version** | 1.14.7 |
| **Environment** | `Agent-Frameworks/CrewAI/.venv/` |
| **Python** | 3.12.13 |
| **Required Python** | `>=3.10, <3.14` (blocks 3.14) |
| **Import** | `import crewai` |
| **CLI** | `python -m crewai` |

### Capabilities

| Feature | Supported |
|---------|-----------|
| Agent definition | ✅ `crewai.Agent` — role, goal, backstory, LLM config |
| Task orchestration | ✅ `crewai.Task`, `crewai.Crew` |
| Process types | ✅ Sequential, Hierarchical |
| Flow (DAG) | ✅ `crewai.Flow` — state-based workflows |
| LLM integration | ✅ `crewai.LLM` — OpenAI, Anthropic, Ollama, etc. |
| Knowledge/RAG | ✅ `crewai.Knowledge` |
| Guardrails | ✅ `crewai.LLMGuardrail` |
| Checkpointing | ✅ `crewai.CheckpointConfig` |
| MCP support | ❌ No native MCP support |
| CLI tool | ✅ `crewai` CLI (scaffold, run, train, test) |

### Business-OS Use Cases

- **Content workflows**: Research → Outline → Draft → Review chains
- **Marketing campaigns**: Copywrite → Design → Review → Publish pipelines
- **Operations**: Ticket → Triage → Assign → Resolve sequential agents
- **Training & fine-tuning**: Crew training mode for consistent outputs

### Limitations

- No native MCP protocol support (can call MCP tools via custom tools)
- Heavy dependency footprint (chromadb, onnxruntime, pymupdf)
- Hierarchical process needs a manager LLM configured separately
- Python 3.14 incompatible — locked to 3.12

---

## 2. LangGraph

| Field | Value |
|-------|-------|
| **Version** | 1.2.4 |
| **Environment** | `Agent-Frameworks/LangGraph/.venv/` |
| **Python** | 3.12.13 |
| **Required Python** | `>=3.10` |
| **Import** | `import langgraph` |
| **Also installed** | `langchain-openai` |

### Capabilities

| Feature | Supported |
|---------|-----------|
| State graphs | ✅ `langgraph.graph.StateGraph`, `MessageGraph` |
| Prebuilt agents | ✅ `langgraph.prebuilt` — create_react_agent |
| Channels | ✅ `langgraph.channels` — state management |
| Managed resources | ✅ `langgraph.managed` — lifecycle-managed state |
| Streaming | ✅ `langgraph.stream` — event streaming |
| Functional API | ✅ `langgraph.func` — entrypoint/task decorators |
| Checkpointing | ✅ Via LangGraph's persistence layer |
| LangChain integration | ✅ Full compatibility (via `langchain-openai`) |
| MCP support | ❌ No native MCP (can use LangChain's MCP tools) |
| CLI tool | ❌ No CLI — library-only |

### Business-OS Use Cases

- **Complex workflows**: Branching, looping, conditional state machines
- **Human-in-the-loop**: Pause/resume workflows for human approval
- **Multi-agent collaboration**: Specialized agent nodes with shared state
- **Content pipelines**: Conditional publishing workflows with approval gates

### Limitations

- Steeper learning curve — graph-based paradigm
- No native MCP protocol support (but LangChain ecosystem has MCP adapters)
- Primarily a state-machine framework, not a "plug and play" agent system
- Requires explicit state schema design

---

## 3. PydanticAI

| Field | Value |
|-------|-------|
| **Version** | 1.107.0 |
| **Environment** | `Agent-Frameworks/PydanticAI/.venv/` |
| **Python** | 3.12.13 |
| **Required Python** | `>=3.10` |
| **Import** | `import pydantic_ai` |
| **Key Feature** | ⭐ **Native MCP support** (`MCPServerTool`) |

### Capabilities

| Feature | Supported |
|---------|-----------|
| Agent definition | ✅ `pydantic_ai.Agent` — typed, validated outputs |
| MCP server tools | ✅ **Native** `pydantic_ai.mcp.MCPServerTool` — connect to any MCP server |
| Web search | ✅ `pydantic_ai.WebSearchTool` |
| Web fetch | ✅ `pydantic_ai.WebFetchTool` |
| Code execution | ✅ `pydantic_ai.CodeExecutionTool` |
| Image generation | ✅ `pydantic_ai.ImageGenerationTool` |
| File search | ✅ `pydantic_ai.FileSearchTool` |
| Embeddings | ✅ `pydantic_ai.embeddings` |
| Multi-modal | ✅ Text, Images, Audio, Video, Documents |
| Model providers | ✅ OpenAI, Anthropic, Gemini, Ollama, Groq, AWS Bedrock, Azure, OpenRouter |
| Usage limits | ✅ `pydantic_ai.UsageLimits` — token budgets, request limits |
| Streaming | ✅ `AgentStream`, event-based streaming |
| Concurrency | ✅ `ConcurrencyLimiter`, `limit_model_concurrency` |
| Retry logic | ✅ `ModelRetry`, `AgentRetries` |
| Instrumentation | ✅ `InstrumentationSettings`, profiles |
| CLI tool | ❌ No CLI — library-only |

### Business-OS Use Cases

- **MCP-connected agents**: Directly uses all installed MCP servers as tools
- **Data extraction**: Structured output from unstructured data (Pydantic-validated)
- **Research pipelines**: Web search + web fetch + LLM synthesis in one agent
- **Content generation**: Typed, validated content with image gen capabilities
- **Multi-modal processing**: Analyze images, audio, video using Gemini/GPT-4o

### Limitations

- Newer framework — smaller community compared to LangChain/CrewAI
- Graph/orchestration is less mature than LangGraph
- No built-in multi-agent orchestration (single-agent focused)
- Relies on external model providers for most capabilities

---

## 4. OpenAI Agents SDK

| Field | Value |
|-------|-------|
| **Version** | 0.17.5 |
| **Environment** | `Agent-Frameworks/OpenAI-Agents/.venv/` |
| **Python** | 3.12.13 |
| **Required Python** | `>=3.10` |
| **Import** | `import agents` |
| **Key Feature** | ⭐ **MCP support** (`HostedMCPTool`, `MCPServerTool`) |

### Capabilities

| Feature | Supported |
|---------|-----------|
| Agent definition | ✅ `agents.Agent` — instructions, tools, handoffs, guardrails |
| Runner | ✅ `agents.Runner` — run agents with streaming |
| Handoffs | ✅ `agents.Handoff` — agent-to-agent handoffs |
| MCP tools | ✅ `agents.mcp.HostedMCPTool`, `MCPServerTool` |
| Guardrails | ✅ Input guardrails, output guardrails, tool guardrails |
| Web search | ✅ `agents.WebSearchTool` |
| File search | ✅ `agents.FileSearchTool` |
| Computer use | ✅ `agents.ComputerTool` — screen, mouse, keyboard |
| Code execution | ✅ `agents.CodeInterpreterTool` |
| Shell execution | ✅ `agents.ShellTool` — local + sandboxed (hosted) |
| Image generation | ✅ `agents.ImageGenerationTool` |
| Tracing | ✅ Built-in tracing with `agents.trace()`, custom spans |
| Session management | ✅ `Session`, `OpenAIConversationsSession` |
| Retry policies | ✅ `RetryPolicy`, backoff settings |
| Repl/demo loop | ✅ `agents.run_demo_loop` — interactive repl |
| Model providers | ✅ OpenAI, + custom via `ModelProvider` |

### Business-OS Use Cases

- **Customer-facing agents**: Built-in guardrails for safe deployment
- **Computer automation**: `ComputerTool` for GUI automation
- **Code-assisted workflows**: `CodeInterpreterTool` for data analysis
- **Multi-agent teams**: Handoffs between specialized agents
- **MCP integration**: Directly calls MCP server tools

### Limitations

- Early-stage v0.17.x — API may change
- Strongly OpenAI-centric (other providers less supported)
- No built-in graph/orchestration DAG (LangGraph needed for complex branching)
- Computer tool requires hosted environment for full safety

---

## 5. AutoGen

| Field | Value |
|-------|-------|
| **Version** | 0.7.5 (core + agentchat + ext) |
| **Environment** | `Agent-Frameworks/AutoGen/.venv/` |
| **Python** | 3.12.13 |
| **Required Python** | `>=3.10` |
| **Import** | `import autogen_core`, `import autogen_agentchat` |
| **Packages** | `autogen-core==0.7.5`, `autogen-agentchat==0.7.5`, `autogen-ext==0.7.5` |

### Capabilities

| Feature | Supported |
|---------|-----------|
| Agent runtime | ✅ `SingleThreadedAgentRuntime` — event-driven agent execution |
| Agent types | ✅ `RoutedAgent`, `BaseAgent`, `ClosureAgent` |
| AgentChat | ✅ `autogen_agentchat` — high-level chat agent API |
| Subscriptions | ✅ `TypeSubscription`, `TypePrefixSubscription`, `DefaultSubscription` |
| Messaging | ✅ Topic-based pub/sub messaging between agents |
| Components | ✅ `Component` — declarative, config-driven agents |
| Cancellation | ✅ `CancellationToken` — cancel running agent tasks |
| Telemetry | ✅ OpenTelemetry integration |
| Extensibility | ✅ `autogen-ext` — extension framework |
| MCP support | ❌ No native MCP support (can be added via extensions) |
| CLI tool | ❌ No CLI — library-only |

### Business-OS Use Cases

- **Event-driven systems**: Pub/sub agent communication at scale
- **Multi-agent backends**: Runtime-managed agent lifecycle
- **Config-driven agents**: Declarative component configuration
- **Enterprise telemetry**: Built-in OpenTelemetry traces

### Limitations

- Newer v0.7.x architecture — different from classic AutoGen
- No native MCP support (unlike PydanticAI and OpenAI Agents SDK)
- More complex than CrewAI for simple sequential tasks
- Smaller ecosystem than LangChain/CrewAI
- Limited model provider support out of the box

---

## Framework Comparison Matrix

| Criteria | CrewAI | LangGraph | PydanticAI | OpenAI SDK | AutoGen |
|----------|--------|-----------|------------|------------|---------|
| **Ease of setup** | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ |
| **MCP native support** | ❌ | ❌ | ✅ **Yes** | ✅ **Yes** | ❌ |
| **Multi-agent orchestration** | ✅ Sequential/Hierarchical | ✅ State graphs | 🟡 Single-agent | ✅ Handoffs | ✅ Pub/Sub runtime |
| **Typed outputs** | 🟡 Pydantic optional | 🟡 Schema-defined | ✅ **Core feature** | 🟡 Structured outputs | 🟡 Component models |
| **Streaming** | ✅ | ✅ | ✅ | ✅ | ✅ |
| **Model flexibility** | ✅ Multi-provider | ✅ LangChain ecosystem | ✅ 10+ providers | 🟡 OpenAI-first | 🟡 Limited |
| **Guardrails** | ✅ LLMGuardrail | 🟡 Custom | 🟡 Custom | ✅ Built-in | 🟡 Custom |
| **CLI tool** | ✅ crewai CLI | ❌ | ❌ | 🟡 run_demo_loop | ❌ |
| **Learning curve** | 🟡 Medium | 🔴 Steep | 🟢 Gentle | 🟢 Gentle | 🔴 Steep |
| **Community size** | ⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐ |

---

## Dependency Map

```
                   ┌─────────────────────┐
                   │   Python 3.12.13     │
                   │  (uv-managed base)   │
                   └──────────┬──────────┘
                              │
         ┌────────────────────┼────────────────────┐
         │                    │                    │
    ┌────▼─────┐       ┌─────▼──────┐      ┌──────▼─────┐
    │  CrewAI   │       │  LangGraph  │      │  PydanticAI │
    │  1.14.7   │       │   1.2.4     │      │  1.107.0    │
    │           │       │             │      │             │
    │ chromadb  │       │ langchain   │      │ pydantic    │
    │ onnxrt    │       │ openai      │      │ httpx       │
    │ pymupdf   │       │ tiktoken    │      │ (minimal)   │
    │ 60+ deps  │       │ 40+ deps    │      │ 20+ deps    │
    └────┬─────┘       └─────┬──────┘      └──────┬─────┘
         │                    │                    │
         │         ┌──────────┴──────────┐         │
         │         │                     │         │
    ┌────▼─────────▼─────┐       ┌───────▼─────────▼──┐
    │  OpenAI Agents SDK  │       │      AutoGen       │
    │      0.17.5        │       │       0.7.5        │
    │                    │       │                    │
    │ openai (responses) │       │ autogen-core       │
    │ pydantic           │       │ autogen-agentchat  │
    │ 20+ deps           │       │ autogen-ext        │
    │                    │       │ opentelemetry      │
    └────────────────────┘       └────────────────────┘
```

---

## Installation Details

### Directory Structure

```
Business-OS/
└── Agent-Frameworks/
    ├── CrewAI/
    │   ├── .venv/          ← Python 3.12.13, crewai 1.14.7
    │   └── [future code]
    ├── LangGraph/
    │   ├── .venv/          ← Python 3.12.13, langgraph 1.2.4
    │   └── [future code]
    ├── PydanticAI/
    │   ├── .venv/          ← Python 3.12.13, pydantic-ai 1.107.0
    │   └── [future code]
    ├── OpenAI-Agents/
    │   ├── .venv/          ← Python 3.12.13, openai-agents 0.17.5
    │   └── [future code]
    └── AutoGen/
        ├── .venv/          ← Python 3.12.13, autogen 0.7.5
        └── [future code]
```

### Environment Activation

```powershell
# Windows (PowerShell)
Agent-Frameworks\CrewAI\.venv\Scripts\activate
Agent-Frameworks\LangGraph\.venv\Scripts\activate
Agent-Frameworks\PydanticAI\.venv\Scripts\activate
Agent-Frameworks\OpenAI-Agents\.venv\Scripts\activate
Agent-Frameworks\AutoGen\.venv\Scripts\activate
```

### Size & Dependencies

| Framework | Dependencies | Approx Size | Install Time |
|-----------|-------------|-------------|--------------|
| CrewAI | 60+ | ~500 MB | Long (chromadb, onnxruntime) |
| LangGraph | 40+ | ~150 MB | Medium |
| PydanticAI | 20+ | ~40 MB | Fast |
| OpenAI Agents SDK | 20+ | ~50 MB | Fast |
| AutoGen | 30+ | ~80 MB | Medium |

---

## MCP Compatibility

| Framework | Native MCP Support | How to Connect |
|-----------|-------------------|----------------|
| **PydanticAI** | ✅ **Yes** — `MCPServerTool` | Built-in MCP client. Connect to any stdio or HTTP MCP server. |
| **OpenAI Agents SDK** | ✅ **Yes** — `HostedMCPTool`, `MCPServerTool` | `agents.mcp` module. HostedMCPTool for remote, MCPServerTool for local. |
| **CrewAI** | ❌ No | Can call MCP tools via custom `Tool` wrappers or LangChain adapters |
| **LangGraph** | ❌ No | Can use LangChain's MCP integration (`langchain-mcp-tools`) |
| **AutoGen** | ❌ No | Can be added via custom extensions |

**To connect Business-OS MCPs to an agent framework:**
- **PydanticAI**: `from pydantic_ai.mcp import MCPServerTool; server = MCPServerTool('npx @playwright/mcp')`
- **OpenAI SDK**: `from agents.mcp import MCPServerTool; tool = await MCPServerTool.connect('npx @playwright/mcp')`

---

## Failed / Blocked

| Item | Status | Reason |
|------|--------|--------|
| Python 3.14 native install | ❌ Blocked | CrewAI requires `<3.14`. Others may have dependency issues. |
| `@mikusnuz/gsc-mcp` | 🗑️ Removed | Replaced by `suganthan-gsc-mcp` (richer feature set) |

---

## Recommended Primary Framework

**PydanticAI** is the recommended primary framework for Business-OS because:

1. **Native MCP support** — directly connects to all 8 installed MCP servers
2. **Fastest install** — minimal dependencies (~20), ~40 MB total
3. **Typed everything** — Pydantic-validated inputs/outputs reduce errors
4. **Multi-provider** — OpenAI, Anthropic, Gemini, Ollama, AWS Bedrock, etc.
5. **Built-in tools** — WebSearch, WebFetch, CodeExecution, FileSearch, ImageGeneration
6. **Lightweight** — runs on anything, no heavy ML dependencies

**Use PydanticAI for**:
- MCP-connected agents (using installed Playwright, Firecrawl, GSC MCPs)
- Typed data extraction and validation
- Research and content generation pipelines
- Web search and fetch automation

**Use OpenAI Agents SDK for**:
- Multi-agent handoff scenarios
- Built-in guardrails (input/output/tool)
- Computer automation needs
- Production deployments needing tracing

**Use LangGraph for**:
- Complex stateful workflows with branching
- Human-in-the-loop approval processes
- Content publishing pipelines with conditional paths

**Use CrewAI for**:
- Sequential multi-agent chains (research → write → review)
- Hierarchical agent teams with manager oversight
- Template-driven content production

**Use AutoGen for**:
- Event-driven multi-agent systems at scale
- Config-driven agent deployment
- Enterprise telemetry requirements

---

*Generated by Claude Code — Phase 2 Agent Framework Installation*
