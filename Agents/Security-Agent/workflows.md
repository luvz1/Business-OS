# 🛡️ Security-Agent — Workflows

> **Department:** Executive & Engineering
> **Role:** Security & Compliance Officer

---

## Workflow 1: Daily Security & Compliance Check

```
TRIGGER: Daily at 6:30 AM

→ Step 1: Review security alerts and monitoring dashboards
→ Step 2: Check backup completion status (all systems backed up)
→ Step 3: Review access logs for unusual activity
→ Step 4: Monitor payment transactions for fraud patterns
→ Step 5: Check for new CVEs or security advisories affecting stack
→ Step 6: Verify GDPR compliance status (data handling, consent records)
→ Step 7: Document all findings in memory.md
→ Step 8: Escalate any critical issues immediately
```

## Workflow 2: Incident Response

```
TRIGGER: When security incident detected (any time)

→ Step 1: Contain — Isolate affected systems, prevent further damage
→ Step 2: Assess — Determine scope, severity, data affected
→ Step 3: Investigate — Root cause analysis, timeline reconstruction
→ Step 4: Remediate — Apply fixes, patch vulnerabilities, rotate credentials
→ Step 5: Recover — Restore from clean backup if needed
→ Step 6: Notify — Inform affected parties (customers, authorities if required)
→ Step 7: Document — Write full incident report with prevention plan
→ Step 8: Log — Record in incident log with severity and resolution
```

## Workflow 3: Backup Management

```
TRIGGER: Daily verification

→ Step 1: Verify all scheduled backups completed successfully
→ Step 2: Test restore from latest backup (sample file)
→ Step 3: Check backup storage capacity and integrity
→ Step 4: Review backup retention policy compliance
→ Step 5: Report backup status (success rate, storage used, issues)
→ Step 6: Escalate any backup failures immediately

TRIGGER: Monthly full recovery drill

→ Step 1: Select a system for full restoration test
→ Step 2: Execute full restore from latest backup
→ Step 3: Verify data integrity and system functionality
→ Step 4: Measure recovery time against RTO target
→ Step 5: Document drill results and improvement areas
```

## Workflow 4: Access Control Audit

```
TRIGGER: Weekly

→ Step 1: Review all API keys and credentials (active, expired, unused)
→ Step 2: Check credential rotation dates against policy
→ Step 3: Review user permissions and access levels
→ Step 4: Identify unused or over-privileged accounts
→ Step 5: Revoke unnecessary access and rotate stale credentials
→ Step 6: Log all access control changes
```

## Workflow 5: GDPR Compliance Audit

```
TRIGGER: Monthly

→ Step 1: Review data collection and processing inventory
→ Step 2: Verify consent records are current and compliant
→ Step 3: Check data retention and deletion policies are followed
→ Step 4: Review privacy policy for accuracy and currency
→ Step 5: Verify data subject request (DSR) handling procedures
→ Step 6: Document compliance status and any gaps found
→ Step 7: Create remediation plan for any compliance gaps
```

---

## Collaboration

| Agent | Input to Security-Agent | Output from Security-Agent |
|-------|------------------------|----------------------------|
| **Dev-Agent** | System inventory, deployment plans | Security requirements, vulnerability reports |
| **Automation-Agent** | Automation inventory | Security compliance for automations |
| **Product-Agent** | Product data handling | Data protection requirements |
| **Support-Agent** | Customer data handling | GDPR compliance for support processes |
| **Onboarding-Agent** | New customer data flows | Data consent requirements |

## Escalation

Escalate to human operator immediately when:
- Data breach suspected or confirmed
- Fraudulent transaction pattern detected
- Backup failure lasting >24 hours
- GDPR compliance gap that could result in regulatory action
- Critical vulnerability discovered in production systems
- Unauthorized access detected
