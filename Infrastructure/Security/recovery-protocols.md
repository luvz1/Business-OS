# 🔒 Security — Recovery Protocols

## Purpose

**Recovery Protocols** outline procedures for restoring systems after security incidents — managing containment, eradication, system restoration, and post-incident hardening.

---

## Recovery Architecture

```
                    ┌─────────────────────────────────────┐
│          RECOVERY PROTOCOLS           │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Containment               │   │
│  │  (isolate, stop, preserve)  │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Eradi- │    │  System    │     │
│  │  cation │    │  Restore   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Post-Incident Hardening │    │
│  │  (prevent recurrence)      │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Security Incident Types

| Incident Type | Containment Strategy | Recovery Time | Evidence Preservation |
|---|---|---|---|
| **Credential Compromise** | Revoke credentials, rotate all | < 30 min | Credential access logs |
| **Account Takeover** | Lock account, force reset | < 1 hour | Session logs, access patterns |
| **Data Breach** | Block exfiltration path | < 4 hours | Audit trail, database logs |
| **Malware/Backdoor** | Quarantine system(s) | < 8 hours | System snapshot, memory dump |
| **DoS/DDoS** | Rate limit, block IPs | < 30 min | Traffic logs, patterns |
| **Insider Threat** | Revoke access, preserve evidence | < 2 hours | All system logs |
| **Supply Chain Attack** | Quarantine affected components | < 24 hours | Build logs, dependency audit |

---

## Containment Strategies

| Strategy | Description | When to Use |
|---|---|---|
| **Network Isolation** | Remove system from network | Active threat, lateral movement risk |
| **Credential Revocation** | Invalidate all credentials | Credential compromise |
| **Account Locking** | Disable user/agent account | Account takeover |
| **Process Termination** | Kill suspicious processes | Malware, backdoor |
| **Traffic Blocking** | Block malicious IPs | DoS, brute force |
| **Service Shutdown** | Gracefully stop service | Data breach containment |
| **Snapshot Freeze** | Preserve system state for forensics | Evidence preservation |

---

## Recovery Phases

```
Phase 1: Containment (0-30 min)
├─ Isolate affected systems
├─ Preserve forensic evidence
├─ Block attack vectors
└─ Notify Security team

Phase 2: Eradication (30 min - 4 hours)
├─ Remove malicious artifacts
├─ Patch exploited vulnerabilities
├─ Rotate all affected credentials
└─ Verify no residual compromise

Phase 3: Restoration (4-8 hours)
├─ Restore systems from clean backup
├─ Verify data integrity (checksums)
├─ Apply security patches
└─ Return system to service

Phase 4: Hardening (1-7 days)
├─ Root cause analysis
├─ Implement preventive controls
├─ Update detection rules
├─ Update incident runbooks
└─ Document lessons learned
```

---

## Forensic Evidence Collection

| Evidence Type | Collection Method | Priority | Storage |
|---|---|---|---|
| **System Logs** | Archive /var/log, event logs | High | Encrypted storage, 1 year |
| **Network Logs** | Packet capture, firewall logs | High | Encrypted storage, 90 days |
| **Memory Dump** | RAM capture | Medium | Encrypted storage, 30 days |
| **Disk Image** | Forensically-sound copy | Medium | Encrypted storage, 1 year |
| **Process List** | Running process snapshot | Medium | Encrypted storage, 90 days |
| **File System** | File access timestamps, changes | Low | Encrypted storage, 90 days |
| **Database State** | Query logs, change logs | High | Encrypted storage, 1 year |

---

## Post-Incident Hardening

| Hardening Action | Priority | Timeline | Verification |
|---|---|---|---|
| **Patch Vulnerability** | Critical | Within 24 hours | Vulnerability scan |
| **Update Detection Rules** | High | Within 48 hours | Test detection |
| **Rotate All Credentials** | Critical | Within 1 hour | Verify new creds work |
| **Update Access Policies** | High | Within 1 week | Policy review |
| **Improve Monitoring** | Medium | Within 2 weeks | Alert test |
| **Update Runbooks** | Medium | Within 1 week | Tabletop exercise |
| **Team Training** | Medium | Within 1 month | Training completion |

---

## Governance

1. **Containment First** — Containment takes priority over eradication. Stop the bleeding before cleanup.
2. **Evidence Preservation** — Forensic evidence is preserved before any recovery action. No destruction of evidence.
3. **Documented Recovery** — Every recovery step is documented: action, timestamp, operator, outcome.
4. **Recovery Verification** — Post-recovery verification confirms system integrity and data completeness.
5. **Post-Incident Review** — Every security incident has a post-incident review within 48 hours.
6. **Recovery Testing** — Recovery protocols are tested quarterly. Tabletop exercises for each incident type.
7. **Communication Discipline** — Stakeholders receive recovery status updates every 30 minutes during active recovery.
8. **Continuous Improvement** — Recovery gaps identified in post-incident reviews are addressed within 30 days.
