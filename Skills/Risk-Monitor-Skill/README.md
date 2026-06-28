# Risk-Monitor-Skill

> **Purpose:** Detects failures — monitors all system outputs for anomalies
> **Owner:** Master-Intelligence-Agent · COO-Agent
> **Last Updated:** 2026-06-20

---

## Description

Continuously monitors the entire Business-OS for failures, anomalies, and risks. Checks posting logs, agent health, queue status, MCP server health, and revenue metrics. Flags issues as:

| Severity | Color | Response Time | Action |
|----------|-------|---------------|--------|
| **Critical** | 🚨 | Immediate | Alert CEO, halt affected processes |
| **Warning** | ⚠️ | Within 1 hour | Alert COO, investigate root cause |
| **Info** | ℹ️ | Within 24 hours | Log for daily review |

## Detection Sources

| Source | What It Monitors | Scan Frequency |
|--------|-----------------|----------------|
| `Analytics/posting-logs/` | Posting failures, platform errors | Every 15 min |
| `Analytics/monitoring/` | Comment anomalies, engagement drops | Every 30 min |
| `Analytics/publishing-logs/` | Publishing cycle failures | After each cycle |
| `Dashboard/active-agents.md` | Agent health degradation | Daily at 06:20 |
| `MCP/MCP-HEALTHCHECK.md` | MCP server connectivity | Every 15 min |
| `Queue/DAY-*/` | Queue emptiness, stale content | Daily at 06:20 |

## Trigger Conditions

| Condition | Severity | Action |
|-----------|----------|--------|
| Posting failure rate > 20% in any cycle | ⚠️ Warning | Retry failed platforms, log severity |
| Queue empty for > 24 hours | ⚠️ Warning | Alert Content Department |
| MCP server down | 🚨 Critical | Attempt restart, alert Dev-Agent |
| Revenue < 50% of daily target | ⚠️ Warning | Flag in next CEO brief |
| Agent documentation missing | ℹ️ Info | Log for daily maintenance |
| Posting success rate < 80% for 3+ cycles | 🚨 Critical | Halt automated posting, manual review |

## Output

Risk flags are included in the Master Intelligence daily brief and logged to `Analytics/master-intel/intel-YYYY-MM-DD.jsonl`.

## Usage

The Master Intelligence engine runs this automatically:

```bash
# Run full risk scan
python Scripts/executive/master_intelligence.py

# Check publishing cycle failures
python Scripts/executive/publishing_orchestrator.py --status
```
