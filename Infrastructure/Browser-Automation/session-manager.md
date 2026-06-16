# 🌐 Browser-Automation — Session Manager

## Purpose

The **Session Manager** manages browser sessions — handling cookie persistence, login state, session rotation, and multi-account management for reliable, authenticated browsing.

---

## Session Architecture

```
                    ┌─────────────────────────────────────┐
│           SESSION MANAGER              │
│                                      │
│  ┌──────────────────────────────┐   │
│  │    Session Store             │   │
│  │  (cookies, localStorage,    │   │
│  │   IndexedDB)                │   │
│  └────┬───────────────┬─────────┘   │
│       │               │             │
│  ┌────▼────┐    ┌─────▼──────┐     │
│  │  Login  │    │  Session   │     │
│  │  Engine │    │  Rotation  │     │
│  └────┬─────┘   └──────┬──────┘     │
│       │                │            │
│  ┌────▼────────────────▼──────┐    │
│  │    Multi-Account Manager   │    │
│  │  (account pools, quotas)  │    │
│  └─────────────────────────────┘    │
└─────────────────────────────────────┘
```

---

## Session Storage

| Storage Type | Data | Persistence | Cleanup |
|---|---|---|---|
| **Cookies** | Auth tokens, preferences | Encrypted file | Per-task or expiry |
| **localStorage** | Site-specific state | Encrypted file | Per-task |
| **sessionStorage** | Tab-specific state | Memory | On tab close |
| **IndexedDB** | Large client data | Encrypted file | Per-task |
| **Cache Storage** | Response cache | Disk | TTL-based |

---

## Session Lifecycle

```
         ┌──────────────┐
         │  New Session │
         └──────┬───────┘
                │
         ┌──────▼───────┐
         │  Authenticate │  Login, load saved session
         └──────┬───────┘
                │
         ┌──────▼───────┐
         │   Active     │  Execute browser workflow
         └──────┬───────┘
                │
      ┌─────────┴──────────┐
      │                    │
┌─────▼──────┐     ┌──────▼───────┐
│  Session   │     │  Session     │
│  Saved     │     │  Expired     │
└─────┬──────┘     └──────┬───────┘
      │                   │
      │            ┌──────▼───────┐
      │            │  Reauth or   │
      └────────────┤  New Session │
                   └──────────────┘
```

---

## Multi-Account Management

| Platform | Accounts | Strategy | Quota per Account | Cooldown |
|---|---|---|---|---|
| **Google** | 3 | Round-robin | 50 queries/hour | 5 min |
| **LinkedIn** | 3 | Round-robin | 30 actions/hour | 10 min |
| **Twitter/X** | 2 | Round-robin | 50 actions/hour | 5 min |
| **Facebook** | 2 | Round-robin | 20 actions/hour | 10 min |

---

## Account Rotation Strategy

```
Rotation triggers:
├─ Rate limit detected (429 response)
├─ Captcha detected
├─ Account blocked/temp-locked
├─ Daily quota exhausted
└─ Suspicious activity flag

Rotation flow:
1. Detect rotation trigger
2. Freeze current session
3. Switch to next available account
4. Load account's session data
5. Verify account is functional
6. Retry operation with new account
7. Log rotation event
```

---

## Session Persistence

```
Save:
  ├─ On login success
  ├─ Every 5 minutes during active session
  ├─ On task completion
  └─ On graceful shutdown

Load:
  ├─ On task start (if saved session exists)
  ├─ On account rotation
  └─ On recovery after crash

Validation:
  ├─ Check cookie expiry dates
  ├─ Verify auth tokens are valid
  └─ Test with a light page load
```

---

## Governance

1. **Encrypted Storage** — All session data is encrypted at rest. No plaintext cookie or token storage.
2. **Session Expiry** — Sessions expire after 24 hours. No indefinite session persistence.
3. **Account Limits** — Each account has a max quota per hour. No single account handles all traffic.
4. **No Credential Storage** — Sessions store tokens, not passwords. Passwords are in Security/ vault.
5. **Session Auditing** — Every session action is logged: account, action, timestamp, result.
6. **Session Cleanup** — Sessions are fully cleaned between unrelated tasks. No cross-session contamination.
7. **Concurrent Sessions** — No account is used in more than one browser instance simultaneously.
8. **Detection Response** — Account restrictions are logged. Affected accounts are quarantined for 24 hours.
