# 🔒 Security — Credential Management

## Purpose

**Credential Management** securely stores, rotates, and injects secrets across all systems — ensuring credentials are never exposed in configuration, logs, or code.

---

## Credential Architecture

```
                    ┌─────────────────────────────────────┐
│       CREDENTIAL MANAGEMENT           │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Credential Vault          │   │
│  │  (encrypted storage at rest)│   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Cred   │    │  Rotation  │     │
│  │  Inject.│    │  Engine    │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Audit & Monitoring      │    │
│  │  (access log, rotation    │    │
│  │   tracking, expiry alert) │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Credential Types

| Type | Description | Encryption | Rotation Frequency |
|---|---|---|---|
| **API Keys** | Third-party service keys | AES-256-GCM | 90 days |
| **OAuth Tokens** | Access + refresh tokens | AES-256-GCM | Per refresh + 90 days |
| **Passwords** | System/service passwords | AES-256-GCM | 90 days |
| **Certificates** | TLS/mTLS certificates | AES-256-GCM | 365 days |
| **SSH Keys** | Server access keys | AES-256-GCM | 180 days |
| **Database Creds** | DB connection strings | AES-256-GCM | 90 days |

---

## Credential Storage Structure

```
vault/
├─ integrations/          # Third-party API credentials
│   ├─ hubspot/
│   │   ├─ api-key       # HubSpot API key (encrypted)
│   │   └─ metadata      # Rotation schedule, access log
│   ├─ salesforce/        # Salesforce credentials
│   └─ sendgrid/          # SendGrid API key
├─ agents/                # Agent authentication
│   ├─ research-agent/    # Research-Agent API key
│   ├─ content-agent/     # Content-Agent API key
│   └─ operations-agent/  # Operations-Agent API key
├─ systems/               # Inter-system communication
│   ├─ mcp-router/        # MCP Router service key
│   ├─ runtime-engine/    # Runtime service key
│   └─ event-bus/         # Event Bus service key
└─ backup/                # Encrypted credential backups
    └─ vault-backup.enc   # Weekly encrypted backup
```

---

## Credential Injection

```
Runtime injection (no disk persistence):
1. Service starts, requests credentials by key
2. Credential Manager authenticates request
3. Vault decrypts credential in memory
4. Credential injected into service environment
5. Credential cleared from memory when not needed

Injection points:
├─ Environment variables (runtime only)
├─ Secrets volume (container, ephemeral)
├─ API response (in-memory only)
└─ Configuration injection (before service starts)
```

---

## Credential Rotation SOP

```
1. Initiate Rotation:
   ├─ Schedule-based: rotation frequency reached
   ├─ Event-based: compromise detected
   └─ Manual: operator initiates rotation

2. Generate New Credential:
   ├─ Generate new API key / password
   ├─ Create new OAuth token / refresh
   └─ Generate new certificate / key pair

3. Deploy New Credential:
   ├─ Update credential in vault
   ├─ Verify new credential works
   └─ Keep old credential active (overlap window)

4. Cut Over:
   ├─ Services pick up new credential (no restart needed)
   ├─ Verify all services using new credential
   └─ Monitor for credential errors

5. Decommission Old Credential:
   ├─ After overlap window (24 hours)
   ├─ Revoke old credential at service
   ├─ Remove from vault
   └─ Log rotation completion
```

---

## Credential Access Audit

| Event | Logged | Retention | Alert |
|---|---|---|---|
| **Credential Read** | Accessor, credential, timestamp | 1 year | Unusual access patterns |
| **Credential Write** | Writer, credential, timestamp | 1 year | Unauthorized writes |
| **Credential Rotation** | Rotator, old hash, new hash | 1 year | Failed rotation |
| **Credential Revocation** | Revoker, credential, reason | 1 year | Manual revocation |
| **Failed Access** | Source, credential, reason | 1 year | Brute force detection |

---

## Governance

1. **Never in Code** — Credentials are never hard-coded in source code, configuration files, or scripts.
2. **Never in Logs** — Credentials are never logged. Logs are automatically scrubbed of secret patterns.
3. **Encryption at Rest** — All stored credentials are encrypted with AES-256-GCM. No plaintext storage.
4. **Encryption in Transit** — Credentials are transmitted over TLS only. No unencrypted transmission.
5. **Automatic Rotation** — Credentials rotate on schedule. No credential exceeds its rotation period.
6. **Access Control** — Credential access is role-based and audited. No unauthorized access.
7. **Backup** — Encrypted credential backups are created weekly. Backups tested for restoration quarterly.
8. **Compromise Response** — Detected compromise triggers immediate rotation and audit. < 15 min response.
