# 🤖 Automation Template — [Automation Name]

> **Template Version:** 1.0 · **Status:** [Design | Build | Test | Active | Deprecated] · **Owner:** Automation-Agent

---

## 1. Automation Overview

| Field | Value |
|---|---|
| **Automation Name** | |
| **Purpose** | |
| **Trigger** | [Schedule / Webhook / Event / API Call] |
| **Frequency** | [Real-time / Hourly / Daily / Weekly / Monthly] |
| **Input(s)** | |
| **Output(s)** | |
| **Dependencies** | |
| **SLA** | [Max execution time] |
| **Owner** | |

---

## 2. Trigger Configuration

| Trigger Type | Detail |
|---|---|
| **Schedule** | [Cron expression or interval] |
| **Webhook** | [Endpoint URL, method, payload] |
| **Event** | [Event name, source system] |
| **API Call** | [Endpoint, auth, payload] |

**Trigger Conditions:**
```
[Additional conditions that must be true for execution, e.g., "Only run if queue is empty"]
```

---

## 3. Execution Flow

```
START → [Step 1] → [Step 2] → [Step 3] → SUCCESS
                            ↘
                           [Error Handler] → RETRY / ESCALATE
```

| Step | Action | System/Tool | Expected Duration | Success Criteria |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |
| 5 | | | | |

---

## 4. Error Handling

| Error Type | Detection | Auto-Recovery | Retry Logic | Escalation |
|---|---|---|---|---|
| API timeout | | | | |
| Data validation | | | | |
| Auth failure | | | | |
| Rate limited | | | | |
| Unknown | | | | |

---

## 5. Logging & Monitoring

| Log Type | Detail | Storage | Retention |
|---|---|---|---|
| Execution log | Start, end, duration, status | | |
| Error log | Error type, message, stack trace | | |
| Data log | Input/output summary | | |

**Alert Rules:**
| Condition | Severity | Notification |
|---|---|---|
| | [Critical / Warning / Info] | |

---

## 6. Testing

### Test Scenarios

| Test | Input | Expected Output | Status |
|---|---|---|---|
| Happy path | | | |
| Error condition 1 | | | |
| Error condition 2 | | | |
| Edge case 1 | | | |
| Idempotency | | | |

### Rollback Plan
```
[Steps to rollback if automation fails in production]
```

---

## 7. Dependencies & Permissions

| Dependency | Version | Purpose |
|---|---|---|
| API Key | | |
| Service Account | | |
| Database connection | | |
| Third-party service | | |

---

## 8. Deployment Checklist

- [ ] Tested in staging environment
- [ ] All error paths covered
- [ ] Monitoring and alerting configured
- [ ] Documentation updated
- [ ] Rollback plan documented
- [ ] Stakeholder notified
- [ ] First 3 executions monitored closely

---

## 9. Version History

| Version | Date | Author | Changes |
|---|---|---|---|
| 1.0 | | | Initial |
| | | | |
