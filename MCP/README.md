# MCP Configuration Guide

> **Purpose:** Documents how MCP servers are configured and loaded in Business-OS.
> **Owner:** Infrastructure-Agent

## Config Architecture

Business-OS uses the **portable `.mcp.json`** pattern — all MCP server definitions live in the project root:

| File | Purpose | Canonical? |
|------|---------|-----------|
| `Business-OS/.mcp.json` | **Canonical** — all MCP server definitions | ✅ Yes |
| `Business-OS/MCP/.mcp.json` | Mirrors root config (kept for workspace tools) | 🔄 Sync from root |
| `~/.claude.json` | Runtime config — `mcpServers: {}`, `enabledMcpjsonServers` points to `.mcp.json` | ⚙️ Auto-managed |

## How It Works

1. The canonical config is `C:\Users\tnduk\Business-OS\.mcp.json`
2. `~/.claude.json` has `mcpServers: {}` (empty) and `enabledMcpjsonServers` listing all 9 servers
3. Claude Code reads `.mcp.json` from the project root and loads only the enabled servers
4. `MCP/.mcp.json` mirrors the root config for tools that expect it here

## Changing MCP Config

**To add/remove/change an MCP server:**

1. Edit `Business-OS/.mcp.json` (the canonical source)
2. Update `Business-OS/MCP/.mcp.json` to match
3. The change is picked up on next session restart

## Active Servers

See `Stack/Installed-MCPs.md` for full inventory and auth status.
