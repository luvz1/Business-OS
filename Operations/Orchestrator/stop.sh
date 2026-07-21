#!/bin/bash
# Business-OS Master Orchestrator Shutdown
# Gracefully stops all Operations services.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "========================================"
echo "  Business-OS Orchestrator Shutdown"
echo "  $(date)"
echo "========================================"

# Activate virtual environment if available
if [ -f "$ROOT_DIR/.venv/bin/activate" ]; then
    source "$ROOT_DIR/.venv/bin/activate"
elif [ -f "$ROOT_DIR/.venv/Scripts/activate" ]; then
    source "$ROOT_DIR/.venv/Scripts/activate"
fi

export PYTHONPATH="$ROOT_DIR:$PYTHONPATH"

# 1. Stop master orchestrator (by PID file)
echo "[1/3] Stopping master orchestrator..."
python "$SCRIPT_DIR/master_orchestrator.py" --stop 2>/dev/null || true

# 2. Kill other Operations processes
echo "[2/3] Stopping supporting services..."
for PID_FILE in \
    "$ROOT_DIR/Operations/Orchestrator/.orchestrator.pid" \
    "$ROOT_DIR/Systems/Execution-Engine/.daemon.pid"; do
    if [ -f "$PID_FILE" ]; then
        PID=$(cat "$PID_FILE" 2>/dev/null)
        if [ -n "$PID" ]; then
            echo "  Stopping PID $PID"
            kill "$PID" 2>/dev/null || true
            rm -f "$PID_FILE"
        fi
    fi
done

# 3. Kill health_monitor and self_healer by process name
echo "[3/3] Stopping health monitor and self-healer..."
pkill -f "health_checker.py --continuous" 2>/dev/null || true
pkill -f "self_healer.py --continuous" 2>/dev/null || true

echo ""
echo "  All services stopped."
echo "  $(date)"
