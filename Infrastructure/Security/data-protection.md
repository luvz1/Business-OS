# 🔒 Security — Data Protection

## Purpose

**Data Protection** safeguards all data within the system — managing encryption, classification, masking, retention, and compliance controls to ensure data confidentiality, integrity, and availability.

---

## Data Protection Architecture

```
                    ┌─────────────────────────────────────┐
│          DATA PROTECTION             │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Data Classification       │   │
│  │  (public, internal,       │   │
│  │   confidential, restricted)│   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │Encrypt. │    │  Data      │     │
│  │ Engine  │    │  Masking   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Retention & Disposal    │    │
│  │  (compliance, deletion)    │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Data Classification

| Level | Label | Examples | Access | Encryption |
|---|---|---|---|---|
| **L1** | Public | Marketing content, docs | No auth required | In-transit only |
| **L2** | Internal | System metrics, logs | Authenticated users | In-transit + at-rest |
| **L3** | Confidential | Lead data, deal amounts | Role-based access | In-transit + at-rest + field-level |
| **L4** | Restricted | Credentials, PII, secrets | Explicit access grant | In-transit + at-rest + field-level + tokenization |

---

## Encryption Standards

| Layer | Algorithm | Key Length | Key Rotation | Scope |
|---|---|---|---|---|
| **In-Transit** | TLS 1.3 | 256-bit | 1 year | All network traffic |
| **At-Rest (Storage)** | AES-256-GCM | 256-bit | 90 days | All persistent data |
| **At-Rest (Database)** | AES-256-CBC | 256-bit | 90 days | Database tables |
| **Field-Level** | AES-256-GCM | 256-bit | Per credential | Sensitive fields |
| **Backup** | AES-256-GCM | 256-bit | Per backup | All backup data |

---

## Data Masking

| Data Type | Masking Technique | Example |
|---|---|---|
| **Email** | Prefix masking | j***@example.com |
| **Phone** | Middle digits mask | (555) ***-1234 |
| **Credit Card** | Last 4 digits | **** **** **** 1234 |
| **SSN** | Last 4 digits | ***-**-1234 |
| **Address** | Street number mask | 123 M*** St |
| **API Key** | Full mask | ***...*** (key) |
| **Password** | Full mask | ***...*** |

```
Masking rules:
├─ Apply at presentation layer (UI, API response)
├─ Original data stored encrypted, not masked
├─ Masking is irreversible
└─ Role-based: some roles see unmasked data (Admin, compliance)
```

---

## Data Retention Policy

| Data Category | Active Retention | Archive Retention | Total | Disposal |
|---|---|---|---|---|
| **Customer Data** | Duration of engagement | 3 years | Engagement + 3 years | Secure deletion |
| **Analytics** | 90 days | 1 year | 1 year | Aggregation + delete |
| **Logs** | 30 days | 90 days | 90 days | Secure deletion |
| **Audit Logs** | 1 year | 6 years | 7 years | Secure deletion |
| **Metrics** | 90 days | 90 days | 180 days | Deletion |
| **Backups** | 30 days | 1 year | 1 year | Secure deletion |

---

## Secure Deletion SOP

```
1. Identify data to delete per retention policy
2. Verify deletion is compliant (legal hold check)
3. Execute deletion:
   ├─ Database: DROP TABLE / secure delete rows
   ├─ Files: shred / overwrite (3 passes)
   ├─ Backups: rotate out backup containing data
   └─ Logs: remove log entries (if required)
4. Verify deletion (count query, file listing)
5. Log deletion event (what, when, auditor)
```

---

## Governance

1. **Data Classification Required** — Every data element has a classification. No unclassified data.
2. **Encryption Everywhere** — Data is encrypted in-transit and at-rest. No plaintext data storage.
3. **Least Access** — Data access is granted per classification level. No over-permissioned access.
4. **Data Minimization** — Only necessary data is collected and stored. No excessive data collection.
5. **Retention Compliance** — Data is retained per policy and securely deleted at end of life.
6. **Data Protection Audit** — Data protection controls are audited quarterly. Gaps are addressed within 30 days.
7. **Breach Notification** — Data breach notification within 72 hours per regulatory requirements.
8. **Privacy by Design** — Data protection is built into system design. Privacy impact assessment for new features.
