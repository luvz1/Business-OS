# 🔒 Security — Threat Monitoring

## Purpose

**Threat Monitoring** continuously detects, analyzes, and responds to security threats — managing threat detection rules, behavioral analysis, threat intelligence, and automated response actions.

---

## Threat Monitoring Architecture

```
                    ┌─────────────────────────────────────┐
│          THREAT MONITORING            │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Detection Engine          │   │
│  │  (signature, anomaly,       │   │
│  │   behavioral)               │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Threat │    │  Intelli-  │     │
│  │  Invest.│    │  gence     │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Response Automation      │    │
│  │  (block, quarantine, alert)│    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Threat Detection Rules

| Rule | Type | Signal | Action | Severity |
|---|---|---|---|---|
| **Brute Force Attack** | Signature | > 10 failed logins in 5 min | Block IP for 1 hour | P1 |
| **Credential Stuffing** | Behavioral | Same creds tried from multiple IPs | Lock account, alert | P1 |
| **API Key Anomaly** | Anomaly | API key used from unusual location | Challenge + verify | P2 |
| **Data Exfiltration** | Behavioral | Abnormal data volume transfer | Throttle, alert | P1 |
| **Privilege Escalation** | Signature | User role changed without approval | Revert, lock, alert | P1 |
| **Suspicious Process** | Signature | Unrecognized process on system | Kill, quarantine | P2 |
| **Unusual Traffic Pattern** | Anomaly | Traffic from non-standard ports | Block, investigate | P2 |
| **Known Bad IP** | Intelligence | Source IP on threat list | Block immediately | P1 |
| **Malicious Payload** | Signature | SQL injection, XSS attempt | Block request, log | P2 |

---

## Behavioral Analysis

```
Baselines established per entity:
├─ Normal access times (business hours vs. after hours)
├─ Normal data volumes (queries, records, size)
├─ Normal access patterns (systems, endpoints, frequency)
├─ Normal geo-locations (expected source regions)
└─ Normal authentication frequency (per hour/day)

Deviation scoring:
├─ Score = weighted sum of behavioral deviations
├─ Weight depends on deviation severity and confidence
├─ Score > 70: flag for review (P3)
├─ Score > 85: alert (P2)
└─ Score > 95: automatic response (P1)
```

---

## Threat Intelligence Sources

| Source | Type | Update Frequency | Coverage |
|---|---|---|---|
| **Known Malicious IPs** | IP blacklist | Hourly | Global |
| **CVE Database** | Vulnerability list | Daily | All CVEs |
| **Attack Pattern Database** | MITRE ATT&CK | Weekly | Tactics, techniques |
| **Domain Reputation** | Domain blacklist | Daily | Malicious domains |
| **Hash Intelligence** | File hash DB | Daily | Known malware |
| **Community Intel** | Threat feeds | Real-time | Emerging threats |

---

## Automated Response Actions

| Response | Trigger | Description | Reversible |
|---|---|---|---|
| **Block IP** | Brute force, known bad IP | Add to firewall deny list | Yes (after review) |
| **Lock Account** | Credential compromise | Disable account, force password reset | Yes (Admin) |
| **Quarantine System** | Malware detection | Isolate from network | Partial |
| **Revoke Token** | Token compromise | Invalidate all tokens | Yes (reissue) |
| **Rate Limit** | DoS-like behavior | Reduce allowed request rate | Yes (auto-decay) |
| **Alert Operator** | Confirmed threat | Notify Security team | N/A |
| **Escalate** | Critical threat | Alert CTO, initiate incident response | N/A |

---

## Threat Response SOP

```
1. Detect:
   ├─ Automated rule fires
   ├─ Behavioral anomaly exceeds threshold
   ├─ Intelligence match found
   └─ Manual report (rare)

2. Triage:
   ├─ Verify detection accuracy (false positive?)
   ├─ Determine severity (P1-P4)
   ├─ Assess scope (single user, system, global)
   └─ Decide response (automatic vs. manual)

3. Respond:
   ├─ Execute automated response (if applicable)
   ├─ Manual: follow threat response runbook
   ├─ Document actions in incident timeline
   └─ Notify stakeholders per severity

4. Recover:
   ├─ Remove threat containment
   ├─ Restore affected systems
   ├─ Verify no residual threat
   └─ Monitor for re-emergence (48 hours)

5. Post-Threat:
   ├─ Root cause analysis
   ├─ Update detection rules
   ├─ Update threat intelligence
   └─ Document lessons learned
```

---

## Governance

1. **Continuous Monitoring** — Threat monitoring runs 24/7. No monitoring gaps.
2. **Detection Coverage** — All threat categories have detection rules. No uncovered attack vectors.
3. **False Positive Management** — > 10% false positive rate triggers rule review and refinement.
4. **Response Automation** — Known threat patterns have automated responses. No delay in known scenarios.
5. **Threat Intelligence Currency** — Threat intelligence feeds are updated per schedule. No stale intelligence.
6. **Threat Monitoring Audit** — Every detection and response is logged: rule, signal, action, outcome.
7. **Threat Hunting** — Proactive threat hunting is conducted weekly. No purely reactive posture.
8. **Continuous Improvement** — Detection rules are reviewed monthly. Gaps identified in reviews are addressed.
