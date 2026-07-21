# Health Endpoints

> **Purpose:** Documents all health check endpoints and monitoring entry points.
> **Owner:** Operations Manager

## CLI Endpoints

| Command | Description | Frequency |
|---------|-------------|-----------|
| `python health_checker.py` | Single health check pass | As needed |
| `python health_checker.py --continuous` | Continuous monitoring | 30s interval |
| `python health_checker.py --json` | Machine-readable health report | As needed |
| `python health_checker.py --alerts-only` | Only show issues | As needed |

## File-Based Health Signals

| File | Written By | Format | Contents |
|------|-----------|--------|----------|
| `Operations/Health/health-report.json` | health_checker.py | JSON | All check results with overall status |
| `Operations/Health/active-alerts.json` | health_checker.py | JSON | Active alerts that need attention |
| `Operations/Orchestrator/.orchestrator-heartbeat.json` | master_orchestrator.py | JSON | Heartbeat with phase completion counts |
| `Operations/Orchestrator/.orchestrator-state.json` | master_orchestrator.py | JSON | Full orchestrator execution state |

## HTTP Endpoints (Legacy)

The Systems/Execution-Engine/trigger_server.py provides HTTP health endpoints:

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Simple health check (200 OK) |
| `/status` | GET | Full status including queue and phases |

These are served on port 8080 by default.

## Automated Alert Flow

```
health_checker.py --continuous
    ↓ every 30s
health_report.json   active-alerts.json
    ↓ (read by)
failure_detector.py
    ↓ if failures found
self_healer.py
    ↓ if action taken
heal-log.jsonl
```

## Alert Severity Levels

| Level | Icon | Action Required | Notification |
|-------|------|----------------|--------------|
| PASS | ✅ | None | None |
| INFO | ℹ️ | Monitor | None |
| WARN | ⚠️ | Investigate within 24h | Logged to alerts |
| FAIL | ❌ | Immediate action | Logged + self-heal triggered |
