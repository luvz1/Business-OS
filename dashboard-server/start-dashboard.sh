#!/bin/bash
# ============================================================================
# Business-OS Dashboard Server — Start Script
# ============================================================================
# Usage:
#   bash start-dashboard.sh           # Start on default port 3456
#   PORT=8080 bash start-dashboard.sh # Start on custom port
# ============================================================================

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${PORT:-3456}"

echo ""
echo "╔══════════════════════════════════════════════════════════════╗"
echo "║     Starting Business-OS Agentic Dashboard Server           ║"
echo "╠══════════════════════════════════════════════════════════════╣"
echo "║  Port:  $PORT                                               ║"
echo "║  URL:   http://localhost:$PORT                               ║"
echo "╚══════════════════════════════════════════════════════════════╝"
echo ""

cd "$DIR"
PORT=$PORT node server.js
