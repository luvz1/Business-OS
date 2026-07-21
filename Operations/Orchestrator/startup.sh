#!/bin/bash
# Business-OS Master Orchestrator Startup
# Launches the orchestrator daemon for 24/7 autonomous operation.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "========================================"
echo "  Business-OS Orchestrator Startup"
echo "  $(date)"
echo "========================================"

# Activate virtual environment if available
if [ -f "$ROOT_DIR/.venv/bin/activate" ]; then
    source "$ROOT_DIR/.venv/bin/activate"
elif [ -f "$ROOT_DIR/.venv/Scripts/activate" ]; then
    source "$ROOT_DIR/.venv/Scripts/activate"
fi

# 1. Export PYTHONPATH for imports
export PYTHONPATH="$ROOT_DIR:$PYTHONPATH"

# 2. Kill any existing orchestrator
echo "[1/4] Stopping existing orchestrator..."
python "$SCRIPT_DIR/master_orchestrator.py" --stop 2>/dev/null || true

# 3. Start health monitor
echo "[2/4] Starting health monitor..."
python "$ROOT_DIR/Operations/Health/health_checker.py" --continuous &
HEALTH_PID=$!
echo "  Health monitor PID: $HEALTH_PID"

# 4. Start self-healer
echo "[3/4] Starting self-healer..."
python "$ROOT_DIR/Operations/Recovery/self_healer.py" --continuous &
HEALER_PID=$!
echo "  Self-healer PID: $HEALER_PID"

# 5. Start main orchestrator daemon
echo "[4/4] Starting master orchestrator..."
python "$SCRIPT_DIR/master_orchestrator.py" --daemon &
ORCH_PID=$!
echo "  Orchestrator PID: $ORCH_PID"

echo ""
echo "  All services started."
echo "  Orchestrator: $ORCH_PID"
echo "  Health monitor: $HEALTH_PID"
echo "  Self-healer: $HEALER_PID"
echo ""
echo "  To stop: $SCRIPT_DIR/stop.sh"
