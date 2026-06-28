#!/bin/bash
# ============================================================================
# Claude Code Observatory — Unified Run Script
# ============================================================================
# This script starts the real-time observatory backend and opens the
# web dashboard in your default browser.
#
# Usage:
#   bash run-system.sh              # Start on default port 3457
#   PORT=8080 bash run-system.sh    # Start on custom port
# ============================================================================

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORT="${PORT:-3457}"

echo ""
echo "╔══════════════════════════════════════════════════════════════════╗"
echo "║        Claude Code Observatory — Launch Sequence                ║"
echo "╠══════════════════════════════════════════════════════════════════╣"
echo "║  Port:    $PORT                                                 ║"
echo "║  URL:     http://localhost:$PORT                                 ║"
echo "║  Source:  $(dirname "$DIR")/.claude/                        ║"
echo "╚══════════════════════════════════════════════════════════════════╝"
echo ""

cd "$DIR"

# Check if node_modules exist
if [ ! -d "node_modules" ]; then
  echo "📦 Installing dependencies..."
  npm install express ws chokidar 2>&1
fi

echo "🚀 Starting observatory server..."
echo ""

PORT=$PORT node server.js
