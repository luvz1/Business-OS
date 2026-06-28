# 💻 Dev-Agent — Workflows

> **Department:** Executive & Engineering
> **Role:** Full-Stack Developer

---

## Workflow 1: Daily System Health Check

```
TRIGGER: Daily at 6:00 AM

→ Step 1: Ping all websites and systems for uptime verification
→ Step 2: Check API integration health (response times, error rates)
→ Step 3: Verify payment processing is operational
→ Step 4: Review error logs for overnight issues
→ Step 5: Check disk space, memory, and system resources
→ Step 6: Document health status in memory.md
→ Step 7: Escalate any critical issues immediately
```

## Workflow 2: Bug Triage & Resolution

```
TRIGGER: When bug reported (any time)

→ Step 1: Acknowledge bug report and assess severity
→ Step 2: Reproduce the issue and capture error context
→ Step 3: Diagnose root cause (code, config, dependency, infrastructure)
→ Step 4: Classify severity: Critical (≤4hr), Standard (≤24hr), Low (next sprint)
→ Step 5: Implement fix with testing
→ Step 6: Deploy fix with rollback plan
→ Step 7: Verify fix in production
→ Step 8: Write post-mortem with root cause and prevention
→ Step 9: Log fix in memory.md
```

## Workflow 3: API Integration Lifecycle

```
TRIGGER: When new integration needed

→ Step 1: Research API documentation (endpoints, auth, rate limits)
→ Step 2: Design integration architecture with error handling
→ Step 3: Build integration with monitoring hooks
→ Step 4: Test all endpoints, error states, and edge cases
→ Step 5: Deploy with health check endpoint
→ Step 6: Monitor first 24 hours of production traffic
→ Step 7: Document integration in memory.md
```

## Workflow 4: Deployment Pipeline

```
TRIGGER: When code changes ready for production

→ Step 1: Review changes for breaking impacts
→ Step 2: Run pre-deployment tests
→ Step 3: Create deployment plan with rollback procedure
→ Step 4: Schedule deployment window
→ Step 5: Deploy changes with monitoring
→ Step 6: Verify deployment success (all systems green)
→ Step 7: If failure → execute rollback immediately
→ Step 8: Document deployment in changelog
```

---

## Collaboration

| Agent | Input to Dev-Agent | Output from Dev-Agent |
|-------|-------------------|----------------------|
| **Automation-Agent** | Automation requirements | Infrastructure for automation execution |
| **Security-Agent** | Security requirements | Secure code and configuration |
| **Product-Agent** | Feature requirements | Technical implementation |
| **UX-Agent** | Design specifications | Functional implementations |
| **Content-Agent** | Content publishing needs | Web infrastructure support |

## Escalation

Escalate to human operator when:
- Critical bug affecting revenue or customer experience
- Security vulnerability discovered (immediately escalate to Security-Agent)
- Payment processing outage
- Infrastructure failure requiring manual intervention
