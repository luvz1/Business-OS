# 🩺 Agent Framework Healthcheck Report

**Date:** 2026-06-11  
**Auditor:** Claude Code  
**Python Runtime:** 3.12.13 (uv-managed, isolated per-framework)  

---

## Executive Summary

| Framework | Version | Status | Dependencies | MCP Support | Key Issue |
|-----------|---------|--------|--------------|-------------|-----------|
| **PydanticAI** | 1.107.0 | 🟢 **READY** | 147 | ✅ Native | Needs API key at runtime |
| **OpenAI Agents SDK** | 0.17.5 | 🟢 **READY** | 43 | ✅ Native | Needs `OPENAI_API_KEY` |
| **CrewAI** | 1.14.7 | 🟡 **PARTIAL** | 142 | ✅ Native | Heavy footprint, Python 3.14 blocked |
| **LangGraph** | 1.2.4 | 🟡 **PARTIAL** | 42 | ❌ None | No MCP, steep learning curve |
| **AutoGen** | 0.7.5 | 🔴 **BROKEN** | 12 | ❌ None | **No LLM providers installed** |

| Metric | Value |
|--------|-------|
| Total frameworks | 5 |
| 🟢 READY | 2 (40%) |
| 🟡 PARTIAL | 2 (40%) |
| 🔴 BROKEN | 1 (20%) |

---

## 1. CrewAI — 🟡 PARTIAL

| Field | Value |
|-------|-------|
| **Version** | 1.14.7 |
| **Install Path** | `Agent-Frameworks/CrewAI/` |
| **Python Env** | `Agent-Frameworks/CrewAI/.venv/` (Python 3.12.13) |
| **Import** | `import crewai` ✅ |
| **CLI** | ✅ `crewai.exe` — `create`, `train`, `test`, `run`, `chat`, `checkpoint` |
| **Dependencies** | 142 packages |
| **Health** | 🟡 Partial |

### Import Verification

| Test | Result |
|------|--------|
| `from crewai import Agent` | ✅ |
| `from crewai import Task, Crew` | ✅ |
| `from crewai import Process, Flow` | ✅ |
| `from crewai import Knowledge, LLM` | ✅ |
| `from crewai import LLMGuardrail, CheckpointConfig` | ✅ |
| `from crewai.mcp import MCPServerConfig` | ✅ |
| `from crewai.mcp import MCPServerStdio, MCPServerHTTP, MCPServerSSE` | ✅ |
| `from crewai.mcp import MCPClient, MCPToolResolver` | ✅ |
| `from crewai.mcp import ToolFilter, StaticToolFilter` | ✅ |

### MCP Compatibility — ✅ **Native Support (Surprising!)**

CrewAI has **first-class MCP support built into the framework core**:
- `crewai.mcp.MCPClient` — Full MCP client with session management, tool calling, retry logic
- `crewai.mcp.MCPServerConfig` — Configuration models (union of Stdio/HTTP/SSE)
- `crewai.mcp.MCPServerStdio` — Local process MCP server transport
- `crewai.mcp.MCPServerHTTP` — Streamable HTTP transport
- `crewai.mcp.MCPServerSSE` — Server-Sent Events transport
- `crewai.mcp.MCPToolResolver` — Resolves MCP tool schemas into CrewAI tools
- `crewai.mcp.filters` — ToolFilter, StaticToolFilter with factory functions

All three MCP transport types (STDIO, SSE, HTTP Streamable) are supported.

### Missing Configuration

| Item | Status |
|------|--------|
| `.env` file | ❌ Not found |
| `OPENAI_API_KEY` | ❌ Not configured |
| Anthropic/Google extras | ❌ Not installed (would need `pip install crewai[anthropic]`) |
| Python 3.14 compatibility | ❌ Blocked (`requires <3.14`) |

### Key Dependencies

| Package | Version | Status |
|---------|---------|--------|
| `mcp` (MCP SDK) | 1.26.0 | ✅ |
| `openai` | 2.41.1 | ✅ |
| `pydantic` | 2.12.5 | ✅ |
| `httpx` | 0.28.1 | ✅ |
| `chromadb` | 1.1.1 | ✅ |
| `tiktoken` | 0.12.0 | ✅ |

### Verdict

**PARTIAL** — Fully installed and functional with native MCP support. Heavy dependency footprint (142 packages). Needs API key configuration and optionally Anthropic/Google extras for multi-provider use.

---

## 2. LangGraph — 🟡 PARTIAL

| Field | Value |
|-------|-------|
| **Version** | 1.2.4 |
| **Install Path** | `Agent-Frameworks/LangGraph/` |
| **Python Env** | `Agent-Frameworks/LangGraph/.venv/` (Python 3.12.13) |
| **Import** | `import langgraph` ✅ |
| **CLI** | ❌ None |
| **Dependencies** | 42 packages |
| **Health** | 🟡 Partial |

### Import Verification

| Test | Result |
|------|--------|
| `from langgraph.graph import StateGraph, MessageGraph` | ✅ |
| `from langgraph.prebuilt import create_react_agent` | ✅ |
| `from langgraph.channels import EphemeralValue` | ✅ |
| `from langgraph.managed import IsLastStep` | ✅ |
| `from langgraph.func import entrypoint, task` | ✅ |
| `from langchain_openai import ChatOpenAI` | ✅ |

### MCP Compatibility — ❌ No Native Support

LangGraph v1.2.4 has **no MCP modules** in its codebase. MCP integration is possible only via the LangChain ecosystem:
- `langchain-mcp-tools` (third-party package, not installed)
- Custom tool wrappers around MCP servers

### Missing Configuration

| Item | Status |
|------|--------|
| `.env` file | ❌ Not found |
| `OPENAI_API_KEY` | ❌ Not configured |
| `langchain-mcp-tools` | ❌ Not installed (would enable MCP) |

### Ecosystem

| Package | Version | Status |
|---------|---------|--------|
| `langgraph-checkpoint` | 4.1.1 | ✅ |
| `langgraph-prebuilt` | 1.1.0 | ✅ |
| `langgraph-sdk` | 0.4.2 | ✅ |
| `langchain-core` | 1.4.6 | ✅ |
| `langchain-openai` | 1.3.0 | ✅ |
| `langsmith` | 0.8.14 | ✅ |
| `openai` | 2.41.1 | ✅ |

### Verdict

**PARTIAL** — Complete and internally consistent installation. No native MCP support, no API key configured, no `.env` file. Best suited for complex stateful workflows where MCP integration is less critical.

---

## 3. PydanticAI — 🟢 READY

| Field | Value |
|-------|-------|
| **Version** | 1.107.0 |
| **Install Path** | `Agent-Frameworks/PydanticAI/` |
| **Python Env** | `Agent-Frameworks/PydanticAI/.venv/` (Python 3.12.13) |
| **Import** | `import pydantic_ai` ✅ |
| **CLI** | ❌ None |
| **Dependencies** | 147 packages (includes model providers) |
| **Health** | 🟢 READY |

### Import Verification

| Test | Result |
|------|--------|
| `from pydantic_ai import Agent` | ✅ |
| `from pydantic_ai import UsageLimits, ModelRetry, Tool` | ✅ |
| `from pydantic_ai.mcp import MCPServer` | ✅ |
| `from pydantic_ai.mcp import MCPServerHTTP, MCPServerSSE, MCPServerStdio` | ✅ |
| `from pydantic_ai.models.openai import OpenAIModel` | ✅ |
| `from pydantic_ai.models.anthropic import AnthropicModel` | ✅ |
| `from pydantic_ai.models.gemini import GeminiModel` | ✅ |

### MCP Compatibility — ✅ **Native Support**

PydanticAI has first-class MCP support:
- `pydantic_ai.mcp.MCPServer` — Primary MCP server connection class
- `pydantic_ai.mcp.MCPServerHTTP` — HTTP/Streamable HTTP transport
- `pydantic_ai.mcp.MCPServerSSE` — Server-Sent Events transport
- `pydantic_ai.mcp.MCPServerStdio` — Local process stdio transport

Connect to any MCP server: `MCPServer('npx @playwright/mcp')`

### Model Provider Coverage

| Provider | Package | Status |
|----------|---------|--------|
| OpenAI | `openai 2.41.1` | ✅ Pre-installed |
| Anthropic | `anthropic 0.109.1` | ✅ Pre-installed |
| Google Gemini | `google-genai 2.8.0` | ✅ Pre-installed |
| Ollama | (ollama) | ❌ Not installed |
| AWS Bedrock | (boto3) | ❌ Not installed |
| Azure | (azure-ai-inference) | ❌ Not installed |

### Missing Configuration

| Item | Status |
|------|--------|
| `.env` file | ❌ Not found |
| `OPENAI_API_KEY` | ❌ Not configured |
| `ANTHROPIC_API_KEY` | ❌ Not configured |
| `GEMINI_API_KEY` | ❌ Not configured |

### Key Dependencies

| Package | Version | Status |
|---------|---------|--------|
| `mcp` (MCP SDK) | 1.27.2 | ✅ |
| `pydantic` | 2.13.4 | ✅ |
| `httpx` | 0.28.1 | ✅ |
| `openai` | 2.41.1 | ✅ |
| `anthropic` | 0.109.1 | ✅ |
| `google-genai` | 2.8.0 | ✅ |

### Verdict

**READY** — Fully installed, multi-provider (OpenAI + Anthropic + Gemini pre-installed), native MCP support with all three transport types. Only missing runtime API keys. **Recommended as primary framework.**

---

## 4. OpenAI Agents SDK — 🟢 READY

| Field | Value |
|-------|-------|
| **Version** | 0.17.5 |
| **Install Path** | `Agent-Frameworks/OpenAI-Agents/` |
| **Python Env** | `Agent-Frameworks/OpenAI-Agents/.venv/` (Python 3.12.13) |
| **Import** | `import agents` ✅ |
| **CLI** | 🟡 `run_demo_loop` available (Python REPL) |
| **Dependencies** | 43 packages |
| **Health** | 🟢 READY |

### Import Verification

| Test | Result |
|------|--------|
| `from agents import Agent, Runner, Handoff` | ✅ |
| `from agents import InputGuardrail, OutputGuardrail` | ✅ |
| `from agents.tracing import trace, Span` | ✅ |
| `from agents.mcp import MCPServer` | ✅ |
| `from agents.mcp import MCPServerStdio, MCPServerSse` | ✅ |
| `from agents.mcp import MCPServerStreamableHttp` | ✅ |
| `from agents import run_demo_loop` | ✅ |

### MCP Compatibility — ✅ **Native Support**

- `agents.mcp.MCPServer` — Base MCP server class
- `agents.mcp.MCPServerStdio` — Local stdio transport
- `agents.mcp.MCPServerSse` — Server-Sent Events transport
- `agents.mcp.MCPServerStreamableHttp` — Streamable HTTP transport
- `agents.mcp.MCPServerManager` — Multi-server lifecycle management

### Missing Configuration

| Item | Status |
|------|--------|
| `.env` file | ❌ Not found |
| `OPENAI_API_KEY` | ❌ Not configured |
| Tracing export key | ❌ Not configured (`set_tracing_disabled(True)` needed) |

### Key Dependencies

| Package | Version | Status |
|---------|---------|--------|
| `openai` | 2.41.1 | ✅ |
| `pydantic` | 2.13.4 | ✅ |
| `mcp` (MCP SDK) | 1.27.2 | ✅ |
| `httpx` | 0.28.1 | ✅ |
| `websockets` | 16.0 | ✅ |

### Verdict

**READY** — Fully installed with all modules. Native MCP support, guardrails, tracing, and handoff system. Only needs `OPENAI_API_KEY` to run. Strongly OpenAI-centric but best framework for production deployments needing safety features.

---

## 5. AutoGen — 🔴 BROKEN

| Field | Value |
|-------|-------|
| **Version** | 0.7.5 |
| **Install Path** | `Agent-Frameworks/AutoGen/` |
| **Python Env** | `Agent-Frameworks/AutoGen/.venv/` (Python 3.12.13) |
| **Import** | `import autogen_core` ✅ / `import autogen_agentchat` ✅ |
| **CLI** | ❌ None |
| **Dependencies** | 12 packages (bare minimum) |
| **Health** | 🔴 BROKEN |

### Import Verification

| Test | Result |
|------|--------|
| `from autogen_core import SingleThreadedAgentRuntime` | ✅ |
| `from autogen_core import RoutedAgent, BaseAgent` | ✅ |
| `from autogen_core import CancellationToken` | ✅ |
| `from autogen_core import TopicId, TypeSubscription` | ✅ |
| `from autogen_agentchat.agents import AssistantAgent` | ✅ |
| `from autogen_agentchat.agents import CodeExecutorAgent, UserProxyAgent` | ✅ |
| `from autogen_agentchat.teams import RoundRobinGroupChat` | ✅ |
| `from autogen_agentchat.teams import SelectorGroupChat` | ✅ |
| `from autogen_ext import Extension` | ❌ No `Extension` class in autogen_ext |

### MCP Compatibility — ❌ No Native Support

AutoGen v0.7.5 has no MCP support. Would need custom extension development or third-party packages to connect to MCP servers.

### CRITICAL: Missing LLM Providers

| Provider Package | Status | Impact |
|-----------------|--------|--------|
| `openai` | ❌ **MISSING** | Cannot use OpenAI models |
| `anthropic` | ❌ **MISSING** | Cannot use Anthropic models |
| `google-genai` | ❌ **MISSING** | Cannot use Gemini models |
| `ollama` | ❌ **MISSING** | Cannot use local models |
| `tiktoken` | ❌ **MISSING** | Token counting unavailable |

**AutoGen has zero LLM provider packages installed.** The framework is effectively non-functional for any AI task. It needs at minimum one provider package (e.g., `openai`) to be usable.

### Dependencies (Everything Installed)

```
annotated-types 0.7.0    (Pydantic dep)
autogen-agentchat 0.7.5  (Framework)
autogen-core 0.7.5       (Framework)
autogen-ext 0.7.5        (Framework)
jsonref 1.1.0            (Dependency)
opentelemetry-api 1.42.1 (Telemetry)
pillow 12.2.0            (Image handling)
protobuf 5.29.6          (Serialization)
pydantic 2.13.4          (Validation)
pydantic-core 2.46.4     (Validation core)
typing-extensions 4.15.0 (Types)
typing-inspection 0.4.2  (Types)
```

Only **12 packages** — the framework core with no usable AI capabilities.

### Verdict

**BROKEN** — Core framework installs and imports, but no LLM provider packages are available. `AssistantAgent.create()` will fail at runtime. Requires `pip install openai` (or equivalent) as a minimum fix. Also lacks MCP support and has the smallest ecosystem of all 5 frameworks.

---

## MCP Compatibility Matrix

| Framework | Native MCP | STDIO | SSE | HTTP | How to Connect |
|-----------|-----------|-------|-----|------|----------------|
| **PydanticAI** | ✅ Yes | ✅ | ✅ | ✅ | `MCPServer('npx @playwright/mcp')` |
| **OpenAI Agents SDK** | ✅ Yes | ✅ | ✅ | ✅ | `MCPServerStdio(params=...)` |
| **CrewAI** | ✅ Yes | ✅ | ✅ | ✅ | `MCPServerStdio(command='npx', args=['...'])` |
| **LangGraph** | ❌ No | 🟡 Via langchain-mcp-tools | 🟡 | 🟡 | Requires third-party package |
| **AutoGen** | ❌ No | ❌ | ❌ | ❌ | Requires custom extension |

---

## Configuration Gap Summary

| Framework | API Key Needed | .env File | Provider Packages | Ready to Run |
|-----------|---------------|-----------|-------------------|-------------|
| **PydanticAI** | OPENAI / ANTHROPIC / GEMINI | ❌ | ✅ All 3 installed | 🟢 With API key |
| **OpenAI Agents SDK** | OPENAI_API_KEY | ❌ | ✅ openai | 🟢 With API key |
| **CrewAI** | OPENAI_API_KEY | ❌ | 🟡 OpenAI only | 🟡 With API key |
| **LangGraph** | OPENAI_API_KEY | ❌ | 🟡 OpenAI only | 🟡 With API key |
| **AutoGen** | OPENAI_API_KEY | ❌ | 🔴 **None installed** | 🔴 Cannot run |

---

## Framework Size & Resource Comparison

| Framework | Packages | Approx Size | Memory Profile | Install Time |
|-----------|----------|-------------|----------------|--------------|
| **PydanticAI** | 147 | ~100 MB | Low (no heavy ML) | Fast |
| **OpenAI Agents SDK** | 43 | ~50 MB | Low | Fast |
| **LangGraph** | 42 | ~150 MB | Medium (langchain weight) | Medium |
| **CrewAI** | 142 | ~500 MB | High (chromadb, onnxruntime) | Long |
| **AutoGen** | 12 | ~30 MB | Very Low | Instant |

---

## Recommendations

### Fix AutoGen (Critical)
```powershell
Agent-Frameworks\AutoGen\.venv\Scripts\python.exe -m pip install openai tiktoken
# And/or:
Agent-Frameworks\AutoGen\.venv\Scripts\python.exe -m pip install anthropic google-genai
```

### Configure API Keys (All Frameworks)
Create a `.env` file in each framework directory or set environment variables at system level:
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY` (for PydanticAI, CrewAI optional)
- `GEMINI_API_KEY` (for PydanticAI)

### Add MCP Support to LangGraph
```powershell
Agent-Frameworks\LangGraph\.venv\Scripts\python.exe -m pip install langchain-mcp-tools
```

### Install CrewAI Provider Extras (Optional)
```powershell
Agent-Frameworks\CrewAI\.venv\Scripts\python.exe -m pip install crewai[anthropic]
```

---

## Primary Framework Selection Rationale

**PydanticAI (1.107.0)** is the healthiest framework due to:
1. **All three major model providers pre-installed** (OpenAI, Anthropic, Gemini)
2. **Native MCP support** with all transport types
3. **Lightweight core** with optional extras
4. **Pydantic-validated types** reduce runtime errors
5. **Fastest path to production** — add API key, write agent

**OpenAI Agents SDK (0.17.5)** is the best production choice when:
- Multi-agent handoff patterns are needed
- Built-in guardrails are required
- Tracing and observability matter
- OpenAI is the primary model provider

**CrewAI (1.14.7)** is unexpectedly capable with its native MCP support, but its size and Python version lock make it secondary.

---

*Generated by Claude Code — Phase 2 Agent Framework Audit*
