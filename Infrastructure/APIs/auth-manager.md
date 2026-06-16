# 🔌 APIs — Auth Manager

## Purpose

The **Auth Manager** handles all authentication and authorization for external API connections — managing credentials, OAuth flows, token refresh, and secure credential storage with rotation automation.

---

## Auth Architecture

```
                    ┌─────────────────────────────────────┐
│            AUTH MANAGER                │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Credential Vault          │   │
│  │  (AES-256-GCM encrypted)    │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  OAuth  │    │  API Key   │     │
│  │  Flows  │    │  Manager   │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Token Refresh Engine    │    │
│  │  (automatic, pre-expiry)  │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Auth Types

| Type | Storage | Refresh | Rotation | Use Case |
|---|---|---|---|---|
| **API Key** | Encrypted vault | Manual rotation | 90 days max | Simple HTTP APIs |
| **OAuth 2.0** | Encrypted vault | Auto-refresh at 80% expiry | 90 days | HubSpot, Salesforce, Google |
| **OAuth 2.0 + JWT** | Encrypted vault | Auto-refresh at 80% expiry | 90 days | Service accounts |
| **Basic Auth** | Encrypted vault | Manual rotation | 30 days | Legacy systems |
| **Bearer Token** | Encrypted vault | Auto-refresh | Per token policy | Modern APIs |
| **mTLS** | Encrypted cert store | Certificate rotation | 365 days | High-security APIs |

---

## Credential Vault Structure

```
Credential Vault
├── Integrations/
│   ├── hubspot/
│   │   ├── client_id (encrypted)
│   │   ├── client_secret (encrypted)
│   │   ├── refresh_token (encrypted)
│   │   └── access_token (encrypted, cached)
│   ├── sendgrid/
│   │   └── api_key (encrypted)
│   └── stripe/
│       └── secret_key (encrypted)
├── Agents/
│   ├── research-agent/
│   │   └── api_tokens (encrypted)
│   └── ...
└── System/
    ├── encryption_key (HSM-managed)
    └── rotation_log
```

---

## OAuth 2.0 Flow

```
1. Initiate Auth
   ├─ Generate auth URL with scopes
   ├─ Redirect user to auth URL
   └─ Listen for callback

2. Handle Callback
   ├─ Receive authorization code
   ├─ Exchange code for tokens
   └─ Store access + refresh tokens

3. Use Token
   ├─ Attach access token to API requests
   ├─ Monitor token expiry
   └─ Refresh before expiry

4. Token Refresh
   ├─ Detect token at 80% of TTL
   ├─ Use refresh token to get new access token
   ├─ Update stored tokens
   └─ Retry failed requests with new token

5. Token Revocation
   ├─ On security event or rotation
   ├─ Revoke current tokens
   └─ Initiate new OAuth flow
```

---

## Credential Rotation SOP

```
Step 1: Rotation Schedule Check
  ├─ Check all credentials daily
  ├─ Flag credentials within 10 days of expiry
  └─ Initiate rotation for flagged credentials

Step 2: Generate New Credentials
  ├─ API Key: Generate new key via API dashboard
  ├─ OAuth: Initiate fresh OAuth flow
  └─ Certificate: Generate new CSR, get signed

Step 3: Validate New Credentials
  ├─ Test new credentials against API
  ├─ Verify all required permissions
  └─ Confirm rate limits are unaffected

Step 4: Swap Credentials
  ├─ Activate new credentials (dual-write during transition)
  ├─ Deactivate old credentials after 1 hour
  └─ Revoke old credentials after 24 hours

Step 5: Audit
  ├─ Log rotation event
  ├─ Update credential metadata
  └─ Notify Operations-Agent
```

---

## Governance

1. **Encryption at Rest** — All credentials encrypted with AES-256-GCM. No plaintext credential storage.
2. **Encryption in Transit** — All auth traffic over TLS 1.3. No unencrypted credential transmission.
3. **Least Privilege** — Each integration uses its own credentials. No credential sharing.
4. **Automatic Rotation** — Rotation is automated for all credential types. Manual rotation as fallback.
5. **Pre-Expiry Refresh** — Tokens are refreshed before expiry (80% of TTL). No expiry-caused failures.
6. **Revocation on Breach** — Credential revocation is immediate on security event. Automated via Security/.
7. **Vault Access Audit** — Every vault access is logged: credential, accessor, timestamp, purpose.
8. **HSM Key Management** — Vault encryption keys managed via HSM. No software-only key storage.
